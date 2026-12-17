"""Render del Video 3: video horizontal para YouTube (16:9).

Uso:
  python render.py youtube            # video horizontal completo
  python render.py youtube --solo=A02,C01   # re-renderiza solo esas tomas (con --conservar en la pasada anterior)
  python render.py cuadro A02 0.5     # un fotograma de control (bloque, fracción)
  python render.py fichas             # fotogramas de referencia para el PDF de edición

Sin locución grabada (carpeta voz/ vacía) se genera una PREVIA: subtítulos quemados,
y tiempos estimados. Con voz/<ID>.wav el render es el final.

Lenguaje visual propio de este video (distinto de los videos 1 y 2):
  · El expediente: hojas de papel que caen sobre el escritorio del archivo, fotos antiguas pegadas,
    texto a máquina, rutas dibujadas a tinta y sellos de veredicto que golpean (con temblor de cámara).
  · Cada época con su luz: 2026 fluorescente fría, 1763 vela y sepia, 1806 noche y fuego, fábrica hollín.
  · Planos espejo entre épocas, campana que se balancea, timbre que vibra, reloj con segundero.
"""
import math
import zlib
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
from guion import BLOQUES, TITULO, CANAL, DESCRIPCION

RAIZ = Path(__file__).resolve().parent
ARTE = RAIZ / "assets" / "arte"
FUENTES = RAIZ / "fonts"
SALIDA = RAIZ / "salida"
TMP = SALIDA / "_tmp"
PREFIJO = "GamiAula_YT03"

W, H = 1920, 1080
FPS = tiempos.FPS_ANIM
FPS_SALIDA = 24

CREMA = (232, 223, 200)
ORO = (214, 180, 112)          # bronce de la campana, aclarado para texto
AZUL = (138, 166, 206)         # azul prusiano, aclarado para texto
CAFE = (200, 148, 98)
ROJO = (204, 72, 60)           # lacre / sello MITO
NEGRO_BASE = (18, 20, 23)      # #121417
TINTA = (46, 34, 26)           # tinta sepia sobre el papel
TINTA_ROJA = (138, 36, 30)
PAPEL = (216, 200, 160)        # #D8C8A0
COLOR_VOZ = {"MARTINA": (172, 202, 236), "CITA": (230, 204, 150)}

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
    "tag_azul": ("DMMono-Medium.ttf", 30, None, AZUL, 5),
    "tag_cafe": ("DMMono-Medium.ttf", 30, None, CAFE, 5),
    "nota": ("DMMono-Regular.ttf", 21, None, (196, 188, 170), 3),
    "palabra": ("BarlowCondensed-Bold.ttf", 96, None, CREMA, 3),
    "palabra_roja": ("BarlowCondensed-Bold.ttf", 96, None, ROJO, 3),
    "dato_num": ("BarlowCondensed-Bold.ttf", 200, None, CREMA, 0),
    "dato_lbl": ("DMMono-Medium.ttf", 24, None, ORO, 3),
    "cita": ("BarlowCondensed-SemiBold.ttf", 64, None, CREMA, 0),
    "cita_fuente": ("DMMono-Regular.ttf", 22, None, ORO, 3),
    "tiza": ("Caveat.ttf", 120, 600, (230, 228, 214), 0),
    "intertitulo": ("BarlowCondensed-Bold.ttf", 132, None, CREMA, 3),
    "intertitulo_sub": ("DMMono-Medium.ttf", 30, None, ORO, 8),
    "cuenta": ("BarlowCondensed-Bold.ttf", 460, None, (226, 228, 222), 0),
    "marca": ("BarlowCondensed-Bold.ttf", 190, None, CREMA, 6),
    "creditos_tit": ("DMMono-Medium.ttf", 40, None, CREMA, 8),
    "creditos": ("DMSans.ttf", 30, 400, CREMA, 0),
    "sub": ("DMSans.ttf", 40, 500, CREMA, 0),
    "marca_previa": ("DMMono-Regular.ttf", 20, None, (200, 190, 170), 3),
    "borde_pelicula": ("DMMono-Regular.ttf", 15, None, (150, 120, 70), 6),
    # sobre el papel del expediente (sin sombra)
    "tinta": ("DMMono-Medium.ttf", 30, None, TINTA, 2),
    "tinta_chica": ("DMMono-Regular.ttf", 23, None, (70, 54, 40), 3),
    "tinta_tit": ("BarlowCondensed-Bold.ttf", 76, None, TINTA, 2),
    "tinta_grande": ("BarlowCondensed-Bold.ttf", 150, None, TINTA, 2),
    "tinta_roja": ("BarlowCondensed-Bold.ttf", 76, None, TINTA_ROJA, 2),
    "tinta_mano": ("Caveat.ttf", 64, 600, (40, 52, 92), 0),
    "cita_grande": ("BarlowCondensed-SemiBold.ttf", 78, None, CREMA, 0),
    "palabra_grande": ("BarlowCondensed-Bold.ttf", 180, None, CREMA, 4),
    "palabra_azul": ("BarlowCondensed-Bold.ttf", 110, None, AZUL, 4),
    "titulo": ("BarlowCondensed-Bold.ttf", 120, None, CREMA, 2),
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


def a_16x9(im):
    w, h = im.size
    if abs(w / h - 16 / 9) > 0.01:
        if w / h > 16 / 9:
            nw = int(h * 16 / 9)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w * 9 / 16)
            im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return im


def cubrir(im, w, h):
    """Escala y recorta al centro para llenar w×h."""
    s = max(w / im.width, h / im.height)
    im = im.resize((max(1, int(im.width * s + 0.5)), max(1, int(im.height * s + 0.5))), Image.LANCZOS)
    x0, y0 = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x0, y0, x0 + w, y0 + h))


@lru_cache(maxsize=32)
def fondo_src(nombre, blur, pantalla=None):
    im = a_16x9(cargar(nombre).convert("RGB"))
    if pantalla:  # proyectar una imagen dentro de un rectángulo del fondo (pantalla de cine, televisor)
        img_p, x0, y0, x1, y1, mezcla = pantalla
        sw, sh = im.size
        box = (int(x0 * sw), int(y0 * sh), int(x1 * sw), int(y1 * sh))
        bw, bh = box[2] - box[0], box[3] - box[1]
        cont = cubrir(a_16x9(cargar(img_p).convert("RGB")), bw, bh)
        orig = np.asarray(im.crop(box), dtype=np.float32)
        c = np.asarray(cont, dtype=np.float32) * np.array([0.86, 0.94, 1.04], np.float32)
        luz = orig.mean(-1, keepdims=True) / 255.0
        mix = orig * (1 - mezcla) + c * mezcla * (0.55 + 0.6 * luz)
        reg = Image.fromarray(np.clip(mix, 0, 255).astype(np.uint8))
        m = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(m).rectangle((3, 3, bw - 4, bh - 4), fill=255)
        im.paste(reg, box[:2], m.filter(ImageFilter.GaussianBlur(2.5)))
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


