"""Reto 10 · ¿Qué pollito no salta nunca?  — estilo dibujo infantil con ceras (lib/crayon.py)

Pollitos dibujados con ceras como los dibujaría un niño (contorno naranja que no cierra del todo, relleno de
garabatos en espiral, puntos apretados para los ojos), cada uno sobre su línea de hierba. Dan saltitos con
estirar y encoger; uno no salta nunca.
    python3 r10_pollitos.py [--out DIR] [--stills 3,8,15]
"""
import numpy as np
from PIL import ImageOps

from engine import Puzzle, main, events, put, soft_ellipse
from sheets import cutout
from crayon import Crayon, COLOURS as C
from core import blur

W, H = 1080, 1920
SW, SH = 96, 92
BODIES = [('yellow', 'orange'), ('lemon', 'orange'), ('yellow', 'red')]


def chick(body, line, seed):
    """a chick facing right, feet at (48, 86)"""
    c = Crayon(SW, SH, seed=seed)
    c.paper(fibres=0.15)
    outline = c.circle(48, 52, 29, 27, lumpy=0.05, amp=1.2)
    m = c.mask(outline)
    c.loops(m, C[body], r=6, width=6, density=0.75, pressure=0.85, mess=0.25)
    c.line(outline, C[line], width=4.2, closed=True, wobble=0.6)
    # wing
    c.line([(36, 56), (44, 66), (54, 60)], C[line], width=3.4)
    # head tuft
    for a, b in (((46, 26), (42, 16)), ((50, 26), (52, 14)), ((54, 27), (61, 19))):
        c.line([a, b], C[line], width=3.0)
    # eye, beak, cheek
    c.dab(62, 44, 3.6, C['black'])
    beak = [(74, 47), (86, 52), (74, 57)]
    c.scribble(c.mask(beak), C['orange'], width=4, reach=None, mess=0.1)
    c.line(beak + [beak[0]], C['red'], width=2.6)
    c.dab(64, 56, 3.0, C['pink'], pressure=0.6)
    # feet
    for x in (42, 56):
        c.line([(x, 77), (x, 85)], C['orange'], width=3.2)
        c.line([(x - 5, 87), (x, 85), (x + 5, 87)], C['orange'], width=3.0)
    reach = np.maximum(c.drawn(0.05), m)
    return cutout(c.composite(), np.clip(blur(reach, 1.6) * 2.4, 0, 1))


