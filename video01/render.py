"""Render del Video 1: horizontal (YouTube 16:9) y shorts (9:16).

Uso:
  python render.py youtube            # video horizontal completo
  python render.py shorts             # los 8 shorts
  python render.py todo               # ambos
  python render.py cuadro B07 0.5     # un fotograma de control (bloque, fracción)
  python render.py fichas             # fotogramas de referencia para el PDF de edición

Sin locución grabada (carpeta voz/ vacía) se genera una PREVIA: subtítulos quemados,
marca "previa" y tiempos estimados. Con voz/<ID>.wav el render es el final.
"""
import math
import zlib
import os
import shutil
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import audio
import tiempos
from guion import BLOQUES, SHORTS, TITULO, CANAL

RAIZ = Path(__file__).resolve().parent
ARTE = RAIZ / "assets" / "arte"
FUENTES = RAIZ / "fonts"
SALIDA = RAIZ / "salida"
TMP = SALIDA / "_tmp"

W, H = 1920, 1080
VW, VH = 1080, 1920
FPS = tiempos.FPS_ANIM
FPS_SALIDA = 24

CREMA = (232, 223, 200)
ORO = (217, 182, 106)
ROJO = (176, 46, 46)
NEGRO_BASE = (11, 12, 16)

# ---------------------------------------------------------------- fuentes y estilos


def fuente(nombre, tam, peso=None):
    f = ImageFont.truetype(str(FUENTES / nombre), tam)
    if peso and nombre == "DMSans.ttf":
        f.set_variation_by_axes([min(40, tam), peso])
    elif peso and nombre == "Caveat.ttf":
        f.set_variation_by_axes([peso])
    return f


ESTILOS = {
    "capitulo": ("DMMono-Medium.ttf", 30, None, ORO, 6),
    "tag": ("DMMono-Regular.ttf", 28, None, CREMA, 4),
    "tag_rojo": ("DMMono-Medium.ttf", 40, None, (214, 92, 82), 4),
    "nota": ("DMMono-Regular.ttf", 21, None, (190, 182, 165), 3),
    "titulo": ("DMMono-Regular.ttf", 68, None, CREMA, 0),
    "palabra": ("BarlowCondensed-Bold.ttf", 84, None, CREMA, 3),
    "palabra_roja": ("BarlowCondensed-Bold.ttf", 84, None, (200, 58, 52), 3),
    "dato_num": ("BarlowCondensed-Bold.ttf", 170, None, CREMA, 0),
    "dato_num_rojo": ("BarlowCondensed-Bold.ttf", 170, None, (206, 62, 56), 0),
    "dato_lbl": ("DMMono-Medium.ttf", 24, None, ORO, 3),
    "cita": ("BarlowCondensed-SemiBold.ttf", 60, None, CREMA, 0),
    "cita_fuente": ("DMMono-Regular.ttf", 22, None, ORO, 3),
    "tiza": ("Caveat.ttf", 150, 700, (228, 226, 212), 0),
    "marca": ("BarlowCondensed-Bold.ttf", 190, None, CREMA, 6),
    "creditos_tit": ("DMMono-Medium.ttf", 44, None, CREMA, 8),
    "creditos": ("DMSans.ttf", 34, 400, CREMA, 0),
    "sub": ("DMSans.ttf", 40, 500, CREMA, 0),
    "sub_v": ("DMSans.ttf", 56, 700, CREMA, 0),
    "gancho_v": ("BarlowCondensed-Bold.ttf", 92, None, CREMA, 0),
    "gancho_v2": ("BarlowCondensed-Bold.ttf", 72, None, CREMA, 0),
    "kicker_v": ("DMMono-Medium.ttf", 30, None, ORO, 4),
    "marca_previa": ("DMMono-Regular.ttf", 20, None, (200, 190, 170), 3),
}


@lru_cache(maxsize=64)
def _font(estilo):
    n, tam, peso, _, _ = ESTILOS[estilo]
    return fuente(n, tam, peso)


