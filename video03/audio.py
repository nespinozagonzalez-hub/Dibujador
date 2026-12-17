"""Banda sonora: música de fondo (drone), ambientes y efectos, más la locución.

Todo se sintetiza en código para que la previa tenga sonido desde ya.
Si se agrega música o efectos reales, basta dejarlos en sfx/<nombre>.wav
(mono o estéreo, cualquier frecuencia): se usan en lugar del sintetizado.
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


# ---------------------------------------------------------------- utilidades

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


# ---------------------------------------------------------------- efectos

def zumbido(seg=8.0):
    t = _t(seg)
    x = 0.5 * np.sin(2 * np.pi * 120 * t) + 0.25 * np.sin(2 * np.pi * 240 * t) + 0.12 * np.sin(2 * np.pi * 360 * t)
    x += 0.15 * _bp(rng.standard_normal(len(t)), 2000, 6000)
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * t)
    return 0.05 * x


def tubo():
    n = int(0.25 * SR)
    clic = _hp(rng.standard_normal(n), 1500) * _env(n, 0.001, 0.02)
    t = np.arange(n) / SR
    zum = np.sin(2 * np.pi * 120 * t) * _env(n, 0.005, 0.12)
    return 0.35 * clic + 0.15 * zum


def papel():
    n = int(0.55 * SR)
    x = _bp(rng.standard_normal(n), 1200, 7000) * _env(n, 0.02, 0.15)
    x *= 0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 9, n)))
    return 0.35 * x


def lapiz():
    n = int(1.2 * SR)
    x = _bp(rng.standard_normal(n), 3000, 9000)
    mod = 0.5 + 0.5 * np.sin(2 * np.pi * 7 * np.arange(n) / SR) ** 2
    return 0.18 * x * mod * _env(n, 0.05, 0.6)


def goma():
    n = int(0.9 * SR)
    x = _bp(rng.standard_normal(n), 400, 2500)
    mod = np.abs(np.sin(2 * np.pi * 5.5 * np.arange(n) / SR))
    return 0.4 * x * mod * _env(n, 0.03, 0.5)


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


def mazo():
    n = int(1.5 * SR)
    t = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 300, 2500) * _env(n, 0.0005, 0.04)
    x += 0.6 * np.sin(2 * np.pi * 180 * t) * _env(n, 0.001, 0.12)
    x += 0.6 * golpe()[:n] * 0.5
    eco = np.zeros(n)
    d = int(0.09 * SR)
    eco[d:] = x[:-d] * 0.3
    return 0.8 * (x + eco)


def tic():
    n = int(0.08 * SR)
    return 0.25 * _hp(rng.standard_normal(n), 2500) * _env(n, 0.0005, 0.01)


def maquina(chars=44, dur=2.6):
    out = np.zeros(int((dur + 0.6) * SR))
    for i in range(chars):
        pos = int((i / chars) * dur * SR + rng.uniform(-0.01, 0.01) * SR)
        n = int(0.06 * SR)
        k = _bp(rng.standard_normal(n), 800, 5000) * _env(n, 0.0005, 0.012)
        k += 0.4 * np.sin(2 * np.pi * rng.uniform(180, 260) * np.arange(n) / SR) * _env(n, 0.0005, 0.02)
        pos = max(0, pos)
        out[pos:pos + n] += 0.5 * k
    return out


def subida(seg=2.6):
    n = int(seg * SR)
    t = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 300, 5000) * (t / seg) ** 2.2
    tono = np.sin(2 * np.pi * (80 + 140 * (t / seg) ** 2) * t) * (t / seg) ** 2
    return 0.25 * x + 0.12 * tono


def barrido():
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    fc = 400 + 3000 * np.sin(np.pi * t / 1.2)
    y = np.zeros(n)
    for i in range(0, n, 2400):  # filtro que barre por tramos
        y[i:i + 2400] = _bp(x[i:i + 2400], max(200, fc[i] * 0.6), min(20000, fc[i] * 1.6))
    return 0.3 * y * np.sin(np.pi * t / 1.2)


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


def pasos(seg=6):
    n = int(seg * SR)
    out = np.zeros(n)
    k = 0
    tt = 0.3
    while tt < seg - 0.4:
        p = int(tt * SR)
        m = int(0.25 * SR)
        g = 0.9 * (1 - tt / seg) ** 1.5
        out[p:p + m] += g * (_lp(rng.standard_normal(m), 900) * _env(m, 0.002, 0.05)
                             + 0.5 * np.sin(2 * np.pi * 70 * np.arange(m) / SR) * _env(m, 0.002, 0.06))
        tt += 0.58
        k += 1
    return 0.5 * out


def crt(seg=8):
    t = _t(seg)
    return 0.012 * np.sin(2 * np.pi * 15734 * t) + 0.03 * _bp(rng.standard_normal(len(t)), 60, 200)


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


def rollo_fin():
    """Final del rollo: la cola de la película golpea suelta y se va deteniendo."""
    seg = 3.2
    n = int(seg * SR)
    out = np.zeros(n)
    m = int(0.02 * SR)
    tt = 0.0
    while tt < seg - 0.05:
        f = 24 * (1 - tt / seg) ** 1.3 + 2
        k = int(tt * SR)
        out[k:k + m] += _bp(rng.standard_normal(m), 600, 4000) * _env(m, 0.0005, 0.008) * (1 - tt / seg)
        tt += 1 / f
    return 0.16 * out


def bip():
    n = int(0.17 * SR)
    t = np.arange(n) / SR
    return 0.18 * np.sin(2 * np.pi * 1000 * t) * np.minimum(1, (n - np.arange(n)) / (0.01 * SR))


def _campana(seg, f0s, ritmo=22.0):
    n = int(seg * SR)
    t = np.arange(n) / SR
    tono = sum(np.sin(2 * np.pi * f * t) / (1 + j) for j, f in enumerate(f0s))
    badajo = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * ritmo * t))
    env = np.minimum(1, t / 0.01) * np.minimum(1, (seg - t) / 0.25)
    return tono * _lp(badajo, 200) * env


def timbre():
    """Timbre eléctrico de escuela."""
    x = _campana(2.2, [1850, 2630, 4120])
    eco = np.zeros_like(x)
    d = int(0.07 * SR)
    eco[d:] = x[:-d] * 0.25
    return 0.07 * (x + eco)


def telefono():
    """Teléfono de disco antiguo: dos repiques."""
    a = _campana(1.6, [980, 1470, 2350], ritmo=18)
    pausa = np.zeros(int(1.0 * SR))
    return 0.08 * np.concatenate([a, pausa, a])


def tela():
    n = int(0.7 * SR)
    x = _bp(rng.standard_normal(n), 700, 5000) * _env(n, 0.05, 0.25)
    x *= 0.5 + 0.5 * np.abs(np.sin(np.linspace(0, 6, n)))
    return 0.3 * x


def tv(seg=12.0):
    """Televisor de tubo con un noticiero lejano (murmullo de voz ininteligible)."""
    n = int(seg * SR)
    t = np.arange(n) / SR
    silabas = _lp((rng.random(n // 2400 + 2) > 0.35).astype(float).repeat(2400)[:n], 12)
    voz = _bp(rng.standard_normal(n), 250, 2200) * silabas * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t))
    return 0.05 * voz + 0.006 * np.sin(2 * np.pi * 15734 * t) + 0.02 * _bp(rng.standard_normal(n), 2000, 7000)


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


def campana_bronce():
    """Campana escolar de bronce: tres golpes graves con cola larga."""
    seg = 4.2
    n = int(seg * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k, t0 in enumerate((0.0, 0.9, 1.8)):
        a = int(t0 * SR)
        tt = t[: n - a]
        tono = sum(np.sin(2 * np.pi * f * tt) * g * np.exp(-tt * d)
                   for f, g, d in ((392, 1.0, 1.1), (466, 0.5, 1.6), (784, 0.35, 2.2), (1052, 0.25, 3.0), (196, 0.4, 0.8)))
        out[a:] += tono * (1 - 0.15 * k)
    return 0.11 * out


def tambor():
    """Redoble militar de caja que termina en golpe."""
    seg = 2.4
    n = int(seg * SR)
    out = np.zeros(n)
    m = int(0.05 * SR)
    golpes = list(np.arange(0, 1.6, 0.055)) + [1.75, 1.95]
    for j, t0 in enumerate(golpes):
        k = int(t0 * SR)
        if k + m >= n:
            break
        g = 0.35 + 0.65 * min(1, j / 20)
        out[k:k + m] += g * _bp(rng.standard_normal(m), 800, 6000) * _env(m, 0.0005, 0.03)
        out[k:k + m] += g * 0.6 * np.sin(2 * np.pi * 190 * np.arange(m) / SR) * _env(m, 0.0005, 0.025)
    return 0.45 * out


def sirena():
    """Silbato de vapor de fábrica."""
    seg = 2.8
    n = int(seg * SR)
    t = np.arange(n) / SR
    f = 330 + 60 * np.minimum(1, t / 0.35)
    fase = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(fase) + 0.5 * np.sin(1.5 * fase) + 0.3 * np.sin(2 * fase)
    x += 0.25 * _bp(rng.standard_normal(n), 800, 3000)
    env = np.minimum(1, t / 0.15) * np.minimum(1, (seg - t) / 0.7)
    return 0.11 * x * env


def sello():
    """Golpe seco del sello de goma sobre la mesa."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = _lp(rng.standard_normal(n), 1800) * _env(n, 0.0005, 0.03)
    x += 0.9 * np.sin(2 * np.pi * (90 * np.exp(-t * 18) + 60) * t) * _env(n, 0.0005, 0.12)
    x += 0.25 * _bp(rng.standard_normal(n), 2000, 6000) * _env(n, 0.0003, 0.008)
    return 0.75 * x


