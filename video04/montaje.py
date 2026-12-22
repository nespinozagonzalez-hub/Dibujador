"""Montaje final: une los planos renderizados, pone títulos, grano, subtítulos y sonido.

python montaje.py previa  [IDs]   con subtítulos quemados y el código de cada plano (para revisar y grabar la voz)
python montaje.py limpio          versión para YouTube, sin subtítulos quemados, más el .srt
python montaje.py clips           un MP4 mudo por plano
"""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import audio
import tiempos

RAIZ = Path(__file__).resolve().parent
PLANOS = Path(os.environ.get("SALIDA04", "/tmp/render04"))
SALIDA = Path(os.environ.get("ENTREGA04", "/mnt/project-files/video04"))
W, H, FPS = 1920, 1080, 24
CREMA = "#F2E8D2"

FUENTES_CREDITO = [
    ("Los hechos", ["Palo Alto Online, 17 de marzo de 2017 (exalumnos de Cubberley High School)", "thewavehome.com, preguntas frecuentes de los exalumnos",
                    "The Cubberley Catamount, 7 y 21 de abril de 1967", "Ron Jones, «The Third Wave»"]),
    ("La ficción", ["Nora, el guardaespaldas y el curso son personajes inventados.", "Los rostros no corresponden a personas reales. Diálogos adaptados."]),
]


def fuente(nombre, tam):
    return ImageFont.truetype(str(RAIZ / "fonts" / nombre), tam)


def bold(t):
    return fuente("BarlowCondensed-Bold.ttf", t)


def espaciado(d, xy, txt, fu, fill, extra, centro=False):
    x, y = xy
    if centro:
        x -= (sum(d.textlength(c, font=fu) + extra for c in txt) - extra) / 2
    for c in txt:
        d.text((x, y), c, font=fu, fill=fill)
        x += d.textlength(c, font=fu) + extra


def suave(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def capa_texto(p, previa):
    """Lista de (imagen RGBA, función alfa(t)) que van sobre el plano."""
    b, D = p["b"], p["dur"]
    out = []
    nueva = lambda: Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if b["rotulo"]:
        im = nueva()
        d = ImageDraw.Draw(im)
        fu = fuente("DMMono-Medium.ttf", 30)
        an = sum(d.textlength(c, font=fu) + 3 for c in b["rotulo"])
        d.rounded_rectangle([90, 84, 90 + an + 44, 148], 8, fill=(18, 20, 24, 190))
        espaciado(d, (112, 95), b["rotulo"], fu, CREMA, 3)
        out.append((im, lambda t: suave((t - .4) / .3) * suave((min(D, 4.8) - t) / .3)))
    if b["id"] == "A06":
        im = nueva()
        d = ImageDraw.Draw(im)
        d.text((110, 92), "LA TERCERA", font=bold(200), fill="#23434A")
        d.text((110, 262), "OLA", font=bold(300), fill="#1E6E6E")
        s = nueva()
        ImageDraw.Draw(s).text((116, 958), "El profesor que convirtió su clase en una dictadura", font=fuente("BarlowCondensed-SemiBold.ttf", 54), fill=CREMA)
        out += [(im, lambda t: suave((t - 2.6) / .25)), (s, lambda t: suave((t - 3.4) / .3))]
    if b["id"] == "I04":
        im = nueva()
        d = ImageDraw.Draw(im)
        y = 190
        for tit, ls in FUENTES_CREDITO:
            espaciado(d, (W / 2, y), tit.upper(), fuente("DMMono-Medium.ttf", 26), "#2FA39A", 6, True)
            y += 62
            for l in ls:
                d.text((W / 2, y), l, font=fuente("BarlowCondensed-SemiBold.ttf", 44), fill=CREMA, anchor="ma")
                y += 62
            y += 56
        d.text((W / 2, 900), "GamiAula", font=bold(84), fill=CREMA, anchor="ma")
        out.append((im, lambda t: suave((t - .3) / .5) * suave((D - .2 - t) / .6)))
    if previa:
        im = nueva()
        espaciado(ImageDraw.Draw(im), (W - 130, 40), b["id"], fuente("DMMono-Medium.ttf", 28), (242, 232, 210, 170), 2)
        out.append((im, lambda t: 1.0))
        for a, z, txt in p["subs"]:
            im = nueva()
            d = ImageDraw.Draw(im)
            fu = fuente("BarlowCondensed-SemiBold.ttf", 54)
            ls, l = [], ""
            for w in txt.split():
                if d.textlength(l + " " + w, font=fu) > 1450:
                    ls.append(l)
                    l = w
                else:
                    l = (l + " " + w).strip()
            ls.append(l)
            for k, l in enumerate(ls):
                d.text((W / 2, 1010 - 62 * (len(ls) - 1 - k)), l, font=fu, fill="#FFF8E6", anchor="ms", stroke_width=5, stroke_fill="#141210")
            out.append((im, lambda t, a=a, z=z: 1.0 if a <= t < z + .15 else 0.0))
    return [(im.crop(c), c[:2], f) for im, f in out if (c := im.getbbox())]


FUNDIDO = {"A00": (.8, 0), "A06": (0, .5), "B01": (.5, 0), "B04": (0, .3), "F06": (0, .5), "G05": (0, .4), "G06": (.2, 0), "G07": (0, .6), "H04": (.4, .4), "H07": (0, .7), "I01": (.6, 0), "I03": (0, .2)}

_yy, _xx = np.mgrid[0:H, 0:W]
VIN = Image.fromarray((np.clip(((_xx / W - .5) ** 2 + (_yy / H - .5) ** 2) * 2 - .38, 0, 1) * 150).astype(np.uint8))
GRANO = [Image.fromarray((np.random.default_rng(k).normal(128, 5.0, (H, W))).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)) for k in range(6)]
NEGRO = Image.new("RGB", (W, H))