@lru_cache(maxsize=16)
def mascara_resplandor(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx / W - cx) / rx) ** 2 + ((yy / H - cy) / ry) ** 2)
    return (np.clip(1 - d, 0, 1) ** 1.6)[..., None].astype(np.float32)


@lru_cache(maxsize=1)
def vineta():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx / W - 0.5) * 1.6
    dy = (yy / H - 0.5) * 1.6
    d = np.sqrt(dx * dx + dy * dy)
    return (1 - 0.40 * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)


@lru_cache(maxsize=1)
def granos():
    g = np.random.default_rng(3)
    out = []
    for _ in range(8):
        n = g.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
        n = np.asarray(Image.fromarray(n).resize((W, H), Image.BILINEAR))
        out.append((n * 7.5)[..., None])
    return out


def momento(c, dur, clave_s="d", clave_f="df", defecto=0.0):
    if clave_f in c:
        return c[clave_f] * dur
    return c.get(clave_s, defecto)


def ventana(c, t, dur):
    """¿Está la capa activa en el instante t? (d/df = entrada, hasta/hasta_f = salida)."""
    t0 = momento(c, dur)
    t1 = c["hasta_f"] * dur if "hasta_f" in c else c.get("hasta", 1e9)
    return t0 <= t < t1


def luz_proyector(t, semilla=0):
    """Parpadeo irregular de la lámpara del proyector (1 ± 6 %)."""
    i = int(t * FPS)
    r = np.random.default_rng(1000 + i + semilla).uniform(-1, 1)
    return 1 + 0.035 * math.sin(t * 47.0) + 0.03 * r


# ---------------------------------------------------------------- composición


def componer(p, i):
    """Cuadro i (a 12 cps) del bloque p del plan. Devuelve PIL RGB 1920x1080 sin posproceso."""
    b = p["b"]
    dur = p["dur"]
    t = i / FPS
    k = t / dur if dur else 0
    jit = np.random.default_rng(zlib.crc32(f"{b['id']}-{i}".encode()))
    lienzo = Image.new("RGB", (W, H), NEGRO_BASE)
    velado = any(c["t"] == "velo" for c in b["capas"])
    for c in b["capas"]:
        tipo = c["t"]
        if tipo in ("fondo", "dividido", "cuenta", "foco", "negro") and not ventana(c, t, dur):
            continue
        if tipo == "negro":
            lienzo.paste(NEGRO_BASE, (0, 0, W, H))
        elif tipo == "fondo":
            lienzo = fondo(c, k, jit)
        elif tipo == "sprite":
            sprite(lienzo, c, t, dur, jit)
        elif tipo == "texto":
            if not velado and c["pos"][1] < 0.3 and c["ancla"][0] == "l" and ventana_texto(c, t, dur):
                lienzo = velo_auto(lienzo)
                velado = True
            texto(lienzo, c, t, dur)
        elif tipo == "foco":
            m = mascara_foco(*c["c"], c["r"], c["fuerza"])
            arr = np.asarray(lienzo, dtype=np.float32) * m
            lienzo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        elif tipo == "resplandor":
            m = mascara_resplandor(*c["c"], *c["r"])
            g = c["fuerza"] * (luz_proyector(t, 7) if c.get("parpadea", True) else 1.0)
            if "df" in c or "d" in c:
                g *= suave((t - momento(c, dur)) / c.get("sube", 0.8))
            arr = np.asarray(lienzo, dtype=np.float32) + m * np.array(c["color"], np.float32) * g
            lienzo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        elif tipo == "velo":  # sombra suave arriba a la izquierda para que se lean los rótulos
            m = mascara_resplandor(*c.get("c", (0.18, 0.12)), *c.get("r", (0.42, 0.26)))
            arr = np.asarray(lienzo, dtype=np.float32) * (1 - c.get("fuerza", 0.55) * m)
            lienzo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        elif tipo == "parpadeo":
            arr = np.asarray(lienzo, dtype=np.float32) * luz_proyector(t)
            lienzo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        elif tipo == "dividido":
            lienzo = dividido(c, t, k, dur, jit)
        elif tipo == "cuenta":
            lienzo = cuenta(c, t, dur)
        elif tipo == "reloj":
            reloj(lienzo, c, t, dur, jit)
        elif tipo == "motas":
            motas(lienzo, c, t)
        elif tipo == "pelicula":
            lienzo = pelicula(lienzo, c, b, i, jit)
        elif tipo == "hoja":
            hoja(lienzo, c, t, dur, jit)
        elif tipo == "foto":
            foto(lienzo, c, t, dur, jit)
        elif tipo == "sello":
            sello(lienzo, c, t, dur, jit)
        elif tipo == "ruta":
            ruta(lienzo, c, t, dur)
        elif tipo == "fila":
            fila(lienzo, c, t, dur, jit)
    return temblor(lienzo, b["capas"], t, dur, jit)


def ventana_texto(c, t, dur):
    t0 = momento(c, dur)
    t1 = c["hasta_f"] * dur if "hasta_f" in c else c.get("hasta", 1e9)
    return t0 <= t <= t1 + 0.4


