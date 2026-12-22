"""Prueba de estilo: une los tres planos con tarjeta de título, rótulos, cifra y subtítulos como en los videos 1 y 2.

Uso: python prueba_estilo.py SALIDA.mp4      (los planos ya compuestos en /tmp/capas04 y scipy para el sonido)
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import audio as A  # noqa: E402
from guion import TITULO  # noqa: E402

W, H, FPS = 1920, 1080, 24
HUESO, ORO, ROJO = "#E8DFC8", "#D9B66A", "#C8363A"
FU = lambda n, t: ImageFont.truetype(str(RAIZ / "fonts" / n), t)
CAPAS = Path("/tmp/capas04")


def suave(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def texto(cosas):
    """cosas: [(x, y, texto, fuente, color, ancla, separación)] → capa BGR y alfa."""
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for x, y, t, f, c, an, sep in cosas:
        if sep:
            an_ = sum(d.textlength(q, font=f) + sep for q in t) - sep
            x = x - an_ / 2 if an == "m" else x
            for q in t:
                d.text((x, y), q, font=f, fill=c, anchor="ls")
                x += d.textlength(q, font=f) + sep
        else:
            d.text((x, y), t, font=f, fill=c, anchor="ms" if an == "m" else "ls")
    return im


def subtitulo(t):
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    f = FU("DMSans.ttf", 38)
    a = d.textlength(t, font=f)
    d.rounded_rectangle([W / 2 - a / 2 - 22, 948, W / 2 + a / 2 + 22, 1012], 6, fill=(12, 13, 17, 205))
    d.text((W / 2, 993), t, font=f, fill="#F4EFE4", anchor="ms")
    return im


def capa(im, a, z, f=.35):
    b = im.getbbox()
    q = np.asarray(im.crop(b), np.float32)
    return q[..., 2::-1], q[..., 3:] / 255, b, lambda t: suave((t - a) / f) * suave((z - t) / f)


mono, cond, condg = FU("DMMono-Medium.ttf", 26), FU("BarlowCondensed-Bold.ttf", 210), FU("BarlowCondensed-Bold.ttf", 104)
PLANOS = [
    ("sala", 6.0, [capa(texto([(96, 116, "LA PANTALLA", mono, HUESO, "l", 5)]), .5, 5.7),
                   capa(texto([(96, 330, "200", cond, HUESO, "l", 0), (102, 384, "ESTUDIANTES", mono, ORO, "l", 5)]), 1.0, 5.7),
                   capa(subtitulo("Doscientos estudiantes esperan a su líder."), .5, 3.3, .08), capa(subtitulo("Nadie se mueve."), 3.8, 5.6, .08)]),
    ("titulo", 4.5, []),
    ("clase", 7.0, [capa(texto([(96, 116, "PALO ALTO, CALIFORNIA  ·  1967", mono, HUESO, "l", 5)]), .4, 6.7),
                    capa(subtitulo("¿Cómo pudo tanta gente común"), 2.9, 4.5, .08), capa(subtitulo("decir que no sabía nada?"), 4.5, 6.4, .08)]),
    ("pasillo", 6.0, [capa(texto([(96, 116, "LOS ROMPEOLAS", mono, HUESO, "l", 5)]), .4, 5.6),
                      capa(subtitulo("Jones la mandó a la biblioteca."), .8, 3.4, .08)]),
]


def titulo(n):
    """Tarjeta oscura con el título que aparece letra por letra."""
    rs = np.random.default_rng(5)
    if not hasattr(titulo, "f"):
        x = sum(cv2.resize(rs.normal(0, 1, (H // k + 1, W // k + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * p for k, p in ((4, 1.0), (18, 1.6), (70, 2.4)))
        titulo.f = np.clip(np.float32((24, 18, 15)) + x[..., None] * 1.1, 0, 255)
    im = Image.fromarray(titulo.f[..., ::-1].astype(np.uint8))
    d, f = ImageDraw.Draw(im), FU("DMMono-Regular.ttf", 62)
    v = int(max(0, n / FPS - .3) / 2.4 * len(TITULO))
    corte = TITULO.rfind(" ", 0, len(TITULO) // 2 + 6)
    y = 520
    for a, l in ((0, TITULO[:corte]), (corte + 1, TITULO[corte + 1:])):
        d.text(((W - d.textlength(l, font=f)) / 2, y), l[:max(0, v - a)], font=f, fill=HUESO, anchor="ls")
        y += 96
    return np.asarray(im)[..., ::-1].astype(np.uint8)


def sonido():
    SR = A.SR
    n = int(sum(p[1] for p in PLANOS) * SR)
    x = np.zeros(n + SR)

    def suma(a, s):
        k = int(a * SR)
        f = min(n, k + len(s))
        x[k:f] += s[:f - k]

    def amb(nm, a, b, g):
        e = np.resize(A.efecto(nm), int((b - a) * SR)) * g
        r = int(.3 * SR)
        e[:r] *= np.linspace(0, 1, r)
        e[-r:] *= np.linspace(1, 0, r)
        suma(a, e)
    amb("nieve", 0, 6, .7); suma(1.0, A.efecto("golpe_suave") * .8)
    for k in range(18):
        suma(6.3 + k * .13, A.efecto("golpe_suave") * .10)
    amb("recreo", 10.5, 17.5, .4); amb("pajaros", 10.5, 17.5, .7); suma(11.9, A.efecto("tela") * .5); amb("pasos", 17.5, 23.5, .7)
    for an, a, b in (("tension", 0, 10.5), ("esperanza", 10.5, 17.5), ("nostalgia", 17.5, 23.5)):
        s = A.pad(an, b - a + 1, a) * 1.5
        r = SR // 2
        s[:r] *= np.linspace(0, 1, r); s[-r:] *= np.linspace(1, 0, r)
        suma(a, s)
    x = x[:n]
    r = int(.6 * SR)
    x[-r:] *= np.linspace(1, 0, r)
    A.guardar(x * .9 / np.abs(x).max(), "/tmp/pr.wav")


def main(ruta):
    sonido()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "/tmp/pr.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", ruta], stdin=subprocess.PIPE)
    for id, dur, cs in PLANOS:
        v = None if id == "titulo" else cv2.VideoCapture(str(CAPAS / f"{id}.mp4"))
        N = int(dur * FPS)
        for n in range(N):
            t = n / FPS
            im = titulo(n) if v is None else v.read()[1]
            for c, a, b, f in cs:
                k = f(t)
                if k > 0:
                    z = im[b[1]:b[3], b[0]:b[2]]
                    z[:] = (z * (1 - a * k) + c * a * k).astype(np.uint8)
            fu = suave((t + .04) / .35) * suave((dur - t) / .35)      # cortes por negro, breves
            p.stdin.write((im if fu > .999 else cv2.convertScaleAbs(im, alpha=fu)).tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    main(sys.argv[1])
