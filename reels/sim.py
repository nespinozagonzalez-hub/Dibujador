"""sim -- a small 2D physics engine for the 'who wins?' simulation Shorts (1080x1920, 30-40 s).

Balls bounce inside arenas built from a few pieces: a round container, walls (segments with a thickness),
pegs, rotating bars and rotating rings with a gap. A game is a subclass of Short: it builds the world, says
what happens when two balls touch (one is eliminated, a colour spreads, someone takes damage...) and when the
game is over. The engine runs the whole simulation first (so the soundtrack knows every bump), then draws it.

The look is shared: a deep navy background with a soft dot grid, the question on top from the first frame,
the arena in the middle, a scoreboard under it, and a winner card that ends on the first frame again, so the
Short loops without a seam.

    class MyGame(Short): ...      see s01_piedra_papel_tijera.py
    python3 s01_piedra_papel_tijera.py            # -> videos/s01_....mp4
    python3 s01_piedra_papel_tijera.py --stills 2,15,30
    python3 s01_piedra_papel_tijera.py --seeds 0-40   # how long each seed takes and who wins (to pick one)
"""
import math
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import engine as E
import quiz as Q
from engine import SR, _place, _tone, clamp01, ease_out, back_out, text_layer, fit_text

W, H, FPS = 1080, 1920, 30
SUB = 8                       # physics steps per frame
DT = 1 / (FPS * SUB)

BG_TOP, BG_BOT = (24, 30, 74), (10, 13, 38)
INK = (255, 255, 255)
SOFT = (170, 182, 230)
GOLD = (255, 205, 64)
CORAL = (255, 107, 107)
TEAL = (64, 222, 196)
VIOLET = (162, 132, 255)

AAC = ('-aac_tns', '0', '-aac_pns', '0')   # ffmpeg's AAC blows dense clicks past 0 dB with these on


# ================================================================ pieces of an arena
class Seg:
    """a wall from a to b, `th` thick (a capsule). `pivot`/`spin`: it turns around pivot at spin rad/s"""
    def __init__(self, a, b, th=12, colour=INK, e=0.6, pivot=None, spin=0.0, draw=True):
        self.a0, self.b0 = np.array(a, float), np.array(b, float)
        self.th, self.colour, self.e, self.draw = th, colour, e, draw
        self.pivot = None if pivot is None else np.array(pivot, float)
        self.spin, self.ang = spin, 0.0
        self.a, self.b = self.a0.copy(), self.b0.copy()

    def update(self, t):
        if self.pivot is None: return
        self.ang = self.spin * t
        c, s = math.cos(self.ang), math.sin(self.ang)
        for src, dst in ((self.a0, self.a), (self.b0, self.b)):
            d = src - self.pivot
            dst[:] = self.pivot + (c * d[0] - s * d[1], s * d[0] + c * d[1])


class Peg:
    def __init__(self, c, r, colour=INK, e=0.7, bumper=0.0):
        self.c, self.r, self.colour, self.e, self.bumper = np.array(c, float), r, colour, e, bumper


class Ring:
    """a circle wall of radius R around c with a gap `gap` rad wide, turning at spin rad/s. Balls inside
    bounce off it except through the gap. broken: gone."""
    def __init__(self, c, R, th=10, gap=0.6, spin=1.0, phase=0.0, colour=INK, e=1.0):
        self.c, self.R, self.th, self.gap, self.spin, self.phase = np.array(c, float), R, th, gap, spin, phase
        self.colour, self.e = colour, e
        self.ang = phase
        self.broken = False
        self.t_break = None

    def update(self, t):
        self.ang = self.phase + self.spin * t

    def in_gap(self, p):
        a = math.atan2(p[1] - self.c[1], p[0] - self.c[0]) - self.ang
        a = (a + math.pi) % (2 * math.pi) - math.pi
        return abs(a) < self.gap / 2


class Bowl:
    """the inside of a circle: balls stay in. R can change over time through R_of(t)"""
    def __init__(self, c, R, e=1.0, colour=INK, th=10, R_of=None):
        self.c, self.R, self.e, self.colour, self.th, self.R_of = np.array(c, float), R, e, colour, th, R_of

    def update(self, t):
        if self.R_of: self.R = self.R_of(t)