def velo_auto(lienzo):
    """Si la esquina de los rótulos es clara, la oscurece un poco para que el texto se lea."""
    lum = np.asarray(lienzo.crop((0, 0, W // 2, int(H * 0.3))).resize((48, 16)), dtype=np.float32).mean()
    f = float(np.clip((lum - 55) / 110, 0, 0.6))
    if f <= 0.02:
        return lienzo
    m = mascara_resplandor(0.18, 0.12, 0.42, 0.26)
    arr = np.asarray(lienzo, dtype=np.float32) * (1 - f * m)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def fondo(c, k, jit):
    pant = c.get("pantalla")
    src = fondo_src(c["img"], c.get("blur", 0), tuple(pant) if pant else None)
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
    return im


def rotar_carretes(im, carretes, ang):
    """Gira las zonas circulares (carretes del proyector) sobre su propio eje."""
    base = np.asarray(im).copy()
    h, w = base.shape[:2]
    for cx, cy, r, *excluir in carretes:
        cxp, cyp, rp = cx * w, cy * h, r * w
        box = (int(cxp - rp), int(cyp - rp), int(cxp + rp), int(cyp + rp))
        disco = im.crop(box).rotate(-ang, Image.BICUBIC, center=(cxp - box[0], cyp - box[1]))
        d = np.asarray(disco)
        yy, xx = np.mgrid[box[1]:box[3], box[0]:box[2]]
        m = np.hypot(xx - cxp, yy - cyp) < rp * 0.985
        if excluir:  # rectángulo (fracciones) que no se toca: la lente tapa el carrete
            ex0, ey0 = excluir[0]
            m &= ~((xx > ex0 * w) & (yy > ey0 * h))
        ys, xs = np.where(m)
        ok = (ys + box[1] < h) & (xs + box[0] < w) & (ys + box[1] >= 0) & (xs + box[0] >= 0)
        base[ys[ok] + box[1], xs[ok] + box[0]] = d[ys[ok], xs[ok]]
    return Image.fromarray(base, "RGBA")


def sprite(lienzo, c, t, dur, jit):
    t0 = momento(c, dur)
    t1 = c["hasta_f"] * dur if "hasta_f" in c else c.get("hasta", 1e9)
    if t < t0 or t > t1 + c.get("fade", 0.3):
        return
    tl = t - t0
    span = max(0.01, min(dur, t1) - t0)
    km = sale(tl / c["mov_dur"]) if "mov_dur" in c else suave(tl / span)
    ke = sale(tl / c["escala_dur"]) if "escala_dur" in c else suave(tl / span)
    im = cargar(c["img"])
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    if c.get("carretes"):
        im = rotar_carretes(im, c["carretes"], 26 * int(t * FPS))
    (x0, y0), (x1, y1) = c["pos"]
    x, y = lerp(x0, x1, km), lerp(y0, y1, km)
    s = lerp(c["escala"][0], c["escala"][1], ke)
    rot = lerp(c["rot"][0], c["rot"][1], km)
    fade = c.get("fade", 0.3)
    op = c.get("opacidad", 1.0) * (min(1.0, tl / fade) if fade > 0 else 1.0)
    if t > t1:
        op *= max(0.0, 1 - (t - t1) / max(0.01, fade))
    ef = c.get("efecto")
    if ef == "caer":
        kk = sale(tl / 0.35)
        y -= 0.05 * (1 - kk)
        s *= 1 + 0.06 * (1 - kk)
        op = min(op, kk * 1.5)
    if ef == "vibrar":
        for f0, f1 in c.get("vibrar", [(0, 1)]):
            if f0 * dur <= t <= f1 * dur:
                x += 0.004 * (1 if int(t * FPS) % 2 else -1)
                rot += 1.2 * (1 if int(t * FPS) % 2 else -1)
    if c.get("andar"):
        y -= 0.008 * abs(math.sin(2 * math.pi * c["andar"] * t))
    hpx = max(2, int(H * c["h"] * s))
    wpx = max(2, int(im.width * hpx / im.height))
    spr = im.resize((wpx, hpx), Image.BICUBIC)
    if c.get("espejo"):
        spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    g_ = c.get("brillo", 1.0)
    if c.get("luz_proyector"):
        g_ *= luz_proyector(t, 3)
    tinte = c.get("tinte")
    if "apagar" in c:
        g_ *= 1 - 0.6 * suave((t - c["apagar"] * dur) / 0.6)
    if abs(g_ - 1) > 0.005 or tinte:
        arr = np.asarray(spr, dtype=np.float32)
        mult = np.array(tinte or (1, 1, 1), np.float32) * g_
        arr[..., :3] = np.clip(arr[..., :3] * mult, 0, 255)
        spr = Image.fromarray(arr.astype(np.uint8), "RGBA")
    rot += jit.uniform(-0.12, 0.12)
    cx_px, cy_px = x * W, y * H
    if c.get("pendulo"):  # se balancea colgado de su borde superior (pos = punto de cuelgue)
        amp, frec = c["pendulo"]
        amort = math.exp(-tl * c.get("amortigua", 0.25))
        ang = amp * amort * math.sin(2 * math.pi * frec * tl)
        rot += ang
        th = math.radians(rot)
        vx, vy = -spr.height / 2 * math.sin(th), -spr.height / 2 * math.cos(th)
        cx_px, cy_px = x * W - vx, y * H - vy
    if abs(rot) > 0.05:
        spr = spr.rotate(rot, Image.BICUBIC, expand=True)
    if op < 1:
        spr.putalpha(spr.getchannel("A").point(lambda v: int(v * max(0, op))))
    px = int(cx_px - spr.width / 2 + jit.uniform(-0.6, 0.6))
    py = int(cy_px - spr.height / 2 + jit.uniform(-0.6, 0.6))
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


def texto(lienzo, c, t, dur):
    t0 = momento(c, dur)
    t1 = c["hasta_f"] * dur if "hasta_f" in c else c.get("hasta", 1e9)
    if t < t0 or t > t1 + 0.4:
        return
    tl = t - t0
    txt = c["txt"]
    op = min(1.0, tl / 0.45) * (1 - min(1.0, max(0.0, (t - t1) / 0.4)))
    dy = int(10 * (1 - sale(tl / 0.6)))
    if c.get("anim") == "parpadeo":  # entra como una imagen de proyector que se enciende
        n = int(tl * FPS)
        op = (0.0, 0.7, 0.15, 1.0, 0.55, 1.0)[n] if n < 6 else 1.0
        op *= 1 - min(1.0, max(0.0, (t - t1) / 0.4))
        dy = 0
    elif c.get("anim") == "maquina":
        n = int(len(txt) * min(1.0, tl / c.get("dur_anim", 2.0)))
        txt = txt[:n]
        op, dy = 1.0 * (1 - min(1.0, max(0.0, (t - t1) / 0.4))), 0
        if not txt:
            return
    if c.get("contar"):
        txt = num_contado(txt, sale(tl / 0.9))
    sombra = not c["estilo"].startswith("tinta")
    img, pad, asc = texto_img(txt, c["estilo"], sombra)
    if c.get("anim") == "maquina":
        img_full = texto_img(c["txt"], c["estilo"], sombra)[0]
        x, y = ancla_xy(img_full, pad, asc, c["pos"][0] * W, c["pos"][1] * H, c["ancla"])
    else:
        x, y = ancla_xy(img, pad, asc, c["pos"][0] * W, c["pos"][1] * H, c["ancla"])
    if op < 1:
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * max(0, op))))
    lienzo.paste(img, (x, y + dy), img)