@lru_cache(maxsize=2048)
def texto_img(txt, estilo, sombra=True):
    """Texto en RGBA ajustado, con espaciado de letras y sombra suave."""
    f = _font(estilo)
    _, _, _, color, track = ESTILOS[estilo]
    asc, desc = f.getmetrics()
    ancho = 0
    for ch in txt:
        ancho += f.getlength(ch) + track
    ancho = int(ancho - track + 4) if txt else 1
    pad = 24
    img = Image.new("RGBA", (ancho + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = pad
    for ch in txt:
        d.text((x, pad), ch, font=f, fill=color + (255,))
        x += f.getlength(ch) + track
    if sombra:
        a = img.getchannel("A").filter(ImageFilter.GaussianBlur(7))
        som = Image.new("RGBA", img.size, (0, 0, 0, 0))
        som.putalpha(a.point(lambda v: int(v * 0.75)))
        som.alpha_composite(img)
        img = som
    return img, pad, asc


def ancla_xy(img, pad, asc, x, y, ancla):
    w, h = img.size
    cw = w - 2 * pad
    ax, ay = ancla[0], ancla[1]
    ox = {"l": 0, "m": cw / 2, "r": cw}[ax]
    oy = {"s": asc, "m": (h - 2 * pad) / 2, "t": 0}.get(ay, asc)
    return int(x - pad - ox), int(y - pad - oy)


# ---------------------------------------------------------------- utilidades


def suave(x):
    x = min(1.0, max(0.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def sale(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def lerp(a, b, k):
    return a + (b - a) * k


@lru_cache(maxsize=64)
def cargar(nombre):
    p = ARTE / f"{nombre}.png"
    im = Image.open(p)
    return im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")


@lru_cache(maxsize=32)
def fondo_src(nombre, blur):
    im = cargar(nombre).convert("RGB")
    # ajustar a 16:9 por recorte central
    w, h = im.size
    if abs(w / h - 16 / 9) > 0.01:
        if w / h > 16 / 9:
            nw = int(h * 16 / 9)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w * 9 / 16)
            im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    if blur:
        im = im.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur))
    return im


@lru_cache(maxsize=16)
def mascara_foco(cx, cy, r, fuerza):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx / W - cx) * (W / H)
    dy = yy / H - cy
    d = np.sqrt(dx * dx + dy * dy)
    k = np.clip((d - r * 0.55) / (r * 0.75), 0, 1)
    k = k * k * (3 - 2 * k)
    return (1 - fuerza * k)[..., None]


@lru_cache(maxsize=1)
def vineta():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx / W - 0.5) * 1.6
    dy = (yy / H - 0.5) * 1.6
    d = np.sqrt(dx * dx + dy * dy)
    return (1 - 0.38 * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)


@lru_cache(maxsize=1)
def granos():
    g = np.random.default_rng(3)
    out = []
    for _ in range(8):
        n = g.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
        n = np.asarray(Image.fromarray(n).resize((W, H), Image.BILINEAR))
        out.append((n * 7.5)[..., None])
    return out


@lru_cache(maxsize=4)
def piso_img():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx / W - 0.5) / 0.32
    dy = (yy / H - 0.8) / 0.14
    k = np.clip(1 - np.sqrt(dx * dx + dy * dy), 0, 1) ** 1.8
    return (k[..., None] * np.array([70, 54, 38], np.float32)).astype(np.float32)


def momento(c, dur, clave_s="d", clave_f="df", defecto=0.0):
    if clave_f in c:
        return c[clave_f] * dur
    return c.get(clave_s, defecto)


# ---------------------------------------------------------------- composición


