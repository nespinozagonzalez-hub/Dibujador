"""Reto 9 · ¿Qué reloj se ha parado?  — estilo azulejo de Delft (lib/delft.py)

Una pared de azulejos de Delft pintados a mano en azul cobalto; en 81 de ellos hay pintada una esfera de reloj
con agujas de hierro montadas encima. Todos marcan los segundos (cada uno a su compás, con el pequeño rebote del
tic); uno está parado.
    python3 r09_relojes.py [--out DIR] [--stills 3,8,15]
"""
import numpy as np
from PIL import Image, ImageDraw

from engine import Puzzle, main, put, soft_ellipse
from delft import DelftTile, ellipse_pts

W, H = 1080, 1920
P = 92                                   # tile = cell
GX0, GY0 = 126, 560
NAVY = (22, 32, 78)


def hand_sprite(length, width, tail=0, disc=0, colour=NAVY):
    """a hand pointing up from the centre of a square sprite (rotated per frame)"""
    s = int((length + 6) * 2)
    k = 4
    im = Image.new('RGBA', (s * k, s * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s * k / 2
    d.polygon([(c - width * k / 2, c + tail * k), (c - width * k * 0.32, c - length * k), (c + width * k * 0.32, c - length * k),
               (c + width * k / 2, c + tail * k)], fill=colour + (255,))
    if disc:
        d.ellipse((c - disc * k, c + (tail - disc) * k, c + disc * k, c + (tail + disc) * k), fill=colour + (255,))
    return im.resize((s, s), Image.LANCZOS)


class Clocks(Puzzle):
    name = 'r09_relojes'
    title = ('¿QUÉ RELOJ', 'SE HA PARADO?')
    cols, rows = 9, 9
    answer = (2, 6)                      # C7
    seed = 91
    grid_box = (GX0, GX0 + 9 * P, GY0, GY0 + 9 * P)
    title_fill = '#ffffff'
    accent = '#ffcf3f'
    ink = '#13225a'
    label_fill = '#13225a'
    label_stroke = '#f3f3ee'
    dim = (236, 239, 246)
    explain = 'Su segundero no se mueve'

    def setup(self):
        rng = self.rng
        self.hour = hand_sprite(17, 6.5, tail=4)
        self.minute = hand_sprite(28, 4.6, tail=5)
        self.second = hand_sprite(33, 2.0, tail=10, disc=3.2, colour=(150, 30, 30))
        self.pin = soft_ellipse(4, 4, NAVY, 1.0, 0.6)
        self.cache = {}
        self.cell = {}
        for c, r in self.grid.cells():
            self.cell[c, r] = dict(h=rng.uniform(0, 12), m=rng.uniform(0, 60), s0=int(rng.integers(60)),
                                   ph=rng.uniform(0, 1), stopped=(c, r) == self.answer)

    def rot(self, which, sprite, deg, step=1.0):
        key = (which, int(round(deg / step)) % int(360 / step))
        if key not in self.cache:
            self.cache[key] = sprite.rotate(-key[1] * step, Image.BICUBIC)
        return self.cache[key]

    def background(self):
        g = self.grid
        t = DelftTile(W, H, seed=self.seed, tile=P, joint=3.2, origin=(GX0 % P, GY0 % P), ss=2)
        i_off, k_off = (GX0 - GX0 % P) // P, (GY0 - GY0 % P) // P
        grid_tiles = {(c + i_off, r + k_off) for c, r in g.cells()}
        t.layer('single')
        outside = [tk for tk in t.visible() if tk not in grid_tiles]

        def calm(i, k):
            """tiles under the title, the coordinates and the bottom text: corner ornaments only"""
            x0, y0, x1, y1 = t.rect(i, k)
            return (y1 > 200 and y0 < 500) or (y1 > 1390 and y0 < 1660) or (x1 > 0 and x0 < GX0 and GY0 - P <= y0 < g.y1) \
                or (GY0 - P <= y0 < GY0)
        busy = [tk for tk in outside if not calm(*tk)]
        t.field(tiles=busy, corners='spin', width=1.2, motifs=('tulip', 'ship', 'mill', 'bird', 'fish', 'boat'))
        for (i, k) in outside:
            if not calm(i, k): continue
            x0, y0, x1, y1 = t.rect(i, k)
            for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
                t.corner(cx - sx * t.joint / 2, cy - sy * t.joint / 2, sx, sy, 'spin', P * 0.24, 1.2)
        t.layer('clocks')
        for (i, k) in sorted(grid_tiles):
            x0, y0, x1, y1 = t.rect(i, k)
            for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
                t.corner(cx - sx * t.joint / 2, cy - sy * t.joint / 2, sx, sy, 'dot', P * 0.2, 1.1)
            cx, cy = t.centre(i, k)
            t.closed(ellipse_pts(cx, cy, 37, 37, 0, 56), 1.7)
            t.wash(ellipse_pts(cx, cy, 36, 36, 0, 48), 0.07, pool=0.4)
            t.closed(ellipse_pts(cx, cy, 33.5, 33.5, 0, 48), 0.9, 0.7)
            for h in range(12):
                a = np.deg2rad(h * 30)
                r0 = 26 if h % 3 == 0 else 29
                t.line((cx + r0 * np.sin(a), cy - r0 * np.cos(a)), (cx + 32 * np.sin(a), cy - 32 * np.cos(a)),
                       1.8 if h % 3 == 0 else 1.1)
        t.fire()
        t.set_wall()
        t.age(craze=0.7, chips=8, specks=0.7, nails=0.3)
        return t.composite()

    def draw(self, img, t, rev):
        g = self.grid
        for (c, r), st in self.cell.items():
            sc = self.pop(t, c, r)
            if sc <= 0.6: continue
            x, y = g.centre(c, r)
            x += 0.5
            if st['stopped']:
                sec = st['s0']
            else:
                tt = t + st['ph']
                n = np.floor(tt)
                u = tt - n
                kick = 1.0 if u > 0.12 else (u / 0.08 if u < 0.08 else 1 + 0.18 * np.sin((u - 0.08) / 0.04 * np.pi))
                sec = st['s0'] + n - 1 + min(kick, 1.18)
            mins = st['m'] + (0 if st['stopped'] else t / 60.0)
            hrs = st['h'] + mins / 720.0
            put(img, self.rot('h', self.hour, hrs * 30), x, y)
            put(img, self.rot('m', self.minute, mins * 6), x, y)
            put(img, self.rot('s', self.second, sec * 6, 0.5), x, y)
            put(img, self.pin, x, y)


if __name__ == '__main__':
    main(Clocks())
