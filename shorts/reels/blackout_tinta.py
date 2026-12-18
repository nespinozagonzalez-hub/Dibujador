"""«¿Y si…?» · BLACKOUT — the 1859 solar storm in ink + red pen.

    python3 shorts/reels/blackout_tinta.py
    python3 shorts/reels/blackout_tinta.py --still 2 9 16
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BW, BH, FONT, aa_poly, aa_dot, base_spec, caps, dashed, decision_card,  # noqa: E402
                    red_circle, red_underline, red_x, seal, sun)
from tormenta import flare_sun, tower  # noqa: E402
from petrov import satellite  # noqa: E402
from doomsday_tinta import pair, shot  # noqa: E402
import render  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def shot_hook():
    k, r = pair(21)
    seal(r, k, t0=0.05)
    cx, cy = BW / 2 - 60, 640
    k.group(0.3, 1.8)
    flare_sun(k, cx, cy, 250, seed=2)
    k.group(2.6, 3.3)
    k.text("1859", (BW / 2, 1150), 170, FONT, outline=False, weight=800)

    def blast(t, E):
        # the ejection: red fronts leaving the Sun towards the lower right, wave after wave
        if t > 0.9:
            ang = np.linspace(0.15, 0.95, 40)
            for j in range(5):
                u = ((t - 0.9) * 0.55 - j * 0.2) % 1.0
                d = 280 + 560 * u
                aa_poly(E, np.stack([cx + d * np.cos(ang), cy + d * np.sin(ang)], 1), 1.0 * (1 - u), w=5 - 2 * u)
            for j in range(26):
                u = ((t - 0.9) * 0.7 + j * 0.037) % 1.0
                a = 0.15 + 0.8 * ((j * 0.618) % 1)
                d = 270 + 600 * u
                aa_dot(E, cx + d * np.cos(a), cy + d * np.sin(a), 3, 0.9 * (1 - u))
        return E
    return shot(k, r, 6.0, anim_red=blast, zoom=(1.0, 1.06), drift=(0, 0),
                flash=[{"t": 1.0, "amount": 0.08, "boost": 0.0, "decay": 0.4, "shake": 8}])


def shot_travel():
    k, r = pair(22)
    k.group(0.05, 0.6)
    sun(k, 150, 640, 110, rays=12)
    k.group(0.2, 0.8)
    ex, ey, R = 900, 640, 80
    k.circle(ex, ey, R, w=3.2)
    k.stroke([(ex - 40, ey - 60), (ex - 10, ey - 20), (ex - 30, ey + 20), (ex + 10, ey + 55)], w=2.0, a=0.7)
    k.stroke([(ex + 30, ey - 60), (ex + 50, ey - 10), (ex + 30, ey + 30)], w=2.0, a=0.7)
    r.group(0.4, 1.4)
    dashed(r, np.array([(280, 640), (520, 600), (800, 630)], np.float32), w=4.5)
    r.poly([(780, 605), (812, 632), (778, 660)], w=4.5, double=0)
    r.group(1.1, 1.7)
    r.text("17 horas", (BW / 2 + 40, 840), 110, FONT, outline=False, weight=800)
    r.group(1.6, 1.9)
    red_underline(r, BW / 2 - 180, BW / 2 + 260, 905)
    return shot(k, r, 2.3, zoom=(1.0, 1.05), drift=(0, 0))


def shot_aurora():
    k, r = pair(23)
    k.group(0.05, 1.0, mode="seq")
    g = np.random.default_rng(11)
    for (x0, x1, amp, aa) in ((-20, 640, 380, 0.9), (380, 1100, 300, 0.75)):
        xs = np.linspace(x0, x1, 11)
        ys = 1000 - amp * (0.3 + 0.7 * g.random(11)) * np.sin(np.linspace(0, np.pi, 11)) ** 0.6
        ys[0] = ys[-1] = 1000
        k.stroke(np.stack([xs, ys], 1), w=3.0, a=aa, smooth=False)
    k.line((-20, 1000), (BW + 20, 1000), w=2.4, a=0.8)
    bx, by = 650, 1150
    k.group(0.6, 1.4)
    k.poly([(bx, by), (bx, by - 110), (bx + 90, by - 170), (bx + 180, by - 110), (bx + 180, by)], w=2.8)
    k.poly([(bx + 110, by - 70), (bx + 150, by - 70), (bx + 150, by - 30), (bx + 110, by - 30)], closed=True, w=2.2)
    k.poly([(bx + 30, by), (bx + 30, by - 70), (bx + 70, by - 70), (bx + 70, by)], w=2.2)
    k.hatch([(-20, 1000), (BW + 20, 1000), (BW + 20, 1320), (-20, 1320)], angle=-15, spacing=26, a=0.3)
    xs = np.linspace(-40, BW + 40, 70)

    def aurora(t, E):
        gg = min(1.0, max(0.0, t / 0.8))
        for band, (y0, amp, sp) in enumerate([(240, 60, 0.7), (360, 45, 0.9), (470, 35, 1.2)]):
            ys = y0 + amp * np.sin(xs / 140 + t * sp + band) + 20 * np.sin(xs / 53 - t * 1.7)
            aa_poly(E, np.stack([xs, ys], 1), 0.95 * gg, w=3)
            for j in range(band, len(xs), 3):
                h = 60 + 160 * (0.5 + 0.5 * np.sin(j * 1.7 + t * 1.3 + band * 2)) * (0.5 + 0.5 * np.sin(j * 0.37))
                aa_poly(E, [(xs[j], ys[j]), (xs[j] + 10, ys[j] - h)], 0.4 * gg, w=1.8)
        return E
    return shot(k, r, 2.8, anim_red=aurora, zoom=(1.0, 1.05))


def shot_telegraph():
    k, r = pair(24)
    k.group(0.05, 1.2)
    k.poly([(220, 960), (860, 960), (880, 1010), (200, 1010), (220, 960)], w=3.2)
    k.poly([(300, 960), (300, 900), (380, 900), (380, 960)], w=2.8)
    k.stroke([(340, 900), (520, 850), (780, 800)], w=4.4)
    k.ellipse(800, 780, 70, 28, w=3.2)
    k.stroke([(730, 780), (735, 750), (865, 750), (870, 780)], w=2.8)
    k.poly([(640, 960), (640, 890), (680, 890), (680, 960)], w=2.6)
    k.group(0.5, 1.6)
    for x in (140, 560, 980):
        k.line((x, 760), (x, 200), w=3.2)
        k.line((x - 70, 250), (x + 70, 250), w=2.8)
    for o in (-50, 50):
        P = []
        for x0, x1 in ((140, 560), (560, 980)):
            u = np.linspace(0, 1, 30)
            P.append(np.stack([x0 + o + (x1 - x0) * u, 245 + 60 * 4 * u * (1 - u)], 1))
        k.stroke(np.vstack(P), w=2.2, a=0.9, smooth=False)
    # the paper tape, with its Morse
    k.group(1.2, 1.9)
    k.poly([(80, 1120), (1000, 1105), (1004, 1165), (84, 1180)], closed=True, w=2.6)
    g = np.random.default_rng(2)
    x = 120
    while x < 960:
        L = 10 if g.random() < 0.5 else 38
        y = 1142 - (x - 80) * 0.016
        k.line((x, y), (x + L, y - L * 0.016), w=5, a=0.9, double=0)
        x += L + 22
    sp = g.random((40, 4))

    def fire(t, E):
        for j, (px, py, vx, ph) in enumerate(sp[:26]):
            if t > 0.6:
                life = (t * 1.6 + ph) % 1
                x0, y0 = 660 + 40 * (px - 0.5), 890
                ang = -np.pi / 2 + (vx - 0.5) * 2.2
                d = 30 + 170 * life
                xx, yy = x0 + d * np.cos(ang), y0 + d * np.sin(ang) + 120 * life ** 2
                aa_poly(E, [(xx, yy), (xx - 12 * np.cos(ang), yy - 12 * np.sin(ang))], 1.0 * (1 - life), w=3)
        if t > 2.2:  # the tape catches fire
            gg = min(1.0, (t - 2.2) / 0.6)
            for j in range(14):
                fx = 140 + j * 62
                h = (60 + 50 * np.sin(t * 7 + j * 1.3)) * gg
                ys = np.linspace(0, 1, 12)
                xs = fx + 14 * np.sin(ys * 5 + t * 9 + j) * ys
                aa_poly(E, np.stack([xs, 1120 - (fx - 80) * 0.016 - h * ys], 1), 0.95 * gg, w=3)
        return E
    r.group(2.6, 3.2)
    r.text("¡FUEGO!", (BW / 2, 1255), 76, FONT, outline=False, weight=800)
    return shot(k, r, 4.4, anim_red=fire, zoom=(1.0, 1.06),
                flash=[{"t": 0.6, "amount": 0.05, "boost": 0.0, "decay": 0.25, "shake": 6},
                       {"t": 2.2, "amount": 0.07, "boost": 0.0, "decay": 0.35, "shake": 7}])


def shot_candle():
    k, r = pair(25)
    cx = BW / 2
    k.group(0.05, 1.0)
    k.ellipse(cx, 1000, 210, 46, w=3.2)
    k.stroke([(cx - 210, 1000), (cx - 200, 1040), (cx + 200, 1040), (cx + 210, 1000)], w=3)
    k.poly([(cx - 70, 990), (cx - 70, 620), (cx + 70, 620), (cx + 70, 990)], w=3.2)
    k.ellipse(cx, 620, 70, 16, w=2.4)
    k.stroke([(cx + 70, 700), (cx + 84, 740), (cx + 78, 790)], w=2.4, a=0.8)
    k.line((cx, 620), (cx + 4, 585), w=3)
    k.group(0.6, 1.2)
    k.text("1859", (cx, 300), 150, FONT, outline=False, weight=800)

    def flame(t, E):
        f = 1 + 0.08 * np.sin(t * 13) + 0.05 * np.sin(t * 7.1)
        th = np.linspace(0, 2 * np.pi, 50)
        x = cx + 4 + 28 * np.sin(th) * (1 - 0.5 * (1 - np.cos(th)) / 2)
        y = 545 - 60 * f * (1 - np.cos(th)) / 2 + 14 * np.cos(th)
        aa_poly(E, np.stack([x, y], 1), 1.0, w=3)
        return E
    return shot(k, r, 2.5, anim=flame, zoom=(1.0, 1.05))


def gps_pin(ink, x, y, s=1.0, w=3.0):
    th = np.linspace(np.deg2rad(150), np.deg2rad(390), 40)
    R = 46 * s
    P = np.stack([x + R * np.cos(th), y - R * np.sin(th)], 1)
    ink.stroke(np.vstack([[(x, y + 1.9 * R)], P, [(x, y + 1.9 * R)]]), w=w, smooth=False)
    ink.circle(x, y, R * 0.38, w=w * 0.8, double=0)


def wifi(ink, x, y, s=1.0, w=3.0):
    for rr in (28, 56, 84):
        th = np.linspace(np.deg2rad(225), np.deg2rad(315), 24)
        ink.stroke(np.stack([x + rr * s * np.cos(th), y + 40 * s + rr * s * np.sin(th)], 1), w=w, smooth=False)
    ink.circle(x, y + 40 * s, 7 * s, w=w, double=0)


def hospital(ink, x, y, s=1.0, w=3.0):
    ink.poly([(x - 60, y - 60), (x + 60, y - 60), (x + 60, y + 60), (x - 60, y + 60)], closed=True, w=w)
    ink.poly([(x - 14, y - 40), (x + 14, y - 40), (x + 14, y - 14), (x + 40, y - 14), (x + 40, y + 14),
              (x + 14, y + 14), (x + 14, y + 40), (x - 14, y + 40), (x - 14, y + 14), (x - 40, y + 14),
              (x - 40, y - 14), (x - 14, y - 14)], closed=True, w=w * 0.9)


def shot_today():
    k, r = pair(26)
    ground = 1100
    k.group(0.05, 1.3, mode="seq")
    k.line((-20, ground), (BW + 20, ground), w=2.6)
    g = np.random.default_rng(5)
    x, blds = 360, []
    while x < BW + 20:
        bw, bh = g.uniform(70, 130), g.uniform(180, 400)
        k.poly([(x, ground), (x, ground - bh), (x + bw, ground - bh), (x + bw, ground)], w=2.6)
        blds.append((x, bw, bh))
        x += bw + g.uniform(6, 20)
    tower(k, 120, ground, 400, a=0.95)
    tower(k, 280, ground, 280, a=0.75)
    k.group(0.6, 1.6, mode="rand")
    for (x0, bw, bh) in blds:
        for yy in np.arange(ground - bh + 30, ground - 30, 46):
            for xx in np.arange(x0 + 16, x0 + bw - 20, 30):
                if g.random() < 0.6:
                    k.poly([(xx, yy), (xx + 12, yy), (xx + 12, yy + 18), (xx, yy + 18)], closed=True, w=1.6,
                           a=0.85, double=0)
    # what we depend on, one by one as the voice names them
    icons = [(170, 1.5, lambda: satellite(k, 170, 300, s=0.42)), (420, 2.2, lambda: gps_pin(k, 420, 290)),
             (660, 2.9, lambda: wifi(k, 660, 270)), (900, 3.5, lambda: hospital(k, 900, 300))]
    for xi, t0, fn in icons:
        k.group(t0, t0 + 0.5)
        fn()
    for j, (xi, _, _) in enumerate(icons):
        r.group(4.3 + 0.2 * j, 4.6 + 0.2 * j)
        red_x(r, xi, 300, 85, w=6)
    # darkness: red pen scribbled over the whole city
    r.group(4.8, 6.4, mode="seq")
    for j, y in enumerate(range(int(ground - 400), int(ground), 34)):
        xs = np.linspace(330 if j % 2 else BW + 10, BW + 10 if j % 2 else 330, 10)
        r.stroke(np.stack([xs, y + 12 * np.sin(np.arange(10) * 1.3 + j)], 1), w=3.2, a=0.75, double=0)
    r.group(7.0, 7.6)
    r.text("BLACKOUT", (BW / 2, 560), 160, FONT, outline=False, weight=800)
    return shot(k, r, 9.5, zoom=(1.0, 1.05), flash=[{"t": 7.0, "amount": 0.1, "boost": 0.0, "decay": 0.4, "shake": 10}])


def shot_2012():
    k, r = pair(27)
    sx, sy, R = 60, 760, 820
    k.group(0.05, 0.6)
    sun(k, sx, sy, 110, rays=14)
    k.group(0.3, 0.9)
    th = np.linspace(-0.9, 0.9, 120)
    k.stroke(np.stack([sx + R * np.cos(th), sy + R * np.sin(th)], 1), w=2.4, a=0.8, smooth=False)
    k.group(0.4, 1.0)
    k.text("2012", (BW / 2, 200), 170, FONT, outline=False, weight=800)
    a_e, a_hit = 0.12, -0.36
    ex, ey = sx + R * np.cos(a_e), sy + R * np.sin(a_e)
    hx, hy = sx + R * np.cos(a_hit), sy + R * np.sin(a_hit)
    k.group(0.5, 1.0)
    k.circle(ex, ey, 40, w=3)
    r.group(2.6, 3.2)
    arc = np.linspace(a_hit + 0.04, a_e - 0.06, 40)
    r.stroke(np.stack([sx + (R + 70) * np.cos(arc), sy + (R + 70) * np.sin(arc)], 1), w=3.4, smooth=False, double=0)
    r.group(3.0, 3.6)
    r.text("1 semana", (hx - 200, ey - 40), 84, FONT, outline=False, weight=800)

    def cme(t, E):
        if t > 0.6:
            u = min(1.0, (t - 0.6) / 1.6)
            d = 120 + (R + 40) * u
            for half in (-0.16, 0.16):
                aa_poly(E, [(sx, sy), (sx + d * np.cos(a_hit + half), sy + d * np.sin(a_hit + half))], 0.8, w=3)
            arcp = np.linspace(a_hit - 0.16, a_hit + 0.16, 30)
            for j in range(4):
                dd = d - j * 40
                if dd > 130:
                    aa_poly(E, np.stack([sx + dd * np.cos(arcp), sy + dd * np.sin(arcp)], 1), 1.0 - 0.2 * j, w=4 - j * 0.6)
        return E
    return shot(k, r, 4.6, anim_red=cme, zoom=(1.0, 1.05))


def shot_decide():
    k, r = pair(28)
    seal(r, k, t0=0.05, y=150)
    decision_card(r, k, "Buscar agua y comida", "Ir por tu familia", t0=0.5)
    return shot(k, r, 6.9, zoom=(1.0, 1.03), drift=(0, 0), fade_out=0.6)


SCRIPT = [
    (0.2, 2.4, "El Sol ya nos disparó *una vez*."),
    (2.6, 3.5, "1859."),
    (3.5, 5.8, "Una bola de fuego de *miles de millones* de toneladas."),
    (6.0, 8.2, "Llegó a la Tierra en solo *17 horas*."),
    (8.4, 11.0, "El cielo ardió en rojo… hasta en el Caribe."),
    (11.2, 13.4, "Los telégrafos echaban chispas."),
    (13.4, 15.4, "El papel se prendía *fuego*."),
    (15.6, 17.8, "Pero en 1859 casi nada era eléctrico."),
    (18.0, 19.4, "¿Y si pasara *hoy*?"),
    (19.6, 22.0, "Satélites. GPS. Internet. Hospitales."),
    (22.2, 24.8, "Zonas enteras, a oscuras durante *meses*."),
    (25.0, 27.4, "El *BLACKOUT* más grande de la historia."),
    (27.6, 30.0, "En 2012, otra tormenta así pasó de largo."),
    (30.2, 32.0, "Nos salvamos por *una semana*."),
    (32.2, 34.6, "Tú decides: un mes sin luz ni internet."),
    (34.6, 38.8, "¿Qué haces primero? Comenta *A* o *B*."),
]


def build():
    spec = base_spec(os.path.join(OUT, "03_blackout_tinta.mp4"), os.path.join(OUT, "03_blackout_tinta_sin_subtitulos.mp4"))
    spec.update(style="tinta", caption_weight=700, caption_size=66)
    spec["shots"] = [shot_hook(), shot_travel(), shot_aurora(), shot_telegraph(), shot_candle(), shot_today(),
                     shot_2012(), shot_decide()]
    spec["captions"] = caps(SCRIPT)
    return spec


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float, nargs="*")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    spec = build()
    if a.still:
        print(render.render(spec, still=sorted(a.still), still_out=os.path.join(OUT, "blackout_check.png")))
    else:
        render.render(spec)