def componer(p, i, modo="h"):
    """Cuadro i (a 12 cps) del bloque p del plan. Devuelve PIL RGB 1920x1080 sin posproceso."""
    b = p["b"]
    dur = p["dur"]
    t = i / FPS
    k = t / dur if dur else 0
    jit = np.random.default_rng(zlib.crc32(f"{b['id']}-{i}".encode()))
    lienzo = Image.new("RGB", (W, H), NEGRO_BASE)
    arr_mult = None
    for c in b["capas"]:
        tipo = c["t"]
        if tipo == "negro":
            lienzo.paste(NEGRO_BASE, (0, 0, W, H))
        elif tipo == "fondo":
            src = fondo_src(c["img"], c.get("blur", 0))
            sw, sh = src.size
            z = lerp(c["zoom"][0], c["zoom"][1], suave(k))
            (x0, y0), (x1, y1) = c["centro"]
            cx, cy = lerp(x0, x1, suave(k)), lerp(y0, y1, suave(k))
            cw, ch = sw / z, sh / z
            l = min(max(cx * sw - cw / 2, 0), sw - cw) + jit.uniform(-0.4, 0.4)
            tp = min(max(cy * sh - ch / 2, 0), sh - ch) + jit.uniform(-0.4, 0.4)
            l, tp = max(0, l), max(0, tp)
            im = src.resize((W, H), Image.BICUBIC, box=(l, tp, min(sw, l + cw), min(sh, tp + ch)))
            if c.get("oscuro"):
                im = Image.blend(Image.new("RGB", (W, H), NEGRO_BASE), im, 1 - c["oscuro"])
            lienzo = im
        elif tipo == "sprite":
            sprite(lienzo, c, t, dur, jit, modo)
        elif tipo == "texto":
            texto(lienzo, c, t, dur, modo)
        elif tipo == "foco":
            m = mascara_foco(*c["c"], c["r"], c["fuerza"])
            arr_mult = m if arr_mult is None else arr_mult * m
            arr = np.asarray(lienzo, dtype=np.float32) * m
            lienzo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        elif tipo == "piso":
            arr = np.asarray(lienzo, dtype=np.float32) + piso_img()
            lienzo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        elif tipo == "parpadeo":
            g = parpadeo(t)
            arr = np.asarray(lienzo, dtype=np.float32) * g
            lienzo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        elif tipo == "borrado":
            borrado(lienzo, c, t, dur, jit)
    return lienzo


def parpadeo(t):
    if t < 0.2:
        return 0.08
    if t < 0.32:
        return 0.9
    if t < 0.5:
        return 0.15
    if t < 1.1:
        return 0.25
    if t < 1.2:
        return 1.0
    if t < 1.28:
        return 0.4
    return 1.0


def sprite(lienzo, c, t, dur, jit, modo):
    t0 = momento(c, dur)
    if t < t0:
        return
    tl = t - t0
    span = max(0.01, dur - t0)
    km = sale(tl / c["mov_dur"]) if "mov_dur" in c else suave(tl / span)
    ke = sale(tl / c["escala_dur"]) if "escala_dur" in c else suave(tl / span)
    im = cargar(c["img"])
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    (x0, y0), (x1, y1) = c["pos"]
    x, y = lerp(x0, x1, km), lerp(y0, y1, km)
    if modo == "v" and (x0 > 0.78 or x0 < 0.22) and 0 <= x0 <= 1:  # traer al recorte 4:3 lo que queda en el borde
        x = 0.5 + (x - 0.5) * 0.74
    s = lerp(c["escala"][0], c["escala"][1], ke)
    rot = lerp(c["rot"][0], c["rot"][1], km)
    op = c.get("opacidad", 1.0) * min(1.0, tl / c.get("fade", 0.3)) if c.get("fade", 0.3) > 0 else c.get("opacidad", 1.0)
    ef = c.get("efecto")
    if ef == "caer":
        kk = sale(tl / 0.35)
        y -= 0.05 * (1 - kk)
        s *= 1 + 0.06 * (1 - kk)
        op = min(op, kk * 1.5)
    if ef == "frotar":
        for f0, f1 in c.get("frotar", []):
            if f0 * dur <= t <= f1 * dur:
                x += 0.012 * math.sin(2 * math.pi * 5.5 * t)
    if c.get("pasos"):
        y += 0.006 * abs(math.sin(2 * math.pi * 0.86 * t))
        op *= 1 - suave((k_ := t / dur) * 1.6 - 0.75) if dur else 1
    hpx = max(2, int(H * c["h"] * s))
    wpx = max(2, int(im.width * hpx / im.height))
    spr = im.resize((wpx, hpx), Image.BICUBIC)
    if ef == "barrido_arriba":
        kk = sale(tl / c.get("dur_anim", 1.5))
        a = np.asarray(spr.getchannel("A"), dtype=np.float32)
        corte = int(hpx * (1 - kk))
        a[:corte] = 0
        spr.putalpha(Image.fromarray(a.astype(np.uint8)))
    if c.get("brillo"):
        g_ = c["brillo"]
        rgb = Image.eval(spr.convert("RGB"), lambda v: min(255, int(v * g_)))
        rgb.putalpha(spr.getchannel("A"))
        spr = rgb
    if "apagar" in c:
        f0 = c["apagar"][0] * dur
        g = 1 - 0.68 * suave((t - f0) / 0.6)
        rgb = Image.eval(spr.convert("RGB"), lambda v: int(v * g))
        rgb.putalpha(spr.getchannel("A"))
        spr = rgb
    rot += jit.uniform(-0.12, 0.12)
    if abs(rot) > 0.05:
        spr = spr.rotate(rot, Image.BICUBIC, expand=True)
    if op < 1:
        spr.putalpha(spr.getchannel("A").point(lambda v: int(v * max(0, op))))
    px = int(x * W - spr.width / 2 + jit.uniform(-0.6, 0.6))
    py = int(y * H - spr.height / 2 + jit.uniform(-0.6, 0.6))
    lienzo.paste(spr, (px, py), spr)


