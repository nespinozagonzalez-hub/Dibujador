"""capsula.py -- paper cut-out explainer reels ("cápsulas de contenido") for teachers.

The art direction comes from the GamiAula scripts: a light-blue background, paper pieces with short shadows,
ink-blue text, coral and petrol green to mark changes, top-down shots of hands, cards and maps. The question is
on screen from the first frame, the voice-over is shown as subtitles of at most two lines (so the presenter can
read them while recording), every concept label stays still for at least two seconds and the source is credited
at the bottom centre. The right edge and the bottom strip are left free for the Reels interface.

An episode is a function that receives a Scene and places sprites, keyframes, subtitles and sounds on it:

    sc = Scene('c01_bloom', header=..., concept=..., number=1, credit=..., duration=44)
    card = sc.add(card_img, 540, 850)
    card.to(5.0, 0.5, y=800)                      # move between keyframes
    sc.say(0, 5, 'Locución del plano')            # subtitles
    sc.sound(0.4, 'tap')                          # paper, pencil, token ... sounds
    sc.render()                                   # -> videos/c01_bloom.mp4 (+ _portada.jpg)
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import engine as E
from engine import back_out, clamp01, ease_inout, ease_out, text_layer
import quiz as Q

W, H, FPS = 1080, 1920, 30
SR = E.SR
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'videos')
BRAND = E.BRAND

C = dict(bg='#cfe8f4', bg_dark='#b9dcee', ink='#1c3557', soft='#4f6687', coral='#ff6b5b', teal='#1f7a7c',
         paper='#fffaf1', cream='#f5ead3', kraft='#ddb985', yellow='#ffd166', sky='#9fd3ec', grey='#c4d1de',
         green='#79c37f', red='#ef5b4c', board='#2e5e52', white='#ffffff')
SKIN = ['#f1c6a3', '#d39b72', '#9c6547', '#f6d5bb', '#b87b57', '#704330']
HAIR = ['#2b2a33', '#5b3a26', '#a3562e', '#d9a441', '#1d1d24', '#7a4b2a']
SHIRT = [C['coral'], C['teal'], C['yellow'], '#7d8fd8', '#8fcb84', '#f39cba', '#f0a35e', '#5aa9d6', '#b08bd9']

EASE = {'lin': lambda u: u, 'inout': ease_inout, 'out': ease_out, 'back': lambda u: back_out(u, 1.6),
        'in': lambda u: u * u}

RISE = 26                              # px a piece rises per unit of `lift`
SAFE_X = (70, 950)                     # keep stage content inside: the right edge holds the Reels buttons
SUB_Y = 1418                           # subtitles centre
CREDIT_Y = 1530                        # source credit centre (above the caption strip)


# ================================================================ hand-drawn look
# The pieces are drawn the way an illustrator inks cut paper: a flat marker / colour-pencil fill that sits a hair
# off its outline, then a navy ink contour that wobbles, swells and thins, and starts and ends with a small
# overlap. Paper grain and pencil streaks run through everything (ideas from lib/sketchbook.py). On screen the
# lines also "boil": Scene.frame redraws them with a slightly different wobble eight times a second.
SKETCH = True                          # False -> the old clean vector pieces
LINE_W = 3.4                           # ink line width, final pixels
FONT_FILE = os.path.join(HERE, 'fonts', 'ShantellSans.ttf')
_WGT = {'black': 800, 'bold': 720, 'semi': 600, 'regular': 470}
_font_cache = {}
_seed = [1]


def font(size, weight='black'):
    """Shantell Sans (OFL), a marker handwriting face that stays readable; weight black / bold / semi / regular"""
    key = (int(size), weight)
    if key not in _font_cache:
        if not os.path.exists(FONT_FILE):
            _font_cache[key] = E.font(size, weight if weight in ('black', 'bold', 'semi') else 'semi')
        else:
            f = ImageFont.truetype(FONT_FILE, int(size))
            f.set_variation_by_axes([_WGT.get(weight, 700), 100 if weight in ('black', 'bold') else 70, 0, 0])
            _font_cache[key] = f
    return _font_cache[key]


def rgba(c, a=255):
    if isinstance(c, str): return E.hexrgb(c) + (a,)
    return tuple(c[:3]) + ((c[3],) if len(c) > 3 else (a,))


def shade_of(c, k=0.8):
    r, g, b, a = rgba(c)
    return (int(r * k), int(g * k), int(b * k), a)


def _next_seed():
    _seed[0] += 1
    return _seed[0] * 7919


def _resample(P, step, closed=False):
    P = np.asarray(P, np.float64)
    if closed: P = np.vstack([P, P[:1]])
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    d = np.r_[0, np.cumsum(seg)]
    if d[-1] < 1e-6: return P[:1]
    n = max(3, int(d[-1] / step) + 1)
    s = np.linspace(0, d[-1], n)
    Q = np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1)
    return Q[:-1] if closed else Q


def _normals(P, closed=False):
    if closed:
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        T = np.gradient(P, axis=0)
    T = T / (np.linalg.norm(T, axis=1, keepdims=True) + 1e-9)
    return np.stack([-T[:, 1], T[:, 0]], 1)


def _noise1(n, sigma, r):
    """smooth 1-D noise of unit std with a correlation length of about sigma samples"""
    sigma = float(np.clip(sigma, 0.5, 400))
    m = int(3 * sigma) + 1
    k = np.exp(-0.5 * (np.arange(-m, m + 1) / sigma) ** 2)
    k /= np.sqrt((k * k).sum())
    return np.convolve(r.standard_normal(n + 2 * m), k, mode='valid')[:n]


def _loop_noise(n, length, r, kmin=2, kmax=7):
    """smooth periodic noise along a closed outline (no jump at the seam), unit-ish std"""
    s = np.arange(n) / max(n, 1)
    out = np.zeros(n)
    hi = max(kmin + 1, min(kmax, int(length / 60) + 3))
    for k in range(kmin, hi + 1):
        out += r.normal(0, 1) / k ** 0.6 * np.sin(2 * np.pi * (k * s + r.random()))
    return out / (out.std() + 1e-9)


def wobble(P, amp, r, closed=False, step=1.5):
    """resample a path and push it sideways by a slow hand wobble plus a little tremor"""
    Q = _resample(P, step, closed)
    if len(Q) < 3 or amp <= 0: return Q
    N = _normals(Q, closed)
    L = len(Q) * step
    if closed:
        off = amp * _loop_noise(len(Q), L, r) + 0.18 * amp * _loop_noise(len(Q), L, r, 9, 18)
    else:
        off = amp * _noise1(len(Q), 30 / step, r) + 0.18 * amp * _noise1(len(Q), 2.5, r)
    return Q + N * off[:, None]


def _quads(d, P, w, fill):
    """fill the ribbon of half-width w/2 along P with quads (no gaps, no even-odd holes)"""
    N = _normals(P)
    L, R = P + N * (w[:, None] / 2), P - N * (w[:, None] / 2)
    for i in range(len(P) - 1):
        d.polygon([tuple(L[i]), tuple(L[i + 1]), tuple(R[i + 1]), tuple(R[i])], fill=fill)


def ink_stroke(d, P, width, colour, ss, r, taper=(0.35, 0.25), wvar=0.16, amp=0.9, closed=False, rec=None):
    """an ink line along P (final px) drawn into ImageDraw d (supersampled by ss): wobble, swell, tapered ends.
    A closed outline is drawn as one loop that starts and ends with a short overlap. rec: the Pad whose reveal map
    learns when the pen passes each pixel of this line"""
    if closed:
        Q = wobble(P, amp, r, closed=True)
        n = len(Q)
        if n < 6: return
        k0 = int(r.integers(n))
        over = int(r.uniform(5, 12) / 1.5)
        idx = (np.arange(n + over) + k0) % n
        Q = Q[idx]
    else:
        Q = wobble(P, amp, r)
        if len(Q) < 2: return
    n = len(Q)
    s = np.arange(n) * 1.5
    Ltot = s[-1] if n > 1 else 1
    tin = np.clip(s / max(10.0, 0.08 * Ltot), 0, 1)
    tout = np.clip((Ltot - s) / max(12.0, 0.1 * Ltot), 0, 1)
    w = width * (taper[0] + (1 - taper[0]) * tin) * (taper[1] + (1 - taper[1]) * tout)
    w = w * (1 + wvar * _noise1(n, 18, r))
    _quads(d, Q * ss, np.maximum(w, 0.4) * ss, colour if isinstance(colour, int) else rgba(colour))
    if rec is not None: rec.record(Q, np.maximum(w, 0.4))


def _rrect_pts(box, rad, step=2.0):
    x0, y0, x1, y1 = box
    rad = max(0.0, min(rad, (x1 - x0) / 2, (y1 - y0) / 2))
    pts = []
    for cx, cy, a0 in ((x1 - rad, y0 + rad, -90), (x1 - rad, y1 - rad, 0), (x0 + rad, y1 - rad, 90),
                       (x0 + rad, y0 + rad, 180)):
        n = max(2, int(math.pi * rad / 2 / step) + 1)
        for a in np.linspace(a0, a0 + 90, n):
            pts.append((cx + rad * math.cos(math.radians(a)), cy + rad * math.sin(math.radians(a))))
    return pts


def _arc_pts(box, a0, a1, step=2.0):
    x0, y0, x1, y1 = box
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    n = max(3, int(math.radians(abs(a1 - a0)) * max(rx, ry) / step) + 1)
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


# ================================================================ paper
_grain_rng = np.random.default_rng(5)


def _streak_tile(n=1024, seed=3):
    """colour-pencil streaks: fine lines along -28 degrees whose pressure drifts slowly"""
    r = np.random.default_rng(seed)
    a = r.normal(0, 1, (n // 40 + 2, n // 2 + 2)).astype(np.float32)
    im = Image.fromarray(a).resize((n * 2, n * 2), Image.BICUBIC).rotate(-28, Image.BICUBIC)
    t = np.asarray(im, np.float32)[n // 2: n // 2 + n, n // 2: n // 2 + n]
    return t / (t.std() + 1e-6)


_STREAK = _streak_tile()


def paper(im, grain=0.05, rim=0.0, streak=0.05):
    """give a flat RGBA shape a drawn-on-paper look: pencil streaks, fibre grain, optionally a darker cut edge"""
    a = np.asarray(im, np.float32).copy()
    h, w = a.shape[:2]
    if h < 2 or w < 2: return im
    small = _grain_rng.normal(0, 1, (max(2, h // 2), max(2, w // 2))).astype(np.float32)
    n = np.asarray(Image.fromarray(small).resize((w, h), Image.BILINEAR), np.float32)
    fine = _grain_rng.normal(0, 1, (h, w)).astype(np.float32)
    g = 1 + grain * (0.7 * n + 0.5 * fine)
    if streak:
        rgb = a[..., :3]
        sat = (rgb.max(-1) - rgb.min(-1)) / 255.0
        streak = streak * (0.3 + 0.7 * np.clip(sat * 2.2, 0, 1))      # pencil shows on colour, not on white
        T = _STREAK
        oy, ox = _grain_rng.integers(0, max(1, T.shape[0] - h)) if h < T.shape[0] else 0, \
            _grain_rng.integers(0, max(1, T.shape[1] - w)) if w < T.shape[1] else 0
        tile = np.tile(T, (h // T.shape[0] + 1, w // T.shape[1] + 1))[oy:oy + h, ox:ox + w]
        g = g * (1 + streak * tile)
    a[..., :3] *= g[..., None]
    if rim:
        al = Image.fromarray(a[..., 3].astype(np.uint8))
        er = np.asarray(al.filter(ImageFilter.MinFilter(5)), np.float32)
        edge = (a[..., 3] - er) / 255.0
        a[..., :3] *= (1 - rim * edge)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


class Pad:
    """a supersampled drawing pad; coordinates are in final pixels. With SKETCH every filled shape gets a marker
    fill set a hair off its line and a wobbly ink outline (ink=False skips the outline, e.g. for eyes)"""

    def __init__(self, w, h, ss=3, ink=None, lw=None, seed=None, sketch=None):
        self.w, self.h, self.ss = int(w), int(h), ss
        self.im = Image.new('RGBA', (self.w * ss, self.h * ss), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.r = np.random.default_rng(_next_seed() if seed is None else seed)
        self.ink = C['ink'] if ink is None else ink
        self.lw = LINE_W if lw is None else lw
        self.sketch = SKETCH if sketch is None else sketch
        self.mis = self.r.normal(0, 0.9, 2)
        self.rv = np.full((self.h, self.w), 1e9, np.float32)    # pen travel when it reaches each ink pixel (1e9: never)
        self.clock = 0.0                                        # pen travel so far, final px

    def record(self, Q, w):
        """note on the reveal map that the pen walks along Q (final px) now: the earliest pass wins"""
        if len(Q) < 2: return
        s = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
        pad = float(w.max()) / 2 + 2.5
        x0, y0 = max(0, int(Q[:, 0].min() - pad)), max(0, int(Q[:, 1].min() - pad))
        x1, y1 = min(self.w, int(Q[:, 0].max() + pad) + 1), min(self.h, int(Q[:, 1].max() + pad) + 1)
        if x1 <= x0 or y1 <= y0: return
        tmp = Image.new('F', (x1 - x0, y1 - y0), 1e9)
        dt = ImageDraw.Draw(tmp)
        R = Q - [x0, y0]
        N = _normals(R)
        L, Rr = R + N * (w[:, None] / 2 + 1.2), R - N * (w[:, None] / 2 + 1.2)
        for i in range(len(R) - 2, -1, -1):                      # backwards: where the line overlaps, first pass wins
            dt.polygon([tuple(L[i]), tuple(L[i + 1]), tuple(Rr[i + 1]), tuple(Rr[i])], fill=float(self.clock + s[i]))
        sub = self.rv[y0:y1, x0:x1]
        np.minimum(sub, np.asarray(tmp, np.float32), out=sub)
        self.clock += s[-1] + 30.0                               # lift the pen, move to the next line

    def cover(self, pts):
        """a colour shape painted over earlier lines hides them: they are no longer drawn"""
        m = Image.new('L', (self.w, self.h), 0)
        ImageDraw.Draw(m).polygon([tuple(q) for q in pts], fill=255)
        self.rv[np.asarray(m) > 127] = 1e9

    def _b(self, box):
        return [v * self.ss for v in box]

    def _sc(self, pts):
        return [(x * self.ss, y * self.ss) for x, y in pts]

    def _inset(self, pts):
        """squeeze a shape that touches the pad's edge so its wobbly line stays inside the pad"""
        P = np.asarray(pts, np.float64).copy()
        m = self.lw / 2 + 2.0
        for ax, lim in ((0, self.w), (1, self.h)):
            lo, hi = P[:, ax].min(), P[:, ax].max()
            a, b = max(lo, m), min(hi, lim - m)
            if (a != lo or b != hi) and hi - lo > 1e-6 and b > a:
                P[:, ax] = a + (P[:, ax] - lo) * (b - a) / (hi - lo)
        return P

    def shape(self, pts, fill, outline=None, width=0, ink=True, wob=0.7):
        """a closed shape from outline points: marker fill (+ hand wobble) then the ink contour"""
        if not self.sketch:
            self.d.polygon(self._sc(pts), fill=rgba(fill) if fill else None,
                           outline=rgba(outline) if outline else None, width=int(width * self.ss) if outline else 0)
            return
        P = self._inset(pts)
        pts = [tuple(q) for q in P]
        span = max(P[:, 0].max() - P[:, 0].min(), P[:, 1].max() - P[:, 1].min())
        if fill:
            Q = wobble(pts, wob, self.r, closed=True) + self.mis * min(1.0, span / 60)
            self.d.polygon([tuple(q) for q in Q * self.ss], fill=rgba(fill))
            if rgba(fill)[3] > 200: self.cover(Q)
        col = outline or (self.ink if (ink and fill and rgba(fill)[3] > 200 and span > 16) else None)
        if col:
            lw = width or self.lw * (0.75 if span < 60 else 1.0)
            ink_stroke(self.d, pts, lw, col, self.ss, self.r, closed=True, amp=0.8, rec=self)

    def rrect(self, box, r, fill, outline=None, width=0, ink=True):
        if not self.sketch:
            self.d.rounded_rectangle(self._b(box), r * self.ss, fill=rgba(fill) if fill else None,
                                     outline=rgba(outline) if outline else None, width=int(width * self.ss))
            return
        self.shape(_rrect_pts(box, r), fill, outline, width, ink)

    def rect(self, box, fill, ink=True):
        self.rrect(box, 2, fill, ink=ink)

    def ellipse(self, box, fill, outline=None, width=0, ink=True):
        if not self.sketch:
            self.d.ellipse(self._b(box), fill=rgba(fill) if fill else None, outline=rgba(outline) if outline else None,
                           width=int(width * self.ss))
            return
        if not fill and outline:                                   # a ring: just a drawn line
            ink_stroke(self.d, _arc_pts(box, 0, 360)[:-1], width, outline, self.ss, self.r, closed=True, amp=0.6, rec=self)
            return
        self.shape(_arc_pts(box, 0, 360)[:-1], fill, outline, width, ink)

    def circle(self, x, y, r, fill, outline=None, width=0, ink=True):
        self.ellipse((x - r, y - r, x + r, y + r), fill, outline, width, ink)

    def chord(self, box, a0, a1, fill, ink=True):
        self.shape(_arc_pts(box, a0, a1), fill, ink=ink)

    def poly(self, pts, fill, outline=None, width=0, ink=True):
        self.shape(list(pts), fill, outline, width, ink, wob=0.5)

    def line(self, pts, fill, width, joint='curve', amp=0.7):
        if not self.sketch:
            self.d.line(self._sc(pts), fill=rgba(fill), width=int(width * self.ss), joint=joint)
            r = width * self.ss / 2
            for x, y in (pts[0], pts[-1]):
                self.d.ellipse((x * self.ss - r, y * self.ss - r, x * self.ss + r, y * self.ss + r), fill=rgba(fill))
            return
        ink_stroke(self.d, pts, width, fill, self.ss, self.r, taper=(0.55, 0.45), wvar=0.12, amp=amp, rec=self)

    def arc(self, box, a0, a1, fill, width):
        if not self.sketch:
            self.d.arc(self._b(box), a0, a1, fill=rgba(fill), width=int(width * self.ss))
            return
        self.line(_arc_pts(box, a0, a1), fill, width, amp=0.5)

    def hatch(self, pts, colour=None, spacing=8.0, angle=-58, frac=0.45, alpha=0.8, width=1.7):
        """pencil hatching inside a shape, strongest at its bottom (a hint of volume)"""
        ss = self.ss
        pts = [tuple(q) for q in self._inset(pts)]
        m = Image.new('L', self.im.size, 0)
        ImageDraw.Draw(m).polygon(self._sc(pts), fill=255)
        lay = Image.new('L', self.im.size, 0)
        dl = ImageDraw.Draw(lay)
        xs, ys = [x for x, _ in pts], [y for _, y in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        a = math.radians(angle)
        dx, dy = math.cos(a), math.sin(a)
        diag = math.hypot(x1 - x0, y1 - y0) / 2 + 10
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        k = int(diag / spacing) + 2
        for i in range(-k, k + 1):
            o = i * spacing + self.r.normal(0, 1.2)
            px, py = cx - dy * o, cy + dx * o
            ink_stroke(dl, [(px - dx * diag, py - dy * diag), (px + dx * diag, py + dy * diag)], width, 255,
                       ss, self.r, taper=(0.6, 0.6), amp=0.5)
        yy = (np.arange(self.im.size[1]) / ss - (y1 - frac * (y1 - y0))) / max(1.0, frac * (y1 - y0))
        g = np.clip(yy, 0, 1)[:, None]
        al = np.asarray(lay, np.float32) * np.asarray(m, np.float32) / 255 * g * alpha
        col = Image.new('RGBA', self.im.size, rgba(colour or C['ink']))
        col.putalpha(Image.fromarray(np.clip(al, 0, 255).astype(np.uint8)))
        self.im.alpha_composite(col)

    def done(self, grain=0.05, rim=0.0, streak=0.05):
        im = self.im.resize((self.w, self.h), Image.LANCZOS)
        im = paper(im, grain, rim, streak) if (grain or rim or streak) else im
        if self.clock > 0:
            im.rev = np.where(self.rv < 1e8, self.rv / self.clock, 9.0).astype(np.float32)
            im.clock = self.clock
        return im


def blit(base, im, x, y):
    """paste for the frame being rendered (no reveal maps)"""
    base.alpha_composite(im, (int(round(x)), int(round(y))))


def _rev_abs(im):
    """an image's reveal map in pen-travel px (9 -> never), or None"""
    rv = getattr(im, 'rev', None)
    if rv is None: return None
    return np.where(rv < 8, rv * im.clock, 9.0e9).astype(np.float64)


def comp(base, im, x, y, first=False):
    """paste im over base; their reveal maps follow (base drawn first, then im on top; first=True draws im first)"""
    X, Y = int(round(x)), int(round(y))
    base.alpha_composite(im, (X, Y))
    rb, ri = getattr(base, 'rev', None), getattr(im, 'rev', None)
    if rb is None and ri is None: return
    cb = base.clock if rb is not None else 0.0
    ci = im.clock if ri is not None else 0.0
    R = _rev_abs(base) if rb is not None else np.full((base.height, base.width), 9.0e9)
    shift_b, shift_i = (ci, 0.0) if first else (0.0, cb)
    R = np.where(R < 9.0e8, R + shift_b, R)
    x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X + im.width, base.width), min(Y + im.height, base.height)
    if x1 > x0 and y1 > y0:
        a = np.asarray(im.getchannel('A'))[y0 - Y:y1 - Y, x0 - X:x1 - X] > 100
        ri_abs = _rev_abs(im)
        sub = (ri_abs[y0 - Y:y1 - Y, x0 - X:x1 - X] + shift_i) if ri_abs is not None else np.full(a.shape, 9.0e9)
        R[y0:y1, x0:x1] = np.where(a, sub, R[y0:y1, x0:x1])
    tot = cb + ci
    if tot <= 0: return
    base.rev = np.where(R < 9.0e8, R / tot, 9.0).astype(np.float32)
    base.clock = tot


