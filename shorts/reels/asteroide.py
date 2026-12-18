"""Reel 1 · ¿Y si el asteroide que mató a los dinosaurios hubiera llegado unos segundos tarde?

    python3 shorts/reels/asteroide.py                 # renders both MP4s into shorts/reels/out/
    python3 shorts/reels/asteroide.py --still 8.5     # one frame, for checking
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BOX, BW, BH, FONT, Ink, aa_poly, aa_dot, arrow, base_spec, caps, dashed, globe,  # noqa: E402
                    mountains, ortho, series_tag, sun)
import render  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# ------------------------------------------------------------------ creatures


def T(pts, s, ox, oy, flip=False):
    P = np.asarray(pts, np.float32)
    if flip:
        P = P.copy(); P[:, 0] = 1000 - P[:, 0]
    return P * s + (ox, oy)


def dino(ink, s, ox, oy, a=1.0, detail=True, t=(0.2, 2.6)):
    """a roaring theropod, facing left (design space ~ 100..1000 x 100..720)"""
    f = lambda pts: T(pts, s, ox, oy)  # noqa: E731
    w = 3.2 if s > 0.6 else 2.4
    t0, t1 = t
    k = (t1 - t0)
    ink.group(t0, t0 + 0.55 * k)
    # far leg first (dim, behind)
    ink.stroke(f([(585, 440), (565, 500), (545, 560), (556, 620), (565, 668), (536, 690), (500, 694)]), w=w * 0.8, a=a * 0.45)
    # head + back + tail
    ink.stroke(f([(118, 172), (160, 150), (212, 128), (262, 116), (302, 122), (326, 142), (340, 178), (356, 218),
                  (385, 250), (430, 272), (500, 280), (580, 272), (660, 262), (740, 280), (820, 318), (900, 372),
                  (985, 432)]), w=w, a=a)
    # tail underside to rump
    ink.stroke(f([(985, 432), (905, 418), (830, 405), (760, 404), (715, 420)]), w=w, a=a)
    # near leg: big thigh, shin, foot
    ink.stroke(f([(715, 420), (730, 480), (718, 540), (690, 585), (700, 630), (712, 672), (716, 700), (660, 708),
                  (606, 712), (568, 704), (600, 690), (642, 684), (658, 660), (640, 615), (615, 570), (585, 505),
                  (580, 460)]), w=w, a=a)
    ink.group(t0 + 0.55 * k, t0 + 0.85 * k)
    # belly, chest, throat, lower jaw
    ink.stroke(f([(580, 460), (540, 478), (480, 470), (430, 445), (395, 410), (370, 360), (352, 300), (336, 254),
                  (320, 226), (282, 252), (220, 254), (166, 242), (148, 234)]), w=w, a=a)
    # mouth: upper jaw line and lower jaw top
    ink.stroke(f([(118, 172), (168, 186), (236, 194), (300, 196)]), w=w * 0.8, a=a)
    ink.stroke(f([(300, 196), (236, 214), (176, 230), (148, 234)]), w=w * 0.8, a=a)
    ink.group(t0 + 0.85 * k, t1)
    # teeth
    for x in np.linspace(140, 280, 8):
        y = 176 + (x - 118) * 0.11
        ink.poly(f([(x - 7, y), (x, y + 13), (x + 7, y + 1)]), w=w * 0.6, a=a * 0.9, double=0)
    for x in np.linspace(170, 280, 6):
        y = 232 - (x - 148) * 0.13
        ink.poly(f([(x - 6, y), (x, y - 11), (x + 6, y - 1)]), w=w * 0.6, a=a * 0.9, double=0)
    # eye, brow, nostril
    ink.ellipse(*f([(262, 146)])[0], 9 * s, 6 * s, w=w * 0.8, a=a)
    ink.stroke(f([(236, 132), (262, 128), (290, 136)]), w=w * 0.8, a=a)
    ink.stroke(f([(134, 160), (142, 156), (150, 160)]), w=w * 0.6, a=a * 0.8, double=0)
    # tiny arm
    ink.stroke(f([(440, 420), (425, 452), (408, 466), (396, 462)]), w=w * 0.8, a=a)
    ink.stroke(f([(408, 466), (402, 480)]), w=w * 0.6, a=a, double=0)
    if detail:
        # muscle contours and shading
        ink.stroke(f([(640, 300), (690, 360), (712, 440), (700, 520)]), w=w * 0.6, a=a * 0.55)
        ink.stroke(f([(430, 300), (450, 345), (455, 390)]), w=w * 0.6, a=a * 0.5)
        ink.stroke(f([(310, 150), (318, 190), (330, 226)]), w=w * 0.6, a=a * 0.5)
        ink.hatch(f([(470, 430), (580, 445), (560, 470), (480, 462), (430, 440), (400, 400), (430, 405)]),
                  angle=65, spacing=9, w=1.3, a=a * 0.45)
        ink.hatch(f([(690, 470), (718, 470), (712, 540), (690, 585), (668, 560)]), angle=70, spacing=8, w=1.3,
                  a=a * 0.45)
        ink.hatch(f([(760, 405), (900, 420), (985, 432), (900, 400), (800, 385)]), angle=40, spacing=10, w=1.2,
                  a=a * 0.35)
        for (x, y) in [(520, 300), (560, 310), (600, 300), (480, 296), (700, 300), (760, 320), (540, 340), (380, 270)]:
            ink.stroke(f([(x, y), (x + 14, y + 4)]), w=w * 0.5, a=a * 0.45, double=0)


def sauropod(ink, s, ox, oy, a=1.0):
    """a long-necked sauropod, facing right"""
    f = lambda pts: T(pts, s, ox, oy)  # noqa: E731
    w = 2.6
    ink.stroke(f([(0, 300), (120, 262), (250, 205), (350, 175), (450, 192), (520, 205), (600, 125), (650, 62),
                  (690, 40), (722, 50), (738, 64), (706, 74), (672, 78), (632, 124), (572, 222), (540, 272),
                  (450, 300), (330, 306), (250, 292), (120, 290), (0, 300)]), w=w, a=a)
    for x0 in (285, 330, 480, 525):
        ink.stroke(f([(x0, 290), (x0 - 4, 350), (x0, 400), (x0 + 26, 400), (x0 + 28, 345), (x0 + 30, 300)]),
                   w=w * 0.9, a=a * (0.55 if x0 in (330, 525) else 1.0))
    ink.ellipse(*f([(700, 54)])[0], 4, 3, w=2, a=a)
    ink.hatch(f([(300, 290), (450, 292), (540, 268), (450, 240), (330, 250)]), angle=60, spacing=10, w=1.2, a=a * 0.4)


def mammal(ink, s, ox, oy, a=1.0, t=(0.2, 1.4)):
    """a small shrew-like mammal, facing right"""
    f = lambda pts: T(pts, s, ox, oy)  # noqa: E731
    w = 2.6
    ink.group(*t)
    ink.stroke(f([(40, 120), (60, 92), (100, 76), (150, 72), (196, 80), (232, 96), (262, 104), (290, 112),
                  (300, 118), (288, 126), (258, 128), (232, 136), (200, 146), (150, 150), (100, 148), (62, 140),
                  (40, 120)]), w=w, a=a)
    ink.stroke(f([(40, 122), (10, 130), (-30, 128), (-70, 118)]), w=w * 0.8, a=a)       # tail
    ink.stroke(f([(206, 86), (214, 64), (230, 70), (226, 92)]), w=w * 0.8, a=a)        # ear
    ink.ellipse(*f([(252, 102)])[0], 4.5 * s, 4.5 * s, w=w, a=a)                         # eye
    for x0 in (90, 120, 200, 226):                                                      # legs
        ink.stroke(f([(x0, 146), (x0 + 4, 166), (x0 + 12, 170)]), w=w * 0.7, a=a)
    for k in range(3):                                                                  # whiskers
        ink.stroke(f([(286, 116), (322, 104 + 10 * k)]), w=1.2, a=a * 0.6, double=0)
    for x in range(80, 200, 22):                                                        # fur
        ink.stroke(f([(x, 90), (x + 10, 98)]), w=1.2, a=a * 0.45, double=0)


def pterosaur(ink, s, ox, oy, a=1.0):
    f = lambda pts: T(pts, s, ox, oy)  # noqa: E731
    ink.stroke(f([(20, 120), (120, 70), (220, 60), (300, 100), (330, 110)]), w=2.6, a=a)          # left wing top
    ink.stroke(f([(20, 120), (150, 118), (260, 125), (330, 120)]), w=2.2, a=a * 0.8)               # left wing edge
    ink.stroke(f([(640, 120), (540, 70), (440, 60), (360, 100), (330, 110)]), w=2.6, a=a)
    ink.stroke(f([(640, 120), (510, 118), (400, 125), (330, 120)]), w=2.2, a=a * 0.8)
    ink.stroke(f([(330, 115), (350, 80), (378, 64), (430, 50)]), w=2.6, a=a)                       # neck + beak
    ink.stroke(f([(378, 64), (360, 40), (330, 30)]), w=2.2, a=a)                                    # crest
    ink.stroke(f([(330, 120), (320, 150), (305, 175)]), w=2.2, a=a)                                 # tail/legs


def ammonite(ink, cx, cy, r, a=1.0):
    th = np.linspace(0, 5.2 * np.pi, 400)
    rr = r * np.exp(-0.17 * th)
    P = np.stack([cx + rr * np.cos(th), cy + rr * np.sin(th)], 1)
    ink.stroke(P, w=2.6, a=a, smooth=False)
    for k in np.linspace(0.2, 3.2 * np.pi, 18):
        r0, r1 = r * np.exp(-0.17 * k), r * np.exp(-0.17 * (k + 2 * np.pi))
        ink.line((cx + r0 * np.cos(k), cy + r0 * np.sin(k)), (cx + r1 * np.cos(k), cy + r1 * np.sin(k)),
                 w=1.6, a=a * 0.7, double=0)


def cycad(ink, x, y, h, a=0.8, seed=0):
    """a palm-like cycad: curved trunk and drooping fronds with leaflets"""
    r = np.random.default_rng(seed)
    top = np.array([x + 18, y - h], float)
    ink.stroke([(x, y), (x + 14, y - h * 0.5), tuple(top)], w=3.2, a=a)
    for k in range(7):
        ang = np.deg2rad(-165 + k * 25 + r.normal(0, 6))
        L = h * r.uniform(0.55, 0.8)
        d = np.array([np.cos(ang), np.sin(ang)])
        mid = top + d * L * 0.5 + (0, -L * 0.18)
        tip = top + d * L + (0, L * 0.35)
        P = np.array([top, mid, tip])
        ink.stroke(P, w=2.2, a=a)
        for u in np.linspace(0.25, 0.9, 6):
            q = (1 - u) ** 2 * P[0] + 2 * (1 - u) * u * P[1] + u ** 2 * P[2]
            ink.line(tuple(q), tuple(q + (0, 22 * (1 - u) + 8)), w=1.3, a=a * 0.6, double=0)


def ground(ink, y, a=0.7, seed=1):
    r = np.random.default_rng(seed)
    xs = np.linspace(-20, BW + 20, 14)
    ink.stroke(np.stack([xs, y + r.normal(0, 6, len(xs))], 1), w=2.2, a=a)
    for k in range(16):
        x = r.uniform(0, BW); yy = y + r.uniform(30, 260); L = r.uniform(30, 120)
        ink.line((x, yy), (x + L, yy + r.normal(0, 3)), w=1.6, a=a * 0.5, double=0)


# ------------------------------------------------------------------ shots

def shot_dino(with_asteroid):
    ink = Ink(BW, BH, seed=3)
    series_tag(ink, 0.15, 1.1)
    ink.group(0.9, 2.4, mode="rand")
    mountains(ink, 960, -20, 560, 140, seed=4, a=0.55)
    mountains(ink, 960, 480, 1100, 80, seed=5, a=0.45)
    ground(ink, 960, seed=2)
    cycad(ink, 980, 1010, 260, a=0.6, seed=1)
    cycad(ink, 60, 1150, 200, a=0.7, seed=2)
    dino(ink, 0.95, 120, 400, t=(0.3, 3.2))
    L, Tm = ink.render()
    spec = {"art": (L, Tm), "box": BOX, "zoom": (1.0, 1.06), "drift": (0, -10)}
    if with_asteroid:
        # streak from the upper left to the horizon, landing at t = 8.9
        a0, a1 = 4.3, 8.9
        p0, p1 = np.array([60.0, 250.0]), np.array([210.0, 955.0])

        def anim(t, E):
            if a0 <= t <= a1 + 0.05:
                u = ((t - a0) / (a1 - a0)) ** 1.8
                head = p0 + (p1 - p0) * u
                d = (p1 - p0) / np.linalg.norm(p1 - p0)
                tail = 90 + 260 * u
                nrm = np.array([-d[1], d[0]])
                aa_poly(E, [head - d * tail, head], 0.6 + 0.4 * u, w=3 + 5 * u)
                for o in (-1, 1):
                    aa_poly(E, [head - d * tail * 1.5 + nrm * o * (10 + 14 * u), head + nrm * o * 3], 0.3, w=2)
                for j in range(8):
                    q = head - d * tail * (0.2 + 0.12 * j) + nrm * np.sin(t * 9 + j * 2.1) * (6 + 10 * u)
                    aa_dot(E, q[0], q[1], 2.2, 0.7 * (1 - j / 8))
                aa_dot(E, head[0], head[1], 7 + 10 * u, 1.6)
            return E
        spec.update(anim=anim, flash=[{"t": 8.9, "amount": 0.14, "boost": 1.6, "decay": 0.45, "shake": 16}],
                    duration=9.3, fade_out=0.25)
    return spec


def shot_section():
    ink = Ink(BW, BH, seed=8)
    sea, floor = 470, 600
    cx = 560
    ink.group(0.05, 1.3, mode="seq")
    # sea surface (waves) and the seabed, broken by the crater
    xs = np.linspace(-20, BW + 20, 60)
    ink.stroke(np.stack([xs, sea + 7 * np.sin(xs / 34)], 1), w=2.6, a=0.9, smooth=False)
    ink.stroke([(-20, floor), (300, floor + 4), (380, floor)], w=2.8, a=1.0)
    ink.stroke([(740, floor), (900, floor - 4), (BW + 20, floor)], w=2.8, a=1.0)
    crater = [(380, floor), (420, 700), (480, 790), (cx, 815), (640, 790), (700, 700), (740, floor)]
    ink.stroke(crater, w=3.4, a=1.0)
    for y, a in ((760, 0.8), (930, 0.7), (1100, 0.55)):
        ink.stroke([(-20, y), (330, y + 6), (440 if y < 800 else 420, y)], w=2.2, a=a)
        ink.stroke([(680 if y < 800 else 700, y), (850, y - 5), (BW + 20, y)], w=2.2, a=a)
    ink.group(1.2, 2.2, mode="rand")
    for x in range(30, BW, 70):  # water ripples
        ink.line((x, sea + 45 + (x % 3) * 22), (x + 34, sea + 45 + (x % 3) * 22), w=1.5, a=0.45, double=0)
    ink.hatch([(-20, 930), (BW + 20, 930), (BW + 20, 1100), (-20, 1100)], angle=20, spacing=26, a=0.3)
    ink.hatch([(-20, 600), (380, 600), (430, 760), (-20, 760)], angle=-35, spacing=30, a=0.25)
    ink.hatch([(740, 600), (BW + 20, 600), (BW + 20, 760), (690, 760)], angle=-35, spacing=30, a=0.25)
    # the hot crater
    ink.group(0.6, 1.5, mode="rand")
    for k in range(9):
        th = np.deg2rad(200 + k * 17)
        r0, r1 = 40, 130 + 25 * (k % 3)
        ink.stroke([(cx + r0 * np.cos(th), 640 + r0 * np.sin(th) * 0.6),
                    (cx + r1 * np.cos(th), 600 + r1 * np.sin(th) * 1.4)], w=2.2, a=0.85)
    # the sulphur layer, lettered in step with the voice
    ink.group(2.0, 2.9)
    ink.text("AZUFRE", (BW / 2, 846), 96, FONT, weight=700, width=3)
    ink.group(0.3, 1.0)
    ink.text("mar poco profundo", (BW / 2 + 180, sea - 70), 54, FONT, weight=600, width=2, a=0.85)
    arrow(ink, (BW / 2 + 180, sea - 40), (BW / 2 + 180, floor - 10), head=18, w=2.0, a=0.8)
    L, Tm = ink.render()
    r = np.random.default_rng(5)
    P = r.uniform(-1, 1, (90, 2))

    def anim(t, E):
        # sulphur rising from the crater
        if t > 2.2:
            u = t - 2.2
            for k, (px, py) in enumerate(P):
                life = (u * (0.5 + 0.5 * abs(py)) + k * 0.013) % 2.4
                x = cx + px * (60 + 160 * life)
                y = 560 - life * 230 - abs(px) * 20
                aa_dot(E, x, y, 2.2, 0.6 * min(1, life * 3) * max(0, 1 - life / 2.4))
        return E
    return {"art": (L, Tm), "box": BOX, "duration": 4.7, "zoom": (1.04, 1.0), "drift": (0, 0),
            "anim": anim, "focus": (0.5, 0.55), "focus_radius": (0.6, 0.45), "dim": 0.55}


def shot_sun():
    ink = Ink(BW, BH, seed=12)
    ink.group(0.05, 1.0)
    sun(ink, BW / 2, 420, 150)
    # ash clouds rolling over
    ink.group(0.8, 3.2, mode="seq")
    r = np.random.default_rng(3)
    for row, y in enumerate((300, 430, 560, 690, 820)):
        xs = np.linspace(-40, BW + 40, 9)
        ys = y + r.normal(0, 18, len(xs))
        ink.stroke(np.stack([xs, ys], 1), w=2.4, a=0.75)
        ink.hatch([(-40, y), (BW + 40, y), (BW + 40, y + 110), (-40, y + 110)], angle=-12 + row * 6,
                  spacing=13, w=1.3, a=0.5)
    ink.group(0.1, 1.4, mode="rand")
    ground(ink, 1080, a=0.5, seed=7)
    L, Tm = ink.render()
    return {"art": (L, Tm), "box": BOX, "duration": 3.8, "zoom": (1.0, 1.05),
            "gain": [(0, 1.0), (1.6, 1.0), (3.4, 0.32), (3.8, 0.3)]}


def shot_species():
    def one(fn, seed, t):
        ink = Ink(BW, BH, seed=seed)
        ink.group(*t)
        fn(ink)
        return ink.render()
    dino_a = one(lambda k: dino(k, 0.36, 90, 210, t=(0.1, 1.0), detail=False), 1, (0.1, 1.0))
    ptero = one(lambda k: sauropod(k, 0.62, 560, 160), 2, (0.3, 1.1))
    ammo = one(lambda k: ammonite(k, 300, 840, 120), 3, (0.5, 1.3))
    mam = one(lambda k: mammal(k, 0.95, 600, 760, t=(0.7, 1.5)), 4, (0.7, 1.5))
    empty = (np.zeros((BH, BW), np.float32), np.full((BH, BW), 1e9, np.float32))

    def fade(t0):
        return [(0, 1), (t0, 1), (t0 + 0.12, 1.6), (t0 + 0.7, 0.1), (9, 0.1)]
    layers = [{"art": dino_a, "weight": fade(1.5)}, {"art": ptero, "weight": fade(1.75)},
              {"art": ammo, "weight": fade(2.0)}, {"art": mam, "weight": [(0, 1)]}]
    return {"art": empty, "box": BOX, "duration": 3.0, "layers": layers, "zoom": (1.0, 1.04)}


def shot_orbit():
    ink = Ink(BW, BH, seed=21)
    sx, sy, R = 40, 700, 820
    ink.group(0.05, 0.9)
    sun(ink, sx, sy, 110, rays=14)
    ink.group(0.5, 1.3)
    th = np.linspace(-0.85, 0.85, 120)
    ink.stroke(np.stack([sx + R * np.cos(th), sy + R * np.sin(th)], 1), w=2.0, a=0.6, smooth=False)
    ink.group(1.0, 1.9)
    ink.text("30 km/s", (470, 1010), 130, FONT, weight=700, width=3)
    L, Tm = ink.render()

    def anim(t, E):
        a = -0.32 + 0.12 * t / 3.2
        ex, ey = sx + R * np.cos(a), sy + R * np.sin(a)
        for k in range(1, 14):  # motion trail
            b = a + 0.012 * k
            aa_dot(E, sx + R * np.cos(b), sy + R * np.sin(b), 3, 0.5 * (1 - k / 14))
        E2 = np.zeros_like(E)
        aa_poly(E2, np.stack([ex + 46 * np.cos(np.linspace(0, 6.3, 60)),
                              ey + 46 * np.sin(np.linspace(0, 6.3, 60))], 1), 1.0, w=3)
        aa_poly(E2, [(ex - 46, ey), (ex + 46, ey)], 0.45, w=1.5)
        aa_poly(E2, np.stack([ex + 18 * np.sin(np.linspace(-1.5, 1.5, 20)), ey + 46 * np.linspace(-1, 1, 20)], 1), 0.45, w=1.5)
        return E + E2 * min(1.0, t / 0.6)
    return {"art": (L, Tm), "box": BOX, "duration": 3.2, "anim": anim, "zoom": (1.0, 1.05)}


def shot_globe():
    ink = Ink(BW, BH, seed=31)
    cx, cy, R, lon0, lat0 = BW / 2, 640, 470, -78, 14
    ink.group(0.05, 1.2, mode="par")
    globe(ink, cx, cy, R, lon0, lat0)
    (hx, hy), _ = ortho(-89.5, 21.3, lon0, lat0, R, cx, cy)
    ink.group(1.0, 1.5)
    ink.line((hx - 22, hy - 22), (hx + 22, hy + 22), w=4, a=1.0)
    ink.line((hx + 22, hy - 22), (hx - 22, hy + 22), w=4, a=1.0)
    ink.circle(hx, hy, 40, w=2.4, a=0.9)
    targets = [(-52, 28), (-112, 6)]
    for k, (lo, la) in enumerate(targets):
        (tx, ty), _ = ortho(lo, la, lon0, lat0, R, cx, cy)
        mid = ((hx + tx) / 2, (hy + ty) / 2 - 90)
        u = np.linspace(0, 1, 60)[:, None]
        P = (1 - u) ** 2 * np.array([hx, hy]) + 2 * (1 - u) * u * np.array(mid) + u ** 2 * np.array([tx, ty])
        ink.group(1.9 + 0.35 * k, 2.6 + 0.35 * k)
        dashed(ink, P, w=2.4, a=0.85)
        ink.group(2.6 + 0.35 * k, 3.0 + 0.35 * k)
        ink.circle(tx, ty, 26, w=2.6, a=1.0)
        ink.circle(tx, ty, 8, w=2.0, a=0.9)
    ink.group(2.6, 3.6)
    ink.text("océano profundo", (BW / 2, 1188), 64, FONT, weight=600, width=2, a=0.9)
    L, Tm = ink.render()
    return {"art": (L, Tm), "box": BOX, "duration": 4.1, "zoom": (1.0, 1.06), "drift": (0, 0)}


def shot_ending():
    ink = Ink(BW, BH, seed=41)
    ink.group(0.2, 1.4, mode="rand")
    mountains(ink, 900, -20, 640, 130, seed=8, a=0.5)
    ground(ink, 900, seed=9)
    cycad(ink, 1000, 950, 240, a=0.55, seed=3)
    dino(ink, 0.82, 260, 300, t=(0.1, 2.4))
    mammal(ink, 0.95, 140, 1000, t=(2.4, 3.6))
    L, Tm = ink.render()
    tag = Ink(BW, BH, seed=42)
    series_tag(tag, 7.6, 8.5)
    return {"art": (L, Tm), "box": BOX, "duration": 9.9, "layers": [{"art": tag.render()}], "focus": (0.55, 0.45), "focus_radius": (0.45, 0.32),
            "dim": 0.35, "rack": {"focus": (0.26, 0.82), "focus_radius": (0.26, 0.14), "at": 4.0, "dur": 1.0},
            "zoom": (1.0, 1.08), "fade_out": 0.5}


def build():
    spec = base_spec(os.path.join(OUT, "01_asteroide.mp4"), os.path.join(OUT, "01_asteroide_sin_subtitulos.mp4"))
    spec["shots"] = [shot_dino(True), shot_section(), shot_sun(), shot_species(), shot_orbit(), shot_globe(),
                     shot_ending()]
    spec["captions"] = caps(SCRIPT)
    return spec


SCRIPT = [
    (0.3, 2.6, "¿Y si el asteroide que mató a los dinosaurios"),
    (2.6, 4.6, "hubiera llegado unos segundos tarde?"),
    (4.9, 6.6, "Hace 66 millones de años,"),
    (6.6, 9.2, "una roca de diez kilómetros cayó en Yucatán."),
    (9.4, 11.3, "Y cayó en el peor lugar posible:"),
    (11.3, 13.8, "un mar poco profundo, con rocas llenas de azufre."),
    (14.0, 15.6, "El azufre subió al cielo"),
    (15.6, 17.6, "y oscureció el planeta durante años."),
    (17.8, 20.6, "Tres de cada cuatro especies desaparecieron."),
    (20.9, 23.9, "Pero la Tierra viaja a 30 kilómetros por segundo."),
    (24.1, 25.8, "Unos segundos antes o después…"),
    (25.8, 28.0, "y habría caído en océano profundo."),
    (28.3, 30.6, "Algunos científicos creen que los dinosaurios"),
    (30.6, 31.9, "habrían sobrevivido."),
    (32.2, 33.4, "Y nosotros…"),
    (33.6, 35.8, "probablemente no estaríamos aquí."),
    (36.0, 37.8, "¿Tú qué crees?"),
]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float, nargs="*")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    spec = build()
    if a.still:
        print(render.render(spec, still=sorted(a.still), still_out=os.path.join(OUT, "asteroide_check.png")))
    else:
        render.render(spec)