def dividido(c, t, k, dur, jit):
    """Pantalla dividida horizontal: arriba la imagen a, abajo la b (los dos ojos)."""
    out = Image.new("RGB", (W, H), NEGRO_BASE)
    z = lerp(c.get("zoom", (1.0, 1.06))[0], c.get("zoom", (1.0, 1.06))[1], suave(k))
    abrir = sale((t - momento(c, dur)) / c.get("abrir", 0.0001))
    mitad = H // 2
    for j, nom in enumerate((c["a"], c["b"])):
        src = fondo_src(nom, 0)
        sw, sh = src.size
        cw = sw / max(z, 1.004)
        chh = min(sh, cw * mitad / W)
        cy = c.get("cy", 0.5) * sh
        l = max(0, min(sw - cw, (sw - cw) / 2 + jit.uniform(-0.4, 0.4)))
        tp = max(0, min(sh - chh, cy - chh / 2))
        franja = src.resize((W, mitad), Image.BICUBIC, box=(l, tp, l + cw, tp + chh))
        # la franja entra deslizándose desde los lados opuestos
        dx = int((1 - abrir) * W * (-1 if j == 0 else 1))
        out.paste(franja, (dx, j * mitad))
    d = ImageDraw.Draw(out)
    d.rectangle((0, mitad - 3, W, mitad + 3), fill=NEGRO_BASE)
    return out


def cuenta(c, t, dur):
    """Cuenta regresiva de película (líder): círculos, cruz, sector que barre y número."""
    out = Image.new("RGB", (W, H), (34, 40, 50))
    arr = np.asarray(out, dtype=np.float32) + mascara_resplandor(0.5, 0.5, 0.75, 0.95) * np.array([40, 46, 54])
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out, "RGBA")
    tl = t - momento(c, dur)
    n0 = c.get("desde", 5)
    num = n0 - int(tl)
    if num < c.get("hasta_num", 2):
        return Image.new("RGB", (W, H), NEGRO_BASE)
    frac = tl % 1.0
    cx, cy = W / 2, H / 2
    r1, r2 = 0.40 * H, 0.33 * H
    ang = -90 + 360 * frac
    d.pieslice((cx - 2 * H, cy - 2 * H, cx + 2 * H, cy + 2 * H), -90, ang, fill=(255, 255, 255, 34))
    d.line((0, cy, W, cy), fill=(10, 12, 16, 200), width=4)
    d.line((cx, 0, cx, H), fill=(10, 12, 16, 200), width=4)
    for r in (r1, r2):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(230, 232, 228, 230), width=7)
    img, pad, asc = texto_img(str(num), "cuenta", sombra=False)
    out.paste(img, ancla_xy(img, pad, asc, cx, cy + 10, "mm"), img)
    return out


@lru_cache(maxsize=4)
def esfera(nombre):
    return cargar(nombre).convert("RGBA")


def reloj(lienzo, c, t, dur, jit):
    """Reloj con manecillas por código sobre la esfera recortada (pieza 03).
    minutos: (m0, m1) sobre la hora fija; segundero opcional que avanza a saltos de un segundo."""
    t0 = momento(c, dur)
    t1 = c["hasta_f"] * dur if "hasta_f" in c else c.get("hasta", 1e9)
    if t < t0 or t > t1:
        return
    base = esfera(c.get("img", "03_reloj_esfera")).copy()
    w, h = base.size
    cx, cy = c.get("centro", (0.5, 0.5))
    cx, cy = cx * w, cy * h
    a0, a1 = c["minutos"]
    t_mov0, t_mov1 = c.get("mover_f", (0.35, 0.75))
    km = suave((t / dur - t_mov0) / max(0.01, t_mov1 - t_mov0))
    m = lerp(a0, a1, km)
    m = math.floor(m + 1e-6) if c.get("salto", True) else m
    hora = c.get("hora", 7) + m / 60
    lh, lm, ls = c.get("largos", (0.235, 0.345, 0.37))
    d = ImageDraw.Draw(base)
    manos = [(hora * 30, lh * w, 0.034 * w, (30, 26, 22, 255)), ((m % 60) * 6, lm * w, 0.022 * w, (30, 26, 22, 255))]
    if c.get("segundero"):
        sg = c.get("seg0", 0) + int(t - t0)
        manos.append((sg * 6, ls * w, 0.008 * w, (168, 34, 28, 255)))
    for ang, largo, ancho, col in manos:
        rad = math.radians(ang - 90)
        ux, uy = math.cos(rad), math.sin(rad)
        px, py = -uy, ux
        cola = 0.06 * w
        pts = [(cx - ux * cola + px * ancho / 2, cy - uy * cola + py * ancho / 2),
               (cx + ux * largo * 0.9 + px * ancho / 2, cy + uy * largo * 0.9 + py * ancho / 2),
               (cx + ux * largo, cy + uy * largo),
               (cx + ux * largo * 0.9 - px * ancho / 2, cy + uy * largo * 0.9 - py * ancho / 2),
               (cx - ux * cola - px * ancho / 2, cy - uy * cola - py * ancho / 2)]
        d.polygon([(x + 3, y + 4) for x, y in pts], fill=(60, 50, 40, 80))
        d.polygon(pts, fill=col)
    rr = 0.03 * w
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(40, 36, 30, 255))
    hpx = int(H * c["h"] * lerp(*c.get("escala", (1.0, 1.0)), suave(t / dur)))
    spr = base.resize((int(w * hpx / h), hpx), Image.LANCZOS)
    x, y = c["pos"]
    if c.get("vibrar_f") and c["vibrar_f"][0] * dur <= t <= c["vibrar_f"][1] * dur:
        x += 0.003 * (1 if int(t * FPS) % 2 else -1)
    lienzo.paste(spr, (int(x * W - spr.width / 2 + jit.uniform(-0.6, 0.6)),
                       int(y * H - spr.height / 2 + jit.uniform(-0.6, 0.6))), spr)


