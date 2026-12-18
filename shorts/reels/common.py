"""shared layout and drawing pieces for the «¿Y si…?» reels"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import ink as inkmod  # noqa: E402
from ink import Ink, aa_poly, aa_dot  # noqa: E402,F401

FONT = os.path.join(os.path.dirname(HERE), "fonts", "EBGaramond-Italic.ttf")
BW, BH = 1080, 1320            # picture box size
BOX = [0, 80, BW, BH]          # sits under the top bar, above the Shorts UI at the bottom
CAP_Y = 1490                   # subtitles: above the channel name / description overlay
CAP_W = 840                    # clear of the like / comment buttons on the right


def base_spec(out, clean):
    return {"out": out, "clean": clean, "caption_y": CAP_Y, "caption_width": CAP_W,
            "caption_size": 64, "shots": [], "captions": []}


def caps(lines):
    return [{"t0": a, "t1": b, "text": s} for a, b, s in lines]


def series_tag(ink, t0=0.2, t1=1.2, y=150):
    """the «¿Y SI…?» lettering that opens every reel"""
    ink.group(t0, t1)
    ink.text("¿Y si…?", (BW / 2, y), 120, FONT, outline=True, weight=700, width=3)


# ------------------------------------------------------------------ globe

def ortho(lon, lat, lon0, lat0, R, cx, cy):
    lon, lat = np.deg2rad(lon), np.deg2rad(lat)
    lon0, lat0 = np.deg2rad(lon0), np.deg2rad(lat0)
    x = np.cos(lat) * np.sin(lon - lon0)
    y = np.cos(lat0) * np.sin(lat) - np.sin(lat0) * np.cos(lat) * np.cos(lon - lon0)
    vis = np.sin(lat0) * np.sin(lat) + np.cos(lat0) * np.cos(lat) * np.cos(lon - lon0) > 0
    return np.stack([cx + R * x, cy - R * y], -1), vis


# rough coastlines (lon, lat) — enough to read as the Americas at a glance
AMERICAS = [(-125, 49), (-124, 41), (-120.5, 34.5), (-117, 32.5), (-114.5, 30), (-112, 28.5), (-109.5, 23.2),
            (-110.3, 24.5), (-112.2, 27), (-114.5, 31.5), (-113, 31), (-110.5, 27.5), (-108.5, 25),
            (-105.5, 20.5), (-102, 18), (-96, 15.7), (-92.5, 14.5), (-87.5, 13), (-85.5, 10.5),
            (-83.5, 8.5), (-80, 7.5), (-78, 8.2), (-77.3, 4), (-79.8, 1), (-80.5, -2.5), (-81.2, -5.5),
            (-78, -10), (-76, -14.5), (-71.5, -17.5), (-70.3, -18.5), (-70.5, -25), (-71.6, -32),
            (-73.5, -37), (-73.8, -43), (-75.3, -48), (-74, -52), (-70, -54.8), (-67, -55), (-65.5, -54.5),
            (-68.5, -50.5), (-67.5, -46.5), (-65, -42.5), (-62.3, -38.8), (-57.5, -38), (-56.8, -36.3),
            (-53.4, -33.8), (-50.2, -30), (-48.5, -26), (-45, -23.5), (-41, -22), (-39, -17.5),
            (-38.9, -13), (-35, -9), (-35.2, -5.5), (-37.5, -4.6), (-41.5, -2.9), (-44.5, -2.5),
            (-48.5, -1.2), (-50.5, 1.8), (-51.5, 4.5), (-54, 5.8), (-57.5, 6), (-60.5, 8.5),
            (-62, 10.6), (-64.5, 10.2), (-68.3, 10.8), (-71.5, 12.3), (-73.5, 11.3), (-75.5, 10.5),
            (-76.8, 8.6), (-79.5, 9.5), (-81.5, 9), (-83.5, 10.8), (-83.4, 15), (-86, 15.9),
            (-88.3, 15.8), (-88.2, 17.8), (-87.5, 19.5), (-86.8, 21.3), (-88, 21.6), (-90.3, 21.3),
            (-90.5, 19.8), (-91.5, 18.5), (-94.5, 18.2), (-96, 19.3), (-97.4, 21.5), (-97.6, 24),
            (-97.2, 26), (-97.3, 27.8), (-95, 29.3), (-93.5, 29.7), (-91, 29.2), (-89.3, 29),
            (-89.5, 30.3), (-86.5, 30.4), (-84.5, 29.8), (-83, 29), (-82.7, 27.5), (-81.7, 26),
            (-81, 25.2), (-80.4, 25.4), (-80.1, 26.8), (-80.6, 28.5), (-81.4, 30.7), (-80.9, 32.1),
            (-79, 33.5), (-77, 34.6), (-75.6, 35.3), (-76.1, 37), (-75.5, 38.5), (-74.1, 39.8),
            (-73.9, 40.6), (-71.5, 41.4), (-70, 41.7), (-70.8, 42.8), (-70, 43.8), (-67, 44.8),
            (-65.8, 44.6), (-64, 45.4), (-61, 45.3), (-60, 46.2), (-62, 47.5), (-65, 49.2),
            (-60, 50.2), (-56, 51.6), (-56, 53.5), (-60, 55.5), (-62, 57.5), (-64.5, 60.3)]
CUBA = [(-84.9, 21.9), (-82.5, 22.7), (-80.5, 23.1), (-78, 22.3), (-75.5, 20.7), (-74.2, 20.2),
        (-77.5, 19.9), (-77.3, 20.7), (-79.5, 21.6), (-82, 22.1), (-84.9, 21.9)]
HISPANIOLA = [(-74.4, 18.4), (-72.5, 19.9), (-70, 19.7), (-68.4, 18.6), (-70.5, 18.2), (-72.8, 18.1),
              (-74.4, 18.4)]


def globe(ink, cx, cy, R, lon0, lat0, coast_a=1.0, grid_a=0.32, w=2.6):
    """a line-drawn Earth: rim, graticule, coastlines"""
    ink.circle(cx, cy, R, w=w + 0.6, a=1.0)
    for lat in range(-60, 90, 30):
        lo = np.linspace(-180, 180, 181)
        P, vis = ortho(lo, np.full_like(lo, lat), lon0, lat0, R, cx, cy)
        _runs(ink, P, vis, w=1.4, a=grid_a, double=0)
    for lon in range(-180, 180, 30):
        la = np.linspace(-89, 89, 120)
        P, vis = ortho(np.full_like(la, lon), la, lon0, lat0, R, cx, cy)
        _runs(ink, P, vis, w=1.4, a=grid_a, double=0)
    for shape in (AMERICAS, CUBA, HISPANIOLA):
        s = np.array(shape, np.float32)
        P, vis = ortho(s[:, 0], s[:, 1], lon0, lat0, R, cx, cy)
        _runs(ink, P, vis, w=w, a=coast_a, smooth=True)


def _runs(ink, P, vis, **kw):
    idx = np.flatnonzero(np.diff(np.r_[0, vis.astype(int), 0]))
    for a, b in zip(idx[::2], idx[1::2]):
        if b - a >= 2:
            ink.stroke(P[a:b], **kw)


# ------------------------------------------------------------------ small kit

def mountains(ink, y, x0, x1, amp, seed, a=0.8, w=2.4, n=9):
    r = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, n)
    ys = y - amp * (0.35 + 0.65 * r.random(n))
    ys[0] = ys[-1] = y
    ink.stroke(np.stack([xs, ys], 1), a=a, w=w)


def sun(ink, cx, cy, r, rays=16, a=1.0):
    ink.circle(cx, cy, r, w=3.2, a=a)
    ink.circle(cx, cy, r * 0.82, w=1.6, a=a * 0.5, double=0)
    for k in range(rays):
        th = 2 * np.pi * k / rays + 0.1
        r0, r1 = r * 1.18, r * (1.45 if k % 2 else 1.7)
        ink.line((cx + r0 * np.cos(th), cy + r0 * np.sin(th)), (cx + r1 * np.cos(th), cy + r1 * np.sin(th)),
                 w=2.2, a=a * 0.9)


def arrow(ink, p0, p1, head=26, **kw):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    ink.line(p0, p1, **kw)
    d = (p1 - p0) / (np.linalg.norm(p1 - p0) + 1e-6)
    n = np.array([-d[1], d[0]])
    ink.poly([p1 - d * head + n * head * 0.55, p1, p1 - d * head - n * head * 0.55], **kw)


def dashed(ink, P, dash=26, gap=16, **kw):
    P = inkmod.resample(P, 2.0)
    i, on = 0, True
    step_d, step_g = max(2, dash // 2), max(1, gap // 2)
    while i < len(P) - 1:
        j = min(len(P), i + (step_d if on else step_g))
        if on and j - i >= 2:
            ink.stroke(P[i:j], smooth=False, double=0, **kw)
        i, on = j, not on


# ------------------------------------------------------------------ «¿Y si…?» seal: ink + red pen

def red_circle(ink, cx, cy, rx, ry, seed=0, w=4.0, a=1.0):
    """a quick red-pen loop around something: a bit more than one turn, never quite closed"""
    r = np.random.default_rng(seed)
    th = np.linspace(-0.6, 2 * np.pi + 0.5, 90)
    k = 1 + 0.06 * np.sin(th * 2 + r.uniform(0, 6)) + np.linspace(0, 0.1, len(th))
    P = np.stack([cx + rx * k * np.cos(th), cy + ry * k * np.sin(th)], 1)
    ink.stroke(P, w=w, a=a, smooth=False, double=0, wobble=1.5)


def red_underline(ink, x0, x1, y, w=5.0, a=1.0):
    ink.stroke([(x0, y + 4), ((x0 + x1) / 2, y - 2), (x1, y + 3)], w=w, a=a, double=0)


def seal(red, black, t0=0.1, y=130, small=True):
    """the series mark: «¿Y SI…?» in red pen, underlined, GAMIAULA above it in ink"""
    if small:
        black.group(t0, t0 + 0.4)
        black.text("GAMIAULA", (BW / 2, y - 80), 40, FONT, outline=False, weight=700)
    red.group(t0 + 0.1, t0 + 0.8)
    red.text("¿Y SI…?", (BW / 2, y), 118, FONT, outline=False, weight=800)
    red.group(t0 + 0.8, t0 + 1.1)
    red_underline(red, BW / 2 - 230, BW / 2 + 230, y + 70)


def red_x(ink, cx, cy, s=60, w=5.5, a=1.0):
    ink.stroke([(cx - s, cy - s), (cx, cy + 4), (cx + s, cy + s)], w=w, a=a, double=0)
    ink.stroke([(cx + s, cy - s), (cx - 4, cy), (cx - s, cy + s)], w=w, a=a, double=0)


def decision_card(red, black, a_text, b_text, t0=0.6, size=58):
    """the closing card of every reel: you decide, A or B (comments), and the timeline that forks"""
    black.group(t0, t0 + 0.6)
    black.text("TÚ DECIDES", (BW / 2, 330), 96, FONT, outline=False, weight=800)
    for k, (letter, txt) in enumerate((("A", a_text), ("B", b_text))):
        y = 560 + k * 230
        black.group(t0 + 0.6 + 0.5 * k, t0 + 1.2 + 0.5 * k)
        black.poly([(110, y - 85), (970, y - 80), (975, y + 85), (105, y + 80)], closed=True, w=3.0)
        black.text(txt, (BW / 2 + 60, y), size, FONT, outline=False, weight=600)
        red.group(t0 + 0.9 + 0.5 * k, t0 + 1.4 + 0.5 * k)
        red.text(letter, (205, y + 4), 92, FONT, outline=False, weight=800)
        red_circle(red, 205, y + 6, 58, 58, seed=k + 3, w=3.6)
    # the fork: what happened (ink) and what could have happened (red)
    yb = 1100
    black.group(t0 + 2.2, t0 + 2.9)
    black.stroke([(80, yb), (540, yb)], w=3.2, smooth=False)
    black.stroke([(540, yb), (760, yb + 10), (1000, yb + 16)], w=3.2)
    black.text("lo que pasó", (860, yb + 60), 44, FONT, outline=False, weight=600)
    red.group(t0 + 2.6, t0 + 3.3)
    red.stroke([(540, yb), (700, yb - 60), (1000, yb - 150)], w=4.0, double=0)
    red.text("¿y si…?", (850, yb - 175), 54, FONT, outline=False, weight=700)
    red.group(t0 + 2.2, t0 + 2.5)
    red.circle(540, yb, 12, w=4, double=0)