def num_contado(txt, kk):
    out, num = "", ""
    for ch in txt + " ":
        if ch.isdigit():
            num += ch
        else:
            if num:
                out += str(int(round(int(num) * kk)))
                num = ""
            out += ch
    return out.rstrip()


def texto(lienzo, c, t, dur, modo):
    if modo == "v" and c["estilo"] in ("capitulo",):
        return
    t0 = momento(c, dur)
    t1 = c["hasta_f"] * dur if "hasta_f" in c else c.get("hasta", 1e9)
    if t < t0 or t > t1 + 0.4:
        return
    tl = t - t0
    txt = c["txt"]
    op = min(1.0, tl / 0.45) * (1 - min(1.0, max(0.0, (t - t1) / 0.4)))
    dy = int(10 * (1 - sale(tl / 0.6)))
    if c.get("anim") == "maquina":
        n = int(len(txt) * min(1.0, tl / c.get("dur_anim", 2.0)))
        cursor = "_" if c["estilo"] != "tiza" else ""
        txt = txt[:n] + (cursor if n < len(c["txt"]) and int(t * 6) % 2 == 0 else "")
        op, dy = 1.0 * (1 - min(1.0, max(0.0, (t - t1) / 0.4))), 0
        if not txt:
            return
    if c.get("contar"):
        txt = num_contado(txt, sale(tl / 0.9))
    img, pad, asc = texto_img(txt, c["estilo"])
    img_full = texto_img(c["txt"], c["estilo"])[0]
    if modo == "v":  # en el short el cuadro se reduce al 74 %: los textos se achican para no encimarse
        e = 0.8
        img = img.resize((max(1, int(img.width * e)), max(1, int(img.height * e))), Image.LANCZOS)
        img_full = img_full.resize((max(1, int(img_full.width * e)), max(1, int(img_full.height * e))), Image.LANCZOS)
        pad, asc = int(pad * e), int(asc * e)
    if c.get("anim") == "maquina":
        x, y = ancla_xy(img_full, pad, asc, c["pos"][0] * W, c["pos"][1] * H, c["ancla"])
    else:
        x, y = ancla_xy(img, pad, asc, c["pos"][0] * W, c["pos"][1] * H, c["ancla"])
    if modo == "v":  # comprimir hacia el centro para que quepa en el recorte 4:3 del short
        x += int((0.5 + (c["pos"][0] - 0.5) * 0.74 - c["pos"][0]) * W)
    if op < 1:
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * op)))
    lienzo.paste(img, (x, y + dy), img)


