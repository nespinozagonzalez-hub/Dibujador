"""«¿Y si…?» · DOOMSDAY 1983 — the Petrov story in the series' own look: ink + red pen on squared paper.

    python3 shorts/reels/doomsday_tinta.py
    python3 shorts/reels/doomsday_tinta.py --still 2 9 16
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BOX, BW, BH, FONT, Ink, aa_poly, aa_dot, base_spec, caps, decision_card,  # noqa: E402
                    red_circle, red_underline, seal)
from petrov import clouds, missile_arc, officer, satellite, telephone  # noqa: E402
import render  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
EMPTY = (np.zeros((BH, BW), np.float32), np.full((BH, BW), 1e9, np.float32))


def pair(seed):
    return Ink(BW, BH, seed=seed), Ink(BW, BH, seed=seed + 100)


def shot(black, red, dur, **kw):
    spec = {"art": black.render(), "box": BOX, "duration": dur, "zoom": (1.0, 1.05), "drift": (0, -8)}
    spec["layers"] = kw.pop("layers", []) + [{"art": red.render(), "color": "red"}]
    spec.update(kw)
    return spec


def shot_hook():
    k, r = pair(1)
    seal(r, k, t0=0.05)
    k.group(0.3, 1.0)
    k.text("1983", (BW / 2, 360), 170, FONT, outline=False, weight=800)
    k.group(0.5, 1.9)
    telephone(k, BW / 2, 820, s=1.35)
    r.group(1.7, 2.4)
    red_circle(r, BW / 2, 800, 340, 230, seed=2, w=5)
    return shot(k, r, 4.0, zoom=(1.0, 1.06), flash=[{"t": 1.7, "amount": 0.0, "boost": 0.0, "shake": 4, "decay": 0.3}])


def shot_radar():
    k, r = pair(2)
    cx, cy, R = BW / 2, 760, 420
    k.group(0.05, 1.3, mode="par")
    k.circle(cx, cy, R, w=3.4)
    for rr in (R * 0.25, R * 0.5, R * 0.75):
        k.circle(cx, cy, rr, w=1.4, a=0.45, double=0)
    k.line((cx - R, cy), (cx + R, cy), w=1.4, a=0.45, double=0)
    k.line((cx, cy - R), (cx, cy + R), w=1.4, a=0.45, double=0)
    for j in range(72):
        th = 2 * np.pi * j / 72
        r0 = R - (24 if j % 6 == 0 else 10)
        k.line((cx + r0 * np.cos(th), cy + r0 * np.sin(th)), (cx + R * np.cos(th), cy + R * np.sin(th)),
               w=1.5, a=0.7, double=0)
    # the missiles, in red, as the voice counts them: one… two… five
    for i, (s, e) in enumerate([(3.6, 4.4), (4.3, 5.0), (4.9, 5.4), (5.05, 5.55), (5.2, 5.7)]):
        r.group(s, e)
        missile_arc(r, cx - 300 + i * 34, cy + 280 - i * 10, cx + 230 + i * 26, cy - 270 + i * 12, 120 + i * 18,
                    w=4.0, a=1.0)
    word = Ink(BW, BH, seed=8)
    word.group(1.5, 1.9, mode="par")
    word.text("СТАРТ", (BW / 2, 200), 170, FONT, outline=False, weight=800)
    blink = [(0, 0)] + [(1.5 + 0.5 * j + d, v) for j in range(12) for d, v in ((0, 1), (0.3, 1), (0.32, 0.15), (0.48, 0.15))]

    def anim(t, E):
        th = t * 2.2
        for j in range(16):
            b = th - j * 0.035
            aa_poly(E, [(cx, cy), (cx + (R - 8) * np.cos(b), cy + (R - 8) * np.sin(b))], 0.5 * (1 - j / 16), w=2)
        return E
    return shot(k, r, 7.3, anim=anim, layers=[{"art": word.render(), "weight": blink, "color": "red"}],
                zoom=(1.0, 1.07), flash=[{"t": 1.5, "amount": 0.10, "boost": 0.0, "decay": 0.35, "shake": 8},
                                         {"t": 5.2, "amount": 0.12, "boost": 0.0, "decay": 0.4, "shake": 10}])


def shot_officer():
    k, r = pair(3)
    officer(k, 1.05, 300, 120, t=(0.1, 2.0))
    k.group(0.6, 2.0)
    k.line((-20, 1000), (BW + 20, 1000), w=2.8, a=0.9)
    k.hatch([(-20, 1000), (BW + 20, 1000), (BW + 20, 1320), (-20, 1320)], angle=-25, spacing=26, a=0.25)
    k.group(1.2, 2.6)
    telephone(k, 330, 930, s=0.95)
    r.group(3.9, 4.5)
    red_circle(r, 330, 900, 250, 150, seed=5, w=5)
    r.group(4.4, 4.9)
    r.stroke([(560, 640), (520, 720), (470, 780)], w=4, double=0)
    r.poly([(445, 752), (470, 780), (500, 760)], w=4, double=0)
    return shot(k, r, 6.4, focus=(0.5, 0.3), focus_radius=(0.36, 0.3), dim=0.35,
                rack={"focus": (0.3, 0.7), "focus_radius": (0.3, 0.15), "at": 3.6, "dur": 0.7})


def shot_five():
    k, r = pair(4)
    k.group(0.05, 0.8)
    th = np.linspace(np.pi * 1.1, np.pi * 1.9, 120)
    Rr, cx, cy = 1500, BW / 2, 2650
    k.stroke(np.stack([cx + Rr * np.cos(th), cy + Rr * np.sin(th)], 1), w=3.2, a=0.95, smooth=False)
    k.group(0.2, 1.2)
    for i in range(5):
        missile_arc(k, 90 + i * 40, 1180 - i * 8, 880 + i * 30, 1140 - i * 6, 560 + i * 40, w=3.4)
    k.group(1.0, 1.5)
    k.text("5", (BW / 2, 330), 210, FONT, outline=False, weight=800)
    r.group(2.0, 3.2, mode="rand")
    g = np.random.default_rng(4)
    for i in range(130):
        missile_arc(r, g.uniform(-60, 420), g.uniform(1100, 1250), g.uniform(620, 1140), g.uniform(1080, 1240),
                    g.uniform(380, 900), w=1.6, a=g.uniform(0.35, 0.7))
    r.group(2.3, 3.0)
    r.text("un ataque real: cientos", (BW / 2, 470), 64, FONT, outline=False, weight=700)
    return shot(k, r, 4.0, zoom=(1.0, 1.05))


def shot_clock():
    k, r = pair(5)
    cx, cy, R = BW / 2, 640, 380
    k.group(0.05, 1.2)
    k.circle(cx, cy, R, w=3.6)
    k.circle(cx, cy, R + 22, w=2.0, a=0.6)
    for j in range(60):
        th = 2 * np.pi * j / 60
        r0 = R - (40 if j % 5 == 0 else 18)
        k.line((cx + r0 * np.sin(th), cy - r0 * np.cos(th)), (cx + (R - 6) * np.sin(th), cy - (R - 6) * np.cos(th)),
               w=3 if j % 5 == 0 else 1.5, a=0.9, double=0)
    for h, lab in ((0, "12"), (3, "3"), (6, "6"), (9, "9")):
        th = 2 * np.pi * h / 12
        k.text(lab, (cx + (R - 95) * np.sin(th), cy - (R - 95) * np.cos(th) + 6), 70, FONT, outline=False, weight=700)
    r.group(4.0, 4.6)
    r.text("23 minutos", (BW / 2, 1160), 96, FONT, outline=False, weight=800)
    a0, a1 = 2.2, 4.4

    def minutes(t):
        return 23.0 * float(np.clip((t - a0) / (a1 - a0), 0, 1)) ** 0.85

    def hands(t, E):
        m = minutes(t)
        thm = 2 * np.pi * m / 60
        thh = 2 * np.pi * (0 + m / 60) / 12
        aa_poly(E, [(cx, cy), (cx + (R - 60) * np.sin(thm), cy - (R - 60) * np.cos(thm))], 1.0, w=7)
        aa_poly(E, [(cx, cy), (cx + (R * 0.5) * np.sin(thh), cy - (R * 0.5) * np.cos(thh))], 1.0, w=10)
        aa_dot(E, cx, cy, 14, 1.0)
        return E

    def sweep(t, E):
        m = minutes(t)
        if m > 0.05:
            ths = np.linspace(0, 2 * np.pi * m / 60, max(2, int(m * 4)))
            for rr in np.arange(60, R - 70, 14):
                aa_poly(E, np.stack([cx + rr * np.sin(ths), cy - rr * np.cos(ths)], 1), 0.55, w=3)
        return E
    return shot(k, r, 5.0, anim=hands, anim_red=sweep, zoom=(1.0, 1.06))


def shot_sun():
    k, r = pair(6)
    k.group(0.05, 1.0)
    satellite(k, 330, 330, s=0.8)
    k.group(0.4, 1.3)
    k.circle(900, 150, 70, w=3.2)
    for j in range(10):
        th = 2 * np.pi * j / 10
        k.line((900 + 85 * np.cos(th), 150 + 85 * np.sin(th)), (900 + 120 * np.cos(th), 150 + 120 * np.sin(th)), w=2.4)
    k.group(0.6, 1.9, mode="seq")
    clouds(k, 860, a=0.9, seed=3)
    clouds(k, 960, a=0.6, seed=4)
    r.group(1.4, 2.3, mode="par")
    for gx in (520, 610, 700):
        r.line((900, 150), (gx, 815), w=2.2, a=0.8, double=0)
        r.line((gx, 815), (330, 410), w=2.2, a=0.8, double=0)
    k.group(3.0, 3.9)
    k.text("Stanislav Petrov", (BW / 2, 1090), 80, FONT, outline=False, weight=800)
    k.group(3.6, 4.1)
    k.text("1939 – 2017", (BW / 2, 1175), 54, FONT, outline=False, weight=600)
    r.group(3.9, 4.3)
    red_underline(r, BW / 2 - 300, BW / 2 + 300, 1132, w=4)

    def glints(t, E):
        if t > 2.0:
            for j, gx in enumerate((520, 610, 700)):
                v = max(0.0, np.sin(t * 5 + j * 2.0))
                aa_dot(E, gx, 815, 6 + 8 * v, 1.0 * v)
        return E
    return shot(k, r, 5.2, anim_red=glints, zoom=(1.0, 1.05))


def shot_decide():
    k, r = pair(7)
    seal(r, k, t0=0.05, y=150, small=True)
    k.group(0, 0.1)
    decision_card(r, k, "Reportar el ataque", "Decir que es una falla", t0=0.5)
    return shot(k, r, 7.1, zoom=(1.0, 1.03), drift=(0, 0), fade_out=0.6)


SCRIPT = [
    (0.2, 2.7, "1983. El mundo estuvo a *una llamada* del fin."),
    (2.7, 3.9, "Y nadie se enteró."),
    (4.1, 5.6, "Búnker secreto. Medianoche."),
    (5.6, 7.6, "La pantalla grita: *LANZAMIENTO*."),
    (7.8, 9.8, "Un misil. Dos. *Cinco*."),
    (9.8, 11.2, "Vienen desde Estados Unidos."),
    (11.4, 13.4, "Un hombre tiene minutos para decidir."),
    (13.4, 14.8, "Stanislav Petrov."),
    (15.0, 17.6, "Si lo reporta, podría empezar el *juicio final*."),
    (17.8, 19.0, "Pero algo no cuadra:"),
    (19.0, 21.6, "nadie empieza una guerra nuclear con *cinco* misiles."),
    (21.8, 23.8, "Se arriesga. Dice que es *una falla*."),
    (24.0, 26.6, "Pasan *23 minutos*. No cae nada."),
    (26.8, 29.0, "Era el sol, reflejado en las nubes."),
    (29.2, 31.8, "Un solo hombre detuvo el *DOOMSDAY*."),
    (32.0, 34.2, "Ahora tú estás en el búnker."),
    (34.4, 38.8, "¿Qué haces? Comenta *A* o *B*."),
]


def build():
    spec = base_spec(os.path.join(OUT, "02_doomsday_tinta.mp4"), os.path.join(OUT, "02_doomsday_tinta_sin_subtitulos.mp4"))
    spec.update(style="tinta", caption_weight=700, caption_size=66)
    spec["shots"] = [shot_hook(), shot_radar(), shot_officer(), shot_five(), shot_clock(), shot_sun(), shot_decide()]
    spec["captions"] = caps(SCRIPT)
    return spec


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float, nargs="*")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    spec = build()
    if a.still:
        print(render.render(spec, still=sorted(a.still), still_out=os.path.join(OUT, "doomsday_check.png")))
    else:
        render.render(spec)