def motas(lienzo, c, t):
    """Polvo suspendido en el haz del proyector."""
    g = np.random.default_rng(c.get("semilla", 5))
    n = c.get("n", 60)
    x0, y0, x1, y1 = c["caja"]
    base_x = g.uniform(x0, x1, n)
    base_y = g.uniform(y0, y1, n)
    vel = g.uniform(-0.01, 0.01, (n, 2))
    tam = g.uniform(1.2, 3.2, n)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for j in range(n):
        x = (base_x[j] + vel[j, 0] * t + 0.004 * math.sin(t * 0.7 + j)) * W
        y = (base_y[j] + vel[j, 1] * t + 0.004 * math.cos(t * 0.5 + j * 1.7)) * H
        a = int(80 + 70 * math.sin(t * 2 + j))
        r = tam[j]
        d.ellipse((x - r, y - r, x + r, y + r), fill=(205, 220, 235, max(0, a)))
    capa = capa.filter(ImageFilter.GaussianBlur(0.8))
    lienzo.paste(capa, (0, 0), capa)


@lru_cache(maxsize=2)
def marco_pelicula(texto_borde):
    """Máscara del cuadro de 16 mm: banda izquierda con perforaciones, esquinas redondeadas."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    banda = int(0.058 * W)
    d.rectangle((0, 0, banda, H), fill=(14, 12, 10, 255))
    d.rectangle((W - int(0.012 * W), 0, W, H), fill=(14, 12, 10, 255))
    # esquinas redondeadas de la ventanilla
    r = 34
    esq = Image.new("L", (W, H), 255)
    de = ImageDraw.Draw(esq)
    de.rounded_rectangle((banda, 0, W - int(0.012 * W), H), r, fill=0)
    negro = Image.new("RGBA", (W, H), (14, 12, 10, 255))
    capa.paste(negro, (0, 0), esq)
    # perforaciones: la luz del proyector pasa por ellas
    d = ImageDraw.Draw(capa)
    hw, hh = int(0.026 * W), int(0.085 * H)
    paso = H / 4.0
    for j in range(-1, 6):
        yc = j * paso + paso / 2
        d.rounded_rectangle((banda * 0.62 - hw / 2, yc - hh / 2, banda * 0.62 + hw / 2, yc + hh / 2), 7,
                            fill=(176, 170, 152, 235))
    # texto del borde (vertical)
    img, pad, asc = texto_img(texto_borde, "borde_pelicula", sombra=False)
    img = img.rotate(90, expand=True)
    for yy in (int(H * 0.06), int(H * 0.56)):
        capa.paste(img, (int(banda * 0.0) - 8, yy), img)
    return capa


def pelicula(lienzo, c, b, i, jit):
    """Recuerdo filmado: vaivén de ventanilla, rayas, polvo y el marco de 16 mm."""
    dx = int(jit.uniform(-1.5, 1.5))
    dy = int(jit.normal(0, 1.6))
    img = Image.new("RGB", (W, H), (14, 12, 10))
    img.paste(lienzo, (dx, dy))
    d = ImageDraw.Draw(img, "RGBA")
    g = np.random.default_rng(zlib.crc32(f"pel-{b['id']}-{i}".encode()))
    for _ in range(g.integers(0, 3)):  # rayas verticales
        x = g.uniform(0.08, 0.98) * W
        d.line((x, 0, x + g.uniform(-6, 6), H), fill=(230, 220, 190, int(g.uniform(20, 55))), width=int(g.integers(1, 3)))
    for _ in range(g.integers(1, 7)):  # polvo y pelusas
        x, y = g.uniform(0.08, 0.98) * W, g.uniform(0, 1) * H
        r = g.uniform(1.5, 5)
        col = (12, 10, 8, int(g.uniform(90, 180))) if g.random() < 0.7 else (240, 232, 210, int(g.uniform(60, 130)))
        if g.random() < 0.2:
            d.arc((x, y, x + r * 8, y + r * 5), g.uniform(0, 180), g.uniform(180, 360), fill=col, width=2)
        else:
            d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    if c.get("marco", True):
        m = marco_pelicula(c.get("borde", "16MM   RICEVILLE   1970"))
        img.paste(m, (0, 0), m)
    return img



# ---------------------------------------------------------------- el expediente (capas propias del Video 3)


def _ruido(w, h, escala, semilla):
    g = np.random.default_rng(semilla)
    n = g.normal(0, 1, (max(2, h // escala), max(2, w // escala))).astype(np.float32)
    return np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))


@lru_cache(maxsize=48)
def hoja_img(wpx, hpx, semilla, tono):
    """Hoja de papel envejecido con borde irregular, manchas y fibras. Devuelve (RGBA, sombra L)."""
    base = np.array(PAPEL if tono == "papel" else (226, 216, 190), np.float32)
    arr = np.ones((hpx, wpx, 3), np.float32) * base
    arr += _ruido(wpx, hpx, 60, semilla)[..., None] * 9
    arr += _ruido(wpx, hpx, 6, semilla + 1)[..., None] * 3.5
    yy, xx = np.mgrid[0:hpx, 0:wpx].astype(np.float32)
    borde = np.minimum(np.minimum(xx, wpx - 1 - xx), np.minimum(yy, hpx - 1 - yy))
    arr *= (0.80 + 0.20 * np.clip(borde / (0.09 * min(wpx, hpx)), 0, 1))[..., None]
    g = np.random.default_rng(semilla)
    for _ in range(3):  # manchas de humedad
        mx, my, mr = g.uniform(0, wpx), g.uniform(0, hpx), g.uniform(0.05, 0.16) * wpx
        d = np.hypot(xx - mx, yy - my)
        arr *= (1 - 0.07 * np.clip(1 - d / mr, 0, 1) ** 2)[..., None]
    arr *= np.array([1.0, 0.985, 0.95], np.float32)
    a = (np.clip(borde - 1.5 + _ruido(wpx, hpx, 9, semilla + 2) * 2.2, 0, 1) * 255).astype(np.uint8)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    img.putalpha(Image.fromarray(a))
    sombra = Image.fromarray(a).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6))
    return img, sombra


def _entrada(c, t, dur):
    """Fracción de entrada (0..1) y opacidad de una capa con d/df y hasta/hasta_f."""
    t0 = momento(c, dur)
    t1 = c["hasta_f"] * dur if "hasta_f" in c else c.get("hasta", 1e9)
    if t < t0 or t > t1 + 0.35:
        return None, 0.0
    k = sale((t - t0) / c.get("entra", 0.45))
    op = 1.0 - min(1.0, max(0.0, (t - t1) / 0.35))
    return k, op


def _pegar_con_sombra(lienzo, img, sombra, cx, cy, rot, op, desplaza=(10, 16)):
    if abs(rot) > 0.05:
        img = img.rotate(rot, Image.BICUBIC, expand=True)
        sombra = sombra.rotate(rot, Image.BICUBIC, expand=True)
    if op < 1:
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * op)))
        sombra = sombra.point(lambda v: int(v * op))
    x, y = int(cx - img.width / 2), int(cy - img.height / 2)
    negro = Image.new("RGB", sombra.size, (0, 0, 0))
    lienzo.paste(negro, (x + desplaza[0], y + desplaza[1]), sombra)
    lienzo.paste(img, (x, y), img)


def hoja(lienzo, c, t, dur, jit):
    """Hoja del expediente que cae sobre la mesa (entra desde abajo y se asienta)."""
    k, op = _entrada(c, t, dur)
    if k is None:
        return
    wpx, hpx = int(c["w"] * W), int(c["h"] * H)
    img, sombra = hoja_img(wpx, hpx, c.get("semilla", 1), c.get("tono", "papel"))
    x, y = c["pos"]
    y = lerp(y + c.get("desde", 0.55), y, k)
    rot = c.get("rot", -1.2) + (1 - k) * 4 + jit.uniform(-0.05, 0.05)
    _pegar_con_sombra(lienzo, img, sombra, x * W, y * H, rot, op * min(1, k * 3))


@lru_cache(maxsize=48)
def foto_img(nombre, wpx, hpx, sepia, borde):
    """Fotografía antigua: recorte, virado sepia, grano, borde de papel y una cinta adhesiva."""
    src = cargar(nombre).convert("RGB")
    im = cubrir(src, wpx, hpx).filter(ImageFilter.GaussianBlur(0.7))
    arr = np.asarray(im, dtype=np.float32)
    lum = arr.mean(-1, keepdims=True)
    vir = lum * np.array([1.10, 0.96, 0.76], np.float32)
    arr = arr * (1 - sepia) + vir * sepia
    arr += _ruido(wpx, hpx, 2, wpx + hpx)[..., None] * 6
    yy, xx = np.mgrid[0:hpx, 0:wpx].astype(np.float32)
    d = np.hypot((xx / wpx - 0.5) * 1.5, (yy / hpx - 0.5) * 1.5)
    arr *= (1 - 0.35 * np.clip(d - 0.4, 0, 1))[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    b = int(borde * min(wpx, hpx))
    out = Image.new("RGBA", (wpx + 2 * b, hpx + int(2.6 * b)), (232, 224, 204, 255))
    out.paste(im, (b, b))
    cinta = Image.new("RGBA", (int(0.34 * out.width), int(0.11 * out.width)), (236, 226, 196, 150))
    cinta = cinta.rotate(4, Image.BICUBIC, expand=True)
    out.alpha_composite(cinta, (int(out.width / 2 - cinta.width / 2), -int(cinta.height * 0.35) if False else 0))
    sombra = out.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.65))
    return out, sombra


def foto(lienzo, c, t, dur, jit):
    """Foto pegada en la hoja: cae con un pequeño rebote y se queda."""
    k, op = _entrada(c, t, dur)
    if k is None:
        return
    wpx, hpx = int(c["w"] * W), int(c["h"] * H)
    img, sombra = foto_img(c["img"], wpx, hpx, c.get("sepia", 0.75), c.get("borde", 0.06))
    zoom = lerp(*c.get("zoom", (1.0, 1.0)), suave((t - momento(c, dur)) / max(0.1, dur - momento(c, dur))))
    s = (1.12 - 0.12 * k) * zoom
    if abs(s - 1) > 0.004:
        img = img.resize((int(img.width * s), int(img.height * s)), Image.BICUBIC)
        sombra = sombra.resize(img.size, Image.BICUBIC)
    x, y = c["pos"]
    _pegar_con_sombra(lienzo, img, sombra, x * W, y * H, c.get("rot", 2.0) + jit.uniform(-0.06, 0.06),
                      op * min(1, k * 2.5), (8, 12))


@lru_cache(maxsize=24)
def sello_img(nombre, wpx, semilla):
    """Impresión de sello de goma: tinta desigual, poros y bordes comidos."""
    im = cargar(nombre).convert("RGBA")
    im = im.resize((wpx, int(im.height * wpx / im.width)), Image.LANCZOS)
    a = np.asarray(im.getchannel("A"), dtype=np.float32)
    h, w = a.shape
    tinta = np.clip(0.92 + 0.16 * _ruido(w, h, 14, semilla) + 0.08 * _ruido(w, h, 3, semilla + 1), 0.35, 1.0)
    poros = _ruido(w, h, 2, semilla + 2) > 2.1
    a = a * tinta
    a[poros] *= 0.15
    im.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    return im


def sello(lienzo, c, t, dur, jit):
    """Sello de veredicto que golpea: baja desde grande, impacta (temblor) y queda estampado."""
    t0 = momento(c, dur)
    t1 = c["hasta_f"] * dur if "hasta_f" in c else c.get("hasta", 1e9)
    if t < t0 or t > t1 + 0.3:
        return
    tl = t - t0
    k = min(1.0, tl / 0.12)
    s = lerp(1.7, 1.0, k * k)
    op = k * c.get("opacidad", 1.0) * (1 - min(1.0, max(0.0, (t - t1) / 0.3)))
    img = sello_img(c["img"], int(c["w"] * W), c.get("semilla", 3))
    if abs(s - 1) > 0.01:
        img = img.resize((int(img.width * s), int(img.height * s)), Image.BICUBIC)
    img = img.rotate(c.get("rot", -6), Image.BICUBIC, expand=True)
    if op < 1:
        img.putalpha(img.getchannel("A").point(lambda v: int(v * op)))
    x, y = c["pos"]
    lienzo.paste(img, (int(x * W - img.width / 2), int(y * H - img.height / 2)), img)


def temblor(lienzo, capas, t, dur, jit):
    """Sacudón de cámara en el impacto de cada sello y en los golpes marcados con t='temblor'."""
    amp = 0.0
    for c in capas:
        if c["t"] in ("sello", "temblor"):
            t_imp = momento(c, dur) + (0.12 if c["t"] == "sello" else 0.0)
            dt = t - t_imp
            larga = c.get("dura", 0.28)
            if 0 <= dt < larga:
                amp = max(amp, c.get("amp", 9.0) * (1 - dt / larga))
    if amp < 0.5:
        return lienzo
    dx, dy = jit.uniform(-amp, amp), jit.uniform(-amp, amp)
    s = 1 + 2.2 * amp / W
    return lienzo.transform((W, H), Image.AFFINE, (1 / s, 0, dx + W * (1 - 1 / s) / 2, 0, 1 / s, dy + H * (1 - 1 / s) / 2),
                            Image.BICUBIC)


def ruta(lienzo, c, t, dur):
    """Ruta a tinta sobre el mapa o la hoja: se dibuja de punto a punto con línea punteada."""
    t0 = momento(c, dur)
    if t < t0:
        return
    pts = [(x * W, y * H) for x, y, *_ in c["puntos"]]
    tramos = len(pts) - 1
    k = min(1.0, (t - t0) / c.get("dur_anim", 3.0)) * tramos
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    col = c.get("color", TINTA_ROJA) + (235,)
    for j in range(tramos):
        f = min(1.0, max(0.0, k - j))
        if f <= 0:
            break
        (xa, ya), (xb, yb) = pts[j], pts[j + 1]
        largo = math.hypot(xb - xa, yb - ya)
        n = int(largo / 22)
        curva = c.get("curva", 0.12)
        for q_ in range(int(n * f)):
            u0, u1 = q_ / n, (q_ + 0.55) / n
            def p_(u):
                bx = xa + (xb - xa) * u - (yb - ya) * curva * math.sin(math.pi * u)
                by = ya + (yb - ya) * u + (xb - xa) * curva * math.sin(math.pi * u) * -1
                return bx, by
            d.line((*p_(u0), *p_(u1)), fill=col, width=6)
    for j, (x, y) in enumerate(pts):
        if k >= j - 0.02:
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=col, outline=(30, 20, 14, 255), width=3)
    lienzo.paste(capa, (0, 0), capa)
    for j, (x, y, *et) in enumerate(c["puntos"]):
        if et and k >= j - 0.02:
            txt, ancla = et[0], (et[1] if len(et) > 1 else "ms")
            img, pad, asc = texto_img(txt, c.get("estilo", "tinta"), False)
            dx_, dy_ = {"ms": (0, -26), "mt": (0, 26), "ls": (26, 10), "rs": (-26, 10)}.get(ancla, (0, -26))
            lienzo.paste(img, ancla_xy(img, pad, asc, x * W + dx_, y * H + dy_, ancla), img)


@lru_cache(maxsize=64)
def sprite_tenido(nombre, hpx, tinte, espejo):
    im = cargar(nombre).convert("RGBA")
    im = im.resize((max(2, int(im.width * hpx / im.height)), hpx), Image.BICUBIC)
    if espejo:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if tinte:
        arr = np.asarray(im, dtype=np.float32)
        lum = arr[..., :3].mean(-1, keepdims=True)
        arr[..., :3] = np.clip((arr[..., :3] * 0.35 + lum * 0.65) * np.array(tinte, np.float32), 0, 255)
        im = Image.fromarray(arr.astype(np.uint8), "RGBA")
    return im


def fila(lienzo, c, t, dur, jit):
    """Filas de figuras repetidas que marchan al mismo paso (los «soldados de juguete»)."""
    k, op = _entrada(c, t, dur)
    if k is None:
        return
    imgs = c["imgs"]
    for r, (y, h, n, dx, x0) in enumerate(c["filas"]):
        hpx = int(h * H)
        paso = abs(math.sin(2 * math.pi * c.get("andar", 1.6) * t + r * 0.5))
        for j in range(n):
            spr = sprite_tenido(imgs[(j + r) % len(imgs)], hpx, tuple(c.get("tinte") or ()), (j + r) % 3 == 1)
            x = (x0 + j * dx + c.get("vel", 0.0) * t) * W
            yy = y * H - 0.010 * H * paso * (h / 0.3)
            if op < 1:
                spr = spr.copy()
                spr.putalpha(spr.getchannel("A").point(lambda v: int(v * op)))
            lienzo.paste(spr, (int(x - spr.width / 2), int(yy - spr.height)), spr)


# ---------------------------------------------------------------- posproceso

GRADOS = {
    # multiplicadores por canal, tinte de negros, desaturación, grano
    "2026": (np.array([0.94, 1.00, 1.07], np.float32), np.array([5, 7, 10], np.float32), 0.08, 0.9),
    "archivo": (np.array([1.05, 1.00, 0.88], np.float32), np.array([8, 6, 4], np.float32), 0.05, 1.0),
    "1763": (np.array([1.08, 0.99, 0.84], np.float32), np.array([10, 7, 4], np.float32), 0.25, 1.3),
    "1806": (np.array([1.06, 0.90, 0.84], np.float32), np.array([8, 5, 6], np.float32), 0.18, 1.35),
    "1890": (np.array([1.07, 0.98, 0.86], np.float32), np.array([9, 7, 4], np.float32), 0.20, 1.2),
    "fabrica": (np.array([1.06, 0.96, 0.88], np.float32), np.array([8, 6, 5], np.float32), 0.10, 1.15),
    None: (np.array([1.0, 1.0, 1.0], np.float32), np.array([6, 7, 9], np.float32), 0.0, 1.0),
}
PAPEL_LUZ = np.array([236, 226, 200], np.float32)


def posproceso(img, b, i, n):
    t = i / FPS
    dur = n / FPS
    arr = np.asarray(img, dtype=np.float32)
    flick = 1 + 0.010 * math.sin(i * 2.3) + 0.007 * math.sin(i * 0.71)
    if b.get("era") in ("1763", "1806"):
        flick += 0.018 * math.sin(i * 4.3)  # luz de vela / fuego
    mult, negros, desat, gr = GRADOS[b.get("era")]
    if desat:
        lum = arr.mean(-1, keepdims=True)
        arr = arr * (1 - desat) + lum * desat
    arr = arr * mult * vineta() * flick
    fi, fo = b.get("fundido", (0.0, 0.0))
    g = 1.0
    if fi and t < fi:
        g *= suave(t / fi)
    if fo and t > dur - fo:
        g *= suave((dur - t) / fo)
    db = b.get("de_blanco")  # entra desde la luz de la lámpara / el papel
    if db and t < db:
        kb = 1 - suave(t / db)
        arr = arr * (1 - kb) + PAPEL_LUZ * kb
    blanco = b.get("a_blanco")
    if blanco and t > dur - blanco:
        kb = suave((t - (dur - blanco)) / blanco)
        arr = arr * (1 - kb) + PAPEL_LUZ * kb
    arr = arr * g
    arr = arr + granos()[i % 8] * gr
    arr = arr * 0.96 + negros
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


# ---------------------------------------------------------------- codificación


def ffmpeg_pipe(ruta, w, h):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
           "-r", str(FPS), "-i", "-", "-r", str(FPS_SALIDA), "-c:v", "libx264", "-preset", "medium",
           "-crf", "21", "-pix_fmt", "yuv420p", "-tune", "film", str(ruta)]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def cuadro_final(p, i, previa):
    b = p["b"]
    fr = posproceso(componer(p, i), b, i, p["n"])
    if previa:
        sub = sub_activo(p, i / FPS)
        if sub:
            subtitulo(fr, sub, "sub", color=COLOR_VOZ.get(b.get("voz")))
    return fr


def render_segmento(args):
    p, ruta, previa = args
    proc = ffmpeg_pipe(ruta, W, H)
    for i in range(p["n"]):
        proc.stdin.write(cuadro_final(p, i, previa).tobytes())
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
                    "-shortest", str(destino)], check=True)


def srt(plan_b, destino):
    def f(s):
        ms = int(round(s * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s_, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s_:02d},{ms:03d}"
    out, k = [], 1
    for p in plan_b:
        quien = {"MARTINA": "MARTINA: "}.get(p["b"].get("voz"), "")
        for j, (a, b_, txt) in enumerate(p["subs"]):
            out.append(f"{k}\n{f(p['inicio'] + a)} --> {f(p['inicio'] + b_)}\n{quien if j == 0 else ''}{txt}\n")
            k += 1
    destino.write_text("\n".join(out), encoding="utf-8")


def capitulos(plan_b):
    caps, vistos = [(0.0, "Inicio")], {"Inicio"}
    for p in plan_b:
        e = p["b"]["escena"]
        if e in ("Apertura", "Título", "Créditos") or e in vistos:
            continue
        caps.append((p["inicio"], e))
        vistos.add(e)
    return caps


def descripcion(plan_b, destino):
    lineas = [f"{int(s // 60)}:{int(s % 60):02d} {n}" for s, n in capitulos(plan_b)]
    destino.write_text(DESCRIPCION.format(capitulos="\n".join(lineas)), encoding="utf-8")


def liviana(origen, mb=95):
    """Copia para compartir de hasta ~100 MB: 1080p, doble pasada y limpieza suave del grano."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(origen)], capture_output=True, text=True).stdout)
    audio_k = 128
    video_k = int(mb * 8 * 1024 * 1024 / dur / 1000) - audio_k - 40
    destino = origen.with_name(origen.stem.replace("_PREVIA", "") + "_liviano.mp4")
    log = TMP / "pasada"
    comun = ["-vf", "hqdn3d=1.5:1.5:6:6", "-c:v", "libx264", "-preset", "slow", "-tune", "film",
             "-b:v", f"{video_k}k", "-passlogfile", str(log)]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(origen), *comun, "-pass", "1",
                    "-an", "-f", "null", "/dev/null"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(origen), *comun, "-pass", "2",
                    "-maxrate", f"{video_k * 2}k", "-bufsize", f"{video_k * 4}k", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", f"{audio_k}k", "-movflags", "+faststart", str(destino)], check=True)
    return destino