def canon():
    """Cañonazo lejano."""
    n = int(3.5 * SR)
    t = np.arange(n) / SR
    x = _lp(rng.standard_normal(n), 220) * _env(n, 0.004, 0.9)
    x += 0.6 * np.sin(2 * np.pi * (45 * np.exp(-t * 2) + 28) * t) * _env(n, 0.002, 0.8)
    eco = np.zeros(n)
    d = int(0.35 * SR)
    eco[d:] = x[:-d] * 0.35
    return 0.8 * _lp(x + eco, 900)


def fuego(seg=12.0):
    """Fuego y brasas: soplido grave con chasquidos."""
    n = int(seg * SR)
    x = 0.5 * _lp(rng.standard_normal(n), 350)
    chas = (rng.random(n) > 0.9993).astype(float)
    x += 0.9 * _hp(chas * rng.standard_normal(n), 1500)
    return 0.08 * x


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


def pluma():
    """Pluma raspando papel."""
    n = int(2.0 * SR)
    t = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 2500, 7000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 3.1 * t)))
    return 0.12 * x * np.minimum(1, t / 0.05) * np.minimum(1, (2.0 - t) / 0.3)


SINTES = dict(campana_bronce=campana_bronce, tambor=tambor, sirena=sirena, sello=sello, canon=canon,
              fuego=fuego, multitud=multitud, pluma=pluma, proyector=proyector, arranque=arranque, rollo_fin=rollo_fin, bip=bip, timbre=timbre,
              telefono=telefono, tela=tela, tv=tv, recreo=recreo, viento=viento, tictac=tictac,
zumbido=zumbido, tubo=tubo, papel=papel, lapiz=lapiz, goma=goma, tiza=tiza, golpe=golpe,
              golpe_suave=golpe_suave, mazo=mazo, tic=tic, maquina=maquina, subida=subida, barrido=barrido,
              grillos=grillos, pajaros=pajaros, latido=latido, pasos=pasos, crt=crt)