def clone(im):
    """a copy that keeps the reveal map"""
    c = im.copy()
    if getattr(im, 'rev', None) is not None:
        c.rev, c.clock = im.rev.copy(), im.clock
    return c


def resized(im, size):
    """resize an image and its reveal map"""
    out = im.resize(size, Image.LANCZOS)
    if getattr(im, 'rev', None) is not None:
        out.rev = np.asarray(Image.fromarray(im.rev, 'F').resize(size, Image.NEAREST), np.float32)
        out.clock = im.clock * size[0] / im.width
    return out


def rotated(im, deg):
    """rotate an image (counter-clockwise degrees, expanded) and its reveal map"""
    out = im.rotate(deg, Image.BICUBIC, expand=True)
    if getattr(im, 'rev', None) is not None:
        out.rev = np.asarray(Image.fromarray(im.rev, 'F').rotate(deg, Image.NEAREST, expand=True, fillcolor=9.0),
                             np.float32)
        out.clock = im.clock
    return out


def write_order(im):
    """handwriting: give a text image a reveal map that walks the skeleton of its letters like a pen
    (Zhang-Suen thinning, de-slanted left-most end first; from the drawing skill, lib/storybook.py)"""
    sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
    from storybook import Storybook
    a = np.asarray(im.getchannel('A'), np.float32) / 255
    T = Storybook._write_order(Storybook, a > 0.5, a > 0.03)
    im.rev = np.where(a > 0.03, T, 9.0).astype(np.float32)
    im.clock = float((a > 0.5).sum()) / 4 + 1
    return im


