"""Reto 8 · ¿Qué pez no hace burbujas?  — estilo collage de papel rasgado (lib/papercut.py)

Peces de papel recortado y rasgado (borde blanco del desgarro, textura de cera) nadando en un mar de capas de
papel. Todos sueltan burbujas de vez en cuando y se dan la vuelta; uno se da la vuelta igual pero no hace
nunca burbujas.
    python3 r08_peces.py [--out DIR] [--stills 3,8,15]
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from engine import Puzzle, main, events, put
from sheets import cutout
from papercut import Collage
from core import polygon_mask, blob_pts, blur

W, H = 1080, 1920
SEA = '#2f86bf'
FISH = [('#f39c34', '#d9682a'), ('#f7c948', '#e39a2d'), ('#ef7a85', '#d14d6a'), ('#8fd17e', '#4f9d5c'),
        ('#b59be6', '#7d63c4')]
SW, SH = 96, 68


def fish(body, dark, seed, stripes=True):
    """a paper fish facing right: torn body, tail and fin, two stripes, a dot eye"""
    c = Collage(SW, SH, seed=seed)
    c.background(SEA, texture='paper')
    union = np.zeros((SH, SW), np.float32)
    tail = [(26, 34), (6, 16), (11, 34), (6, 52)]
    union = np.maximum(union, c.piece(tail, dark, 'crayon', torn=0.5, rim=0.9, shadow=0.0))
    fin = [(44, 16), (60, 8), (64, 22)]
    union = np.maximum(union, c.piece(fin, dark, 'crayon', torn=0.4, rim=0.8, shadow=0.0))
    bodym = polygon_mask(SH, SW, blob_pts(52, 35, 30, 19, 0.04, 80, seed), ss=2)
    union = np.maximum(union, c.piece(mask=bodym, colour=body, texture='crayon', torn=0.6, rim=0.9, shadow=0.25))
    if stripes:
        for x in (44, 56):
            st = polygon_mask(SH, SW, [(x - 3, 16), (x + 3, 16), (x + 4, 54), (x - 4, 54)], ss=2) * bodym
            c.piece(mask=st, colour=dark, texture='paper', torn=0.2, rim=0.0, shadow=0.0)
    c.dot(70, 30, 5.2, '#fbf8ef')
    c.dot(71.5, 30, 2.8, '#2b2430')
    c.crayon([(76, 41), (79, 43), (76, 45)], 1.8, '#2b2430', 0.9)
    return cutout(c.composite(), np.clip(blur(union, 1.2) * 1.6, 0, 1))


def bubble(r):
    s = int(r * 2 + 6)
    im = Image.new('RGBA', (s * 4, s * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = 4
    o = 3 * k
    d.ellipse((o, o, o + 2 * r * k, o + 2 * r * k), fill=(220, 240, 255, 60), outline=(240, 250, 255, 235), width=int(1.6 * k))
    d.ellipse((o + r * k * 0.45, o + r * k * 0.4, o + r * k * 0.85, o + r * k * 0.8), fill=(255, 255, 255, 230))
    return im.resize((s, s), Image.LANCZOS)


class Fish(Puzzle):
    name = 'r08_peces'
    title = ('¿QUÉ PEZ', 'NO HACE BURBUJAS?')
    cols, rows = 9, 10
    answer = (4, 5)                     # E6
    seed = 81
    title_fill = '#ffffff'
    accent = '#ffd23f'
    ink = '#0d2a40'
    label_fill = '#eaf6ff'
    dim = (8, 30, 50)
    explain = 'Todos echan burbujas menos este'

    def setup(self):
        rng = self.rng
        right = [fish(b, d, 3 + k) for k, (b, d) in enumerate(FISH)]
        self.sprites = {(k, 1): im for k, im in enumerate(right)}
        self.sprites.update({(k, -1): ImageOps.mirror(im) for k, im in enumerate(right)})
        self.bubbles = [bubble(r) for r in (5, 6.5, 8)]
        end = self.timing.total + 1
        self.cell = {}
        for c, r in self.grid.cells():
            blows = [] if (c, r) == self.answer else events(rng, self.timing.t_play - 0.6, end, (1.4, 3.0), (0.0, 1.8), 3)
            turns = events(rng, 0.0, end, (2.5, 5.5), (0.8, 4.0), 2)
            self.cell[c, r] = dict(kind=int(rng.integers(len(FISH))), face=int(rng.choice([-1, 1])), blows=blows,
                                   turns=turns, f=rng.uniform(0.5, 0.9), ph=rng.uniform(0, 1),
                                   wob=[rng.uniform(0, 6.3) for _ in range(3)])

    def background(self):
        g = self.grid
        c = Collage(W, H, seed=self.seed)
        c.background('#3c97cf', texture='paper')
        xs = np.linspace(-30, W + 30, 50)
        for y0, col, amp, ph in ((420, '#348dc6', 14, 0.3), (900, SEA, 16, 1.8), (1350, '#2775ad', 18, 3.1)):
            pts = [(x, y0 + amp * np.sin(x / 140 + ph)) for x in xs] + [(W + 40, H + 40), (-40, H + 40)]
            c.piece(pts, col, 'paper', torn=0.8, rim=0.7, shadow=0.25)
        # light from the surface: pale paper rays
        for x0, w0 in ((140, 70), (420, 50), (760, 80)):
            c.piece([(x0, -10), (x0 + w0, -10), (x0 + w0 + 160, 560), (x0 + 120, 560)], '#5aaee0', 'paper', torn=0.3,
                    rim=0.0, shadow=0.0)
        # sand, rocks and weed at the bottom
        sand = [(x, 1640 + 22 * np.sin(x / 110 + 0.6)) for x in xs] + [(W + 40, H + 40), (-40, H + 40)]
        c.piece(sand, '#eccf8c', 'crayon', torn=0.8, rim=0.9, shadow=0.35)
        for x, h, col in ((70, 300, '#3f9a5a'), (120, 220, '#58b46c'), (980, 340, '#3f9a5a'), (1030, 240, '#6cc07a'),
                          (860, 170, '#58b46c')):
            P = [(x + 18 * np.sin(k / 2.2 + x), 1700 - h * k / 12) for k in range(13)]
            left = [(px - 14 * (1 - k / 13), py) for k, (px, py) in enumerate(P)]
            right = [(px + 14 * (1 - k / 13), py) for k, (px, py) in enumerate(P)][::-1]
            c.piece(left + right, col, 'crayon', torn=0.5, rim=0.8, shadow=0.3)
        for x, y, r, col in ((240, 1700, 60, '#7d7f94'), (330, 1720, 40, '#9a9cb0'), (760, 1710, 55, '#86889c')):
            c.piece(mask=c.circle_mask(x, y, r) * (c.YY < y + r * 0.3), colour=col, texture='crayon', torn=0.5, rim=0.8,
                    shadow=0.35)
        for x, y, r in ((520, 1500, 9), (548, 1460, 6), (900, 1420, 7), (180, 1440, 8)):
            c.piece(mask=np.clip(c.circle_mask(x, y, r) - c.circle_mask(x, y, r - 2.5), 0, 1), colour='#eaf6ff',
                    texture='paper', torn=0.0, rim=0.0, shadow=0.0)
        return c.composite()

    def face(self, st, t):
        """facing direction and the squash of a turn (scale x goes 1 -> 0 -> 1 around each turn)"""
        f, sx = st['face'], 1.0
        for tt in st['turns']:
            if t >= tt + 0.12: f = -f
            elif t >= tt - 0.12: sx = max(0.08, abs(t - tt) / 0.12)
        return f, sx

    def draw(self, img, t, rev):
        g = self.grid
        for (c, r), st in self.cell.items():
            s = self.pop(t, c, r)
            if s <= 0.01: continue
            x, y = g.centre(c, r)
            f, tx = self.face(st, t)
            wag = 1 + 0.04 * np.sin(2 * np.pi * (t * 2.2 + st['ph']))
            bob = 2.4 * np.sin(2 * np.pi * (t * st['f'] + st['ph']))
            put(img, self.sprites[st['kind'], f], x, y + bob, sx=s * tx * wag * 0.97, sy=s * 0.97)
        # bubbles over the fish (they rise into the row above)
        for (c, r), st in self.cell.items():
            x, y = g.centre(c, r)
            f, _ = self.face(st, t)
            for b in st['blows']:
                for k in range(3):
                    u = (t - b - k * 0.16) / 1.1
                    if not 0 <= u < 1: continue
                    bx = x + f * 36 + 5 * np.sin(u * 7 + st['wob'][k]) + f * 6 * u
                    by = y - 6 - u * 70
                    put(img, self.bubbles[k], bx, by, sx=0.6 + 0.5 * u, alpha=min(1.0, (1 - u) * 3))


if __name__ == '__main__':
    main(Fish())