# ================================================================ the world
class World:
    def __init__(self, gravity=0.0, e_ball=0.9, drag=0.0, fric=1.0):
        self.g = gravity
        self.fric = fric                    # sliding friction on walls, per second of contact
        self.e_ball = e_ball
        self.drag = drag
        self.P = np.zeros((0, 2)); self.V = np.zeros((0, 2))
        self.R = np.zeros(0); self.M = np.zeros(0)
        self.alive = np.zeros(0, bool)
        self.spin = np.zeros(0)            # drawn rotation of each ball (rolling)
        self.segs, self.pegs, self.rings, self.bowls = [], [], [], []
        self.t = 0.0
        self.hits = []                      # (t, kind, i, j_or_None, speed): for sound and logic
        self.pair_cb = None                 # f(i, j, speed): called when two live balls touch
        self.touching = set()

    def add_ball(self, p, v, r, m=None):
        self.P = np.vstack([self.P, p]); self.V = np.vstack([self.V, v])
        self.R = np.append(self.R, r); self.M = np.append(self.M, m if m else r * r)
        self.alive = np.append(self.alive, True); self.spin = np.append(self.spin, 0.0)
        return len(self.R) - 1

    # ------------------------------------------------------------ one step
    def step(self, dt=DT):
        self.t += dt
        for s in self.segs: s.update(self.t)
        for r in self.rings: r.update(self.t)
        for b in self.bowls: b.update(self.t)
        A = self.alive
        self.V[A, 1] += self.g * dt
        if self.drag: self.V[A] *= (1 - self.drag * dt)
        self.P[A] += self.V[A] * dt
        self._balls()
        for i in np.flatnonzero(self.alive):
            for s in self.segs: self._seg(i, s, dt)
            for pg in self.pegs: self._peg(i, pg)
            for b in self.bowls: self._bowl(i, b)
            for rg in self.rings:
                if not rg.broken: self._ring(i, rg)

    def _hit(self, kind, i, j, speed):
        self.hits.append((self.t, kind, i, j, speed))

    def _balls(self):
        idx = np.flatnonzero(self.alive)
        if len(idx) < 2: return
        P, R = self.P[idx], self.R[idx]
        d = P[:, None, :] - P[None, :, :]
        dist = np.sqrt((d ** 2).sum(-1)) + 1e-9
        over = (R[:, None] + R[None, :]) - dist
        ii, jj = np.nonzero(np.triu(over > 0, 1))
        now = set()
        for a, b in zip(ii, jj):
            i, j = idx[a], idx[b]
            if not (self.alive[i] and self.alive[j]): continue
            n = (self.P[i] - self.P[j]) / dist[a, b]
            mi, mj = self.M[i], self.M[j]
            pen = over[a, b]
            self.P[i] += n * pen * mj / (mi + mj)
            self.P[j] -= n * pen * mi / (mi + mj)
            vn = np.dot(self.V[i] - self.V[j], n)
            key = (min(i, j), max(i, j))
            now.add(key)
            if vn < 0:
                jimp = -(1 + self.e_ball) * vn / (1 / mi + 1 / mj)
                self.V[i] += jimp / mi * n
                self.V[j] -= jimp / mj * n
            if key not in self.touching:
                self._hit('ball', i, j, -vn)
                if self.pair_cb: self.pair_cb(i, j, -vn)
        self.touching = now

    def _push(self, i, n, pen, e, wall_v=None, kind='wall', fric=0.0):
        self.P[i] += n * pen
        rel = self.V[i] - (wall_v if wall_v is not None else 0)
        vn = np.dot(rel, n)
        if vn < 0:
            rel = rel - (1 + e) * vn * n
            if fric:
                tng = rel - np.dot(rel, n) * n
                rel = rel - tng * fric
            self.V[i] = rel + (wall_v if wall_v is not None else 0)
            if -vn > 60: self._hit(kind, i, None, -vn)

    def _seg(self, i, s, dt):
        p = self.P[i]
        ab = s.b - s.a
        u = clamp01(np.dot(p - s.a, ab) / max(np.dot(ab, ab), 1e-9))
        q = s.a + u * ab
        d = p - q
        dist = math.hypot(d[0], d[1])
        lim = self.R[i] + s.th / 2
        if dist < lim and dist > 1e-9:
            n = d / dist
            wv = None
            if s.pivot is not None and s.spin:
                rq = q - s.pivot
                wv = np.array([-rq[1], rq[0]]) * s.spin
            self._push(i, n, lim - dist, s.e, wv, 'seg', fric=self.fric * dt)

    def _peg(self, i, pg):
        d = self.P[i] - pg.c
        dist = math.hypot(d[0], d[1])
        lim = self.R[i] + pg.r
        if dist < lim and dist > 1e-9:
            n = d / dist
            self._push(i, n, lim - dist, pg.e, kind='peg')
            if pg.bumper and np.dot(self.V[i], n) < pg.bumper:
                self.V[i] += n * pg.bumper * 0.5

    def _bowl(self, i, b):
        d = self.P[i] - b.c
        dist = math.hypot(d[0], d[1])
        lim = b.R - b.th / 2 - self.R[i]
        if dist > lim:
            n = -d / max(dist, 1e-9)
            self._push(i, n, dist - lim, b.e, kind='bowl')

    def _ring(self, i, rg):
        d = self.P[i] - rg.c
        dist = math.hypot(d[0], d[1])
        r = self.R[i]
        inner = rg.R - rg.th / 2 - r
        if dist > inner and dist < rg.R + rg.th / 2 + r:
            if rg.in_gap(self.P[i]):             # in the gap: only the two rounded ends can be hit
                for sgn in (-1, 1):
                    a = rg.ang + sgn * rg.gap / 2
                    cp = rg.c + rg.R * np.array([math.cos(a), math.sin(a)])
                    dd = self.P[i] - cp
                    dl = math.hypot(dd[0], dd[1])
                    if 1e-9 < dl < r + rg.th / 2:
                        self._push(i, dd / dl, r + rg.th / 2 - dl, rg.e, kind='ring')
                return
            if dist < rg.R:                      # inside: push back in
                n = -d / max(dist, 1e-9)
                self._push(i, n, dist - inner, rg.e, kind='ring')
            else:                                 # outside: push out
                n = d / max(dist, 1e-9)
                self._push(i, n, rg.R + rg.th / 2 + r - dist, rg.e, kind='ring')