def render_youtube(procesos=4, solo=None):
    plan_b = tiempos.plan()
    previa = not any(p["voz_real"] for p in plan_b)
    TMP.mkdir(parents=True, exist_ok=True)
    trabajos = [(p, TMP / f"yt_{p['b']['id']}.mp4", previa) for p in plan_b]
    segs = [tr[1] for tr in trabajos]
    if solo:  # re-renderizar solo esas tomas y reutilizar el resto (mismos tiempos)
        trabajos = [tr for tr in trabajos if tr[0]["b"]["id"] in solo or not tr[1].exists()]
    # las tomas largas primero, para repartir mejor la carga
    trabajos.sort(key=lambda tr: -tr[0]["n"])
    with Pool(procesos) as pool:
        pool.map(render_segmento, trabajos, chunksize=1)
    mezcla, hay_voz = audio.mezclar(plan_b)
    wav = TMP / "yt_audio.wav"
    audio.guardar(mezcla, wav)
    destino = SALIDA / f"{PREFIJO}_horizontal{'_PREVIA' if previa else ''}.mp4"
    concatenar(segs, wav, destino, hay_voz)
    srt(plan_b, SALIDA / f"{PREFIJO}_subtitulos.srt")
    descripcion(plan_b, SALIDA / f"{PREFIJO}_descripcion_youtube.txt")
    liviana(destino)
    return destino