def drawon(img, split=0.6, sweep=-30.0, seed=5):
    """«se dibuja solo»: fn(p) -> img drawn up to p (0..1). The ink lines appear where and when the pen passed
    (img.rev, see Pad.record), then the colour comes in with back-and-forth marker strokes that leave a slightly
    darker wet front. Without a reveal map only the marker strokes play."""
    a = np.asarray(img)
    alpha = a[..., 3].astype(np.float32)
    rgb = a[..., :3].astype(np.float32)
    rev = getattr(img, 'rev', None)
    h, w = alpha.shape
    ink = (rev < 8) & (alpha > 0) if rev is not None else np.zeros((h, w), bool)
    if not ink.any(): split = 0.0
    fill = (alpha > 0) & ~ink
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    th = math.radians(sweep)
    u = xx * math.cos(th) + yy * math.sin(th)
    v = -xx * math.sin(th) + yy * math.cos(th)
    reg = fill if fill.any() else (alpha > 0)
    if reg.any():
        vmin, vmax = v[reg].min(), v[reg].max()
        umin, umax = u[reg].min(), u[reg].max()
    else:
        vmin, vmax, umin, umax = 0.0, 1.0, 0.0, 1.0
    bw = max(12.0, (vmax - vmin) / 6.0)
    band = np.floor((v - vmin) / bw)
    nb = max(1.0, float(np.floor((vmax - vmin) / bw)) + 1)
    fu = np.clip((u - umin) / max(umax - umin, 1e-3), 0, 1)
    fu = np.where(band % 2 == 0, fu, 1 - fu)
    rng = np.random.default_rng(seed)
    jit = np.asarray(Image.fromarray(rng.random((h // 24 + 2, w // 24 + 2)).astype(np.float32))
                     .resize((w, h), Image.BICUBIC), np.float32)
    frev = np.clip((band + fu * 0.8 + 0.15 * jit) / nb, 0, 1)
    rv = np.where(ink, rev, 0) if rev is not None else np.zeros((h, w), np.float32)

    def fn(p):
        pi = clamp01(p / split) if split > 0 else 1.0
        pf = clamp01((p - split * 0.75) / (1 - split * 0.75)) if split > 0 else clamp01(p)
        mi = np.clip((pi * 1.02 - rv) / 0.02, 0, 1)
        mf = np.clip((pf * 1.03 - frev) / 0.03, 0, 1)
        m = np.where(ink, mi, mf)
        front = np.where(ink, 0, mf * (1 - mf) * 4)[..., None]
        out = np.dstack([rgb * (1 - 0.22 * front), alpha * m])
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
    return fn


def tight(im):
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def text(s, size, colour=None, weight='black'):
    f = font(size, weight)
    l, t, r, b = f.getbbox(s)
    im = Image.new('RGBA', (r - l + 12, b - t + 12), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((6 - l, 6 - t), s, font=f, fill=rgba(colour or C['ink']))
    return tight(im)


def _line_img(s, size, colour, weight):
    """one line of text on a fixed ascent / descent box (lines stack on a common baseline)"""
    f = font(size, weight)
    asc, desc = f.getmetrics()
    l, _, r, _ = f.getbbox(s)
    im = Image.new('RGBA', (max(1, r - l + 8), asc + desc), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 0), s, font=f, fill=rgba(colour or C['ink']))
    return im


def text_lines(s, size, colour, max_w, weight='black', max_lines=3, align='c', lead=1.12, balance=True):
    """wrap s into lines that fit max_w (shrinking if needed) and stack them; returns an RGBA image.
    With balance, two-line text is split where both lines come out closest in width"""
    while True:
        f = font(size, weight)
        words, lines, cur = s.split(), [], ''
        for wd in words:
            tryl = (cur + ' ' + wd).strip()
            if cur and f.getlength(tryl) > max_w:
                lines.append(cur); cur = wd
            else:
                cur = tryl
        lines.append(cur)
        if len(lines) <= max_lines or size < 22: break
        size = int(size * 0.92)
    if balance and len(lines) == 2:
        best = None
        for k in range(1, len(words)):
            a, b = ' '.join(words[:k]), ' '.join(words[k:])
            wa, wb = f.getlength(a), f.getlength(b)
            if max(wa, wb) <= max_w and (best is None or max(wa, wb) < best[0]):
                best = (max(wa, wb), [a, b])
        if best: lines = best[1]
    ims = [_line_img(l, size, colour, weight) for l in lines]
    lh = int(size * lead)
    hh = lh * (len(ims) - 1) + ims[-1].height
    ww = max(i.width for i in ims)
    out = Image.new('RGBA', (ww, hh), (0, 0, 0, 0))
    for k, im in enumerate(ims):
        x = {'c': (ww - im.width) / 2, 'l': 0, 'r': ww - im.width}[align]
        comp(out, im, x, k * lh)
    return tight(out)


def ink_line(pts, colour=None, width=6.0, seed=None, head=0, dash=None):
    """a hand-drawn stroke that can be drawn on: returns (fn(p) -> image of the first p of the line, x0, y0).
    pts are world pixels; with head > 0 an arrow head appears at the end once p = 1; dash=(on, off) px"""
    r = np.random.default_rng(_next_seed() if seed is None else seed)
    P = wobble(pts, 1.0, r)
    pad = width + head + 8
    x0, y0 = P[:, 0].min() - pad, P[:, 1].min() - pad
    w, h = int(P[:, 0].max() - x0 + pad), int(P[:, 1].max() - y0 + pad)
    Q = P - [x0, y0]
    col = colour or C['ink']

    def fn(p):
        p = clamp01(p)
        pd = Pad(w, h, sketch=True, seed=11)
        n = max(2, int(len(Q) * p))
        if p > 0.01:
            m = len(Q[:n])
            s = np.arange(m) * 1.5
            tin = np.clip(s / 10.0, 0, 1)
            tout = np.clip((s[-1] - s) / 14.0, 0, 1) if p >= 0.999 else np.ones(m)
            wv = width * (0.4 + 0.6 * tin) * (0.3 + 0.7 * tout)
            if dash:
                on = (s % (dash[0] + dash[1])) < dash[0]
                k = 0
                while k < m:
                    if not on[k]: k += 1; continue
                    j = k
                    while j < m and on[j]: j += 1
                    if j - k >= 2: _quads(pd.d, Q[k:j] * pd.ss, wv[k:j] * pd.ss, rgba(col))
                    k = j
            else:
                _quads(pd.d, Q[:n] * pd.ss, wv * pd.ss, rgba(col))
        if head and p >= 0.999:
            (ax, ay), (bx, by) = Q[-6], Q[-1]
            ang = math.atan2(by - ay, bx - ax)
            for da in (2.5, -2.5):
                pd.line([(bx + math.cos(ang + da) * head, by + math.sin(ang + da) * head), (bx, by)], col, width * 0.9)
        return pd.done(grain=0.0, streak=0.0)
    return fn, x0 + w / 2, y0 + h / 2


# ================================================================ paper pieces
def card(w, h, label='', fill=None, ink=None, size=46, radius=22, weight='black', sub=None, sub_size=30, edge=None):
    p = Pad(w, h)
    p.rrect((0, 0, w, h), radius, fill or C['paper'], edge, 3 if edge else 0)
    im = p.done()
    if label:
        t = text_lines(label, size, ink or C['ink'], w - 50, weight, max_lines=3)
        if sub:
            st = text_lines(sub, sub_size, C['soft'], w - 50, 'bold', max_lines=2)
            tot = t.height + 10 + st.height
            comp(im, t, (w - t.width) / 2, (h - tot) / 2)
            comp(im, st, (w - st.width) / 2, (h - tot) / 2 + t.height + 10)
        else:
            comp(im, t, (w - t.width) / 2, (h - t.height) / 2)
    return im


def pill(label, fill=None, ink=None, size=34, pad=(30, 14), weight='black'):
    t = text(label, size, ink or C['white'], weight)
    w, h = t.width + 2 * pad[0], t.height + 2 * pad[1]
    p = Pad(w, h)
    p.rrect((0, 0, w, h), h / 2, fill or C['coral'])
    im = p.done(grain=0.03)
    comp(im, t, pad[0], pad[1])
    return im


def bubble(w, h, label='', fill=None, ink=None, size=36, tail='bl', weight='black'):
    """a speech bubble; tail in bl / br / bc / l / r"""
    th = 34
    p = Pad(w + 2 * th, h + 2 * th)
    p.rrect((th, th, th + w, th + h), min(h / 2, 40), fill or C['white'])
    tails = {'bl': [(th + 40, th + h - 4), (th + 90, th + h - 4), (th + 22, th + h + th - 4)],
             'br': [(th + w - 90, th + h - 4), (th + w - 40, th + h - 4), (th + w - 22, th + h + th - 4)],
             'bc': [(th + w / 2 - 26, th + h - 4), (th + w / 2 + 26, th + h - 4), (th + w / 2, th + h + th - 2)],
             'l': [(th + 4, th + h / 2 - 22), (th + 4, th + h / 2 + 22), (4, th + h / 2 + 30)],
             'r': [(th + w - 4, th + h / 2 - 22), (th + w - 4, th + h / 2 + 22), (th + w + th - 4, th + h / 2 + 30)]}
    tl = tails[tail]
    p.poly(tl, fill or C['white'])
    if p.sketch:                                     # hide the seam between body and tail with a fill patch
        (ax, ay), (bx, by), (cx, cy) = tl
        mx, my = (ax + bx) / 2, (ay + by) / 2
        ux, uy = mx - cx, my - cy
        k = math.hypot(ux, uy) or 1
        ux, uy = ux / k * 12, uy / k * 12
        p.poly([(ax + 0.14 * (bx - ax) + ux, ay + 0.14 * (by - ay) + uy),
                (ax + 0.86 * (bx - ax) + ux, ay + 0.86 * (by - ay) + uy),
                (mx + 0.4 * (cx - mx), my + 0.4 * (cy - my))], fill or C['white'], ink=False)
    im = p.done()
    if label:
        t = text_lines(label, size, ink or C['ink'], w - 36, weight, max_lines=2)
        comp(im, t, th + (w - t.width) / 2, th + (h - t.height) / 2)
    return im


def avatar_front(k=0, size=1.0, look=(0, 0), mouth='smile', arms=False):
    """a paper puppet seen from the front: shirt, neck, head, hair, dot eyes. k picks the colours"""
    w, h = int(230 * size), int(300 * size)
    s = size
    skin, hair, shirt = SKIN[k % len(SKIN)], HAIR[(k * 2 + 1) % len(HAIR)], SHIRT[k % len(SHIRT)]
    p = Pad(w, h)
    cx = w / 2
    p.rrect((cx - 100 * s, 190 * s, cx + 100 * s, 330 * s), 70 * s, shirt)            # body
    p.rrect((cx - 22 * s, 160 * s, cx + 22 * s, 205 * s), 10 * s, skin)               # neck
    hy = 105 * s
    style = k % 4
    if style == 1:                                                                       # long hair behind
        p.rrect((cx - 78 * s, hy - 70 * s, cx + 78 * s, hy + 92 * s), 60 * s, hair)
    p.circle(cx, hy, 70 * s, skin)
    if style == 0:
        p.chord((cx - 74 * s, hy - 76 * s, cx + 74 * s, hy + 40 * s), 180, 360, hair)
    elif style == 1:
        p.chord((cx - 74 * s, hy - 78 * s, cx + 74 * s, hy + 30 * s), 170, 370, hair)
    elif style == 2:
        p.chord((cx - 72 * s, hy - 74 * s, cx + 72 * s, hy + 26 * s), 180, 360, hair)
        p.circle(cx, hy - 82 * s, 30 * s, hair)                                          # bun
    else:
        for j in range(7):                                                               # curls
            a = math.pi * (1.05 + 0.9 * j / 6)
            p.circle(cx + 60 * s * math.cos(a), hy + 52 * s * math.sin(a) - 8 * s, 26 * s, hair)
    ex, ey = look[0] * 6 * s, look[1] * 6 * s
    for sx in (-1, 1):
        p.circle(cx + sx * 25 * s + ex, hy + 8 * s + ey, 7.5 * s, C['ink'], ink=False)
        p.circle(cx + sx * 42 * s, hy + 34 * s, 11 * s, (255, 140, 120, 90), ink=False)
    if mouth == 'smile':
        p.arc((cx - 20 * s, hy + 18 * s, cx + 20 * s, hy + 46 * s), 20, 160, C['ink'], 4.5 * s)
    elif mouth == 'o':
        p.circle(cx, hy + 40 * s, 8 * s, C['ink'], ink=False)
    else:
        p.line([(cx - 14 * s, hy + 40 * s), (cx + 14 * s, hy + 40 * s)], C['ink'], 4.5 * s)
    return p.done()


def avatar_top(k=0, size=1.0):
    """a seated person seen from above (facing up): shoulders and a head with hair"""
    s = size
    w, h = int(130 * s), int(110 * s)
    hair, shirt = HAIR[(k * 2 + 1) % len(HAIR)], SHIRT[k % len(SHIRT)]
    p = Pad(w, h)
    p.ellipse((5 * s, 38 * s, w - 5 * s, h - 6 * s), shirt)
    p.circle(w / 2, 50 * s, 34 * s, SKIN[k % len(SKIN)])
    if k % 3 == 0:
        p.circle(w / 2, 53 * s, 36 * s, hair)
    else:
        p.chord((w / 2 - 36 * s, 14 * s, w / 2 + 36 * s, 92 * s), 0, 330, hair)
    return p.done()


NICO = dict(skin='#f1c6a3', hair='#2b2a33', shirt='#4f86c6', pants='#33415c', shoe='#2b2a33', frame='#1d1d24',
            mouth='#7a2f3a', tongue='#f08a8a')
NICO_POSES = ('rest', 'open', 'point', 'down')     # arms: by his sides, open (presenting), up, down to the side


def _capsule(p0, p1, r):
    """outline points of a rounded bar from p0 to p1 (an arm, a finger)"""
    (x0, y0), (x1, y1) = p0, p1
    ang = math.atan2(y1 - y0, x1 - x0)
    pts = [(x1 + r * math.cos(ang + math.radians(k)), y1 + r * math.sin(ang + math.radians(k))) for k in np.linspace(-90, 90, 14)]
    pts += [(x0 + r * math.cos(ang + math.radians(k)), y0 + r * math.sin(ang + math.radians(k))) for k in np.linspace(90, 270, 14)]
    return pts


def _nico_body(pose, s, lw, seed):
    N = NICO
    w, h = int(560 * s), int(880 * s)
    p = Pad(w, h, lw=lw, seed=seed)
    cx = w / 2
    for sx in (-1, 1):                                                              # legs and shoes
        p.rrect((cx + sx * 14 * s - (58 * s if sx < 0 else 0), 700 * s, cx + sx * 14 * s + (58 * s if sx > 0 else 0), 840 * s), 24 * s, N['pants'])
    for sx in (-1, 1):
        p.ellipse((cx + sx * 52 * s - 46 * s, 818 * s, cx + sx * 52 * s + 46 * s, 866 * s), N['shoe'])
    p.rrect((cx - 28 * s, 396 * s, cx + 28 * s, 480 * s), 12 * s, N['skin'])          # neck
    p.rrect((cx - 120 * s, 452 * s, cx + 120 * s, 730 * s), 74 * s, N['shirt'])       # shirt
    p.poly([(cx - 36 * s, 456 * s), (cx + 36 * s, 456 * s), (cx, 512 * s)], N['skin'])  # open collar
    arms = {'rest': ((-140, 690), (140, 690)), 'open': ((-218, 575), (218, 575)),
            'point': ((-140, 690), (196, 318)), 'down': ((-140, 690), (226, 700))}[pose]
    for sx, (hx, hy) in zip((-1, 1), arms):
        sh, hd = (cx + sx * 96 * s, 500 * s), (cx + hx * s, hy * s)
        p.shape(_capsule(sh, hd, 30 * s), N['shirt'])
        p.circle(hd[0], hd[1], 31 * s, N['skin'])
        if (pose == 'point' and sx > 0) or (pose == 'down' and sx > 0):          # the pointing finger
            ang = math.atan2(hd[1] - sh[1], hd[0] - sh[0])
            tip = (hd[0] + math.cos(ang) * 50 * s, hd[1] + math.sin(ang) * 50 * s)
            p.shape(_capsule(hd, tip, 11 * s), N['skin'])
    return p.done(grain=0.04)


def _nico_head(mouth, blink, s, lw, seed):
    N = NICO
    w, h = int(560 * s), int(480 * s)
    p = Pad(w, h, lw=lw, seed=seed)
    cx = w / 2
    for sx in (-1, 1): p.circle(cx + sx * 148 * s, 270 * s, 30 * s, N['skin'])        # ears
    p.ellipse((cx - 166 * s, 66 * s, cx + 166 * s, 300 * s), N['hair'])                # hair behind
    p.circle(cx, 252 * s, 150 * s, N['skin'])                                         # face
    p.chord((cx - 156 * s, 92 * s, cx + 156 * s, 300 * s), 180, 360, N['hair'])       # fringe
    for j in range(9):                                                                # dark curls
        a = math.pi * (1.0 + j / 8)
        p.circle(cx + 150 * s * math.cos(a), 190 * s + 118 * s * math.sin(a), (40 - 4 * (j % 2)) * s, N['hair'])
    for sx in (-1, 1):                                                                # brows
        p.line([(cx + sx * 96 * s, 212 * s), (cx + sx * 34 * s, 204 * s)], N['hair'], 10 * s)
    p.r = np.random.default_rng(seed + 1)
    for sx in (-1, 1):                                                                # eyes
        ex = cx + sx * 62 * s
        if blink:
            p.arc((ex - 20 * s, 252 * s, ex + 20 * s, 284 * s), 20, 160, C['ink'], 6.5 * s)
        else:
            p.circle(ex, 270 * s, 12.5 * s, C['ink'], ink=False)
            p.circle(ex + 4 * s, 265 * s, 4 * s, C['white'], ink=False)
    p.r = np.random.default_rng(seed + 2)
    for sx in (-1, 1):                                                                # black glasses
        ex = cx + sx * 62 * s
        p.ellipse((ex - 50 * s, 224 * s, ex + 50 * s, 310 * s), None, N['frame'], 8 * s)
        p.line([(cx + sx * 112 * s, 258 * s), (cx + sx * 150 * s, 250 * s)], N['frame'], 7 * s)
    p.line([(cx - 13 * s, 262 * s), (cx + 13 * s, 260 * s)], N['frame'], 7 * s)
    p.line([(cx + 2 * s, 296 * s), (cx - 9 * s, 320 * s), (cx + 7 * s, 324 * s)], shade_of(N['skin'], 0.62), 5 * s)
    for sx in (-1, 1): p.circle(cx + sx * 104 * s, 330 * s, 22 * s, (255, 140, 120, 90), ink=False)
    p.r = np.random.default_rng(seed + 3)
    if mouth == 'smile':
        p.arc((cx - 40 * s, 318 * s, cx + 40 * s, 370 * s), 20, 160, C['ink'], 7 * s)
    elif mouth == 'o':
        p.ellipse((cx - 18 * s, 336 * s, cx + 18 * s, 376 * s), N['mouth'])
    else:
        p.chord((cx - 44 * s, 304 * s, cx + 44 * s, 392 * s), 0, 180, N['mouth'])
        p.ellipse((cx - 22 * s, 356 * s, cx + 22 * s, 386 * s), N['tongue'], ink=False)
    return p.done(grain=0.04)


def nico(s=1.0, poses=NICO_POSES, seed=900):
    """Profe Nico, a paper puppet seen from the front: dark curls, black glasses, blue shirt. Returns the faces
    of a Sprite, indexed pose * 6 + mouth * 2 + blink (mouth: 0 smile, 1 o, 2 open). The head is drawn first."""
    lw = max(LINE_W, 6.2 * s)
    heads = {(m, b): _nico_head(m, b, s, lw, seed + 10) for m in ('smile', 'o', 'open') for b in (0, 1)}
    faces = []
    for k, pose in enumerate(poses):
        body = _nico_body(pose, s, lw, seed + 20 + k)
        for m in ('smile', 'o', 'open'):
            for b in (0, 1):
                f = clone(body)
                comp(f, heads[(m, b)], 0, 0, first=True)
                faces.append(f)
    return faces


def hand_label(word, task=None, colour=None, size=96, task_size=46):
    """a word written by hand (it writes itself, letter by letter), and an optional smaller line under it"""
    a = write_order(text(word, size, colour or C['coral'], 'black'))
    b = write_order(text(task, task_size, C['ink'], 'bold')) if task else None
    w = max(a.width, b.width if b else 0) + 24
    h = a.height + (b.height + 10 if b else 0) + 12
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    comp(im, a, (w - a.width) / 2, 4)
    if b: comp(im, b, (w - b.width) / 2, a.height + 14)
    return im


def cross_mark(size=80, colour=None):
    p = Pad(size, size)
    p.circle(size / 2, size / 2, size / 2 - 2, colour or C['red'])
    p.line([(size * 0.32, size * 0.32), (size * 0.68, size * 0.68)], C['white'], size * 0.11)
    p.line([(size * 0.68, size * 0.32), (size * 0.32, size * 0.68)], C['white'], size * 0.11)
    return p.done()


def hand(size=1.0, k=0, sleeve=None):
    """a paper hand seen from above, fingers up, with a sleeve below"""
    s = size
    w, h = int(170 * s), int(300 * s)
    skin = SKIN[k % len(SKIN)]
    p = Pad(w, h)
    p.rrect((30 * s, 170 * s, 140 * s, 300 * s), 26 * s, sleeve or C['teal'])
    p.rrect((34 * s, 76 * s, 136 * s, 196 * s), 46 * s, skin)
    for j, (x, top) in enumerate(((44, 14), (70, 4), (96, 8), (120, 26))):
        p.rrect(((x - 11) * s, top * s, (x + 11) * s, 110 * s), 11 * s, skin)
    p.rrect((0 * s, 110 * s, 64 * s, 140 * s), 15 * s, skin)
    return p.done()


def token(colour, r=34):
    p = Pad(2 * r + 4, 2 * r + 4)
    p.circle(r + 2, r + 2, r, colour)
    p.circle(r + 2, r + 2, r * 0.62, None, (255, 255, 255, 120), 4)
    return p.done()


def check_mark(size=80, colour=None):
    p = Pad(size, size)
    p.circle(size / 2, size / 2, size / 2 - 2, colour or C['green'])
    p.line([(size * 0.28, size * 0.52), (size * 0.44, size * 0.68), (size * 0.73, size * 0.34)], C['white'], size * 0.11)
    return p.done()


def arrow_img(pts, colour, width=10, head=26, dashed=False):
    """a paper arrow along pts (list of (x, y) relative to a box that starts at 0,0)"""
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    pad = head + width
    w, h = int(max(xs) + pad), int(max(ys) + pad)
    p = Pad(w, h)
    if dashed:
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 26))
            for j in range(n):
                if j % 2 == 0:
                    a, b = j / n, (j + 1) / n
                    p.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], colour, width)
    else:
        p.line(pts, colour, width)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    ang = math.atan2(y1 - y0, x1 - x0)
    tip = (x1 + math.cos(ang) * head * 0.5, y1 + math.sin(ang) * head * 0.5)
    l = (x1 + math.cos(ang + 2.5) * head, y1 + math.sin(ang + 2.5) * head)
    r = (x1 + math.cos(ang - 2.5) * head, y1 + math.sin(ang - 2.5) * head)
    p.poly([tip, l, r], colour, ink=False)
    return p.done(grain=0.02)


