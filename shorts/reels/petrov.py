"""Reel 2 · ¿Y si Petrov hubiera obedecido? (26 de septiembre de 1983)

    python3 shorts/reels/petrov.py
    python3 shorts/reels/petrov.py --still 3 10 20
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BOX, BW, BH, FONT, Ink, aa_poly, aa_dot, base_spec, caps, series_tag  # noqa: E402
import render  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def T(pts, s, ox, oy):
    return np.asarray(pts, np.float32) * s + (ox, oy)


def officer(ink, s, ox, oy, a=1.0, t=(0.2, 2.6)):
    """a Soviet duty officer in profile, facing left, peaked cap (design space 0..620 x 60..660)"""
    f = lambda pts: T(pts, s, ox, oy)  # noqa: E731
    w = 3.0
    t0, t1 = t
    k = t1 - t0
    ink.group(t0, t0 + 0.5 * k)
    # face: brow, nose, lips, chin, jaw, throat
    ink.stroke(f([(168, 186), (160, 214), (150, 238), (140, 256), (118, 292), (104, 312), (112, 322), (130, 326),
                  (128, 340), (118, 350), (126, 360), (122, 374), (126, 392), (138, 412), (158, 428), (200, 440),
                  (240, 444)]), w=w, a=a)
    ink.stroke(f([(240, 444), (238, 480), (244, 530)]), w=w, a=a)
    # back of the head and neck
    ink.stroke(f([(452, 176), (458, 236), (446, 300), (424, 352), (414, 420), (428, 520)]), w=w, a=a)
    # cap: crown, band, visor, badge
    ink.stroke(f([(160, 182), (140, 150), (170, 118), (250, 92), (360, 88), (450, 108), (476, 134), (462, 160),
                  (452, 176)]), w=w, a=a)
    ink.stroke(f([(160, 182), (300, 178), (452, 176)]), w=w * 0.9, a=a)
    ink.stroke(f([(166, 150), (300, 142), (462, 146)]), w=w * 0.7, a=a * 0.7)
    ink.stroke(f([(168, 182), (120, 192), (78, 206), (64, 214), (110, 210), (170, 196)]), w=w, a=a)
    ink.group(t0 + 0.5 * k, t0 + 0.8 * k)
    ink.circle(*f([(214, 162)])[0], 12 * s, w=2.2, a=a)
    ink.stroke(f([(206, 162), (214, 152), (222, 162), (214, 172), (206, 162)]), w=1.4, a=a * 0.8, double=0)
    # ear
    ink.ellipse(*f([(352, 282)])[0], 22 * s, 40 * s, w=2.4, a=a)
    ink.stroke(f([(348, 260), (340, 282), (350, 304)]), w=1.4, a=a * 0.6, double=0)
    # eye, brow, cheek, mouth corner
    ink.stroke(f([(150, 256), (168, 252), (182, 258)]), w=2.2, a=a)
    ink.stroke(f([(150, 236), (176, 228), (204, 234)]), w=2.6, a=a)
    ink.stroke(f([(176, 300), (196, 336), (186, 372)]), w=1.4, a=a * 0.5)
    ink.stroke(f([(126, 360), (144, 362)]), w=1.6, a=a * 0.8, double=0)
    # hair at the temple
    for i in range(5):
        ink.stroke(f([(300 + 18 * i, 184), (306 + 18 * i, 214)]), w=1.4, a=a * 0.5, double=0)
    ink.group(t0 + 0.8 * k, t1)
    # uniform: collar, lapels, shoulders, shoulder board
    ink.stroke(f([(244, 530), (200, 560), (110, 600), (0, 650)]), w=w, a=a)
    ink.stroke(f([(428, 520), (520, 556), (620, 610)]), w=w, a=a)
    ink.stroke(f([(244, 500), (330, 540), (428, 500)]), w=w * 0.8, a=a)
    ink.stroke(f([(260, 520), (300, 600), (330, 660)]), w=w * 0.8, a=a * 0.8)
    ink.stroke(f([(410, 520), (370, 600), (340, 660)]), w=w * 0.8, a=a * 0.8)
    ink.poly(f([(470, 552), (580, 586), (572, 606), (462, 572)]), closed=True, w=2.2, a=a * 0.9)
    for x in (500, 530):
        ink.circle(*f([(x, 576)])[0], 5 * s, w=1.6, a=a * 0.8, double=0)
    ink.hatch(f([(420, 350), (446, 300), (458, 236), (440, 240), (430, 320)]), angle=80, spacing=8, w=1.2, a=a * 0.35)
    ink.hatch(f([(250, 446), (414, 420), (428, 500), (244, 500)]), angle=60, spacing=11, w=1.2, a=a * 0.3)


def telephone(ink, cx, cy, s=1.0, a=1.0):
    f = lambda pts: np.asarray(pts, np.float32) * s + (cx, cy)  # noqa: E731
    # body
    ink.stroke(f([(-170, 120), (-140, -10), (140, -10), (170, 120), (-170, 120)]), w=3, a=a, smooth=False)
    ink.stroke(f([(-150, 60), (150, 60)]), w=1.6, a=a * 0.6, smooth=False)
    # rotary dial
    ink.ellipse(*f([(0, 62)])[0], 78 * s, 40 * s, w=2.6, a=a)
    ink.ellipse(*f([(0, 62)])[0], 26 * s, 13 * s, w=2.0, a=a)
    for k in range(10):
        th = np.deg2rad(200 + k * 26)
        ink.circle(*f([(55 * np.cos(th), 62 + 28 * np.sin(th))])[0], 7 * s, w=1.6, a=a * 0.8, double=0)
    # cradle and handset
    ink.stroke(f([(-120, -10), (-110, -40), (110, -40), (120, -10)]), w=2.4, a=a)
    ink.stroke(f([(-210, -70), (-190, -100), (-120, -110), (0, -108), (120, -110), (190, -100), (210, -70),
                  (180, -48), (120, -60), (0, -66), (-120, -60), (-180, -48), (-210, -70)]), w=3, a=a)
    # coiled cord
    th = np.linspace(0, 14 * np.pi, 260)
    x = -170 - 120 * np.linspace(0, 1, 260) + 9 * np.cos(th)
    y = 100 + 60 * np.linspace(0, 1, 260) ** 1.5 + 9 * np.sin(th)
    ink.stroke(f(np.stack([x, y], 1)), w=1.6, a=a * 0.7, smooth=False, double=0)


def shot_hook():
    ink = Ink(BW, BH, seed=5)
    series_tag(ink, 0.15, 1.0)
    officer(ink, 1.25, 230, 300, t=(0.3, 3.2))
    L, Tm = ink.render()
    return {"art": (L, Tm), "box": BOX, "duration": 4.8, "zoom": (1.0, 1.06)}


def shot_date():
    ink = Ink(BW, BH, seed=6)
    ink.group(0.1, 1.2)
    ink.text("26·IX·1983", (BW / 2, 330), 150, FONT, weight=700, width=3)
    # bunker: wall of consoles with lamps and screens
    ink.group(1.0, 3.2, mode="rand")
    y0 = 620
    ink.line((-20, y0), (BW + 20, y0), w=2.4, a=0.8)
    ink.line((-20, 1180), (BW + 20, 1180), w=2.4, a=0.8)
    for i, x in enumerate(range(40, BW, 250)):
        ink.poly([(x, y0 + 40), (x + 210, y0 + 40), (x + 210, y0 + 220), (x, y0 + 220)], closed=True, w=2.4, a=0.85)
        ink.ellipse(x + 105, y0 + 130, 80, 60, w=1.6, a=0.5)
        for r in range(3):
            for c in range(6):
                ink.circle(x + 25 + c * 32, y0 + 270 + r * 40, 8, w=1.6, a=0.75, double=0)
        ink.line((x, y0 + 400), (x + 210, y0 + 400), w=1.6, a=0.5)
        for c in range(4):
            ink.line((x + 20 + c * 50, y0 + 430), (x + 20 + c * 50, y0 + 520), w=2.0, a=0.6)
    ink.hatch([(-20, 1180), (BW + 20, 1180), (BW + 20, 1320), (-20, 1320)], angle=-20, spacing=22, a=0.25)
    L, Tm = ink.render()
    lamps = np.random.default_rng(3).integers(0, 2, (8, 3, 6))

    def anim(t, E):
        # lamps blinking on the consoles
        for i, x in enumerate(range(40, BW, 250)):
            for r in range(3):
                for c in range(6):
                    if lamps[i, r, c] and np.sin(t * (3 + c) + i + r) > 0.2 and t > 2.0:
                        aa_dot(E, x + 25 + c * 32, y0 + 270 + r * 40, 5, 0.9)
        return E
    return {"art": (L, Tm), "box": BOX, "duration": 4.1, "anim": anim, "zoom": (1.06, 1.0), "drift": (0, 0)}


def missile_arc(ink, x0, y0, x1, y1, lift, w=2.6, a=1.0):
    u = np.linspace(0, 1, 80)[:, None]
    mid = np.array([(x0 + x1) / 2, min(y0, y1) - lift])
    P = (1 - u) ** 2 * np.array([x0, y0]) + 2 * (1 - u) * u * mid + u ** 2 * np.array([x1, y1])
    ink.stroke(P, w=w, a=a, smooth=False)
    return P


def shot_radar():
    ink = Ink(BW, BH, seed=7)
    cx, cy, R = BW / 2, 700, 440
    ink.group(0.05, 1.2, mode="par")
    ink.circle(cx, cy, R, w=3.2)
    for r in (R * 0.25, R * 0.5, R * 0.75):
        ink.circle(cx, cy, r, w=1.4, a=0.4, double=0)
    ink.line((cx - R, cy), (cx + R, cy), w=1.4, a=0.4, double=0)
    ink.line((cx, cy - R), (cx, cy + R), w=1.4, a=0.4, double=0)
    for k in range(72):
        th = 2 * np.pi * k / 72
        r0 = R - (22 if k % 6 == 0 else 10)
        ink.line((cx + r0 * np.cos(th), cy + r0 * np.sin(th)), (cx + R * np.cos(th), cy + R * np.sin(th)),
                 w=1.4, a=0.6, double=0)
    # missiles: one at "la alarma se dispara", one more, then five
    starts = [(0.6, 2.4), (5.0, 6.2), (5.6, 6.8), (5.8, 7.0), (6.0, 7.2)]
    for i, (s, e) in enumerate(starts):
        ink.group(s, e)
        missile_arc(ink, cx - 300 + i * 34, cy + 280 - i * 10, cx + 230 + i * 26, cy - 270 + i * 12, 120 + i * 18)
    L, Tm = ink.render()
    word = Ink(BW, BH, seed=8)
    word.group(0.2, 0.7, mode="par")
    word.text("СТАРТ", (BW / 2, 150), 150, FONT, weight=700, width=4)
    blink = [(0, 0)] + [(0.2 + 0.5 * k + d, v) for k in range(14) for d, v in ((0, 1.25), (0.3, 1.25), (0.32, 0.25), (0.48, 0.25))]

    def anim(t, E):
        th = t * 2.4
        for j in range(18):  # sweep with a fading trail
            b = th - j * 0.03
            aa_poly(E, [(cx, cy), (cx + (R - 6) * np.cos(b), cy + (R - 6) * np.sin(b))], 0.5 * (1 - j / 18), w=2)
        return E
    return {"art": (L, Tm), "box": BOX, "duration": 6.9, "anim": anim, "layers": [{"art": word.render(), "weight": blink}],
            "zoom": (1.0, 1.07), "flash": [{"t": 0.25, "amount": 0.06, "boost": 0.8, "decay": 0.3, "shake": 6},
                                           {"t": 5.0, "amount": 0.05, "boost": 0.6, "decay": 0.3, "shake": 5}]}


def shot_phone():
    ink = Ink(BW, BH, seed=9)
    officer(ink, 1.05, 300, 120, t=(0.1, 2.0))
    ink.group(0.6, 2.0)
    ink.line((-20, 1000), (BW + 20, 1000), w=2.6, a=0.8)
    ink.hatch([(-20, 1000), (BW + 20, 1000), (BW + 20, 1320), (-20, 1320)], angle=-25, spacing=24, a=0.22)
    ink.group(1.2, 2.6)
    telephone(ink, 330, 930, s=0.95)
    L, Tm = ink.render()
    return {"art": (L, Tm), "box": BOX, "duration": 7.5, "focus": (0.5, 0.3), "focus_radius": (0.36, 0.3),
            "dim": 0.3, "rack": {"focus": (0.3, 0.7), "focus_radius": (0.3, 0.14), "at": 2.6, "dur": 0.8},
            "zoom": (1.0, 1.06)}


def shot_hundreds():
    ink = Ink(BW, BH, seed=10)
    ink.group(0.05, 1.0)
    th = np.linspace(np.pi * 1.1, np.pi * 1.9, 120)
    R, cx, cy = 1500, BW / 2, 2650
    ink.stroke(np.stack([cx + R * np.cos(th), cy + R * np.sin(th)], 1), w=3, a=0.9, smooth=False)
    ink.group(0.3, 1.9)
    for i in range(5):
        missile_arc(ink, 90 + i * 40, 1180 - i * 8, 880 + i * 30, 1140 - i * 6, 560 + i * 40, w=3, a=1.0)
    ink.group(1.6, 2.4)
    ink.text("5", (BW / 2, 330), 200, FONT, weight=700, width=4)
    L, Tm = ink.render()
    many = Ink(BW, BH, seed=11)
    many.group(4.4, 5.9, mode="rand")
    r = np.random.default_rng(4)
    for i in range(160):
        x0 = r.uniform(-60, 420); x1 = r.uniform(620, 1140)
        missile_arc(many, x0, r.uniform(1100, 1250), x1, r.uniform(1080, 1240), r.uniform(380, 900), w=1.4,
                    a=r.uniform(0.25, 0.55))
    many.group(4.6, 5.6)
    many.text("cientos", (BW / 2, 330), 170, FONT, weight=700, width=4)
    five_w = [(0, 1), (4.3, 1), (4.7, 0.15), (9, 0.15)]
    return {"art": (np.zeros((BH, BW), np.float32), np.full((BH, BW), 1e9, np.float32)), "box": BOX,
            "duration": 6.5, "layers": [{"art": (L, Tm), "weight": five_w}, {"art": many.render()}],
            "zoom": (1.0, 1.05)}


def clouds(ink, y, a=0.7, seed=0):
    r = np.random.default_rng(seed)
    x = -40
    while x < BW + 40:
        rw = r.uniform(60, 120)
        th = np.linspace(np.pi, 2 * np.pi, 24)
        ink.stroke(np.stack([x + rw + rw * np.cos(th), y + rw * 0.55 * np.sin(th)], 1), w=2.4, a=a, smooth=False)
        x += rw * 2 - 10


def satellite(ink, cx, cy, s=1.0, a=1.0):
    f = lambda pts: np.asarray(pts, np.float32) * s + (cx, cy)  # noqa: E731
    ink.poly(f([(-40, -50), (40, -50), (40, 50), (-40, 50)]), closed=True, w=3, a=a)
    for side in (-1, 1):
        x0, x1 = side * 60, side * 260
        ink.line(f([(side * 40, 0)])[0], f([(x0, 0)])[0], w=2.4, a=a)
        ink.poly(f([(x0, -45), (x1, -45), (x1, 45), (x0, 45)]), closed=True, w=2.6, a=a)
        for k in range(1, 5):
            xx = x0 + (x1 - x0) * k / 5
            ink.line(f([(xx, -45)])[0], f([(xx, 45)])[0], w=1.3, a=a * 0.6, double=0)
        ink.line(f([(x0, 0)])[0], f([(x1, 0)])[0], w=1.3, a=a * 0.6, double=0)
    ink.stroke(f([(-26, 50), (-36, 90), (36, 90), (26, 50)]), w=2.4, a=a, smooth=False)


def shot_satellite():
    ink = Ink(BW, BH, seed=12)
    ink.group(0.05, 1.0)
    satellite(ink, 360, 330, s=0.8)
    ink.group(0.5, 1.4)
    ink.circle(900, 140, 70, w=3)
    for k in range(10):
        th = 2 * np.pi * k / 10
        ink.line((900 + 85 * np.cos(th), 140 + 85 * np.sin(th)), (900 + 120 * np.cos(th), 140 + 120 * np.sin(th)), w=2)
    ink.group(0.8, 2.4, mode="seq")
    clouds(ink, 980, seed=3)
    clouds(ink, 1100, a=0.5, seed=4)
    # sunlight bouncing off the cloud tops into the sensor
    ink.group(2.2, 3.4, mode="par")
    for gx in (520, 610, 700):
        ink.line((900, 140), (gx, 935), w=1.4, a=0.35, double=0)
        ink.line((gx, 935), (360, 410), w=1.4, a=0.35, double=0)
    L, Tm = ink.render()
    ending = Ink(BW, BH, seed=13)
    ending.group(5.4, 6.4)
    ending.text("Stanislav Petrov · 1939–2017", (BW / 2, 640), 62, FONT, weight=600, width=2, a=0.9)
    series_tag(ending, 6.4, 7.3)

    def anim(t, E):
        if t > 2.6:
            for j, gx in enumerate((520, 610, 700)):
                v = max(0.0, np.sin(t * 5 + j * 2.0))
                aa_dot(E, gx, 935, 6 + 6 * v, 1.4 * v)
        return E
    return {"art": (L, Tm), "box": BOX, "duration": 8.8, "anim": anim, "layers": [{"art": ending.render()}],
            "zoom": (1.0, 1.06), "fade_out": 0.5}


SCRIPT = [
    (0.3, 2.8, "¿Y si un solo hombre hubiera obedecido una orden?"),
    (2.8, 4.6, "Hoy no estarías viendo esto."),
    (4.9, 6.8, "26 de septiembre de 1983."),
    (6.8, 8.8, "Un búnker secreto cerca de Moscú."),
    (9.0, 11.2, "La alarma se dispara:"),
    (11.2, 13.6, "un misil nuclear viene desde Estados Unidos."),
    (13.8, 15.6, "Luego otro. Luego cinco."),
    (15.9, 18.4, "El oficial de guardia, Stanislav Petrov,"),
    (18.4, 20.6, "debía reportarlo de inmediato."),
    (20.8, 23.2, "Sus jefes tendrían minutos para contraatacar."),
    (23.5, 25.6, "Pero Petrov pensó:"),
    (25.6, 28.0, "si Estados Unidos ataca, no lanza cinco misiles…"),
    (28.0, 29.6, "lanza cientos."),
    (29.9, 31.8, "Lo reportó como una falla."),
    (32.0, 33.4, "Y tenía razón:"),
    (33.4, 36.0, "eran reflejos del sol en las nubes."),
    (36.2, 38.4, "¿Tú habrías obedecido?"),
]


def build():
    spec = base_spec(os.path.join(OUT, "02_petrov.mp4"), os.path.join(OUT, "02_petrov_sin_subtitulos.mp4"))
    spec["shots"] = [shot_hook(), shot_date(), shot_radar(), shot_phone(), shot_hundreds(), shot_satellite()]
    spec["captions"] = caps(SCRIPT)
    return spec


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float, nargs="*")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    spec = build()
    if a.still:
        print(render.render(spec, still=sorted(a.still), still_out=os.path.join(OUT, "petrov_check.png")))
    else:
        render.render(spec)