def cuadro(bid, frac, ruta=None):
    pl = {p["b"]["id"]: p for p in tiempos.plan()}
    p = pl[bid]
    i = min(p["n"] - 1, int(frac * p["n"]))
    fr = cuadro_final(p, i, True)
    ruta = ruta or (SALIDA / "cuadros" / f"{bid}_{int(frac * 100):02d}.png")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fr.save(ruta)
    return ruta


def _ficha(p):
    """Fotograma de referencia de un bloque (sin subtítulos) para el PDF de edición."""
    i = min(p["n"] - 1, int(p["b"].get("ficha", 0.7) * p["n"]))
    fr = posproceso(componer(p, i), p["b"], i, p["n"])
    ruta = SALIDA / "fichas" / f"{p['b']['id']}.jpg"
    fr.resize((640, 360), Image.LANCZOS).save(ruta, quality=88)
    return ruta


def fichas(procesos=4):
    (SALIDA / "fichas").mkdir(parents=True, exist_ok=True)
    with Pool(procesos) as pool:
        return pool.map(_ficha, tiempos.plan())


if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else "youtube"
    SALIDA.mkdir(exist_ok=True)
    if accion == "cuadro":
        print(cuadro(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.6))
    elif accion == "fichas":
        print(len(fichas()), "fichas")
    elif accion == "youtube":
        solo = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--solo=")), None)
        print(render_youtube(solo=solo))
        if "--conservar" not in sys.argv:
            shutil.rmtree(TMP, ignore_errors=True)