def emoji(ch, size):
    return Q.emoji_run(ch, size)


# ================================================================ sprites
class Sprite:
    """an image (or several faces, or a function of a progress value) with keyframed properties.
    x, y: centre in world pixels; s: scale; r: rotation (degrees, clockwise); a: opacity;
    flip: 0 -> 1 turns the card over (face 0 -> face 1); lift: 0 -> 1 raises it (longer, softer shadow);
    p: a free progress value for drawn-on-the-fly sprites (fn(p) -> image)"""

    def __init__(self, img, x, y, z=0, s=1.0, r=0.0, a=1.0, cam=True, shadow=True, t_in=None, t_out=None, fn=None,
                 steps=60):
        self.faces = img if isinstance(img, list) else [img]
        self.fn, self.steps, self._fcache = fn, steps, {}
        self.base = dict(x=x, y=y, s=s, r=r, a=a, flip=0.0, lift=0.0, p=0.0, face=0.0, sx=1.0, pose=0.0)
        self.drawing, self._dfn = None, {}       # (t0, dur, split): the piece draws itself on the paper
        self.face_fn = None                      # t -> face index (a talking, blinking character)
        self.tracks, self.arcs = {}, []
        self.z, self.cam, self.shadow, self.t_in, self.t_out = z, cam, shadow, t_in, t_out
        self._shadow = {}

    def to(self, t, dur=0.45, ease='inout', arc=0.0, **kv):
        for k, v in kv.items():
            self.tracks.setdefault(k, []).append((t, t + max(dur, 1e-4), v, EASE[ease]))
            self.tracks[k].sort(key=lambda e: e[0])
        if arc: self.arcs.append((t, t + dur, arc))
        return self

    def at(self, t, **kv):
        return self.to(t, 0.0001, 'lin', **kv)

    def pop(self, t, dur=0.4, s=1.0):
        """appear with a little bounce at t"""
        if self.t_in is None or self.t_in > t: self.t_in = t
        self.base['s'] = 0.0 if not self.tracks.get('s') else self.base['s']
        self.at(t, s=0.0)
        self.to(t, dur, 'back', s=s)
        return self

    def drop(self, t, dur=0.35):
        """placed on the table from slightly above: lifted and bigger -> down"""
        if self.t_in is None or self.t_in > t: self.t_in = t
        self.at(t, lift=1.0, a=0.0)
        self.to(t, dur * 0.4, 'out', a=1.0)
        self.to(t, dur, 'out', lift=0.0)
        return self

    def fade(self, t, dur=0.3, a=0.0):
        return self.to(t, dur, 'inout', a=a)

    def val(self, k, t):
        v = self.base[k]
        for t0, t1, v1, e in self.tracks.get(k, ()):
            if t >= t1:
                v = v1
            elif t > t0:
                v = v + (v1 - v) * e((t - t0) / (t1 - t0))
                break
            else:
                break
        return v

    def visible(self, t):
        return (self.t_in is None or t >= self.t_in) and (self.t_out is None or t < self.t_out)

    def draw(self, t, dur=0.8, split=0.6):
        """the piece draws itself from t: ink lines first (split of the time), then the marker colour"""
        if self.t_in is None or self.t_in > t: self.t_in = t
        self.drawing = (t, dur, split)
        return self

    def drawn(self, t):
        if self.drawing is None: return 1.0
        t0, dur, _ = self.drawing
        return clamp01((t - t0) / dur)

    def image(self, t):
        if self.fn is not None:
            q = round(clamp01(self.val('p', t)) * self.steps)
            if q not in self._fcache: self._fcache[q] = self.fn(q / self.steps)
            return self._fcache[q], q
        if self.face_fn is not None:
            idx = self.face_fn(t)
        else:
            flip = self.val('flip', t)
            idx = int(self.val('face', t) + 0.5) + (1 if (flip % 2) >= 0.5 else 0)
        idx = min(idx, len(self.faces) - 1)
        img = self.faces[idx]
        if self.drawing is not None:
            t0, dur, split = self.drawing
            if t < t0 + dur:
                steps = max(8, int(round(dur * FPS)))
                q = round(clamp01((t - t0) / dur) * steps)
                key = ('d', idx, q)
                if key not in self._fcache:
                    if idx not in self._dfn: self._dfn[idx] = drawon(img, split)
                    self._fcache[key] = self._dfn[idx](q / steps)
                return self._fcache[key], key
        return img, idx

    def shadow_of(self, im, key):
        if key not in self._shadow:
            pad = 18
            a = Image.new('L', (im.width + 2 * pad, im.height + 2 * pad), 0)
            a.paste(im.getchannel('A'), (pad, pad))
            a = a.filter(ImageFilter.GaussianBlur(6))
            sh = Image.new('RGBA', a.size, rgba(C['ink'], 0))
            sh.putalpha(a.point(lambda v: int(v * 0.30)))
            self._shadow[key] = (sh, pad)
        return self._shadow[key]


