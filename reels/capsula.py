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
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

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

SAFE_X = (70, 950)                     # keep stage content inside: the right edge holds the Reels buttons
SUB_Y = 1418                           # subtitles centre
CREDIT_Y = 1530                        # source credit centre (above the caption strip)


def rgba(c, a=255):
    if isinstance(c, str): return E.hexrgb(c) + (a,)
    return tuple(c[:3]) + ((c[3],) if len(c) > 3 else (a,))


# ================================================================ paper
_grain_rng = np.random.default_rng(5)


def paper(im, grain=0.045, rim=0.13):
    """give a flat RGBA shape a paper look: fibre grain and a slightly darker cut edge"""
    a = np.asarray(im, np.float32).copy()
    h, w = a.shape[:2]
    if h < 2 or w < 2: return im
    small = _grain_rng.normal(0, 1, (max(2, h // 2), max(2, w // 2))).astype(np.float32)
    n = np.asarray(Image.fromarray(small).resize((w, h), Image.BILINEAR), np.float32)
    fine = _grain_rng.normal(0, 1, (h, w)).astype(np.float32)
    g = 1 + grain * (0.7 * n + 0.5 * fine)
    a[..., :3] *= g[..., None]
    if rim:
        al = Image.fromarray(a[..., 3].astype(np.uint8))
        er = np.asarray(al.filter(ImageFilter.MinFilter(5)), np.float32)
        edge = (a[..., 3] - er) / 255.0
        a[..., :3] *= (1 - rim * edge)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


class Pad:
    """a supersampled drawing pad; coordinates are in final pixels"""

    def __init__(self, w, h, ss=3):
        self.w, self.h, self.ss = int(w), int(h), ss
        self.im = Image.new('RGBA', (self.w * ss, self.h * ss), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def _b(self, box):
        return [v * self.ss for v in box]

    def rrect(self, box, r, fill, outline=None, width=0):
        self.d.rounded_rectangle(self._b(box), r * self.ss, fill=rgba(fill) if fill else None,
                                 outline=rgba(outline) if outline else None, width=int(width * self.ss))

    def rect(self, box, fill):
        self.d.rectangle(self._b(box), fill=rgba(fill))

    def ellipse(self, box, fill, outline=None, width=0):
        self.d.ellipse(self._b(box), fill=rgba(fill) if fill else None, outline=rgba(outline) if outline else None,
                       width=int(width * self.ss))

    def circle(self, x, y, r, fill, outline=None, width=0):
        self.ellipse((x - r, y - r, x + r, y + r), fill, outline, width)

    def poly(self, pts, fill, outline=None, width=0):
        self.d.polygon([(x * self.ss, y * self.ss) for x, y in pts], fill=rgba(fill) if fill else None,
                       outline=rgba(outline) if outline else None, width=int(width * self.ss) if outline else 0)

    def line(self, pts, fill, width, joint='curve'):
        self.d.line([(x * self.ss, y * self.ss) for x, y in pts], fill=rgba(fill), width=int(width * self.ss), joint=joint)
        r = width * self.ss / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse((x * self.ss - r, y * self.ss - r, x * self.ss + r, y * self.ss + r), fill=rgba(fill))

    def arc(self, box, a0, a1, fill, width):
        self.d.arc(self._b(box), a0, a1, fill=rgba(fill), width=int(width * self.ss))

    def done(self, grain=0.045, rim=0.13):
        im = self.im.resize((self.w, self.h), Image.LANCZOS)
        return paper(im, grain, rim) if grain or rim else im


def comp(base, im, x, y):
    base.alpha_composite(im, (int(round(x)), int(round(y))))


def tight(im):
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def text(s, size, colour=None, weight='black'):
    return tight(text_layer(s, size, colour or C['ink'], weight))


def text_lines(s, size, colour, max_w, weight='black', max_lines=3, align='c', lead=1.12, balance=True):
    """wrap s into lines that fit max_w (shrinking if needed) and stack them; returns an RGBA image.
    With balance, two-line text is split where both lines come out closest in width"""
    while True:
        f = E.font(size, weight)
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
    ims = [text(l, size, colour, weight) for l in lines]
    lh = int(size * lead)
    hh = lh * (len(ims) - 1) + max(i.height for i in ims)
    ww = max(i.width for i in ims)
    out = Image.new('RGBA', (ww, hh + 4), (0, 0, 0, 0))
    for k, im in enumerate(ims):
        x = {'c': (ww - im.width) / 2, 'l': 0, 'r': ww - im.width}[align]
        comp(out, im, x, k * lh + (size - im.height) * 0.0)
    return out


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
    p.poly(tails[tail], fill or C['white'])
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
        p.d.chord(p._b((cx - 74 * s, hy - 76 * s, cx + 74 * s, hy + 40 * s)), 180, 360, fill=rgba(hair))
    elif style == 1:
        p.d.chord(p._b((cx - 74 * s, hy - 78 * s, cx + 74 * s, hy + 30 * s)), 170, 370, fill=rgba(hair))
    elif style == 2:
        p.d.chord(p._b((cx - 72 * s, hy - 74 * s, cx + 72 * s, hy + 26 * s)), 180, 360, fill=rgba(hair))
        p.circle(cx, hy - 82 * s, 30 * s, hair)                                          # bun
    else:
        for j in range(7):                                                               # curls
            a = math.pi * (1.05 + 0.9 * j / 6)
            p.circle(cx + 60 * s * math.cos(a), hy + 52 * s * math.sin(a) - 8 * s, 26 * s, hair)
    ex, ey = look[0] * 6 * s, look[1] * 6 * s
    for sx in (-1, 1):
        p.circle(cx + sx * 25 * s + ex, hy + 8 * s + ey, 7.5 * s, C['ink'])
        p.circle(cx + sx * 42 * s, hy + 34 * s, 11 * s, (255, 140, 120, 90))
    if mouth == 'smile':
        p.arc((cx - 20 * s, hy + 18 * s, cx + 20 * s, hy + 46 * s), 20, 160, C['ink'], 4.5 * s)
    elif mouth == 'o':
        p.circle(cx, hy + 40 * s, 8 * s, C['ink'])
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
    p.d.chord(p._b((w / 2 - 36 * s, 14 * s, w / 2 + 36 * s, 92 * s)), 0, 360 if k % 3 == 0 else 330, fill=rgba(hair))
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
    p.d.rounded_rectangle(p._b((0 * s, 110 * s, 64 * s, 140 * s)), 15 * s * 3, fill=rgba(skin))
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
    p.poly([tip, l, r], colour)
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
        self.base = dict(x=x, y=y, s=s, r=r, a=a, flip=0.0, lift=0.0, p=0.0, face=0.0, sx=1.0)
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

    def image(self, t):
        if self.fn is not None:
            q = round(clamp01(self.val('p', t)) * self.steps)
            if q not in self._fcache: self._fcache[q] = self.fn(q / self.steps)
            return self._fcache[q], q
        flip = self.val('flip', t)
        idx = int(self.val('face', t) + 0.5) + (1 if (flip % 2) >= 0.5 else 0)
        return self.faces[min(idx, len(self.faces) - 1)], idx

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
    raise KeyError(kind)


_sfx_cache = {}


# ================================================================ the scene
class Scene:
    def __init__(self, name, header, concept, number, credit, duration, cover=None, cover_t=None):
        self.name, self.header, self.concept, self.number, self.credit = name, header, concept, number, credit
        self.T = duration
        self.cover_text, self.cover_t = cover, cover_t
        self.sprites, self.subs, self.sounds, self.duck = [], [], [], []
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

    def sound(self, t, kind, gain=1.0):
        self.sounds.append((t, kind, gain))

    def music_down(self, t0, t1, level=0.45):
        self.duck.append((t0, t1, level))

    # ---------------------------------------------------------------- fixed layers
    def paint_bg(self):
        a = np.zeros((H, W, 3), np.float32)
        top, bot = np.array(E.hexrgb(C['bg']), np.float32), np.array(E.hexrgb(C['bg_dark']), np.float32)
        yy = np.linspace(0, 1, H)[:, None, None]
        a[:] = top * (1 - yy) + bot * yy
        rng = np.random.default_rng(7)
        small = rng.normal(0, 1, (H // 3, W // 3)).astype(np.float32)
        n = np.asarray(Image.fromarray(small).resize((W, H), Image.BILINEAR), np.float32)
        a *= (1 + 0.018 * n + 0.012 * rng.normal(0, 1, (H, W)).astype(np.float32))[..., None]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')

    def paint_header(self):
        im = Image.new('RGBA', (W, 420), (0, 0, 0, 0))
        kicker = text(f'{BRAND.upper()} · CÁPSULA {self.number:02d}', 26, C['soft'], 'bold')
        comp(im, kicker, (W - kicker.width) / 2, 120)
        pl = pill(self.concept.upper(), C['teal'], C['white'], 28, (24, 11))
        comp(im, pl, (W - pl.width) / 2, 162)
        q = text_lines(self.header, 62, C['ink'], 900, 'black', max_lines=2, lead=1.1)
        comp(im, q, (W - q.width) / 2, 236)
        return im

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
            sh, pad = sp.shadow_of(im, key)
            sw, shh = max(1, int(sh.width * sc * max(sx, 0.02))), max(1, int(sh.height * sc))
            shi = sh.resize((sw, shh), Image.BILINEAR)
            if abs(r) > 0.05: shi = shi.rotate(-r, Image.BILINEAR, expand=True)
            off = (5 + 22 * lift) * max(s, 0.3), (7 + 30 * lift) * max(s, 0.3)
            sa = a * (1 - 0.45 * lift)
            if sa < 0.999:
                shi = shi.copy(); shi.putalpha(shi.getchannel('A').point(lambda v: int(v * sa)))
            comp(frame, shi, x - shi.width / 2 + off[0], y - shi.height / 2 + off[1])
        if a < 0.999:
            src = src.copy(); src.putalpha(src.getchannel('A').point(lambda v: int(v * a)))
        comp(frame, src, x - src.width / 2, y - src.height / 2)

    def frame(self, t, cover=False):
        fr = self.bg.copy()
        cam = self.cam.get(t)
        for sp in sorted((s for s in self.sprites if s.visible(t)), key=lambda s: s.z):
            self.draw_sprite(fr, sp, t, cam)
        comp(fr, self.head, 0, 0)
        if not cover:
            for t0, t1, txt in self.subs:
                if t0 <= t < t1:
                    im = self.sub_img(txt)
                    u = min(clamp01((t - t0) / 0.12), clamp01((t1 - t) / 0.12))
                    if u < 0.999:
                        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * u)))
                    comp(fr, im, (W - im.width) / 2, SUB_Y - im.height / 2)
            if t >= self.credit_t:
                u = ease_out((t - self.credit_t) / 0.4)
                im = self.credit_img
                comp(fr, with_alpha(im, u), (W - im.width) / 2, CREDIT_Y - im.height / 2 + (1 - u) * 20)
        return fr.convert('RGB')

    def cover(self):
        fr = self.frame(self.cover_t if self.cover_t is not None else self.T * 0.5, cover=True).convert('RGBA')
        veil = Image.new('RGBA', fr.size, rgba(C['bg'], 120))
        fr.alpha_composite(veil)
        comp(fr, self.head, 0, 0)
        if self.cover_text:
            c = card(820, 330, self.cover_text, C['paper'], C['ink'], 92, 36)
            sh = Image.new('RGBA', (c.width + 40, c.height + 40), (0, 0, 0, 0))
            a = Image.new('L', sh.size, 0); a.paste(c.getchannel('A'), (20, 20))
            a = a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35))
            sh.putalpha(a)
            comp(fr, sh, (W - c.width) / 2 - 10, 900 - c.height / 2 + 4)
            comp(fr, c, (W - c.width) / 2, 880 - c.height / 2)
        return fr.convert('RGB')

    # ---------------------------------------------------------------- sound
    def soundtrack(self, path):
        n = int(self.T * SR) + SR
        mus = Q.music_bed(n, bpm=92) * 0.55
        env = np.ones(n)
        tt = np.arange(n) / SR
        for t0, t1, lev in self.duck:
            k = np.clip(np.minimum((tt - t0) / 0.6, (t1 - tt) / 0.6), 0, 1)
            env = np.minimum(env, 1 - (1 - lev) * k)
        fade = np.clip((self.T - tt) / 2.5, 0, 1)
        mus = mus * env * fade
        buf = mus.copy()
        for t, kind, g in self.sounds:
            if kind not in _sfx_cache: _sfx_cache[kind] = sfx(kind)
            E._place(buf, _sfx_cache[kind], t, 0.5 * g)
        buf = buf[:int(self.T * SR)]
        pk = np.max(np.abs(buf))
        if pk > 0.89: buf *= 0.89 / pk
        Q.write_wav(path, buf)

    # ---------------------------------------------------------------- output
    def render(self, out=None, stills=None):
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
        self.soundtrack(wav)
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
    else:
        sc.render(a[a.index('--out') + 1] if '--out' in a else None)
