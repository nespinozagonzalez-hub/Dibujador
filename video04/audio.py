"""Banda sonora del video 4: ambientes, efectos y música sintetizados, más la locución.

Los tiempos de cada efecto están en segundos del plano estimado: si la locución real alarga
o acorta un plano, los efectos se corren en la misma proporción que la imagen.
Para usar un sonido real en vez del sintetizado, dejarlo en sfx/<nombre>.wav.
La locución se lee desde voz/<ID>.wav y baja la música automáticamente.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter, resample_poly

SR = 48000
RAIZ = Path(__file__).resolve().parent
rng = np.random.default_rng(7)


def _bp(x, lo, hi, orden=2):
    b, a = butter(orden, [lo / (SR / 2), hi / (SR / 2)], btype="band")
    return lfilter(b, a, x)


def _lp(x, f, orden=2):
    b, a = butter(orden, f / (SR / 2), btype="low")
    return lfilter(b, a, x)


def _hp(x, f, orden=2):
    b, a = butter(orden, f / (SR / 2), btype="high")
    return lfilter(b, a, x)


def _env(n, ataque, caida):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(ataque, 1e-4)) * np.exp(-t / max(caida, 1e-4))


def _t(seg):
    return np.arange(int(seg * SR)) / SR


def leer_wav(p: Path):
    sr, x = wavfile.read(str(p))
    if x.dtype.kind in "iu":
        x = x.astype(np.float32) / float(np.iinfo(x.dtype).max)
    else:
        x = x.astype(np.float32)
    if x.ndim == 2:
        x = x.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = resample_poly(x, SR // g, sr // g)
    return x.astype(np.float32)


def zumbido(seg=8.0):
    t = _t(seg)
    x = 0.5 * np.sin(2 * np.pi * 120 * t) + 0.25 * np.sin(2 * np.pi * 240 * t) + 0.12 * np.sin(2 * np.pi * 360 * t)
    x += 0.15 * _bp(rng.standard_normal(len(t)), 2000, 6000)
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * t)
    return 0.05 * x


def papel():
    n = int(0.55 * SR)
    x = _bp(rng.standard_normal(n), 1200, 7000) * _env(n, 0.02, 0.15)
    x *= 0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 9, n)))
    return 0.35 * x


def tiza():
    n = int(3.2 * SR)
    x = _bp(rng.standard_normal(n), 300, 1800)
    mod = 0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 2.2 * np.arange(n) / SR))
    return 0.28 * x * mod * np.minimum(1, np.arange(n) / (0.1 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.4 * SR))


def golpe():
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    f = 55 * np.exp(-t * 1.5) + 30
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.7)
    x += 0.3 * _lp(rng.standard_normal(n), 400) * _env(n, 0.001, 0.08)
    return 0.7 * x


def golpe_suave():
    return 0.45 * golpe()[: int(1.4 * SR)] * _env(int(1.4 * SR), 0.001, 0.5)


def tic():
    n = int(0.08 * SR)
    return 0.25 * _hp(rng.standard_normal(n), 2500) * _env(n, 0.0005, 0.01)


def subida(seg=2.6):
    n = int(seg * SR)
    t = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 300, 5000) * (t / seg) ** 2.2
    tono = np.sin(2 * np.pi * (80 + 140 * (t / seg) ** 2) * t) * (t / seg) ** 2
    return 0.25 * x + 0.12 * tono


def grillos(seg=18):
    n = int(seg * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f0, ritmo, fase in [(4300, 2.7, 0), (4700, 3.1, 1.3), (3900, 2.3, 2.1)]:
        canto = np.sin(2 * np.pi * f0 * t) * (np.sin(2 * np.pi * 30 * t) > 0)
        puerta = (np.sin(2 * np.pi * ritmo * t + fase) > 0.6).astype(float)
        out += canto * _lp(puerta, 60)
    return 0.025 * out


def pajaros(seg=18):
    n = int(seg * SR)
    out = np.zeros(n)
    for _ in range(int(seg * 0.9)):
        p = int(rng.uniform(0, seg - 0.5) * SR)
        m = int(rng.uniform(0.08, 0.2) * SR)
        tt = np.arange(m) / SR
        f = rng.uniform(2500, 4500) + 900 * np.sin(2 * np.pi * rng.uniform(8, 20) * tt)
        out[p:p + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1])
    return 0.03 * _lp(out, 9000)


def latido():
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for d in (0.0, 0.28):
        k = int(d * SR)
        m = n - k
        x[k:] += np.sin(2 * np.pi * 48 * t[:m]) * _env(m, 0.005, 0.12)
    return 0.6 * x


def proyector(seg=12.0):
    """Traqueteo de proyector de 16 mm: 24 golpecitos por segundo, motor y ventilador."""
    n = int(seg * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    m = int(0.012 * SR)
    clic = _bp(rng.standard_normal(m), 1500, 6000) * _env(m, 0.0004, 0.003)
    paso = SR / 24.0
    k = 0.0
    while k < n - m:
        g = 0.75 + 0.25 * rng.random()
        out[int(k):int(k) + m] += g * clic
        k += paso * (1 + rng.uniform(-0.03, 0.03))
    out += 0.25 * np.sin(2 * np.pi * 50 * t) + 0.12 * np.sin(2 * np.pi * 100 * t)
    out += 0.5 * _bp(rng.standard_normal(n), 300, 1400)
    return 0.05 * out


def arranque():
    """El proyector arranca: los golpecitos aceleran de 4 a 24 por segundo."""
    seg = 1.8
    n = int(seg * SR)
    out = np.zeros(n)
    m = int(0.014 * SR)
    tt = 0.0
    while tt < seg - 0.02:
        f = 4 + 20 * (tt / seg) ** 0.7
        k = int(tt * SR)
        out[k:k + m] += _bp(rng.standard_normal(m), 1200, 6000) * _env(m, 0.0004, 0.004)
        tt += 1 / f
    t = np.arange(n) / SR
    out += 0.3 * np.sin(2 * np.pi * (20 + 30 * t / seg) * t) * (t / seg)
    return 0.12 * out


def tela():
    n = int(0.7 * SR)
    x = _bp(rng.standard_normal(n), 700, 5000) * _env(n, 0.05, 0.25)
    x *= 0.5 + 0.5 * np.abs(np.sin(np.linspace(0, 6, n)))
    return 0.3 * x


def recreo(seg=12.0):
    """Patio de recreo a lo lejos: murmullo y gritos cortos."""
    n = int(seg * SR)
    t = np.arange(n) / SR
    base = _bp(rng.standard_normal(n), 400, 2600) * (0.6 + 0.4 * _lp(rng.random(n), 3) * 2)
    out = 0.3 * base
    for _ in range(int(seg * 1.6)):
        k = int(rng.uniform(0, seg - 0.6) * SR)
        m = int(rng.uniform(0.15, 0.4) * SR)
        tt = np.arange(m) / SR
        f = rng.uniform(500, 900) * (1 + 0.5 * np.sin(np.pi * tt / tt[-1]))
        grito = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(2 * f) / SR)
        out[k:k + m] += 0.25 * grito * np.sin(np.pi * tt / tt[-1]) ** 2
    return 0.06 * _lp(out, 5000)


def viento(seg=12.0):
    n = int(seg * SR)
    t = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 150, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + 1))
    return 0.09 * x


def tictac(seg=12.0):
    n = int(seg * SR)
    out = np.zeros(n)
    m = int(0.03 * SR)
    for j, k in enumerate(range(0, n - m, SR // 2)):
        f = 3200 if j % 2 == 0 else 2600
        out[k:k + m] += _bp(rng.standard_normal(m), f * 0.7, f * 1.3) * _env(m, 0.0003, 0.006)
    return 0.4 * out


def multitud(seg=12.0):
    """Multitud marchando a lo lejos: murmullo y pasos."""
    n = int(seg * SR)
    t = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 200, 1400) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * t))
    pasos_ = np.zeros(n)
    for k in range(0, n, int(0.55 * SR)):
        m = int(0.08 * SR)
        if k + m < n:
            pasos_[k:k + m] += _lp(rng.standard_normal(m), 300) * _env(m, 0.002, 0.03)
    return 0.07 * x + 0.12 * pasos_

# ---------------------------------------------------------------- efectos propios de este video

def _tramas(seg, golpe_, cada, azar=.02):
    n = int(seg * SR)
    out = np.zeros(n)
    t = .1
    while t < seg - .4:
        g = golpe_()
        k = int(t * SR)
        out[k:k + len(g)] += g[: n - k] * rng.uniform(.75, 1.0)
        t += cada + rng.uniform(-azar, azar)
    return out


def nieve(seg=12.0):
    """Televisor sin señal."""
    n = int(seg * SR)
    x = _bp(rng.standard_normal(n), 900, 9000) + .5 * _bp(rng.standard_normal(n), 200, 900)
    return .045 * x * (1 + .15 * _lp(rng.standard_normal(n), 6) * 20) + .012 * np.sin(2 * np.pi * 60 * _t(seg)[:n])


def apagado():
    """El televisor se apaga: clic, golpe corto y silbido que cae."""
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    x = .9 * _hp(rng.standard_normal(n), 1200) * _env(n, .0005, .012)
    x += .5 * np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 5) + 38) / SR) * _env(n, .002, .25)
    x += .10 * np.sin(2 * np.pi * np.cumsum(5200 * np.exp(-t * 2.4)) / SR) * _env(n, .01, .4)
    return .55 * x


def clic():
    n = int(.2 * SR)
    x = _bp(rng.standard_normal(n), 900, 5000) * _env(n, .0004, .010)
    d = int(.055 * SR)
    x[d:] += .6 * x[:-d]
    return .7 * x


def camara():
    """Obturador de una cámara de los 60."""
    n = int(.5 * SR)
    x = np.zeros(n)
    for t0, g, f in ((0, .9, 3200), (.045, .7, 2100), (.19, .45, 1500)):
        k = int(t0 * SR)
        x[k:] += g * _bp(rng.standard_normal(n - k), f * .5, f * 1.8) * _env(n - k, .0004, .012)
    return .7 * x


def olas(seg=12.0):
    n = int(seg * SR)
    t = np.arange(n) / SR
    s = .35 + .65 * np.sin(np.pi * ((t / 5.5) % 1)) ** 2
    return .16 * (_lp(rng.standard_normal(n), 500) * 1.4 + .5 * _bp(rng.standard_normal(n), 500, 4000)) * s


def gotas(seg=12.0):
    """Cuarto oscuro: ventilador lejano y gotas."""
    n = int(seg * SR)
    out = .035 * _lp(rng.standard_normal(n), 220)
    t = .5
    while t < seg - .6:
        k, m = int(t * SR), int(.35 * SR)
        tt = np.arange(m) / SR
        f = rng.uniform(900, 1500) * (1 + .7 * np.minimum(1, tt / .03))
        out[k:k + m] += .10 * np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(m, .002, .035)
        t += rng.uniform(1.2, 2.6)
    return out


def agua(seg=12.0):
    """El líquido de la bandeja, de un lado al otro."""
    n = int(seg * SR)
    t = np.arange(n) / SR
    s = np.abs(np.sin(2 * np.pi * .42 * t)) ** 1.5 * (.6 + .4 * _lp(rng.random(n), 8) * 2)
    x = _bp(rng.standard_normal(n), 350, 2400) * s
    return .13 * x + gotas(seg) * .8


def pasos(seg=12.0, cada=.42, g=.45):
    def p():
        m = int(.28 * SR)
        x = _lp(rng.standard_normal(m), 1100) * _env(m, .002, .045) + .5 * np.sin(2 * np.pi * 78 * np.arange(m) / SR) * _env(m, .002, .05)
        x[int(.03 * SR):] += .35 * x[: m - int(.03 * SR)]
        return g * x
    return _tramas(seg, p, cada)


def pasos_varios(seg=12.0):
    return pasos(seg, .37, .40) + .7 * pasos(seg, .46, .34) + .4 * recreo(seg)


def silla():
    n = int(.65 * SR)
    t = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 250, 1500) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 46 * t))) * np.sin(np.pi * t / .65)
    return .5 * x + .35 * golpe_suave()[:n]


def pies():
    """Diez pies que se juntan casi a la vez."""
    n = int(.8 * SR)
    x = np.zeros(n)
    for _ in range(9):
        k = int(rng.uniform(0, .10) * SR)
        m = int(.3 * SR)
        x[k:k + m] += _lp(rng.standard_normal(m), 1500) * _env(m, .001, .035)
    return .8 * x


def susurro(seg=12.0):
    n = int(seg * SR)
    s = _lp((rng.random(n // 3600 + 2) > .3).astype(float).repeat(3600)[:n], 14)
    return .13 * _bp(rng.standard_normal(n), 1800, 7500) * s


def desgarro():
    n = int(.9 * SR)
    t = np.arange(n) / SR
    x = _hp(rng.standard_normal(n), 900) * (.35 + .65 * (rng.random(n // 240 + 1) > .4).astype(float).repeat(240)[:n])
    return .55 * x * np.minimum(1, t / .04) * np.minimum(1, (.9 - t) / .25)


def motor(seg=12.0):
    """Auto viejo que llega y se detiene."""
    n = int(seg * SR)
    t = np.arange(n) / SR
    q = np.minimum(1, t / (seg * .75))
    f = 58 - 26 * q
    fa = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(fa) + .6 * np.sin(2 * fa + .4) + .35 * np.sin(3 * fa) + .5 * _lp(rng.standard_normal(n), 380)
    return .13 * x * (.35 + .65 * np.sin(np.pi * np.minimum(1, q * .85 + .12)))


SINTES = {f.__name__: f for f in (zumbido, papel, tiza, golpe, golpe_suave, tic, subida, grillos, pajaros, latido, proyector, arranque, tela, recreo, viento, tictac, multitud, nieve, apagado, clic, camara, olas, gotas, agua, pasos, pasos_varios, silla, pies, susurro, desgarro, motor)}
AMBIENTES = {"nieve", "olas", "gotas", "agua", "pasos", "pasos_varios", "susurro", "motor", "zumbido", "grillos", "pajaros",
             "proyector", "recreo", "viento", "tictac", "multitud"}     # duran todo el plano (o hasta el segundo indicado)

# Cada entrada: (S, D) → [(sonido, segundo en que entra, volumen[, segundo en que termina])], con S = inicio de cada frase y D = duración del bloque.
SFX = {
    "A00": lambda S, D: [("nieve", 0, 1.0)],
    "A01": lambda S, D: [("nieve", 0, .8)],
    "A02": lambda S, D: [("nieve", 0, .6)],
    "A03": lambda S, D: [("golpe", .15, .8), ("golpe", S[1] + .05, .9), ("golpe", S[2], 1.0), ("susurro", S[2], .8)],
    "A04": lambda S, D: [("nieve", 0, .45)],
    "A05": lambda S, D: [("gotas", 0, 1.0)],
    "A06": lambda S, D: [("olas", 0, 1.4), ("subida", .1, .7), ("golpe", 1.85, .9)],
    "B01": lambda S, D: [("recreo", 0, .55), ("pajaros", 0, .8)],
    "B02": lambda S, D: [("pajaros", 0, .6), ("tela", S[1] - .1, .5)],
    "B03": lambda S, D: [("pajaros", 0, .35, S[1]), ("subida", D - 2.6, .45)],
    "C01": lambda S, D: [("pajaros", 0, .3, S[1]), ("silla", S[1] - .1, .7), ("golpe_suave", S[1] + .3, .8), ("tictac", S[1] + .4, .22)],
    "C02": lambda S, D: [("silla", S[0] + .1, .5), ("pies", S[1] + .25, 1.0), ("tela", S[2], .8), ("tictac", 0, .18)],
    "C03": lambda S, D: [("pasos", 0, .7, S[2]), ("tictac", 0, .2, S[2]), ("tictac", S[2], .6), ("golpe_suave", S[2] + .15, .7)],
    "C04": lambda S, D: [("tictac", 0, .12), ("tela", S[1] - .4, .5)],
    "C05": lambda S, D: [("camara", .45, 1.0)],
    "D01": lambda S, D: [("tiza", S[1] - .1, .8), ("tiza", S[1] + .7, .6), ("tiza", S[2] - .1, .8), ("tiza", S[2] + .7, .6)],
    "D02": lambda S, D: [("tela", .1, .9), ("golpe_suave", .35, .7), ("olas", 0, .8)],
    "D03": lambda S, D: [("tela", .3, .6), ("pasos_varios", S[2] - .3, .6)],
    "E01": lambda S, D: [("papel", .1, .7), ("papel", .28, .6), ("papel", .44, .6), ("papel", S[1] - .05, .7), ("golpe", S[1] + .25, .9), ("latido", S[2], .6), ("latido", S[3], .7)],
    "E02": lambda S, D: [("susurro", 0, 1.0)],
    "E03": lambda S, D: [("pasos", 0, .9)],
    "E04": lambda S, D: [("pajaros", 0, .3), ("multitud", S[1] - .4, .9), ("pasos_varios", 0, .6), ("golpe", S[2] - .1, .9)],
    "F01": lambda S, D: [("silla", .1, .6)],
    "F02": lambda S, D: [("pasos", 0, .8)],
    "F03": lambda S, D: [("tictac", 0, .14), ("pajaros", 0, .35)],
    "F04": lambda S, D: [("grillos", 0, .9), ("motor", 0, .9)],
    "F05": lambda S, D: [("papel", .15, .5), ("papel", .8, .5), ("papel", 1.4, .5), ("papel", 2.0, .5), ("grillos", 0, .3), ("tiza", S[3] - .1, .8)],
    "F06": lambda S, D: [("papel", .05, .4), ("desgarro", S[0] + .12, .9), ("desgarro", S[1] - .05, .7), ("golpe_suave", S[1], .7)],
    "G01": lambda S, D: [("pies", .3, .6), ("golpe_suave", S[1], .7), ("nieve", S[2] - .1, .6)],
    "G02": lambda S, D: [("nieve", 0, .7)],
    "G03": lambda S, D: [("nieve", 0, .6), ("tictac", 0, .3, S[2]), ("nieve", S[2] - .1, .6)],
    "G04": lambda S, D: [("nieve", 0, .5), ("silla", S[1] - .1, .8), ("golpe", S[2] - .05, .8)],
    "G05": lambda S, D: [("nieve", 0, 1.0, S[0] + .2), ("clic", S[0] + .1, .7), ("apagado", S[0] + .15, 1.0)],
    "G06": lambda S, D: [("clic", S[0] + .2, .8), ("arranque", S[0] + .3, 1.0), ("proyector", S[0] + .9, .9)],
    "G07": lambda S, D: [("proyector", 0, .6)],
    "H01": lambda S, D: [("gotas", 0, 1.0)],
    "H02": lambda S, D: [("papel", .1, .7), ("golpe", .38, .8), ("golpe", S[1] - .1, 1.0)],
    "H03": lambda S, D: [("viento", 0, .9)],
    "H04": lambda S, D: [("agua", 0, 1.0), ("papel", .1, .4)],
    "H05": lambda S, D: [("agua", 0, .9), ("latido", 3.2, .7), ("latido", 4.6, .8)],
    "H06": lambda S, D: [("gotas", 0, .8)],
    "I01": lambda S, D: [("zumbido", 0, .6), ("tela", S[1] - .1, .6), ("silla", S[2] - .1, .4)],
    "I02": lambda S, D: [("gotas", 0, .8, S[1] - .3), ("clic", S[1] - .35, 1.0)],
}

AJUSTE = {"golpe": .5, "desgarro": .45, "golpe_suave": .7}      # los golpes no deben tapar la voz

# (acorde, pulsos por minuto, fuerza del pulso, caja de música)
MUSICA = {"A05": ("nostalgia", 0, 0, 1), "A06": ("oscuro", 0, 0, 1), "B03": ("oscuro", 0, 0, 0), "C05": ("nostalgia", 0, 0, 1), "F05": ("esperanza", 0, 0, 1), "F06": ("oscuro", 0, 0, 0),
          "G05": None, "G06": ("oscuro", 0, 0, 0), "G07": ("oscuro", 0, 0, 1), "H04": ("nostalgia", 0, 0, 1), "H05": ("nostalgia", 0, 0, 1), "H06": None, "I02": ("esperanza", 0, 0, 1), "I03": ("esperanza", 0, 0, 1)}
MUSICA_CAP = {"A": ("tension", 60, .5, 0), "B": ("esperanza", 0, 0, 1), "C": ("marcial", 72, .5, 0), "D": ("marcial", 80, .7, 0), "E": ("tension", 88, .9, 0),
              "F": ("nostalgia", 0, 0, 0), "G": ("tension", 60, .8, 0), "H": ("oscuro", 0, 0, 0), "I": ("nostalgia", 0, 0, 1)}
ACORDES = {
    "oscuro": [55.0, 82.41, 110.0, 130.81],
    "tension": [55.0, 58.27, 82.41, 116.54],
    "esperanza": [65.41, 98.0, 130.81, 164.81],
    "nostalgia": [65.41, 82.41, 98.0, 123.47],
    "marcial": [55.0, 82.41, 87.31, 110.0],
}
MELODIA = {"esperanza": [523.3, 659.3, 784.0, 659.3, 587.3, 784.0, 880.0, 784.0], "nostalgia": [493.9, 659.3, 784.0, 740.0, 659.3, 493.9, 587.3, 523.3],
           "oscuro": [440.0, 523.3, 659.3, 622.3, 523.3, 440.0, 415.3, 440.0]}


@lru_cache(maxsize=None)
def efecto(nombre):
    real = RAIZ / "sfx" / f"{nombre}.wav"
    return leer_wav(real) if real.exists() else np.asarray(SINTES[nombre](), dtype=np.float32)


def pad(animo, seg, fase=0.0):
    t = _t(seg) + fase
    x = np.zeros(len(t))
    for i, f in enumerate(ACORDES[animo]):
        for det in (-.6, .6):
            x += np.sin(2 * np.pi * (f + det) * t + i) / (1 + i * .6)
    x = _lp(x, 900) + .15 * _lp(rng.standard_normal(len(t)), 250)
    return .03 * x * (.75 + .25 * np.sin(2 * np.pi * .07 * t))


def _pulso(f):
    n = int(.5 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t)) * _env(n, .004, .13) + .12 * _bp(rng.standard_normal(n), 900, 3000) * _env(n, .001, .015)


def _caja(f):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 6) + .2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)) * _env(n, .002, .45)


def musica(plan):
    """Un acorde por tramo con fundido cruzado; el pulso y la caja de música siguen un reloj común para no saltar en los cortes."""
    total = plan[-1]["inicio"] + plan[-1]["dur"]
    x = np.zeros(int(total * SR) + 3 * SR)
    grupos = []
    for p in plan:
        id = p["b"]["id"]
        m = MUSICA.get(id, MUSICA_CAP[id[0]])
        if grupos and grupos[-1][0] == m:
            grupos[-1][2] = p["inicio"] + p["dur"]
        else:
            grupos.append([m, p["inicio"], p["inicio"] + p["dur"]])
    xf = 1.2
    for m, a, b in grupos:
        if m is None:
            continue
        an, bpm, fz, caja = m
        a0 = max(0, a - xf)
        s = pad(an, b - a0 + xf, a0)
        r_ = int(xf * SR)
        s[:r_] *= np.linspace(0, 1, r_)
        s[-r_:] *= np.linspace(1, 0, r_)
        k = int(a0 * SR)
        x[k:k + len(s)] += s[: len(x) - k]
        if bpm:
            d = 60 / bpm
            for j in range(int(math_ceil(a / d)), int(b / d)):
                g = _pulso(ACORDES[an][0 if j % 4 else 1]) * .075 * fz * (1.25 if j % 4 == 0 else .8)
                k = int(j * d * SR)
                x[k:k + len(g)] += g[: len(x) - k]
        if caja:
            d = .62
            for j in range(int(math_ceil((a + .4) / d)), int((b - .4) / d)):
                if j % 8 in (3, 7) and j % 16 != 7:
                    continue
                g = _caja(MELODIA[an][j % 8]) * .020
                k = int(j * d * SR)
                x[k:k + len(g)] += g[: len(x) - k]
    return x[: int(total * SR)]


def math_ceil(v):
    return int(np.ceil(v))


def mezclar(plan):
    """(música y efectos ya con la baja por voz, locución), las dos en mono float."""
    mus = musica(plan)
    n = len(mus)
    fx, voz, baja = np.zeros(n), np.zeros(n), np.ones(n)
    for p in plan:
        id = p["b"]["id"]
        a, S = p["inicio"], [q[0] for q in p["subs"]]
        for nombre, t0, gan, *fin in SFX[id](S, p["dur"]) if id in SFX else []:
            e = efecto(nombre) * AJUSTE.get(nombre, 1)
            k = int((a + t0) * SR)
            if nombre in AMBIENTES:
                m = int(((fin[0] if fin else p["dur"]) - t0) * SR)
                e = np.resize(e, m).copy()
                r_ = min(m // 3, int(.12 * SR))
                e[:r_] *= np.linspace(0, 1, r_)
                e[-r_:] *= np.linspace(1, 0, r_)
            f = min(n, k + len(e))
            fx[k:f] += gan * e[: f - k]
        if p["voz_real"]:
            v = leer_wav(RAIZ / "voz" / f"{id}.wav")
            k = int((a + p["pre"]) * SR)
            f = min(n, k + len(v))
            voz[k:f] += v[: f - k]
            baja[max(0, k - int(.3 * SR)):min(n, f + int(.4 * SR))] = .5
    if voz.any():
        baja = _lp(baja, 3)
    x = (mus * 1.5 + fx) * baja
    pico = max(np.abs(x + voz).max(), 1e-6)
    g = min(1.0, .95 / pico)
    return (x * g).astype(np.float32), (voz * g).astype(np.float32)


def guardar(x, ruta):
    wavfile.write(str(ruta), SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