class Camera:
    def __init__(self):
        self.sp = Sprite(None, 540, 960)
        self.sp.base['s'] = 1.0

    def to(self, t, dur=0.8, ease='inout', x=None, y=None, zoom=None):
        kv = {}
        if x is not None: kv['x'] = x
        if y is not None: kv['y'] = y
        if zoom is not None: kv['s'] = zoom
        self.sp.to(t, dur, ease, **kv)

    def at(self, t, **kw):
        self.to(t, 0.0001, 'lin', **kw)

    def get(self, t):
        return self.sp.val('x', t), self.sp.val('y', t), self.sp.val('s', t)


# ================================================================ sounds
_srng = np.random.default_rng(21)


def _bp(x, lo, hi):
    """band-pass by FFT mask"""
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X = np.fft.rfft(x)
    m = ((f >= lo) & (f <= hi)).astype(float)
    return np.fft.irfft(X * m, n)


def _norm(x, peak=1.0):
    return x / (np.max(np.abs(x)) + 1e-9) * peak


def sfx(kind):
    n = lambda d: int(d * SR)
    t = lambda d: np.arange(n(d)) / SR
    if kind == 'tap':                                        # soft cardboard knock
        s = E._tone([150, 230], 0.2, 0.002, 0.05, [1, 0.4]) + _bp(_srng.normal(0, 1, n(0.2)), 300, 2500) * E._env(n(0.2), 0.001, 0.012) * 0.5
        return _norm(s, 0.9)
    if kind == 'paper':                                      # short paper rustle
        d = 0.32
        x = _bp(_srng.normal(0, 1, n(d)), 1800, 7000)
        env = np.sin(np.pi * np.clip(t(d) / d, 0, 1)) ** 1.5 * (0.7 + 0.3 * _srng.random(n(d)))
        return _norm(x * env, 0.55)
    if kind == 'pencil':                                     # pencil on paper
        d = 0.8
        x = _bp(_srng.normal(0, 1, n(d)), 2500, 8000)
        mod = (0.55 + 0.45 * np.sin(2 * np.pi * 11 * t(d) + 2 * np.sin(2 * np.pi * 3 * t(d)))) ** 2
        env = np.minimum(1, t(d) / 0.05) * np.minimum(1, (d - t(d)) / 0.12)
        return _norm(x * mod * env, 0.45)
    if kind == 'token':                                      # a wooden token set down
        s = E._tone([820, 820 * 2.6], 0.12, 0.001, 0.025, [1, 0.3]) + _bp(_srng.normal(0, 1, n(0.12)), 600, 4000) * E._env(n(0.12), 0.0005, 0.006) * 0.4
        return _norm(s, 0.8)
    if kind == 'block':                                      # a paper block landing
        s = E._tone([300, 470], 0.16, 0.002, 0.035, [1, 0.5]) + _bp(_srng.normal(0, 1, n(0.16)), 500, 3000) * E._env(n(0.16), 0.001, 0.01) * 0.5
        return _norm(s, 0.85)
    if kind == 'slide':                                      # a paper desk sliding
        d = 0.45
        x = _bp(_srng.normal(0, 1, n(d)), 250, 2200)
        env = np.sin(np.pi * np.clip(t(d) / d, 0, 1)) ** 2
        return _norm(x * env, 0.5)
    if kind == 'bell':                                       # a soft hand bell
        s = sum(a * np.sin(2 * np.pi * f * t(1.4)) * np.exp(-t(1.4) / dcy) for f, a, dcy in
                ((1318.5, 1, 0.7), (2637, 0.35, 0.35), (3950, 0.15, 0.2)))
        return _norm(s * np.minimum(1, t(1.4) / 0.003), 0.5)
    if kind == 'pulse':                                      # soft pulse when an icon appears
        s = E._tone([330, 495], 0.45, 0.04, 0.18, [1, 0.25])
        return _norm(s, 0.45)
    if kind == 'snap':                                       # a dry tap (freeze)
        return _norm(E._tick(True, _srng), 0.8)
    if kind == 'coin':
        s = sum(a * np.sin(2 * np.pi * f * t(0.7)) * np.exp(-t(0.7) / dcy) for f, a, dcy in
                ((2093, 1, 0.25), (3136, 0.6, 0.18), (4699, 0.3, 0.1)))
        return _norm(s, 0.5)
    if kind == 'rewind':                                     # tape rewind: a fast warble down
        d = 1.2
        x = _bp(_srng.normal(0, 1, n(d)), 400, 5000)
        f = 18 + 30 * (1 - t(d) / d)
        mod = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)
        env = np.minimum(1, t(d) / 0.08) * np.minimum(1, (d - t(d)) / 0.2)
        return _norm(x * mod * env, 0.45)
    if kind == 'reveal':                                     # two soft notes
        a = E._tone([659.25, 1318.5], 0.9, 0.004, 0.35, [1, 0.2])
        b = E._tone([987.77, 1975.5], 0.9, 0.004, 0.4, [1, 0.2])
        out = np.zeros(n(1.2))
        out[:len(a)] += a
        out[n(0.12):n(0.12) + len(b)] += b
        return _norm(out, 0.5)
    if kind == 'pop':
        return _norm(E._tone([620, 1240], 0.14, 0.002, 0.05), 0.5)
    if kind == 'whoosh':                                     # air rushing past, rising (0.32 s)
        d = 0.32
        x = _srng.normal(0, 1, n(d))
        lo = _bp(x, 300, 1500); hi = _bp(x, 1500, 7000)
        u = t(d) / d
        env = np.sin(np.pi * np.clip(u, 0, 1) ** 0.7) ** 2
        return _norm((lo * (1 - u) + hi * u) * env, 0.6)
    if kind == 'thump':                                      # a cardboard model landing hard: body + slap
        d = 0.38
        f = 92 * np.exp(-t(d) / 0.09) + 48
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t(d) / 0.11)
        slap = _bp(_srng.normal(0, 1, n(d)), 700, 4500) * E._env(n(d), 0.0008, 0.018)
        return _norm(body + 0.55 * slap, 0.95)
    if kind == 'scribble':                                   # a quick pencil underline (0.4 s)
        d = 0.4
        x = _bp(_srng.normal(0, 1, n(d)), 2800, 9000)
        mod = (0.5 + 0.5 * np.sin(2 * np.pi * 16 * t(d))) ** 2
        env = np.minimum(1, t(d) / 0.03) * np.minimum(1, (d - t(d)) / 0.1)
        return _norm(x * mod * env, 0.4)
    if kind == 'stamp':                                      # a rubber stamp on paper
        s = E._tone([180, 360], 0.18, 0.001, 0.05, [1, 0.3]) + _bp(_srng.normal(0, 1, n(0.18)), 400, 3000) * E._env(n(0.18), 0.0005, 0.03)
        return _norm(s, 0.85)
    if kind == 'boing':                                      # a speech bubble bumping into a head
        d = 0.5
        f = 300 + 150 * np.sin(2 * np.pi * 8 * t(d)) * np.exp(-t(d) / 0.16)
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-t(d) / 0.2) * np.minimum(1, t(d) / 0.004)
        return _norm(s, 0.55)
    if kind == 'womp':                                       # a comic «not so much»: two sad notes
        out = np.zeros(n(0.95))
        for t0, f0, f1, d in ((0.0, 233.1, 233.1, 0.26), (0.3, 220.0, 196.0, 0.62)):
            tt = t(d)
            f = f0 + (f1 - f0) * np.clip(tt / d, 0, 1) ** 2 + 3 * np.sin(2 * np.pi * 6 * tt) * (tt > 0.2)
            ph = 2 * np.pi * np.cumsum(f) / SR
            s = sum(a * np.sin(k * ph) for k, a in enumerate((1, 0.6, 0.4, 0.25, 0.15), 1))
            s *= np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.12)
            out[n(t0):n(t0) + len(s)] += s
        return _norm(out, 0.5)
    if kind == 'ding':                                       # a small bell: right
        return _norm(E._tone([1318.5, 2637.0, 3951.0], 0.7, 0.002, 0.28, [1, 0.3, 0.1]), 0.45)
    if kind == 'motif':                                      # the GamiAula motif on a glockenspiel (F major)
        out = np.zeros(n(1.9))
        for t0, f in ((0.0, 698.46), (0.17, 880.0), (0.34, 1046.5), (0.51, 880.0), (0.76, 1396.9)):
            tt = t(1.1)
            s = sum(a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt / dc) for k, a, dc in
                    ((1, 1, 0.55), (2.76, 0.3, 0.18), (5.4, 0.1, 0.07)))
            s *= np.minimum(1, tt / 0.002)
            out[n(t0):n(t0) + len(s)] += s
        return _norm(out, 0.5)
    raise KeyError(kind)