class Chicks(Puzzle):
    name = 'r10_pollitos'
    title = ('¿QUÉ POLLITO', 'NO SALTA NUNCA?')
    cols, rows = 9, 10
    answer = (8, 4)                     # I5
    seed = 101
    title_fill = '#ffffff'
    accent = '#ff9f1c'
    ink = '#2a2826'
    label_fill = '#2a2826'
    label_stroke = '#f7f3e9'
    dim = (245, 241, 230)
    explain = 'Todos dan saltitos menos este'

    def setup(self):
        rng = self.rng
        right = [chick(b, l, 5 + k) for k, (b, l) in enumerate(BODIES)]
        self.sprites = {(k, 1): im for k, im in enumerate(right)}
        self.sprites.update({(k, -1): ImageOps.mirror(im) for k, im in enumerate(right)})
        self.shadow = soft_ellipse(24, 4, (60, 50, 30), 0.35)
        end = self.timing.total + 1
        self.cell = {}
        for c, r in self.grid.cells():
            hops = [] if (c, r) == self.answer else events(rng, self.timing.t_play - 0.8, end, (1.3, 3.0), (0.0, 1.8), 3)
            self.cell[c, r] = dict(kind=int(rng.integers(len(BODIES))), face=int(rng.choice([-1, 1])), hops=hops,
                                   high=[rng.uniform(26, 40) for _ in hops], ph=rng.uniform(0, 1), f=rng.uniform(0.4, 0.7))

    def hop(self, st, t):
        """(lift px, scale x, scale y): crouch, launch, stretch in the air, squash on landing"""
        for s, hgt in zip(st['hops'], st['high']):
            u = t - s
            if u < 0 or u > 0.72: continue
            if u < 0.1:
                k = u / 0.1
                return 0.0, 1 + 0.14 * k, 1 - 0.2 * k
            if u < 0.56:
                k = (u - 0.1) / 0.46
                return hgt * 4 * k * (1 - k), 0.92, 1.1
            k = (u - 0.56) / 0.16
            sq = np.sin(np.pi * k)
            return 0.0, 1 + 0.16 * sq, 1 - 0.18 * sq
        return 0.0, 1.0, 1.0

    def background(self):
        g = self.grid
        c = Crayon(W, H, seed=self.seed)
        c.paper()
        # sun and clouds
        sun = c.circle(940, 150, 70, 70)
        c.loops(c.mask(sun), C['yellow'], r=14, width=10)
        c.line(sun, C['orange'], width=8, closed=True)
        for a in np.linspace(0, 2 * np.pi, 11, endpoint=False):
            c.line([(940 + 88 * np.cos(a), 150 + 88 * np.sin(a)), (940 + 128 * np.cos(a), 150 + 128 * np.sin(a))],
                   C['orange'], width=7)
        for cx, cy in ((150, 140), (470, 90)):
            bumps = [(cx - 70, cy + 20), (cx - 60, cy - 15), (cx - 25, cy - 40), (cx + 20, cy - 35), (cx + 55, cy - 10),
                     (cx + 75, cy + 20)]
            c.line(c.wobble(bumps + [(cx, cy + 28)], 2.0), C['blue'] if 'blue' in C else '#3a6fd8', width=7, closed=True)
        # a line of grass under every row
        for r in range(g.rows):
            y = g.y0 + (r + 1) * g.ch - 8
            xs = np.linspace(g.x0 - 30, g.x1 + 30, 40)
            pts = [(x, y + 3 * np.sin(x / 37 + r)) for x in xs]
            c.line(pts, C['green'] if r % 2 == 0 else C['yellowgreen'], width=7)
            for x in np.linspace(g.x0 - 10, g.x1 + 10, 14):
                x += c.rng.uniform(-12, 12)
                c.line([(x - 6, y - 12), (x, y + 2), (x + 6, y - 12)], C['green'], width=4)
        # a hill at the bottom with flowers
        hill = [(-20, 1700), (200, 1660), (520, 1690), (820, 1650), (1100, 1680), (1100, 1940), (-20, 1940)]
        hm = c.mask(c.poly(hill))
        c.scribble(hm, C['yellowgreen'], angle=12, width=18, density=0.7, reach=300)
        c.line(c.wobble(hill[:5], 2.5, closed=False), C['green'], width=8)
        for x, y, col in ((160, 1760, 'red'), (420, 1790, 'pink'), (700, 1770, 'magenta'), (960, 1790, 'red')):
            c.line([(x, y + 40), (x, y)], C['green'], width=5)
            fl = c.circle(x, y - 6, 14, 14)
            c.loops(c.mask(fl), C[col], r=5, width=6)
            c.dab(x, y - 6, 5, C['yellow'])
        return c.composite()

    def draw(self, img, t, rev):
        g = self.grid
        for (c, r), st in self.cell.items():
            s = self.pop(t, c, r)
            if s <= 0.01: continue
            x, _ = g.centre(c, r)
            base = g.y0 + (r + 1) * g.ch - 8
            lift, kx, ky = self.hop(st, t)
            sway = 1.5 * np.sin(2 * np.pi * (t * st['f'] + st['ph']))
            put(img, self.shadow, x, base + 1, sx=s * (1 - lift / 90), alpha=1 - lift / 70)
            put(img, self.sprites[st['kind'], st['face']], x + sway * (lift == 0), base + 6 - lift, sx=s * kx * 0.86,
                sy=s * ky * 0.86, anchor='bottom')


if __name__ == '__main__':
    main(Chicks())
