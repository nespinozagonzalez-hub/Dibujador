"""Reto 2 · ¿Qué molinillo gira al revés?  — estilo serigrafía Bauhaus (lib/bauhaus.py)

Molinillos de viento en los tres primarios y negro, impresos con la serigrafía de la skill (tinta que
multiplica, fuera de registro, poro del papel). Todos giran en el sentido de las agujas del reloj, cada uno a
su ritmo y con rachas; uno gira al revés.
    python3 r02_molinillos.py [--out DIR] [--stills 3,8,15]
"""
import numpy as np
from PIL import Image

from engine import Puzzle, main, put, soft_ellipse
from sheets import cutout
from bauhaus import Bauhaus, YELLOW, RED, BLUE, BLACK, TINT

INKS = [YELLOW, RED, BLUE, BLACK]
S = 84                 # sprite sheet size (px)
R = 36                 # blade radius
STEP = 3               # degrees between cached rotations (4-fold symmetry: 0..87)


def blades(b, cx, cy, r, order):
    """four pinwheel blades: a right triangle per quarter, its outer edge curling into the next quarter"""
    out = []
    for k in range(4):
        a = np.deg2rad(90 * k)
        u = np.array([np.cos(a), -np.sin(a)]); v = np.array([np.cos(a + np.pi / 2), -np.sin(a + np.pi / 2)])
        c = np.array([cx, cy])
        tip = c + u * r
        mid = c + (u * 0.62 + v * 0.62) * r
        m = b.poly([tuple(c + u * 2), tuple(tip), tuple(mid)])
        out.append((m, order[k]))
    return out


def pinwheel(order, seed):
    b = Bauhaus(S, S, seed=seed, misreg=1.0)
    b.paper(margin=0, module=S)
    union = np.zeros((S, S), np.float32)
    for m, ink in blades(b, S / 2, S / 2, R, order):
        b.pull(m, ink, edge=0.5)
        union = np.maximum(union, m)
    pin = b.circle(S / 2, S / 2, 5.2)
    b.pull(pin, BLACK, edge=0.2)
    b.pull(b.circle(S / 2, S / 2, 1.8), TINT, edge=0, opacity=1.0)
    union = np.maximum(union, pin)
    return cutout(b.composite(), union, grow=0.8)


class Pinwheels(Puzzle):
    name = 'r02_molinillos'
    title = ('¿QUÉ MOLINILLO', 'GIRA AL REVÉS?')
    cols, rows = 9, 10
    answer = (2, 4)                    # C5
    seed = 21
    title_fill = '#f6efe0'
    accent = '#e8392f'
    ink = '#1a1917'
    label_fill = '#1a1917'
    label_stroke = '#f0e7d4'
    dim = (240, 231, 212)
    explain = 'Todos giran como el reloj... ¡menos este!'

    def setup(self):
        rng = self.rng
        self.rot = {}
        for v in range(4):
            order = INKS[v:] + INKS[:v]
            base = pinwheel(order, seed=v)
            big = base.resize((S * 2, S * 2), Image.LANCZOS)
            for a in range(0, 90, STEP):
                im = big.rotate(a, Image.BICUBIC)            # PIL: positive = counter-clockwise
                self.rot[v, a] = im.resize((S, S), Image.LANCZOS)
        self.shadow = soft_ellipse(26, 5, (60, 40, 20), 0.28)
        self.cell = {}
        for c, r in self.grid.cells():
            w0 = rng.uniform(80, 170)                         # degrees per second
            self.cell[c, r] = dict(v=int(rng.integers(4)), w0=w0, a0=rng.uniform(0, 90),
                                   gust=rng.uniform(0.25, 0.55) * w0, f=rng.uniform(0.6, 1.4), ph=rng.uniform(0, 6.3),
                                   sign=1 if (c, r) == self.answer else -1)

    def angle(self, st, t):
        """integrated spin: w0 plus a gust term whose derivative never cancels w0 (so it never stops or reverses)"""
        th = st['w0'] * t + st['gust'] / st['f'] * np.sin(st['f'] * t + st['ph'])
        return st['a0'] + st['sign'] * th

    def background(self):
        W, H = 1080, 1920
        b = Bauhaus(W, H, seed=self.seed, misreg=2.4)
        b.paper(margin=40, module=120)
        g = self.grid
        # composition: shapes that rhyme with the blades, kept off the grid and out of the title's way
        b.pull(b.sector(1080, 0, 250, 180, 270), RED)
        b.pull(b.circle(115, 160, 70), YELLOW)
        b.pull(b.rect(0, 470, 260, 486), BLACK)
        b.pull(b.rect(820, 470, 1080, 486), BLACK)
        b.pull(b.triangle(-40, 360, 1920, height=330), YELLOW)
        b.pull(b.rect(700, 1600, 1080, 1920), BLUE)
        b.pull(b.circle(880, 1640, 120), RED)
        b.pull(b.rect(0, 1410, 1080, 1424), BLACK)
        # the construction grid, one module per cell
        lines = np.zeros((H, W), np.float32)
        for c in range(g.cols + 1):
            x = g.x0 + c * g.cw
            lines = np.maximum(lines, b.rect(x - 0.8, g.y0, x + 0.8, g.y1))
        for r in range(g.rows + 1):
            y = g.y0 + r * g.ch
            lines = np.maximum(lines, b.rect(g.x0, y - 0.8, g.x1, y + 0.8))
        b.pull(lines, TINT, edge=0)
        # a stick under every pinwheel
        sticks = np.zeros((H, W), np.float32)
        for c, r in g.cells():
            x, y = g.centre(c, r)
            sticks = np.maximum(sticks, b.rect(x - 1.6, y, x + 1.6, y + g.ch * 0.5 - 4))
        b.pull(sticks, BLACK, edge=0.3)
        return b.composite()

    def draw(self, img, t, rev):
        g = self.grid
        for (c, r), st in self.cell.items():
            s = self.pop(t, c, r)
            if s <= 0.01: continue
            x, y = g.centre(c, r)
            a = self.angle(st, t) % 90
            sp = self.rot[st['v'], int(a // STEP) * STEP]
            put(img, self.shadow, x + 3, y + 30, sx=s)
            put(img, sp, x, y, sx=s)


if __name__ == '__main__':
    main(Pinwheels())