def borrado(lienzo, c, t, dur, jit):
    x0, y0, x1, y1 = c["caja"]
    a, b_ = c["desde_f"] * dur, c["hasta_f"] * dur
    prog = min(1.0, max(0.0, (t - a) / (b_ - a)))
    box = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))
    bw, bh = box[2] - box[0], box[3] - box[1]
    if prog > 0:
        region = lienzo.crop(box)
        mancha = region.filter(ImageFilter.GaussianBlur(26))
        mancha = Image.blend(mancha, Image.new("RGB", region.size, (58, 78, 66)), 0.35)
        m = Image.new("L", region.size, 0)
        d = ImageDraw.Draw(m)
        pasos = int(90 * prog)
        for j in range(pasos + 1):
            u = j / 90
            px = u * bw
            py = bh * (0.5 + 0.32 * math.sin(u * math.pi * 7))
            d.ellipse((px - 0.09 * W, py - 0.16 * H, px + 0.09 * W, py + 0.16 * H), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(18))
        region.paste(mancha, (0, 0), m)
        lienzo.paste(region, box[:2])
    # mano con borrador
    if a - 0.6 <= t <= b_ + 0.8:
        mano = cargar(c["mano"])
        hpx = int(0.42 * H)
        mano = mano.resize((int(mano.width * hpx / mano.height), hpx), Image.BICUBIC)
        if t < a:
            u, extra = 0.0, (a - t) / 0.6
            px, py = box[0], box[1] + bh * 0.5 + extra * 0.5 * H
        elif t <= b_:
            u = prog
            px = box[0] + u * bw
            py = box[1] + bh * (0.5 + 0.32 * math.sin(u * math.pi * 7))
        else:
            extra = (t - b_) / 0.8
            px, py = box[2] + extra * 0.2 * W, box[1] + bh * 0.5 + sale(extra) * 0.6 * H
        lienzo.paste(mano, (int(px - mano.width * 0.25), int(py - mano.height * 0.45)), mano)


# ---------------------------------------------------------------- posproceso


def posproceso(img, b, i, n, previa=True):
    t = i / FPS
    dur = n / FPS
    arr = np.asarray(img, dtype=np.float32)
    flick = 1 + 0.012 * math.sin(i * 2.3) + 0.008 * math.sin(i * 0.71)
    arr = arr * vineta() * flick
    fi, fo = b.get("fundido", (0.0, 0.0))
    g = 1.0
    if fi and t < fi:
        g *= suave(t / fi)
    if fo and t > dur - fo:
        g *= suave((dur - t) / fo)
    arr = arr * g
    arr = arr + granos()[i % 8]
    # gradación: negros levantados al azul del fondo general y altas suaves
    arr = arr * 0.96 + np.array([6, 7, 10], np.float32)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def subtitulo(lienzo, txt, estilo="sub", y=None, ancho_max=1500, color=None, caja=True):
    f = _font(estilo)
    palabras = txt.split()
    lineas, cur = [], ""
    for w_ in palabras:
        prueba = (cur + " " + w_).strip()
        if f.getlength(prueba) > ancho_max and cur:
            lineas.append(cur)
            cur = w_
        else:
            cur = prueba
    if cur:
        lineas.append(cur)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.12)
    tot = lh * len(lineas)
    LW, LH = lienzo.size
    y0 = (y if y is not None else LH - 70 - tot)
    d = ImageDraw.Draw(lienzo, "RGBA")
    if caja:
        wmax = max(f.getlength(l) for l in lineas)
        d.rounded_rectangle((LW / 2 - wmax / 2 - 22, y0 - 10, LW / 2 + wmax / 2 + 22, y0 + tot + 6), 10,
                            fill=(8, 9, 12, 165))
    for j, l in enumerate(lineas):
        x = LW / 2 - f.getlength(l) / 2
        yy = y0 + j * lh
        d.text((x + 2, yy + 3), l, font=f, fill=(0, 0, 0, 200))
        d.text((x, yy), l, font=f, fill=(color or ESTILOS[estilo][3]) + (255,))


def sub_activo(p, t):
    for a, b_, txt in p["subs"]:
        if a <= t < b_ + 0.15:
            return txt
    return None


