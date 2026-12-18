"""«¿Y si…?» · ARMAGEDÓN — the dinosaur asteroid in ink + red pen.

    python3 shorts/reels/armagedon_tinta.py
    python3 shorts/reels/armagedon_tinta.py --still 2 9 16
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BW, BH, FONT, Ink, aa_poly, aa_dot, arrow, caps, base_spec, dashed, decision_card,  # noqa: E402
                    globe, ortho, red_circle, red_x, seal, sun)
from asteroide import ammonite, cycad, dino, ground, mammal, sauropod  # noqa: E402
from doomsday_tinta import pair, shot  # noqa: E402
import render  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
EMPTY = (np.zeros((BH, BW), np.float32), np.full((BH, BW), 1e9, np.float32))


def rock(ink, cx, cy, R, seed=0, w=4.0):
    th = np.linspace(0, 2 * np.pi + 0.15, 120)
    rr = R * (1 + 0.07 * np.sin(3 * th + seed) + 0.045 * np.sin(7 * th + 1 + seed) + 0.02 * np.sin(13 * th))
    ink.stroke(np.stack([cx + rr * np.cos(th), cy + rr * np.sin(th)], 1), w=w, smooth=False)
    g = np.random.default_rng(seed)
    for (dx, dy, s) in [(-0.35, -0.25, 0.22), (0.25, 0.1, 0.3), (-0.1, 0.42, 0.16), (0.4, -0.38, 0.12)]:
        ink.ellipse(cx + dx * R, cy + dy * R, s * R, s * R * 0.7, rot=g.uniform(0, 1), w=w * 0.6, double=0)


def shot_hook():
    k, r = pair(11)
    seal(r, k, t0=0.05)
    # Everest (ink) next to the rock (red), to scale: 8.8 km vs ~10 km
    k.group(0.3, 1.6)
    k.stroke([(-10, 1010), (90, 820), (150, 845), (230, 640), (270, 560), (315, 625), (360, 605), (450, 800),
              (520, 780), (640, 1010)], w=3.4, smooth=False)
    k.hatch([(230, 640), (270, 560), (315, 625), (360, 605), (390, 680), (200, 700)], angle=60, spacing=11, a=0.5)
    k.line((-20, 1010), (BW + 20, 1010), w=2.6, a=0.8)
    k.group(1.4, 2.0)
    k.text("Everest · 8,8 km", (300, 1075), 48, FONT, outline=False, weight=700)
    r.group(0.9, 1.9)
    rock(r, 790, 700, 272, seed=1)
    r.group(1.8, 2.3)
    r.text("10 km", (790, 1075), 64, FONT, outline=False, weight=800)
    # speed: red streaks behind the rock and ×20
    r.group(2.5, 3.4, mode="rand")
    for j in range(7):
        a = np.deg2rad(-40 + j * 4)
        p0 = np.array([790 + 290 * np.cos(a), 700 + 290 * np.sin(a)])
        r.line(tuple(p0), tuple(p0 + (260 + 40 * (j % 3)) * np.array([0.72, -0.69])), w=3.0, a=0.9, double=0)
    r.group(3.1, 3.7)
    r.text("×20", (330, 360), 130, FONT, outline=False, weight=800)
    k.group(3.2, 3.8)
    k.text("una bala", (330, 455), 52, FONT, outline=False, weight=700)
    return shot(k, r, 4.4, zoom=(1.0, 1.05))


def shot_impact():
    k, r = pair(12)
    k.group(0.05, 1.2, mode="rand")
    k.stroke([(-20, 960), (120, 860), (230, 900), (330, 820), (460, 960)], w=2.4, a=0.6)
    ground(k, 960, seed=2)
    cycad(k, 980, 1010, 260, a=0.7, seed=1)
    cycad(k, 60, 1150, 200, a=0.8, seed=2)
    dino(k, 0.95, 120, 400, t=(0.1, 2.0))
    a0, a1 = 0.3, 2.9
    p0, p1 = np.array([60.0, 230.0]), np.array([230.0, 955.0])

    def streak(t, E):
        if a0 <= t <= a1 + 0.05:
            u = ((t - a0) / (a1 - a0)) ** 1.8
            head = p0 + (p1 - p0) * u
            d = (p1 - p0) / np.linalg.norm(p1 - p0)
            n = np.array([-d[1], d[0]])
            aa_poly(E, [head - d * (90 + 260 * u), head], 1.0, w=4 + 4 * u)
            for o in (-1, 1):
                aa_poly(E, [head - d * (140 + 380 * u) + n * o * (10 + 14 * u), head + n * o * 3], 0.7, w=2)
            aa_dot(E, head[0], head[1], 9 + 9 * u, 1.0)
        if t > a1:  # shock waves racing out along the ground
            for j in range(4):
                u = t - a1 - j * 0.35
                if u > 0:
                    rx = 60 + 520 * u
                    th = np.linspace(np.pi, 2 * np.pi, 60)
                    aa_poly(E, np.stack([p1[0] + rx * np.cos(th), p1[1] + 0.28 * rx * np.sin(th)], 1),
                            max(0.0, 1 - u / 2.2), w=4)
        return E
    r.group(3.3, 4.2)
    r.text("mil millones", (BW / 2 + 120, 230), 96, FONT, outline=False, weight=800)
    r.group(3.8, 4.5)
    r.text("de bombas atómicas", (BW / 2 + 120, 320), 58, FONT, outline=False, weight=700)
    return shot(k, r, 5.3, anim_red=streak, zoom=(1.0, 1.06),
                flash=[{"t": a1, "amount": 0.2, "boost": 0.0, "decay": 0.5, "shake": 18}])


def shot_section():
    k, r = pair(13)
    sea, floor, cx = 470, 600, 560
    k.group(0.05, 0.8, mode="par")
    xs = np.linspace(-20, BW + 20, 60)
    k.stroke(np.stack([xs, sea + 7 * np.sin(xs / 34)], 1), w=2.8, smooth=False)
    k.stroke([(-20, floor), (300, floor + 4), (380, floor)], w=3.0)
    k.stroke([(740, floor), (900, floor - 4), (BW + 20, floor)], w=3.0)
    k.stroke([(380, floor), (420, 700), (480, 790), (cx, 815), (640, 790), (700, 700), (740, floor)], w=3.4)
    for y, a in ((760, 0.85), (930, 0.7), (1100, 0.55)):
        k.stroke([(-20, y), (330, y + 6), (430, y)], w=2.4, a=a)
        k.stroke([(690, y), (850, y - 5), (BW + 20, y)], w=2.4, a=a)
    k.group(0.5, 1.2, mode="rand")
    k.hatch([(-20, 930), (BW + 20, 930), (BW + 20, 1100), (-20, 1100)], angle=20, spacing=26, a=0.35)
    k.group(0.2, 0.8)
    k.text("mar poco profundo", (BW / 2 + 180, sea - 70), 54, FONT, outline=False, weight=700)
    r.group(0.8, 1.4)
    r.text("AZUFRE", (BW / 2, 846), 110, FONT, outline=False, weight=800)
    g = np.random.default_rng(5)
    P = g.uniform(-1, 1, (90, 2))

    def sulphur(t, E):
        if t > 0.6:
            u = t - 0.6
            for j, (px, py) in enumerate(P):
                life = (u * (0.7 + 0.5 * abs(py)) + j * 0.013) % 2.0
                aa_dot(E, cx + px * (60 + 180 * life), 560 - life * 260 - abs(px) * 20, 2.6,
                       0.9 * min(1, life * 3) * max(0, 1 - life / 2.0))
        return E
    return shot(k, r, 2.5, anim_red=sulphur, zoom=(1.04, 1.0), drift=(0, 0))


def shot_dark():
    k, r = pair(14)
    k.group(0.05, 0.5)
    sun(k, BW / 2, 420, 150)
    k.group(0.4, 2.1, mode="seq")
    g = np.random.default_rng(3)
    for row, y in enumerate((260, 390, 520, 650, 780, 910)):
        xs = np.linspace(-40, BW + 40, 9)
        k.stroke(np.stack([xs, y + g.normal(0, 18, len(xs))], 1), w=2.6, a=0.85)
        k.hatch([(-40, y), (BW + 40, y), (BW + 40, y + 125), (-40, y + 125)], angle=-12 + row * 6, spacing=8,
                w=1.6, a=0.75)
    return shot(k, r, 2.3, zoom=(1.0, 1.05))


def shot_species():
    k, r = pair(15)
    r.group(0.1, 0.7)
    r.text("ARMAGEDÓN", (BW / 2, 190), 140, FONT, outline=False, weight=800)
    k.group(0.2, 1.4, mode="par")
    dino(k, 0.36, 90, 330, t=(0.2, 1.2), detail=False)
    k.group(0.4, 1.4)
    sauropod(k, 0.62, 560, 290)
    k.group(0.6, 1.5)
    ammonite(k, 300, 900, 120)
    mammal(k, 0.95, 600, 860, t=(0.8, 1.6))
    for (x, y, s, t0) in [(270, 480, 150, 1.9), (790, 430, 160, 2.3), (300, 900, 140, 2.7)]:
        r.group(t0, t0 + 0.35)
        red_x(r, x, y, s * 0.8, w=6)
    r.group(3.3, 3.9)
    red_circle(r, 720, 960, 230, 110, seed=4, w=5)
    return shot(k, r, 4.3, zoom=(1.0, 1.04))


def shot_orbit():
    k, r = pair(16)
    sx, sy, R = 40, 700, 820
    k.group(0.05, 0.8)
    sun(k, sx, sy, 110, rays=14)
    k.group(0.4, 1.1)
    th = np.linspace(-0.85, 0.85, 120)
    k.stroke(np.stack([sx + R * np.cos(th), sy + R * np.sin(th)], 1), w=2.4, a=0.8, smooth=False)
    r.group(0.9, 1.7)
    r.text("30 km/s", (470, 1010), 140, FONT, outline=False, weight=800)

    def earth(t, E):
        a = -0.32 + 0.12 * t / 3.1
        ex, ey = sx + R * np.cos(a), sy + R * np.sin(a)
        for j in range(1, 14):
            b = a + 0.012 * j
            aa_dot(E, sx + R * np.cos(b), sy + R * np.sin(b), 3, 0.6 * (1 - j / 14))
        c = np.linspace(0, 6.3, 60)
        aa_poly(E, np.stack([ex + 46 * np.cos(c), ey + 46 * np.sin(c)], 1), 1.0, w=3)
        aa_poly(E, [(ex - 46, ey), (ex + 46, ey)], 0.5, w=1.5)
        return E
    return shot(k, r, 3.1, anim=earth, zoom=(1.0, 1.05))


def shot_globe():
    k, r = pair(17)
    cx, cy, R, lon0, lat0 = BW / 2, 640, 470, -78, 14
    k.group(0.05, 1.0, mode="par")
    globe(k, cx, cy, R, lon0, lat0, grid_a=0.4)
    (hx, hy), _ = ortho(-89.5, 21.3, lon0, lat0, R, cx, cy)
    r.group(0.6, 1.0)
    red_x(r, hx, hy, 26, w=6)
    for j, (lo, la) in enumerate([(-52, 28), (-112, 6)]):
        (tx, ty), _ = ortho(lo, la, lon0, lat0, R, cx, cy)
        mid = ((hx + tx) / 2, (hy + ty) / 2 - 90)
        u = np.linspace(0, 1, 60)[:, None]
        P = (1 - u) ** 2 * np.array([hx, hy]) + 2 * (1 - u) * u * np.array(mid) + u ** 2 * np.array([tx, ty])
        r.group(1.3 + 0.3 * j, 2.0 + 0.3 * j)
        dashed(r, P, w=3.4)
        r.group(1.9 + 0.3 * j, 2.3 + 0.3 * j)
        red_circle(r, tx, ty, 34, 34, seed=j, w=4)
    r.group(2.1, 2.9)
    r.text("océano profundo", (BW / 2, 1188), 72, FONT, outline=False, weight=800)
    return shot(k, r, 3.8, zoom=(1.0, 1.06), drift=(0, 0))


def shot_us():
    k, r = pair(18)
    k.group(0.1, 1.2, mode="rand")
    k.stroke([(-20, 900), (140, 800), (260, 840), (380, 770), (560, 900)], w=2.4, a=0.6)
    ground(k, 900, seed=9)
    cycad(k, 1000, 950, 240, a=0.7, seed=3)
    dino(k, 0.82, 260, 300, t=(0.05, 1.8))
    mammal(k, 0.95, 140, 1000, t=(1.6, 2.6))
    r.group(3.3, 3.9)
    red_circle(r, 250, 1110, 230, 100, seed=6, w=5)
    r.group(3.9, 4.3)
    r.text("¿nosotros?", (280, 1240), 66, FONT, outline=False, weight=800)
    return shot(k, r, 6.1, focus=(0.55, 0.45), focus_radius=(0.45, 0.32), dim=0.35,
                rack={"focus": (0.26, 0.82), "focus_radius": (0.28, 0.15), "at": 3.0, "dur": 0.9}, zoom=(1.0, 1.07))


def shot_decide():
    k, r = pair(19)
    seal(r, k, t0=0.05, y=150)
    decision_card(r, k, "Reinarían los dinosaurios", "Ganarían los mamíferos", t0=0.5, size=54)
    return shot(k, r, 7.2, zoom=(1.0, 1.03), drift=(0, 0), fade_out=0.6)


SCRIPT = [
    (0.2, 2.4, "Una roca más grande que el *Everest*."),
    (2.4, 4.3, "Veinte veces más rápida que una bala."),
    (4.5, 7.6, "Golpeó con la fuerza de *mil millones* de bombas atómicas."),
    (7.8, 9.6, "Y cayó en el peor lugar del planeta:"),
    (9.6, 12.0, "un mar poco profundo, lleno de *azufre*."),
    (12.2, 14.4, "El cielo se volvió negro durante años."),
    (14.6, 16.2, "El *ARMAGEDÓN* real:"),
    (16.2, 18.6, "tres de cada cuatro especies, *borradas*."),
    (18.9, 21.8, "Pero la Tierra se mueve a 30 kilómetros… por segundo."),
    (22.0, 23.6, "Unos segundos antes o después…"),
    (23.6, 25.6, "y caía en *océano profundo*."),
    (25.9, 28.6, "Algunos científicos creen que los dinosaurios habrían sobrevivido."),
    (28.8, 31.6, "Y nosotros… quizás *nunca* habríamos existido."),
    (31.9, 33.6, "Tú decides:"),
    (33.8, 38.8, "¿Quién dominaría hoy? Comenta *A* o *B*."),
]


def build():
    spec = base_spec(os.path.join(OUT, "01_armagedon_tinta.mp4"), os.path.join(OUT, "01_armagedon_tinta_sin_subtitulos.mp4"))
    spec.update(style="tinta", caption_weight=700, caption_size=66)
    spec["shots"] = [shot_hook(), shot_impact(), shot_section(), shot_dark(), shot_species(), shot_orbit(),
                     shot_globe(), shot_us(), shot_decide()]
    spec["captions"] = caps(SCRIPT)
    return spec


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float, nargs="*")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    spec = build()
    if a.still:
        print(render.render(spec, still=sorted(a.still), still_out=os.path.join(OUT, "armagedon_check.png")))
    else:
        render.render(spec)