# ================================================================ sprites
def ball_sprite(r, fill, rim=(255, 255, 255), rim_w=0.08, gloss=True, ss=4):
    """a glossy marble: a filled disc with a thin rim and a soft highlight"""
    D = int(round(2 * r))
    big = Image.new('RGBA', (D * ss, D * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    d.ellipse((0, 0, D * ss - 1, D * ss - 1), fill=tuple(rim) + (255,))
    k = int(D * ss * rim_w)
    d.ellipse((k, k, D * ss - 1 - k, D * ss - 1 - k), fill=tuple(fill) + (255,))
    im = big.resize((D, D), Image.LANCZOS)
    if gloss: im = add_gloss(im)
    return im


def add_gloss(im):
    D = im.width
    g = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((D * 0.2, D * 0.1, D * 0.55, D * 0.38), fill=(255, 255, 255, 110))
    g = g.filter(ImageFilter.GaussianBlur(D * 0.05))
    a = Image.fromarray(np.minimum(np.array(g.getchannel('A')), np.array(im.getchannel('A'))))
    g.putalpha(a)
    return Image.alpha_composite(im, g)


def emoji_ball(ch, r, bg=None, rim=None, scale=1.0):
    """an emoji on a disc (or alone, bg None) about 2r wide"""
    D = int(round(2 * r))
    out = Image.new('RGBA', (D, D), (0, 0, 0, 0))
    if bg is not None:
        out = Q.circle_img(r, bg, rim, max(2, int(r * 0.1)) if rim else 0)
        out = out.resize((D, D), Image.LANCZOS)
    em = E.emoji(ch, int(D * (0.66 if bg is not None else 1.0) * scale))
    if em is not None:
        if em.width > D * (0.8 if bg is not None else 1.05):
            k = D * (0.8 if bg is not None else 1.05) / em.width
            em = em.resize((max(1, int(em.width * k)), max(1, int(em.height * k))), Image.LANCZOS)
        out.alpha_composite(em, ((D - em.width) // 2, (D - em.height) // 2))
    return out


def flag_ball(ch, r, rim=(255, 255, 255), ss=4):
    """a flag emoji squeezed into a marble with a white rim and a highlight"""
    D = int(round(2 * r))
    em = E.emoji(ch, 109)
    bb = em.getbbox()
    em = em.crop(bb)
    # trim the wavy edge a little so the colours fill the disc
    w, h = em.size
    em = em.crop((int(w * 0.04), int(h * 0.07), int(w * 0.96), int(h * 0.93)))
    em = em.resize((D * ss, D * ss), Image.LANCZOS)
    mask = Image.new('L', (D * ss, D * ss), 0)
    k = int(D * ss * 0.07)
    ImageDraw.Draw(mask).ellipse((k, k, D * ss - 1 - k, D * ss - 1 - k), fill=255)
    base = Image.new('RGBA', (D * ss, D * ss), (0, 0, 0, 0))
    ImageDraw.Draw(base).ellipse((0, 0, D * ss - 1, D * ss - 1), fill=tuple(rim) + (255,))
    base.paste(em.convert('RGB'), (0, 0), mask)
    return add_gloss(base.resize((D, D), Image.LANCZOS))


def rotated(im, deg):
    return im.rotate(deg, resample=Image.BICUBIC, expand=False)


def ring_image(R, th, gap, colour, ss=3):
    """a ring with its gap centred on angle 0 (pointing right), as an RGBA image 2R+th wide"""
    S = int(2 * R + th + 4)
    big = Image.new('RGBA', (S * ss, S * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    c = S * ss / 2
    rr = R * ss
    g = math.degrees(gap) / 2
    d.arc((c - rr - th * ss / 2, c - rr - th * ss / 2, c + rr + th * ss / 2, c + rr + th * ss / 2),
          g, 360 - g, fill=tuple(colour) + (255,), width=int(th * ss))
    for a in (g, -g):          # round caps at the gap
        x = c + rr * math.cos(math.radians(a)); y = c + rr * math.sin(math.radians(a))
        d.ellipse((x - th * ss / 2, y - th * ss / 2, x + th * ss / 2, y + th * ss / 2), fill=tuple(colour) + (255,))
    return big.resize((S, S), Image.LANCZOS)


def background(seed=3, top=BG_TOP, bot=BG_BOT, dots=True):
    """a deep vertical gradient with a faint dot grid and two soft glows"""
    y = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - y) + np.array(bot)[None, None, :] * y) * np.ones((1, W, 1))
    rng = np.random.default_rng(seed)
    for _ in range(2):
        cx, cy, r = rng.uniform(0, W), rng.uniform(300, H - 300), rng.uniform(380, 620)
        col = np.array([(90, 70, 200), (30, 140, 190), (200, 70, 140)][rng.integers(3)])
        yy, xx = np.mgrid[0:H, 0:W]
        g = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r))[..., None]
        arr = arr + g * col * 0.22
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    if dots:
        d = ImageDraw.Draw(im, 'RGBA')
        for yy in range(30, H, 48):
            for xx in range(30, W, 48):
                d.ellipse((xx - 1.6, yy - 1.6, xx + 1.6, yy + 1.6), fill=(255, 255, 255, 22))
    return im


def pill(text, size, fg, bg, pad=(26, 12)):
    t = text_layer(text, size, fg, 'black')
    t = t.crop(t.getbbox())
    box = Q.rrect_img(t.width + 2 * pad[0], t.height + 2 * pad[1], (t.height + 2 * pad[1]) / 2, bg)
    box.alpha_composite(t, (pad[0], pad[1]))
    return box


def tight(im):
    return im.crop(im.getbbox()) if im.getbbox() else im


def mixed(s, size, colour, weight='black', max_w=W - 100, shadow=False):
    """a line of text with emojis in it (the fonts have no emojis): text runs and emojis side by side,
    shrunk to max_w"""
    toks, cur, emo = [], '', ''
    for ch in s:
        if Q.is_text(ch) and not (emo and ord(ch) in (0xFE0F, 0x200D)):
            if emo: toks.append(emo); emo = ''
            cur += ch
        else:
            if cur.strip(): toks.append(cur.strip())
            cur = ''
            emo += ch
    if emo: toks.append(emo)
    if cur.strip(): toks.append(cur.strip())
    while True:
        im, _ = Q.row_image(toks, size, colour, gap=int(size * 0.22), weight=weight)
        if im.width <= max_w or size < 24: break
        size = int(size * 0.94)
    if shadow:
        sh = Image.new('RGBA', (im.width + 20, im.height + 20), (0, 0, 0, 0))
        a_ = im.getchannel('A').point(lambda v: int(v * 0.5))
        blk = Image.new('RGBA', im.size, (0, 0, 0, 255)); blk.putalpha(a_)
        sh.alpha_composite(blk, (10, 16)); sh = sh.filter(ImageFilter.GaussianBlur(3))
        sh.alpha_composite(im, (10, 10))
        im = sh
    return im


# ================================================================ sounds
def bonk(f=520, dur=0.09):
    """a soft wooden bump"""
    return _tone([f, f * 2.02, f * 3.1], dur, 0.001, dur / 4, [1, 0.3, 0.1])


def poof(rng, dur=0.22):
    n = int(dur * SR)
    s = np.convolve(rng.normal(0, 1, n), np.ones(18) / 18, 'same')
    env = np.exp(-np.arange(n) / (0.06 * SR))
    sweep = _tone([300], dur, 0.002, 0.08) * 0.6
    return (s * env * 1.4 + sweep[:n])


def fanfare():
    out = np.zeros(int(1.6 * SR))
    for j, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
        _place(out, _tone([f, f * 2.01, f * 3], 1.2 - 0.1 * j, 0.004, 0.45, [1, 0.35, 0.1]), 0.09 * j, 0.32)
    return out


def applause(rng, dur=2.4, n=120):
    import m01_ritmo as M
    out = np.zeros(int((dur + 0.3) * SR))
    for _ in range(n):
        _place(out, M.make_clap(rng), rng.uniform(0, dur) ** 1.2 / dur ** 0.2, rng.uniform(0.03, 0.12))
    return out


# ================================================================ a Short
class Short:
    """subclass: name, title, setup(), on_pair(), over(), state(), draw_world(), board()"""
    name = 's00'
    title = '¿QUIÉN GANA?'
    ask = 'Elige uno y comenta 👇'
    series = None                 # e.g. 'EPISODIO 1'
    seed = 0
    t_max = 40.0                  # stop the simulation here whatever happens
    after = 1.2                   # seconds the world keeps moving after the result, before the card
    card_time = 3.6               # the winner card
    loop_time = 0.6               # cross-fade back to the first frame
    bpm = 118
    music_gain = 0.55
    hit_f = (380, 760)            # pitch range of the bumps

    def __init__(self, seed=None):
        if seed is not None: self.seed = seed
        self.rng = np.random.default_rng(self.seed)
        self.w = World()
        self.w.pair_cb = self.on_pair
        self.events = []          # (t, kind, data): eliminations etc. for sound and drawing
        self.result = None        # set by the game when it is decided
        self.t_result = None
        self.setup()

    # -------- to override
    def setup(self): pass
    def on_pair(self, i, j, speed): pass
    def logic(self, t): pass
    def over(self, t): return None
    def state(self): return {}
    def draw_world(self, img, snap, t): pass
    def board(self, img, snap, t): pass
    def card(self, img, t, u): pass

    # -------- simulate the whole thing
    def simulate(self, quick=False):
        self.snaps = []
        f = 0
        while True:
            t = f / FPS
            if self.result is None:
                r = self.over(t)
                if r is not None:
                    self.result, self.t_result = r, t
            if self.result is not None and t >= self.t_result + self.after: break
            if t >= self.t_max and self.result is None:
                self.result, self.t_result = self.timeout(), t
            if not quick: self.snaps.append(self.snapshot(t))
            for _ in range(SUB):
                self.w.step()
                self.logic(self.w.t)
            f += 1
        self.t_card = len(self.snaps) / FPS if not quick else t
        self.total = self.t_card + self.card_time + self.loop_time
        return self.result, self.t_result

    def timeout(self):
        return None

    def snapshot(self, t):
        w = self.w
        s = dict(P=w.P.copy(), alive=w.alive.copy(), spin=w.spin.copy(),
                 segs=[(sg.a.copy(), sg.b.copy()) for sg in w.segs],
                 rings=[(rg.ang, rg.broken) for rg in w.rings],
                 bowls=[b.R for b in w.bowls])
        s.update(self.state())
        return s

    # -------- drawing
    def prepare(self):
        self.bg = background(self.seed + 5)
        self.title_img = fit_text(self.title, 980, 92, fill=INK, weight='black', shadow=(0, 5))
        self.ask_img = mixed(self.ask, 48, GOLD, max_w=940)
        self.series_img = pill(self.series, 34, (20, 24, 60), GOLD) if self.series else None
        self.brand = text_layer(E.BRAND, 30, (255, 255, 255, 120), 'bold')

    def header(self, img, t):
        y = 120
        if self.series_img is not None:
            Q.comp_c(img, self.series_img, W / 2, 128)
            y = 200
        Q.comp_c(img, self.title_img, W / 2, y + 40)
        pulse = 1 + 0.04 * math.sin(t * 7) if t < 4 else 1
        Q.comp_c(img, self.ask_img, W / 2, y + 128, scale=pulse)

    def frame(self, t):
        if t >= self.total - self.loop_time:                         # back to the start: seamless loop
            u = (t - (self.total - self.loop_time)) / self.loop_time
            a = self.frame_at(self.total - self.loop_time - 1e-6)
            b = self.frame_at(0)
            return Image.blend(a, b, ease_out(u))
        return self.frame_at(t)

    def frame_at(self, t):
        img = self.bg.copy()
        k = min(len(self.snaps) - 1, int(t * FPS))
        snap = self.snaps[k]
        self.draw_world(img, snap, t)
        self.header(img, t)
        self.board(img, snap, t)
        Q.comp_c(img, self.brand, W / 2, 1560)
        if t >= self.t_card:
            u = (t - self.t_card)
            veil = Image.new('RGBA', (W, H), (8, 10, 30, int(190 * clamp01(u / 0.4))))
            img.alpha_composite(veil)
            self.card(img, t, u)
        return img.convert('RGB')

    # -------- sound
    def soundtrack(self, path):
        rng = np.random.default_rng(7)
        n = int((self.total + 0.5) * SR)
        buf = np.zeros(n)
        music = Q.music_bed(n, self.bpm) * self.music_gain
        # the music dips under the winner card and comes back for the loop
        g = np.ones(n)
        a, b = int(self.t_card * SR), int((self.t_card + 0.4) * SR)
        g[a:b] = np.linspace(1, 0.35, b - a); g[b:] = 0.35
        buf += music * g
        last = -1
        f0, f1 = self.hit_f
        for (t, kind, i, j, speed) in self.w.hits:
            if t >= self.t_card: break
            if t - last < 0.035: continue
            last = t
            gain = min(1.0, speed / 900) * (0.32 if kind == 'ball' else 0.22)
            if gain < 0.04: continue
            f = f0 + (f1 - f0) * rng.random()
            _place(buf, bonk(f), t, gain)
        self.extra_sound(buf, rng)
        _place(buf, fanfare(), self.t_card + 0.05, 0.8)
        _place(buf, applause(rng), self.t_card + 0.1, 0.9)
        fade = int(0.3 * SR)
        end = int(self.total * SR)
        buf[end - fade:end] *= np.linspace(1, 0.6, fade)
        Q.write_wav(path, buf[:end])
        import clase as C
        C.loudness(path, target=-14.0, ceiling=0.6)

    def extra_sound(self, buf, rng):
        for (t, kind, data) in self.events:
            if kind == 'out':
                _place(buf, poof(rng), t, 0.5)

    # -------- render
    def render(self, stills=None, outdir=None):
        t0 = time.time()
        self.simulate()
        self.prepare()
        outdir = outdir or os.path.join(E.HERE, 'videos')
        os.makedirs(outdir, exist_ok=True)
        base = os.path.join(outdir, self.name)
        if stills:
            for t in stills:
                self.frame(min(t, self.total - 0.01)).save(f'{base}_t{t:05.2f}.png')
            print(f'[{self.name}] result {self.result} at {self.t_result:.1f}s, total {self.total:.1f}s, '
                  f'stills in {time.time() - t0:.1f}s')
            return
        wav = base + '.wav'
        self.soundtrack(wav)
        w = E.Writer(base + '.mp4', wav, crf=22, size=(W, H), aac=AAC)
        nfr = int(round(self.total * FPS))
        for i in range(nfr):
            im = self.frame(i / FPS)
            w.write(im)
            if i == int(1.5 * FPS): im.save(base + '_portada.jpg', quality=90)
        w.close()
        os.remove(wav)
        print(f'[{self.name}] result {self.result} at {self.t_result:.1f}s, {self.total:.1f}s video in '
              f'{time.time() - t0:.1f}s -> {base}.mp4', flush=True)


def main(cls):
    a = sys.argv[1:]
    if '--seeds' in a:
        lo, hi = (int(x) for x in a[a.index('--seeds') + 1].split('-'))
        for s in range(lo, hi + 1):
            g = cls(seed=s)
            r, t = g.simulate(quick=True)
            print(f'seed {s:3d}: {r} at {t:.1f}s', g.describe() if hasattr(g, 'describe') else '', flush=True)
        return
    seed = int(a[a.index('--seed') + 1]) if '--seed' in a else None
    g = cls(seed=seed)
    stills = [float(x) for x in a[a.index('--stills') + 1].split(',')] if '--stills' in a else None
    g.render(stills)