def vertical(frame, short, idx_short, total_shorts, sub, t_short, dur_short):
    """Arma el cuadro 9:16 a partir del cuadro 16:9 ya posprocesado."""
    peq = frame.resize((192, 108), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
    cw = 108 * VW / VH
    fondo = peq.crop((96 - cw / 2, 0, 96 + cw / 2, 108)).resize((VW, VH), Image.BILINEAR)
    fondo = Image.blend(Image.new("RGB", (VW, VH), NEGRO_BASE), fondo, 0.42)
    principal = frame.crop((240, 0, 1680, 1080)).resize((VW, 810), Image.BICUBIC)
    y0 = 560
    fondo.paste(principal, (0, y0))
    d = ImageDraw.Draw(fondo, "RGBA")
    d.line((0, y0 - 1, VW, y0 - 1), fill=ORO + (110,), width=2)
    d.line((0, y0 + 810, VW, y0 + 810), fill=ORO + (110,), width=2)
    # cabecera
    kick = f"{CANAL.upper()}  ·  CASO ATLANTA  ·  {idx_short}/{total_shorts}"
    img, pad, asc = texto_img(kick, "kicker_v")
    fondo.paste(img, ancla_xy(img, pad, asc, VW / 2, 225, "ms"), img)
    for est, alto in (("gancho_v", 92), ("gancho_v2", 72)):
        f = _font(est)
        lineas, cur = [], ""
        for w_ in short["gancho"].upper().split():
            prueba = (cur + " " + w_).strip()
            if f.getlength(prueba) > 960 and cur:
                lineas.append(cur)
                cur = w_
            else:
                cur = prueba
        lineas.append(cur)
        if len(lineas) <= 2:
            break
    yy = 270 if len(lineas) > 1 else 310
    for l in lineas[:3]:
        img, pad, asc = texto_img(l, est)
        fondo.paste(img, ancla_xy(img, pad, asc, VW / 2, yy + asc, "ms"), img)
        yy += alto
    # subtítulos
    if sub:
        subtitulo(fondo, sub, "sub_v", y=1420, ancho_max=940, caja=False)
    # cierre
    if t_short > dur_short - 2.0:
        k = suave((t_short - (dur_short - 2.0)) / 0.4)
        capa = Image.new("RGBA", (VW, VH), (0, 0, 0, 0))
        dd = ImageDraw.Draw(capa)
        dd.rounded_rectangle((110, 1400, VW - 110, 1600), 16, fill=(12, 13, 17, int(225 * k)))
        img, pad, asc = texto_img("HISTORIA COMPLETA EN EL CANAL", "kicker_v", sombra=False)
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * k)))
        capa.paste(img, ancla_xy(img, pad, asc, VW / 2, 1475, "ms"), img)
        img, pad, asc = texto_img(TITULO.upper(), "nota", sombra=False)
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * k)))
        capa.paste(img, ancla_xy(img, pad, asc, VW / 2, 1545, "ms"), img)
        fondo.paste(capa, (0, 0), capa)
    return fondo


# ---------------------------------------------------------------- codificación


def ffmpeg_pipe(ruta, w, h):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
           "-r", str(FPS), "-i", "-", "-r", str(FPS_SALIDA), "-c:v", "libx264", "-preset", "medium",
           "-crf", "21", "-pix_fmt", "yuv420p", "-tune", "film", str(ruta)]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def render_segmento(args):
    p, ruta, previa, modo, short_info = args
    b = p["b"]
    n = p["n"]
    proc = ffmpeg_pipe(ruta, *(W, H) if modo == "h" else (VW, VH))
    for i in range(n):
        fr = posproceso(componer(p, i, modo), b, i, n, previa)
        t = i / FPS
        sub = sub_activo(p, t)
        if modo == "h":
            if previa and sub:
                subtitulo(fr, sub, "sub", color=ORO if b.get("voz") in ("MARTA", "JAVIER") else None)
            if previa:
                img, pad, asc = texto_img("PREVIA  ·  SIN LOCUCIÓN", "marca_previa", sombra=False)
                fr.paste(img, ancla_xy(img, pad, asc, W - 40, 50, "rs"), img)
        else:
            short, idx, tot, t0s, durs = short_info
            fr = vertical(fr, short, idx, tot, sub, t0s + t, durs)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    proc.wait()
    return ruta