def curva():
    x = np.arange(256) / 255
    y = x + .055 * np.sin(2 * np.pi * (x - .5)) * (x > 0)      # un poco más de contraste
    return [int(v) for v in (np.clip(y, 0, 1) * 255).round()] * 3


CURVA = curva()


def base(ruta, i):
    im = Image.open(ruta).convert("RGB")
    dx, dy = np.random.default_rng(i * 7 + 3).uniform(-.5, .5, 2)       # la cámara nunca queda exactamente en el mismo sitio
    e = 1280 / W * .997
    im = im.transform((W, H), Image.AFFINE, (e, 0, 2 + dx, 0, e, 1.2 + dy), Image.BICUBIC)
    im = ImageEnhance.Color(im.filter(ImageFilter.UnsharpMask(2.2, 60, 2))).enhance(1.10).point(CURVA)
    im.paste(NEGRO, (0, 0), VIN)
    g = GRANO[i % 6]
    a = np.asarray(im, dtype=np.int16) + (np.asarray(g, dtype=np.int16)[..., None] - 128)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def cuadros(p, previa, textos=True):
    b, D = p["b"], p["dur"]
    fs = sorted((PLANOS / b["id"]).glob("*.jpg"))
    n0 = int(round(p["guia"] * b["fps"]))
    fs = fs[:n0]
    capas = capa_texto(p, previa) if textos else []
    fi, fo = FUNDIDO.get(b["id"], (0, 0))
    ult, prev, clave = None, None, None
    for k in range(int(round(D * FPS))):
        t = k / FPS
        i = min(len(fs) - 1, int(t / D * n0 + 1e-6)) if fs else 0
        if i != prev:
            ult, prev = (base(fs[i], i) if fs else NEGRO.copy()), i
        al = [round(f(t), 2) for _, _, f in capas]
        v = 1.0
        if fi:
            v = min(v, t / fi)
        if fo:
            v = min(v, (D - t) / fo)
        nk = (i, tuple(al), round(max(0, v), 2))
        if nk != clave:
            im = ult.copy()
            for (c, pos, _), a in zip(capas, al):
                if a > 0:
                    im.paste(c, pos, c.getchannel("A").point(lambda q, a=a: int(q * a)))
            if nk[2] < 1:
                im = Image.blend(NEGRO, im, nk[2])
            crudo, clave = im.tobytes(), nk
        yield crudo


def codifica(ps, ruta, previa, textos=True, sonido=None, crf=18):
    c = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if sonido:
        c += ["-i", str(sonido), "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=14", "-ar", "48000", "-shortest"]
    c += ["-c:v", "libx264", "-preset", "medium" if crf > 20 else "fast", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(ruta)]
    pr = subprocess.Popen(c, stdin=subprocess.PIPE)
    for p in ps:
        for f in cuadros(p, previa, textos):
            pr.stdin.write(f)
    pr.stdin.close()
    if pr.wait():
        raise SystemExit("ffmpeg falló")


def srt(ps, ruta):
    f = lambda s: f"{int(s // 3600):02d}:{int(s // 60 % 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}"
    out, n = [], 1
    for p in ps:
        for a, z, t in p["subs"]:
            out.append(f"{n}\n{f(p['inicio'] + a)} --> {f(p['inicio'] + z + .15)}\n{t}\n")
            n += 1
    Path(ruta).write_text("\n".join(out), encoding="utf-8")


def reubica(ps):
    t = 0.0
    for p in ps:
        p["inicio"] = t
        t += p["dur"]
    return ps


if __name__ == "__main__":
    modo, ids = sys.argv[1], sys.argv[2:]
    ps = [p for p in tiempos.plan() if not ids or p["b"]["id"] in ids or p["b"]["id"][0] in ids]
    SALIDA.mkdir(parents=True, exist_ok=True)
    if modo == "clips":
        d = SALIDA / "planos"
        d.mkdir(exist_ok=True)
        for p in ps:
            codifica([p], d / f"{p['b']['id']}.mp4", False, False)
    else:
        reubica(ps)
        x, v = audio.mezclar(ps)
        tmp = Path("/tmp") / f"mezcla04_{modo}{''.join(ids)}.wav"
        audio.guardar(x + v, tmp)
        nom = "GamiAula_YT04_" + (modo if not ids else f"{modo}_{'_'.join(ids)}")
        codifica(ps, SALIDA / f"{nom}.mp4", modo == "previa", sonido=tmp, crf=25 if modo == "previa" else 19)
        srt(ps, SALIDA / f"{nom}.srt")
        print(SALIDA / f"{nom}.mp4")