AMBIENTES = {"fuego", "multitud", "zumbido", "grillos", "pajaros", "crt", "proyector", "tv", "recreo", "viento", "tictac"}  # se recortan a la duración del bloque


@lru_cache(maxsize=None)
def efecto(nombre: str):
    real = RAIZ / "sfx" / f"{nombre}.wav"
    if real.exists():
        return leer_wav(real)
    return np.asarray(SINTES[nombre](), dtype=np.float32)


# ---------------------------------------------------------------- música

ACORDES = {
    "oscuro": [55.0, 82.41, 110.0, 130.81],
    "tension": [55.0, 58.27, 82.41, 116.54],
    "esperanza": [65.41, 98.0, 130.81, 164.81],
    "nostalgia": [65.41, 82.41, 98.0, 123.47],   # Do maj7: recuerdos de 1968, cálido pero incómodo
    "frio": [55.0, 65.41, 82.41, 98.0],          # La m7
    "archivo": [49.0, 73.42, 98.0, 116.54],      # Sol m: el expediente, grave y quieto
    "marcial": [55.0, 82.41, 87.31, 110.0],      # La con b9: Prusia, obediencia
}


def pad(animo: str, seg: float, fase=0.0):
    t = _t(seg) + fase
    x = np.zeros(len(t))
    for i, f in enumerate(ACORDES[animo]):
        for det in (-0.6, 0.6):
            x += np.sin(2 * np.pi * (f + det) * t + i) / (1 + i * 0.6)
    x = _lp(x, 900)
    x += 0.15 * _lp(rng.standard_normal(len(t)), 250)
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t)
    return 0.03 * x