def concatenar(segs, audio_wav, destino, hay_voz):
    lista = TMP / f"{destino.stem}_lista.txt"
    lista.write_text("".join(f"file '{s.resolve()}'\n" for s in segs))
    mudo = TMP / f"{destino.stem}_mudo.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lista),
                    "-c", "copy", str(mudo)], check=True)
    filtro = ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11"] if hay_voz else []
    # codificación final: CRF 26 conserva el grano y deja ~50 MB por minuto (YouTube re-codifica igual)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mudo), "-i", str(audio_wav), *filtro,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "26", "-tune", "film", "-pix_fmt", "yuv420p",
                    "-r", str(FPS_SALIDA), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                    str(destino)], check=True)


def srt(plan_b, destino):
    def f(s):
        ms = int(round(s * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s_, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s_:02d},{ms:03d}"
    out, k = [], 1
    for p in plan_b:
        for a, b_, txt in p["subs"]:
            out.append(f"{k}\n{f(p['inicio'] + a)} --> {f(p['inicio'] + b_)}\n{txt}\n")
            k += 1
    destino.write_text("\n".join(out), encoding="utf-8")


def descripcion(plan_b, destino):
    caps, vistos = [], set()
    for p in plan_b:
        e = p["b"]["escena"]
        if e in ("Apertura", "Título") and "Inicio" not in vistos:
            caps.append((0.0, "Inicio"))
            vistos.add("Inicio")
        elif e not in vistos and e not in ("Apertura", "Título"):
            caps.append((p["inicio"], e))
            vistos.add(e)
    lineas = [f"{int(s // 60)}:{int(s % 60):02d} {n}" for s, n in caps]
    txt = f"""{TITULO} | {CANAL}

En Atlanta, un distrito escolar que era ejemplo nacional terminó en un tribunal: maestros y directores que cambiaron respuestas de pruebas estandarizadas bajo una presión enorme por los resultados. ¿Fue un crimen, o un sistema que empujó a la gente a cruzar la línea?

Capítulos
{chr(10).join(lineas)}

Fuentes
· Georgia Public Broadcasting · Widespread Cheating Found In Atlanta Schools (5 jul 2011)
· The Atlanta Journal-Constitution · The story so far (1 abr 2015)
· Associated Press / GPB · 11 Atlanta Educators Convicted In Test Cheating Scandal (1 abr 2015)
· NPR · Governor's Report Details Widespread, Organized Cheating In Atlanta Schools (6 jul 2011)
· PBS NewsHour · Eleven former educators convicted of racketeering charges in Atlanta (abr 2015)

Marta y Javier son personajes ficticios basados en lo documentado en el caso. Todas las imágenes son recreaciones animadas.

#educación #historia #ética #documental
"""
    destino.write_text(txt, encoding="utf-8")


def plan_short(short):
    por_id = {b["id"]: b for b in BLOQUES}
    bls = []
    for j, bid in enumerate(short["bloques"]):
        b = dict(por_id[bid])
        if j == 0:
            b["pre"] = 0.3
            b["fundido"] = (0.0, b.get("fundido", (0, 0))[1])
        if j == len(short["bloques"]) - 1:
            b["post"] = b.get("post", tiempos.POST_DEF) + 1.6
            b["fundido"] = (b.get("fundido", (0, 0))[0], 0.6)
        bls.append(b)
    return tiempos.plan(bls)


def render_youtube(procesos=4, solo=None):
    plan_b = tiempos.plan()
    previa = not any(p["voz_real"] for p in plan_b)
    TMP.mkdir(parents=True, exist_ok=True)
    trabajos = [(p, TMP / f"yt_{p['b']['id']}.mp4", previa, "h", None) for p in plan_b]
    segs = [tr[1] for tr in trabajos]
    if solo:  # re-renderizar solo esas tomas y reutilizar el resto (mismos tiempos)
        trabajos = [tr for tr in trabajos if tr[0]["b"]["id"] in solo or not tr[1].exists()]
    with Pool(procesos) as pool:
        pool.map(render_segmento, trabajos, chunksize=1)
    mezcla, hay_voz = audio.mezclar(plan_b)
    wav = TMP / "yt_audio.wav"
    audio.guardar(mezcla, wav)
    nombre = "GamiAula_YT01_horizontal" + ("_PREVIA" if previa else "") + ".mp4"
    destino = SALIDA / nombre
    concatenar(segs, wav, destino, hay_voz)
    srt(plan_b, SALIDA / "GamiAula_YT01_subtitulos.srt")
    descripcion(plan_b, SALIDA / "GamiAula_YT01_descripcion_youtube.txt")
    return destino


def render_shorts(procesos=4):
    TMP.mkdir(parents=True, exist_ok=True)
    trabajos, por_short = [], []
    for idx, sh in enumerate(SHORTS, 1):
        pl = plan_short(sh)
        durs = pl[-1]["inicio"] + pl[-1]["dur"]
        segs = []
        for p in pl:
            ruta = TMP / f"{sh['id']}_{p['b']['id']}.mp4"
            trabajos.append((p, ruta, True, "v", (sh, idx, len(SHORTS), p["inicio"], durs)))
            segs.append(ruta)
        por_short.append((sh, pl, segs))
    if "--reusar" in sys.argv:
        trabajos = [tr for tr in trabajos if not tr[1].exists()]
    with Pool(procesos) as pool:
        pool.map(render_segmento, trabajos, chunksize=1)
    salidas = []
    for sh, pl, segs in por_short:
        mezcla, hay_voz = audio.mezclar(pl)
        wav = TMP / f"{sh['id']}_audio.wav"
        audio.guardar(mezcla, wav)
        previa = not hay_voz
        slug = sh["titulo"].lower().replace(" ", "_").replace("¿", "").replace("?", "").replace(",", "")
        for a_, b_ in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n")):
            slug = slug.replace(a_, b_)
        destino = SALIDA / "shorts" / f"GamiAula_YT01_{sh['id']}_{slug}{'_PREVIA' if previa else ''}.mp4"
        destino.parent.mkdir(parents=True, exist_ok=True)
        concatenar(segs, wav, destino, hay_voz)
        salidas.append((destino, pl[-1]["inicio"] + pl[-1]["dur"]))
    return salidas


def cuadro(bid, frac, modo="h", ruta=None):
    pl = {p["b"]["id"]: p for p in tiempos.plan()}
    p = pl[bid]
    i = min(p["n"] - 1, int(frac * p["n"]))
    fr = posproceso(componer(p, i, modo), p["b"], i, p["n"])
    sub = sub_activo(p, i / FPS)
    if sub:
        subtitulo(fr, sub, "sub", color=ORO if p["b"].get("voz") in ("MARTA", "JAVIER") else None)
    ruta = ruta or (SALIDA / f"cuadro_{bid}.png")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fr.save(ruta)
    return ruta


def _ficha(p):
    """Fotograma de referencia de un bloque (sin subtítulos) para el PDF de edición."""
    i = min(p["n"] - 1, int(0.7 * p["n"]))
    fr = posproceso(componer(p, i, "h"), p["b"], i, p["n"])
    ruta = SALIDA / "fichas" / f"{p['b']['id']}.jpg"
    fr.resize((640, 360), Image.LANCZOS).save(ruta, quality=88)
    return ruta


def fichas(procesos=4):
    (SALIDA / "fichas").mkdir(parents=True, exist_ok=True)
    with Pool(procesos) as pool:
        return pool.map(_ficha, tiempos.plan())


if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else "todo"
    SALIDA.mkdir(exist_ok=True)
    if accion == "cuadro":
        print(cuadro(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.6))
    elif accion == "fichas":
        print(len(fichas()), "fichas")
    elif accion in ("youtube", "todo"):
        solo = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--solo=")), None)
        print(render_youtube(solo=solo))
    if accion in ("shorts", "todo"):
        for d, s in render_shorts():
            print(f"{d.name}  {s:.1f}s")
    if accion in ("youtube", "shorts", "todo") and "--conservar" not in sys.argv:
        shutil.rmtree(TMP, ignore_errors=True)
