"""Reel 3 · ¿Y si la tormenta solar de 1859 nos golpeara hoy?

    python3 shorts/reels/tormenta.py
    python3 shorts/reels/tormenta.py --still 3 10 20
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BOX, BW, BH, FONT, Ink, aa_poly, aa_dot, arrow, base_spec, caps, mountains,  # noqa: E402
                    series_tag, sun)
from petrov import satellite  # noqa: E402
import render  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
EMPTY = (np.zeros((BH, BW), np.float32), np.full((BH, BW), 1e9, np.float32))


def flare_sun(ink, cx, cy, r, a=1.0, seed=0):
    rr = np.random.default_rng(seed)
    ink.circle(cx, cy, r, w=3.4, a=a)
    # granulation and sunspots
    for k in range(26):
        th, d = rr.uniform(0, 2 * np.pi), r * np.sqrt(rr.uniform(0, 0.8))
        x, y = cx + d * np.cos(th), cy + d * np.sin(th)
        ink.stroke([(x - 8, y), (x + 8, y + 2)], w=1.2, a=a * 0.25, double=0)
    # prominences: loops on the limb
    # wavy corona
    for k in range(18):
        th = 2 * np.pi * k / 18 + rr.normal(0, 0.05)
        d = np.linspace(r * 1.08, r * (1.5 + 0.3 * rr.random()), 30)
        wob = 0.025 * np.sin(np.linspace(0, 3 * np.pi, 30) + k)
        ink.stroke(np.stack([cx + d * np.cos(th + wob), cy + d * np.sin(th + wob)], 1), w=1.6, a=a * 0.45,
                   smooth=False, double=0)
    for th0, hgt in ((-2.5, 0.22), (-1.7, 0.12), (-0.8, 0.18), (0.4, 0.26), (1.3, 0.1), (2.3, 0.16)):
        for k, (sp, hh, aa) in enumerate(((0.09, hgt, 0.95), (0.06, hgt * 0.7, 0.55))):
            u = np.linspace(-1, 1, 24)
            ang = th0 + sp * u
            rad = r * (1 + hh * np.sqrt(np.clip(1 - u * u, 0, 1)))
            ink.stroke(np.stack([cx + rad * np.cos(ang), cy + rad * np.sin(ang)], 1), w=2.4 - k, a=a * aa,
                       double=0.3 if k == 0 else 0)


def shot_hook():
    ink = Ink(BW, BH, seed=1)
    series_tag(ink, 0.15, 1.0)
    ink.group(0.4, 2.6)
    flare_sun(ink, BW / 2, 690, 330, seed=2)
    L, Tm = ink.render()
    r = np.random.default_rng(3)
    jets = r.uniform(0, 2 * np.pi, 40)

    def anim(t, E):
        # plasma streaming off the Sun
        for k, th in enumerate(jets):
            life = (t * 0.45 + k * 0.071) % 1.0
            d = 340 + life * 380
            x, y = BW / 2 + d * np.cos(th), 690 + d * np.sin(th)
            aa_dot(E, x, y, 2.4, 0.9 * (1 - life) * min(1, t / 1.5))
        return E
    return {"art": (L, Tm), "box": BOX, "duration": 4.8, "anim": anim, "zoom": (1.0, 1.08), "drift": (0, 0)}


def shot_carrington():
    ink = Ink(BW, BH, seed=4)
    ink.group(0.05, 1.0)
    ink.text("1859", (BW / 2, 200), 190, FONT, weight=700, width=4)
    ink.group(0.6, 1.8)
    cx, cy, r = BW / 2, 760, 360
    ink.circle(cx, cy, r, w=3)                          # the projected image of the Sun
    ink.circle(cx, cy, r + 18, w=1.4, a=0.4, double=0)
    ink.group(1.6, 2.6)
    # the sunspot group Carrington was sketching
    for (x, y, s) in [(-60, -30, 34), (-10, -50, 22), (40, -20, 28), (-30, 20, 16), (70, 10, 14)]:
        ink.ellipse(cx + x, cy + y, s, s * 0.7, w=2.4, a=0.95)
        ink.ellipse(cx + x, cy + y, s * 0.45, s * 0.3, w=1.6, a=0.8, double=0)
    ink.hatch([(cx - 120, cy - 90), (cx + 110, cy - 90), (cx + 110, cy + 50), (cx - 120, cy + 50)], angle=30,
              spacing=10, w=1.0, a=0.25)
    L, Tm = ink.render()

    def anim(t, E):
        # the two white flashes, as seen at 11:18 that morning
        for (x, y, t0) in [(-20, -60, 2.2), (50, -40, 2.5)]:
            if t > t0:
                v = np.exp(-(t - t0) / 1.6)
                aa_dot(E, cx + x, cy + y, 12 + 10 * v, 2.0 * v + 0.4)
        return E
    return {"art": (L, Tm), "box": BOX, "duration": 6.0, "anim": anim, "zoom": (1.0, 1.08),
            "flash": [{"t": 2.2, "amount": 0.05, "boost": 0.6, "decay": 0.4, "shake": 0}]}


def shot_aurora():
    ink = Ink(BW, BH, seed=5)
    ink.group(0.05, 1.4, mode="seq")
    rr = np.random.default_rng(11)
    for (x0, x1, amp, aa) in ((-20, 640, 380, 0.85), (380, 1100, 300, 0.7)):
        xs = np.linspace(x0, x1, 11)
        ys = 1000 - amp * (0.3 + 0.7 * rr.random(11)) * np.sin(np.linspace(0, np.pi, 11)) ** 0.6
        ys[0] = ys[-1] = 1000
        ink.stroke(np.stack([xs, ys], 1), w=2.8, a=aa, smooth=False)
    ink.line((-20, 1000), (BW + 20, 1000), w=2.2, a=0.7)
    # a miners' cabin with a lit window and smoke
    ink.group(1.0, 2.2)
    bx, by = 650, 1150
    ink.poly([(bx, by), (bx, by - 110), (bx + 90, by - 170), (bx + 180, by - 110), (bx + 180, by)], w=2.6)
    ink.line((bx - 20, by - 100), (bx + 90, by - 180), w=2.6)
    ink.line((bx + 90, by - 180), (bx + 200, by - 100), w=2.6)
    ink.poly([(bx + 110, by - 70), (bx + 150, by - 70), (bx + 150, by - 30), (bx + 110, by - 30)], closed=True, w=2.2)
    ink.poly([(bx + 30, by), (bx + 30, by - 70), (bx + 70, by - 70), (bx + 70, by)], w=2.2)
    ink.line((bx + 140, by - 150), (bx + 140, by - 200), w=2.2)
    ink.hatch([(-20, 1000), (BW + 20, 1000), (BW + 20, 1320), (-20, 1320)], angle=-15, spacing=26, a=0.22)
    L, Tm = ink.render()
    xs = np.linspace(-40, BW + 40, 70)

    def anim(t, E):
        g = min(1.0, max(0.0, (t - 0.4) / 1.2))
        # aurora curtains: wavy bands with vertical rays
        for band, (y0, amp, sp) in enumerate([(260, 60, 0.7), (380, 45, 0.9), (480, 35, 1.2)]):
            ys = y0 + amp * np.sin(xs / 140 + t * sp + band) + 20 * np.sin(xs / 53 - t * 1.7)
            aa_poly(E, np.stack([xs, ys], 1), 0.8 * g, w=2.4)
            for j in range(band, len(xs), 3):
                h = 60 + 150 * (0.5 + 0.5 * np.sin(j * 1.7 + t * 1.3 + band * 2)) * (0.5 + 0.5 * np.sin(j * 0.37))
                aa_poly(E, [(xs[j], ys[j]), (xs[j] + 10, ys[j] - h)], 0.16 * g, w=1.4)
        # window glow and smoke
        aa_dot(E, bx + 130, by - 50, 14, 0.5 + 0.1 * np.sin(t * 9))
        for k in range(6):
            u = (t * 0.3 + k / 6) % 1
            aa_dot(E, bx + 140 + 30 * u + 8 * np.sin(u * 9), by - 210 - 160 * u, 4 + 6 * u, 0.4 * (1 - u))
        return E
    return {"art": (L, Tm), "box": BOX, "duration": 6.8, "anim": anim, "zoom": (1.0, 1.06)}


def shot_telegraph():
    ink = Ink(BW, BH, seed=6)
    ink.group(0.05, 1.6)
    # telegraph key: base, lever, knob, contacts
    ink.poly([(220, 1060), (860, 1060), (880, 1110), (200, 1110), (220, 1060)], w=3)
    ink.poly([(300, 1060), (300, 1000), (380, 1000), (380, 1060)], w=2.6)
    ink.stroke([(340, 1000), (520, 950), (780, 900)], w=4)
    ink.ellipse(800, 880, 70, 28, w=3)
    ink.stroke([(730, 880), (735, 850), (865, 850), (870, 880)], w=2.6)
    ink.poly([(640, 1060), (640, 990), (680, 990), (680, 1060)], w=2.4)
    ink.circle(560, 1085, 12, w=2)
    ink.circle(470, 1085, 12, w=2)
    ink.group(1.2, 2.8)
    # poles and wires
    for x in (140, 560, 980):
        ink.line((x, 900), (x, 250), w=3)
        ink.line((x - 70, 300), (x + 70, 300), w=2.6)
        for o in (-50, 50):
            ink.circle(x + o, 290, 8, w=1.8, double=0)
    for o in (-50, 50):
        P = []
        for x0, x1 in ((140, 560), (560, 980)):
            u = np.linspace(0, 1, 30)
            P.append(np.stack([x0 + o + (x1 - x0) * u, 290 + 60 * 4 * u * (1 - u)], 1))
        ink.stroke(np.vstack(P), w=2.0, a=0.8, smooth=False)
        ink.stroke([(-20, 330), (140 + o, 290)], w=2.0, a=0.8)
        ink.stroke([(980 + o, 290), (BW + 20, 330)], w=2.0, a=0.8)
    L, Tm = ink.render()
    r = np.random.default_rng(9)
    sparks = r.random((60, 4))

    def anim(t, E):
        if t < 1.0:
            return E
        for k, (px, py, vx, ph) in enumerate(sparks):
            # sparks jumping at the contacts and along the wires
            if k < 30:
                life = (t * 1.6 + ph) % 1
                x0, y0 = 660 + 40 * (px - 0.5), 990
                ang = -np.pi / 2 + (vx - 0.5) * 2.2
                d = 30 + 160 * life
                x, y = x0 + d * np.cos(ang), y0 + d * np.sin(ang) + 120 * life ** 2
                aa_poly(E, [(x, y), (x - 10 * np.cos(ang), y - 10 * np.sin(ang))], 1.2 * (1 - life), w=2)
            else:
                if np.sin(t * 13 + ph * 40) > 0.85:
                    x = 140 + 840 * px
                    aa_dot(E, x, 290 + 60 * 4 * ((x - 140) % 420 / 420) * (1 - (x - 140) % 420 / 420) + 50 * (py - 0.5),
                           5, 1.6)
        return E
    return {"art": (L, Tm), "box": BOX, "duration": 6.0, "anim": anim, "zoom": (1.0, 1.07),
            "flash": [{"t": 1.0, "amount": 0.04, "boost": 0.7, "decay": 0.25, "shake": 5},
                      {"t": 2.1, "amount": 0.04, "boost": 0.7, "decay": 0.25, "shake": 4}]}


def tower(ink, x, y, h, a=0.8):
    w0, w1 = h * 0.28, h * 0.06
    ink.poly([(x - w0 / 2, y), (x - w1 / 2, y - h), (x + w1 / 2, y - h), (x + w0 / 2, y)], w=2.4, a=a)
    for k in range(1, 6):
        u = k / 6
        wl = w0 + (w1 - w0) * u
        ink.line((x - wl / 2, y - h * u), (x + wl / 2, y - h * u), w=1.4, a=a * 0.7, double=0)
    for arm in (0.78, 0.92):
        ink.line((x - h * 0.22, y - h * arm), (x + h * 0.22, y - h * arm), w=2.2, a=a)


def shot_today():
    ink = Ink(BW, BH, seed=7)
    ink.group(0.05, 1.6, mode="seq")
    ground = 1060
    ink.line((-20, ground), (BW + 20, ground), w=2.4, a=0.8)
    r = np.random.default_rng(5)
    x, buildings = 380, []
    while x < BW + 20:
        bw, bh = r.uniform(70, 130), r.uniform(200, 520)
        ink.poly([(x, ground), (x, ground - bh), (x + bw, ground - bh), (x + bw, ground)], w=2.4, a=0.85)
        buildings.append((x, bw, bh))
        x += bw + r.uniform(6, 20)
    tower(ink, 130, ground, 420)
    tower(ink, 300, ground, 300, a=0.6)
    for o in (-0.22, 0.22):
        ink.stroke([(130 + 420 * o, ground - 420 * 0.78), (215, ground - 260), (300 + 300 * o, ground - 300 * 0.78)],
                   w=1.6, a=0.6)
    ink.group(1.0, 2.0)
    satellite(ink, 300, 260, s=0.55)
    L, Tm = ink.render()
    win = Ink(BW, BH, seed=8)
    win.group(0.4, 1.6, mode="rand")
    for (x, bw, bh) in buildings:
        for yy in np.arange(ground - bh + 30, ground - 30, 46):
            for xx in np.arange(x + 16, x + bw - 20, 30):
                if r.random() < 0.6:
                    win.poly([(xx, yy), (xx + 12, yy), (xx + 12, yy + 18), (xx, yy + 18)], closed=True, w=1.6,
                             a=0.9, double=0)
    lights = [(0, 1), (4.0, 1), (4.1, 0.2), (4.25, 1.2), (4.45, 0.05), (4.6, 0.6), (4.7, 0.0), (9, 0)]
    return {"art": (L, Tm), "box": BOX, "duration": 7.4, "layers": [{"art": win.render(), "weight": lights}],
            "gain": [(0, 1), (4.4, 1), (5.2, 0.55), (7.4, 0.55)], "zoom": (1.0, 1.06)}


def shot_2012():
    ink = Ink(BW, BH, seed=9)
    sx, sy, R = 60, 760, 820
    ink.group(0.05, 0.9)
    sun(ink, sx, sy, 110, rays=14)
    ink.group(0.5, 1.3)
    th = np.linspace(-0.9, 0.9, 120)
    ink.stroke(np.stack([sx + R * np.cos(th), sy + R * np.sin(th)], 1), w=2.0, a=0.6, smooth=False)
    ink.group(0.9, 1.7)
    ink.text("2012", (BW / 2, 200), 170, FONT, weight=700, width=4)
    # where Earth was, and where the blast crossed a week later
    ink.group(3.2, 4.0)
    a_e, a_hit = 0.12, -0.36
    ex, ey = sx + R * np.cos(a_e), sy + R * np.sin(a_e)
    hx, hy = sx + R * np.cos(a_hit), sy + R * np.sin(a_hit)
    arc = np.linspace(a_hit + 0.04, a_e - 0.06, 40)
    ink.stroke(np.stack([sx + (R + 70) * np.cos(arc), sy + (R + 70) * np.sin(arc)], 1), w=2.0, a=0.9, smooth=False)
    ink.group(3.8, 4.6)
    ink.text("1 semana", (hx - 200, ey - 40), 70, FONT, weight=700, width=2)
    L, Tm = ink.render()

    def anim(t, E):
        # Earth on its orbit
        for k in range(46):
            b = np.linspace(0, 2 * np.pi, 46)[k]
            aa_dot(E, ex + 40 * np.cos(b), ey + 40 * np.sin(b), 1.6, 0.8 * min(1, t / 0.6))
        # the coronal mass ejection: a widening cone sweeping out from the Sun
        if t > 1.2:
            u = min(1.0, (t - 1.2) / 1.6)
            d = 120 + (R + 40) * u
            for half in (-0.16, 0.16):
                aa_poly(E, [(sx, sy), (sx + d * np.cos(a_hit + half), sy + d * np.sin(a_hit + half))], 0.5, w=2)
            arcp = np.linspace(a_hit - 0.16, a_hit + 0.16, 30)
            for j in range(4):
                dd = d - j * 40
                if dd > 130:
                    aa_poly(E, np.stack([sx + dd * np.cos(arcp), sy + dd * np.sin(arcp)], 1), 0.9 - 0.2 * j, w=3 - j * 0.5)
        return E
    end = Ink(BW, BH, seed=10)
    series_tag(end, 6.2, 7.0, y=1170)
    return {"art": (L, Tm), "box": BOX, "duration": 8.0, "anim": anim, "layers": [{"art": end.render()}],
            "zoom": (1.0, 1.05), "fade_out": 0.5}


SCRIPT = [
    (0.3, 2.8, "¿Y si la tormenta solar más fuerte jamás registrada"),
    (2.8, 4.6, "nos golpeara hoy?"),
    (4.9, 6.6, "1 de septiembre de 1859."),
    (6.6, 9.6, "Un astrónomo ve dos destellos blancos sobre el Sol."),
    (10.9, 12.8, "Horas después, el cielo se enciende:"),
    (12.8, 14.6, "auroras hasta en el Caribe."),
    (14.7, 17.5, "Unos mineros se levantan a desayunar… en plena noche."),
    (17.8, 19.6, "Los telégrafos sueltan chispas."),
    (19.8, 22.6, "Algunos siguen funcionando… sin baterías."),
    (23.9, 25.0, "¿Y si pasara hoy?"),
    (25.2, 27.6, "Satélites, GPS, redes eléctricas…"),
    (27.8, 30.9, "zonas enteras podrían quedar sin luz durante meses."),
    (31.2, 34.2, "En 2012, una tormenta parecida cruzó la órbita de la Tierra."),
    (34.4, 36.2, "Nos salvamos por una semana."),
    (36.4, 38.8, "La pregunta no es si volverá a pasar. Es cuándo."),
]


def build():
    spec = base_spec(os.path.join(OUT, "03_tormenta_solar.mp4"), os.path.join(OUT, "03_tormenta_solar_sin_subtitulos.mp4"))
    spec["shots"] = [shot_hook(), shot_carrington(), shot_aurora(), shot_telegraph(), shot_today(), shot_2012()]
    spec["captions"] = caps(SCRIPT)
    return spec


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float, nargs="*")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    spec = build()
    if a.still:
        print(render.render(spec, still=sorted(a.still), still_out=os.path.join(OUT, "tormenta_check.png")))
    else:
        render.render(spec)