# ---------------------------------------------------------------- mezcla

def mezclar(plan_bloques, con_musica=True):
    """Devuelve (señal mono float32, hay_voz) para la lista de bloques del plan."""
    total = plan_bloques[-1]["inicio"] + plan_bloques[-1]["dur"] - plan_bloques[0]["inicio"]
    base = plan_bloques[0]["inicio"]
    n = int(total * SR) + SR
    mus = np.zeros(n)
    fx = np.zeros(n)
    voz = np.zeros(n)
    duck = np.ones(n)
    hay_voz = False
    xf = int(1.5 * SR)
    for p in plan_bloques:
        b = p["b"]
        a = int((p["inicio"] - base) * SR)
        m = int(p["dur"] * SR)
        # música: un pad por bloque, con fundido cruzado de 1,5 s
        if con_musica and not b.get("sin_musica"):
            s = pad(b.get("animo", "oscuro"), (m + 2 * xf) / SR, fase=p["inicio"])
            env = np.ones(len(s))
            env[:xf] = np.linspace(0, 1, xf)
            env[-xf:] = np.linspace(1, 0, xf)
            ini = max(0, a - xf)
            s = s[(xf - (a - ini)):]
            env = env[(xf - (a - ini)):]
            fin = min(n, ini + len(s))
            mus[ini:fin] += (s * env)[: fin - ini]
        # efectos
        for nombre, cuando, gan in b.get("sfx", []):
            off = cuando * p["dur"] if b.get("sfx_f") and 0 <= cuando <= 1 and nombre not in AMBIENTES else cuando
            if off < 0:
                off = p["dur"] + off
            e = efecto(nombre)
            if nombre in AMBIENTES:
                e = np.resize(e, m)
                rampa = min(len(e) // 4, int(0.6 * SR))
                e = e.copy()
                e[:rampa] *= np.linspace(0, 1, rampa)
                e[-rampa:] *= np.linspace(1, 0, rampa)
            k = a + int(off * SR)
            fin = min(n, k + len(e))
            if fin > k >= 0:
                fx[k:fin] += gan * e[: fin - k]
        # locución
        if p["voz_real"]:
            hay_voz = True
            v = leer_wav(RAIZ / "voz" / f"{b['id']}.wav")
            k = a + int(p["pre"] * SR)
            fin = min(n, k + len(v))
            voz[k:fin] += v[: fin - k]
            d0, d1 = max(0, k - int(0.3 * SR)), min(n, fin + int(0.4 * SR))
            duck[d0:d1] = 0.45
    if hay_voz:
        duck = _lp(duck, 3)
    mezcla = mus * duck + fx + voz
    mezcla = mezcla[: int(total * SR)]
    pico = np.abs(mezcla).max() or 1
    if pico > 0.95:
        mezcla *= 0.95 / pico
    return mezcla.astype(np.float32), hay_voz


def guardar(x, ruta):
    wavfile.write(str(ruta), SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