# ================================================================ music and level
TARGET_LUFS = -15.0                    # Reels / TikTok land around -14; keep a dB of room for the encoder


def calm_bed(n, bpm=84, seed=4):
    """a quiet, original bed for a voice-over: a soft pad, a felt-piano arpeggio with rests and a round bass,
    Fmaj7 - Am7 - Dm7 - G6, mid frequencies kept clear for the voice"""
    r = np.random.default_rng(seed)
    out = np.zeros(n)
    beat = 60 / bpm
    bar = 4 * beat
    mid = lambda f: 440 * 2 ** ((f - 69) / 12)
    chords = [(53, 57, 60, 64), (57, 60, 64, 67), (50, 53, 57, 60), (55, 59, 62, 64)]
    bass = [41, 45, 38, 43]
    patt = [0, 2, 1, 3, None, 2, 1, None]
    k = 0
    while k * bar < n / SR:
        ch = chords[k % 4]
        i0 = int(k * bar * SR)
        L = int(bar * SR)
        t = np.arange(L) / SR
        pad = sum(np.sin(2 * np.pi * mid(m) * (1 + d) * t + r.random() * 6) for m in ch for d in (-0.0015, 0.0015))
        penv = np.minimum(1, t / 0.6) * np.minimum(1, (bar - t) / 0.5)
        seg = 0.018 * pad * penv
        for j, note in enumerate(patt):
            if note is None: continue
            tj = j * beat / 2
            f = mid(ch[note] + 12)
            m = int(1.1 * SR)
            tt = np.arange(m) / SR
            pl = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt / 0.42) * np.minimum(1, tt / 0.006)
            a = int(tj * SR)
            b = min(L, a + m)
            seg[a:b] += 0.05 * (0.85 + 0.3 * r.random()) * pl[:b - a]
        for j in (0, 2):
            f = mid(bass[k % 4])
            m = int(1.2 * beat * SR)
            tt = np.arange(m) / SR
            bs = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.5) * np.minimum(1, tt / 0.01)
            a = int(j * beat * SR)
            b = min(L, a + m)
            seg[a:b] += 0.07 * bs[:b - a]
        b = min(n, i0 + L)
        out[i0:b] += seg[:b - i0]
        k += 1
    return out


def lufs(x):
    """integrated loudness (EBU R128, as ffmpeg measures it) of a mono float signal at SR"""
    import re
    tmp = os.path.join(OUT, f'_lufs_{os.getpid()}.wav')     # one per process: renders can run side by side
    os.makedirs(OUT, exist_ok=True)
    Q.write_wav(tmp, np.clip(x, -1, 1))
    res = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-af', 'ebur128', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    os.remove(tmp)
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', res)
    return float(m[-1]) if m else -23.0


def soft_limit(x, ceiling=0.84, win=0.008):
    """a look-ahead peak limiter: the gain each peak needs is spread over ~8 ms around it (min, then average),
    so the waveform is turned down smoothly instead of being bent (bending adds overs between samples)"""
    from numpy.lib.stride_tricks import sliding_window_view
    w = max(3, int(win * SR)) | 1
    n = len(x)                                      # true peak: look at the waveform between samples (4x)
    X = np.fft.rfft(x)
    Y = np.zeros(2 * n + 1, complex)
    Y[:len(X)] = X
    up = np.abs(np.fft.irfft(Y, 4 * n) * 4).reshape(n, 4).max(axis=1)
    need = np.minimum(1.0, ceiling / np.maximum(np.maximum(np.abs(x), up), 1e-9))
    pad = np.pad(need, (w // 2, w // 2), constant_values=1.0)
    g = sliding_window_view(pad, w).min(axis=1)
    g = np.convolve(np.pad(g, (w // 2, w // 2), mode='edge'), np.ones(w) / w, mode='valid')
    return np.clip(x * g, -ceiling, ceiling)


_sfx_cache = {}


# ================================================================ the scene
class Scene:
    def __init__(self, name, header, concept, number, credit, duration, cover=None, cover_t=None):
        self.name, self.header, self.concept, self.number, self.credit = name, header, concept, number, credit
        self.T = duration
        self.cover_text, self.cover_t = cover, cover_t
        self.sprites, self.subs, self.sounds, self.duck = [], [], [], []
        self.screens, self.vo, self._vidx = [], [], 0
        self.boil = 1.0                                   # px of line boil (0 = still lines)
        self._boil_maps = None
        self.cam = Camera()
        self.credit_t = duration - 9
        self.bg = self.paint_bg()
        self.head = self.paint_header()
        self.credit_img = self.paint_credit()
        self._sub_cache = {}

    # ---------------------------------------------------------------- building
    def add(self, img, x=0, y=0, z=0, **kw):
        sp = img if isinstance(img, Sprite) else Sprite(img, x, y, z, **kw)
        self.sprites.append(sp)
        return sp

    def label(self, t0, t1, txt, x, y, fill=None, ink=None, size=40, z=50, cam=False, img=None):
        """a concept label that pops in at t0 and leaves at t1 (keep t1 - t0 >= 2 s)"""
        im = img if img is not None else pill(txt, fill or C['coral'], ink, size)
        sp = self.add(im, x, y, z, cam=cam, t_in=t0, t_out=t1)
        sp.pop(t0, 0.4)
        sp.to(t1 - 0.25, 0.25, 'in', s=0.0)
        return sp

    def say(self, t0, t1, txt):
        """voice-over line(s) for a shot -> subtitle chunks of at most two lines, timed by length"""
        parts = self.chunks(txt)
        tot = sum(len(p) for p in parts)
        a, b = t0 + 0.2, t1 - 0.15
        t = a
        for p in parts:
            d = (b - a) * len(p) / tot
            self.subs.append((t, t + d, p))
            t += d

    def chunks(self, txt, max_chars=64):
        import re
        sents = re.findall(r'[^.?!]+[.?!]*', txt)
        out = []
        for s in sents:
            s = s.strip()
            if not s: continue
            if len(s) <= max_chars:
                if out and len(out[-1]) + 1 + len(s) <= max_chars * 0.75 and not out[-1].endswith('?'):
                    out[-1] += ' ' + s
                else:
                    out.append(s)
                continue
            pieces, cur = re.split(r'(?<=,)\s+', s), ''
            for pc in pieces:
                if cur and len(cur) + 1 + len(pc) > max_chars:
                    out.append(cur); cur = pc
                else:
                    cur = (cur + ' ' + pc).strip()
            if cur: out.append(cur)
        return out

    def voice(self, t, txt, gap=0.3, speed=1.0, sub=True):
        """speak txt from t on (a recorded line from reels/voz/<name>/NN.wav, or the guide voice), one subtitle
        per chunk, timed to the audio; the music ducks under it. Returns the time the line ends"""
        import voz
        for p in self.chunks(txt):
            x = voz.line(p, self.name, self._vidx + 1, speed)
            self._vidx += 1
            d = len(x) / SR
            self.vo.append((t, x, self._vidx, p))
            if sub: self.subs.append((t - 0.06, t + d + 0.2, p))
            self.duck.append((t - 0.15, t + d + 0.1, 0.38))
            t += d + gap
        return t - gap

    def screen(self, t, title, sub=None, colour=None, size=64):
        """the on-screen title of a shot (top of the frame): it replaces the previous one at t, and a coral
        underline is drawn under it"""
        self.screens.append((t, self.paint_screen(title, sub, colour, size)))
        self.screens.sort(key=lambda e: e[0])

    def _talk(self):
        """loudness of the voice-over per video frame (0 silent .. ~1 normal speech), for the talking mouth"""
        if getattr(self, '_env', None) is None:
            n = int(self.T * FPS) + 2
            env = np.zeros(n)
            hop = SR // FPS
            for t, x, _, _ in self.vo:
                m = len(x) // hop
                if m == 0: continue
                r = np.sqrt((np.asarray(x[:m * hop]).reshape(m, hop) ** 2).mean(1))
                k0 = int(round(t * FPS))
                k1 = min(n, k0 + m)
                if k1 > k0: env[k0:k1] = np.maximum(env[k0:k1], r[:k1 - k0])
            on = env > 1e-4
            ref = np.percentile(env[on], 85) if on.any() else 1.0
            self._env = env / max(ref, 1e-6)
        return self._env

    def mouth(self, t):
        """0 smile (closed), 1 small o, 2 open: follows the voice-over"""
        env = self._talk()
        k = int(t * FPS)
        if k >= len(env): return 0
        v = env[k]
        if v > 0.5: return 2 if (k // 3) % 3 != 2 else 1
        return 1 if v > 0.16 else 0

    def blink(self, t):
        if not hasattr(self, '_blinks'):
            r = np.random.default_rng(31)
            self._blinks, x = [], 1.3
            while x < self.T:
                self._blinks.append(x)
                x += r.uniform(2.3, 4.4)
        return int(any(b <= t < b + 0.13 for b in self._blinks))

    def talker(self, sp):
        """make a nico() sprite talk with the voice-over and blink; its pose comes from the 'pose' track"""
        sp.face_fn = lambda t: int(sp.val('pose', t) + 0.5) * 6 + self.mouth(t) * 2 + self.blink(t)
        return sp

    def sound(self, t, kind, gain=1.0):
        self.sounds.append((t, kind, gain))

    def music_down(self, t0, t1, level=0.45):
        self.duck.append((t0, t1, level))

    # ---------------------------------------------------------------- fixed layers
    def paint_bg(self):
        """light-blue drawing paper: a soft wash that pools a little, fibres and tooth"""
        a = np.zeros((H, W, 3), np.float32)
        top, bot = np.array(E.hexrgb(C['bg']), np.float32), np.array(E.hexrgb(C['bg_dark']), np.float32)
        yy = np.linspace(0, 1, H)[:, None, None]
        a[:] = top * (1 - yy) + bot * yy
        rng = np.random.default_rng(7)
        wash = rng.normal(0, 1, (H // 160 + 2, W // 160 + 2)).astype(np.float32)
        wash = np.asarray(Image.fromarray(wash).resize((W, H), Image.BICUBIC), np.float32)
        small = rng.normal(0, 1, (H // 3, W // 3)).astype(np.float32)
        n = np.asarray(Image.fromarray(small).resize((W, H), Image.BILINEAR), np.float32)
        fib = np.asarray(Image.fromarray(rng.normal(0, 1, (H // 2, W // 24)).astype(np.float32))
                         .resize((W, H), Image.BICUBIC).rotate(14, Image.BICUBIC), np.float32)
        a *= (1 + 0.022 * wash + 0.02 * n + 0.012 * fib + 0.014 * rng.normal(0, 1, (H, W)).astype(np.float32))[..., None]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')

    def paint_header(self):
        im = Image.new('RGBA', (W, 230), (0, 0, 0, 0))
        kicker = text(f'{BRAND.upper()} · CÁPSULA {self.number:02d}', 28, C['soft'], 'bold')
        comp(im, kicker, (W - kicker.width) / 2, 112)
        pl = pill(self.concept.upper(), C['teal'], C['white'], 28, (24, 11))
        comp(im, pl, (W - pl.width) / 2, 158)
        return im

    def paint_screen(self, title, sub=None, colour=None, size=64):
        one = len(title) <= 34                                   # a short question stays on one line
        q = text_lines(title, size, colour or C['ink'], 920, 'black', max_lines=1 if one else 2, lead=1.08)
        st = text_lines(sub, 42, C['soft'], 900, 'bold', max_lines=1) if sub else None
        hh = q.height + 30 + (st.height + 14 if st else 0)
        im = Image.new('RGBA', (W, hh + 10), (0, 0, 0, 0))
        comp(im, q, (W - q.width) / 2, 0)
        if st: comp(im, st, (W - st.width) / 2, q.height + 30)
        last_w = q.width if q.height < size * 1.6 else q.width * 0.7
        x0, x1 = (W - last_w) / 2 - 8, (W + last_w) / 2 + 8
        yb = q.height + 12
        fn, cx, cy = ink_line([(x0, yb + 3), ((x0 + x1) / 2, yb - 2), (x1, yb + 2)], C['coral'], 8.0)
        return dict(img=im, ul=fn, ul_xy=(cx, cy), ul_cache={})

    def paint_credit(self):
        t = text(self.credit, 30, C['ink'], 'bold')
        lab = text('FUENTE', 22, C['teal'], 'black')
        w, h = lab.width + t.width + 64, max(t.height, lab.height) + 28
        p = Pad(w, h)
        p.rrect((0, 0, w, h), h / 2, C['paper'])
        im = p.done(grain=0.03)
        comp(im, lab, 22, (h - lab.height) / 2)
        comp(im, t, 22 + lab.width + 20, (h - t.height) / 2)
        return im

    def sub_img(self, txt):
        if txt not in self._sub_cache:
            t = text_lines(txt, 42, C['ink'], 760, 'semi', max_lines=2, lead=1.2)
            w, h = t.width + 56, t.height + 34
            p = Pad(w, h)
            p.rrect((0, 0, w, h), 26, (255, 255, 255, 236))
            im = p.done(grain=0.0, rim=0.0)
            comp(im, t, 28, 15)
            self._sub_cache[txt] = im
        return self._sub_cache[txt]

    # ---------------------------------------------------------------- drawing
    def draw_sprite(self, frame, sp, t, cam):
        a = sp.val('a', t)
        if a <= 0.004: return
        s = sp.val('s', t)
        if s <= 0.01: return
        x, y = sp.val('x', t), sp.val('y', t)
        for t0, t1, hgt in sp.arcs:
            if t0 < t < t1: y -= hgt * math.sin(math.pi * (t - t0) / (t1 - t0))
        lift = sp.val('lift', t)
        y -= RISE * lift * sp.val('s', t)                # raised pieces come up off the table, their shadow stays
        if sp.cam:
            cx, cy, z = cam
            x, y, s = (x - cx) * z + 540, (y - cy) * z + 960, s * z
        im, key = sp.image(t)
        if im is None: return
        flip = sp.val('flip', t)
        sx = abs(math.cos(math.pi * flip)) * sp.val('sx', t)
        sc = s * (1 + 0.06 * lift)
        w, h = max(1, int(im.width * sc * max(sx, 0.02))), max(1, int(im.height * sc))
        r = sp.val('r', t)
        src = im if (w, h) == im.size else im.resize((w, h), Image.BICUBIC)
        if abs(r) > 0.05: src = src.rotate(-r, Image.BICUBIC, expand=True)
        if sp.shadow:
            if isinstance(key, tuple):                   # drawing itself: the shadow of the whole piece fades in
                sh, pad = sp.shadow_of(sp.faces[key[1]], key[1])
            else:
                sh, pad = sp.shadow_of(im, key)
            sw, shh = max(1, int(sh.width * sc * max(sx, 0.02))), max(1, int(sh.height * sc))
            shi = sh.resize((sw, shh), Image.BILINEAR)
            if abs(r) > 0.05: shi = shi.rotate(-r, Image.BILINEAR, expand=True)
            off = (5 + 10 * lift) * max(s, 0.3), (7 + (12 + RISE) * lift) * max(s, 0.3)
            sa = a * max(0.25, 1 - 0.45 * lift) * sp.drawn(t) ** 3
            if sa < 0.999:
                shi = shi.copy(); shi.putalpha(shi.getchannel('A').point(lambda v: int(v * sa)))
            blit(frame, shi, x - shi.width / 2 + off[0], y - shi.height / 2 + off[1])
        if a < 0.999:
            src = src.copy(); src.putalpha(src.getchannel('A').point(lambda v: int(v * a)))
        blit(frame, src, x - src.width / 2, y - src.height / 2)

    def boil_maps(self):
        """three small, smooth displacement fields: the stage is redrawn through one of them every 4 frames, so
        the ink lines tremble like a hand-drawn animation (line boil)"""
        if self._boil_maps is None:
            maps = []
            yy, xx = np.mgrid[0:H, 0:W]
            for k in range(3):
                r = np.random.default_rng(40 + k)
                f = []
                for _ in range(2):
                    sm = r.normal(0, 1, (H // 36 + 2, W // 36 + 2)).astype(np.float32)
                    a = np.asarray(Image.fromarray(sm).resize((W, H), Image.BICUBIC), np.float32)
                    f.append(a / (a.std() + 1e-6) * self.boil)
                iy = np.clip(np.round(yy + f[1]), 0, H - 1).astype(np.int32)
                ix = np.clip(np.round(xx + f[0]), 0, W - 1).astype(np.int32)
                maps.append((iy * W + ix).ravel())
            self._boil_maps = maps
        return self._boil_maps

    def draw_screens(self, fr, t):
        if not self.screens:
            if not hasattr(self, '_legacy'):
                self._legacy = self.paint_screen(self.header, None, None, 62)
            cur, t0, prev = self._legacy, -1.0, None
        else:
            idx = max([i for i, (ts, _) in enumerate(self.screens) if ts <= t], default=None)
            if idx is None: return
            t0, cur = self.screens[idx]
            prev = self.screens[idx - 1][1] if idx > 0 else None
        Y = 246
        u = 1.0 if t0 <= 0 else ease_out(clamp01((t - t0) / 0.3))     # the first title is there from frame 0
        if prev is not None and u < 1:
            blit(fr, with_alpha(prev['img'], 1 - u), 0, Y - 26 * u)
        blit(fr, with_alpha(cur['img'], u), 0, Y + 22 * (1 - u))
        p = clamp01((t - t0 - 0.22) / 0.4)
        if p > 0:
            q = round(p * 16)
            if q not in cur['ul_cache']: cur['ul_cache'][q] = cur['ul'](q / 16)
            im = cur['ul_cache'][q]
            cx, cy = cur['ul_xy']
            blit(fr, with_alpha(im, u), cx - im.width / 2, Y + cy - im.height / 2 + 22 * (1 - u))

    def frame(self, t, cover=False):
        boil = self.boil and SKETCH
        fr = Image.new('RGBA', (W, H), (0, 0, 0, 0)) if boil else self.bg.copy()
        cam = self.cam.get(t)
        for sp in sorted((s for s in self.sprites if s.visible(t)), key=lambda s: s.z):
            self.draw_sprite(fr, sp, t, cam)
        if boil:                                     # only the drawn pieces tremble; the paper stays still
            m = self.boil_maps()[int(t * FPS) // 4 % 3]
            a = np.asarray(fr).reshape(-1, 4)[m].reshape(H, W, 4)
            st = Image.fromarray(a, 'RGBA')
            fr = self.bg.copy()
            fr.alpha_composite(st)
        blit(fr, self.head, 0, 0)
        if not cover:
            self.draw_screens(fr, t)
            for t0, t1, txt in self.subs:
                if t0 <= t < t1:
                    im = self.sub_img(txt)
                    u = min(clamp01((t - t0) / 0.12), clamp01((t1 - t) / 0.12))
                    if u < 0.999:
                        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * u)))
                    blit(fr, im, (W - im.width) / 2, SUB_Y - im.height / 2)
            if t >= self.credit_t:
                u = ease_out((t - self.credit_t) / 0.4)
                im = self.credit_img
                blit(fr, with_alpha(im, u), (W - im.width) / 2, CREDIT_Y - im.height / 2 + (1 - u) * 20)
        return fr.convert('RGB')

    def cover(self):
        fr = self.frame(self.cover_t if self.cover_t is not None else self.T * 0.5, cover=True).convert('RGBA')
        fr.alpha_composite(self.bg.crop((0, 0, W, 240)), (0, 0))
        veil = Image.new('RGBA', fr.size, rgba(C['bg'], 120))
        fr.alpha_composite(veil)
        blit(fr, self.head, 0, 0)
        if self.cover_text:
            c = card(820, 330, self.cover_text, C['paper'], C['ink'], 92, 36)
            sh = Image.new('RGBA', (c.width + 40, c.height + 40), (0, 0, 0, 0))
            a = Image.new('L', sh.size, 0); a.paste(c.getchannel('A'), (20, 20))
            a = a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35))
            sh.putalpha(a)
            blit(fr, sh, (W - c.width) / 2 - 10, 900 - c.height / 2 + 4)
            blit(fr, c, (W - c.width) / 2, 880 - c.height / 2)
        return fr.convert('RGB')

    # ---------------------------------------------------------------- sound
    def tracks(self):
        """the three stems as float arrays at SR: voice, music, effects (before the final level)"""
        n = int(self.T * SR)
        tt = np.arange(n) / SR
        voice = np.zeros(n)
        for t, x, _, _ in self.vo:
            E._place(voice, x, t, 1.0)
        mus = calm_bed(n + SR)[:n]
        env = np.ones(n)
        for t0, t1, lev in self.duck:
            k = np.clip(np.minimum((tt - t0) / 0.35, (t1 - tt) / 0.5), 0, 1)
            env = np.minimum(env, 1 - (1 - lev) * k)
        fade = np.clip((self.T - tt) / 2.5, 0, 1) * np.clip(tt / 0.15, 0, 1)
        mus = mus * env * fade
        fx = np.zeros(n)
        for t, kind, g in self.sounds:
            if kind not in _sfx_cache: _sfx_cache[kind] = sfx(kind)
            E._place(fx, _sfx_cache[kind], t, 0.42 * g)
        if self.vo:                                          # effects sit lower while the voice speaks
            vduck = np.ones(n)
            for t0, t1, _ in self.duck:
                k = np.clip(np.minimum((tt - t0) / 0.1, (t1 - tt) / 0.2), 0, 1)
                vduck = np.minimum(vduck, 1 - 0.35 * k)
            fx = fx * vduck
        return voice, mus, fx

    def soundtrack(self, path, stems_dir=None):
        voice, mus, fx = self.tracks()
        mix = voice + mus + fx
        g = 10 ** ((TARGET_LUFS - lufs(mix)) / 20)
        out = soft_limit(mix * g)
        g *= 10 ** ((TARGET_LUFS - lufs(out)) / 20)          # the limiter takes a little level: measure again
        out = soft_limit(mix * g)
        Q.write_wav(path, out)
        if stems_dir:
            os.makedirs(stems_dir, exist_ok=True)
            for nm, x in (('voz', voice), ('musica', mus), ('efectos', fx)):
                wav = os.path.join(stems_dir, nm + '.wav')
                Q.write_wav(wav, np.clip(x * g, -1, 1))
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-c:a', 'aac', '-b:a', '192k',
                                os.path.join(stems_dir, nm + '.m4a')], check=True)
                os.remove(wav)

    def script_txt(self):
        """the voice script, one numbered line per recording (reels/voz/<name>/NN.wav replaces line NN)"""
        lines = [f'Locución de {self.name} ({self.T:.0f} s). Graba cada línea como reels/voz/{self.name}/NN.wav', '']
        for t, x, k, p in self.vo:
            lines.append(f'{k:02d}  [{t:5.1f} s, {len(x) / SR:4.1f} s]  {p}')
        return '\n'.join(lines) + '\n'

    # ---------------------------------------------------------------- output
    def render(self, out=None, stills=None, stems=False):
        os.makedirs(OUT, exist_ok=True)
        out = out or os.path.join(OUT, self.name + '.mp4')
        if stills:
            ims = [self.frame(t).resize((360, 640), Image.LANCZOS) for t in stills]
            sheet = Image.new('RGB', (368 * len(ims) - 8, 640), (255, 255, 255))
            for i, im in enumerate(ims): sheet.paste(im, (i * 368, 0))
            p = os.path.splitext(out)[0] + '_stills.png'
            sheet.save(p)
            print(p)
            return
        wav = os.path.splitext(out)[0] + '.wav'
        self.soundtrack(wav, os.path.join(OUT, 'stems', self.name) if stems else None)
        if self.vo:
            d = os.path.join(HERE, 'voz', self.name)
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, 'guion.txt'), 'w') as f: f.write(self.script_txt())
        wr = E.Writer(out, wav, crf=21, size=(W, H))
        import time
        t0 = time.time()
        for i in range(int(round(self.T * FPS))):
            wr.write(self.frame(i / FPS))
        wr.close()
        os.remove(wav)
        self.cover().save(os.path.splitext(out)[0] + '_portada.jpg', quality=90)
        print(f'[{self.name}] {self.T:.1f}s video in {time.time() - t0:.1f}s -> {out}')


def with_alpha(im, a):
    if a >= 0.999: return im
    im = im.copy()
    im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    return im


def main(build):
    a = sys.argv[1:]
    sc = build()
    if '--stills' in a:
        sc.render(stills=[float(x) for x in a[a.index('--stills') + 1].split(',')])
    elif '--cover' in a:
        sc.cover().save(os.path.join(OUT, sc.name + '_portada.jpg'), quality=90)
    elif '--audio' in a:
        p = os.path.join(OUT, sc.name + '_audio.wav')
        sc.soundtrack(p)
        print(p)
    else:
        sc.render(a[a.index('--out') + 1] if '--out' in a else None, stems='--stems' in a)
