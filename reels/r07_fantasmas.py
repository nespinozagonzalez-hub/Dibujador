"""Reto 7 · ¿Qué fantasma no desaparece nunca?  — estilo acuarela (lib/watercolor.py)

Fantasmitas pintados en acuarela (el blanco es el papel reservado, sombras en lavado violeta, bordes húmedos)
flotando sobre una noche de lavados índigo con luna levantada del papel. Todos se desvanecen de vez en cuando
y vuelven; uno no desaparece nunca.
    python3 r07_fantasmas.py [--out DIR] [--stills 3,8,15]
"""
import numpy as np

from engine import Puzzle, main, events, put, soft_ellipse
from sheets import cutout
from watercolor import Watercolor, hexc
from core import polygon_mask, blob_pts

W, H = 1080, 1920
SW, SH = 84, 92


def ghost_pts(cx, top, w, h, waves=3, lean=0.0, arm=0):
    """dome, straight-ish sides, a hem of `waves` scallops; optional little arm (-1 left, 1 right)"""
    r = w / 2
    t = np.linspace(np.pi, 2 * np.pi, 40)
    dome = [(cx + r * np.cos(a), top + r + r * np.sin(a)) for a in t]
    right = [(cx + r + lean * 4 + 1.5 * np.sin(k), top + r + (h - r) * k / 10) for k in np.linspace(0, 10, 11)][1:]
    hem = []
    for i in range(waves * 12 + 1):
        u = i / (waves * 12)
        x = cx + r + lean * 4 - u * (2 * r + lean * 4)
        y = top + h - 6 * abs(np.sin(np.pi * u * waves)) + 2
        hem.append((x, y))
    left = [(cx - r - 1.5 * np.sin(k), top + h - (h - r) * k / 10) for k in np.linspace(0, 10, 11)][1:]
    pts = dome + right + hem + left
    if arm:
        ax = cx + arm * (r + 1)
        pts = pts[:40] + [(ax, top + r + 8), (ax + arm * 11, top + r + 2), (ax + arm * 10, top + r + 12), (ax, top + r + 18)] + pts[40:] if arm > 0 else pts
    return np.array(pts, np.float32)


def ghost(kind, seed):
    w = Watercolor(SW, SH, seed=seed)
    w.paper()
    cx = SW / 2
    pts = ghost_pts(cx, 8, 50, 70, waves=3 + kind % 2, lean=(kind - 1) * 0.6, arm=(1 if kind == 2 else 0))
    hard = polygon_mask(SH, SW, pts, ss=3)
    body = w.soften(hard, 1.2, 0.12)
    w.glaze(body, hexc('#dfe6ff'), 0.25, edge=0.5, gran=0.2)
    shade = np.clip(body - np.roll(np.roll(body, -5, 1), -4, 0), 0, 1) + body * np.clip((w.XX - cx) / 40, 0, 1) * 0.5
    w.glaze(w.soften(np.clip(shade, 0, 1), 2.0, 0.2), hexc('#8c8fd0'), 0.5, edge=0.4, gran=0.4)
    ex = [cx - 9, cx + 9] if kind != 1 else [cx - 7, cx + 11]
    for x in ex:
        w.glaze(w.shape(blob_pts(x, 34, 4.2, 6.2, 0.05, 30, seed + int(x)), soft=0.6, ragged=0.05), hexc('#221b38'), 1.25,
                edge=0.2, gran=0.1)
    if kind == 0:
        w.glaze(w.shape(blob_pts(cx + 1, 48, 3.6, 4.6, 0.06, 24, seed + 3), soft=0.6), hexc('#3a2a50'), 1.0, edge=0.3)
    else:
        w.line([(cx - 5, 46), (cx, 49), (cx + 5, 46)], 1.8, hexc('#2a2140'), 0.9)
    for x in (ex[0] - 6, ex[1] + 6):
        w.glaze(w.shape(blob_pts(x, 44, 4.5, 3, 0.1, 24, seed + 5), soft=1.5), hexc('#f2a0b6'), 0.45, edge=0.2)
    return cutout(w.composite(), np.clip(body * 1.15, 0, 1))


class Ghosts(Puzzle):
    name = 'r07_fantasmas'
    title = ('¿QUÉ FANTASMA', 'NO DESAPARECE NUNCA?')
    cols, rows = 9, 10
    answer = (1, 8)                     # B9
    seed = 71
    title_fill = '#ffffff'
    accent = '#b9f26b'
    ink = '#151230'
    label_fill = '#e6e2ff'
    dim = (12, 10, 32)
    explain = 'Los demás se esfuman; este siempre está'

    def setup(self):
        rng = self.rng
        self.sprites = [ghost(k, 10 + k) for k in range(3)]
        self.shadow = soft_ellipse(18, 4, (10, 8, 30), 0.4)
        end = self.timing.total + 1
        self.cell = {}
        for c, r in self.grid.cells():
            gone = [] if (c, r) == self.answer else events(rng, self.timing.t_play - 0.8, end, (2.3, 4.3), (0.0, 2.6), 3)
            self.cell[c, r] = dict(kind=int(rng.integers(3)), gone=gone, hold=[rng.uniform(0.4, 0.8) for _ in gone],
                                   f=rng.uniform(0.45, 0.75), ph=rng.uniform(0, 1), sway=rng.uniform(0.3, 0.5))

    def alpha(self, st, t):
        for s, d in zip(st['gone'], st['hold']):
            u = t - s
            if 0 <= u < 0.35: return 1 - u / 0.35
            if 0.35 <= u < 0.35 + d: return 0.0
            if 0.35 + d <= u < 0.7 + d: return (u - 0.35 - d) / 0.35
        return 1.0

    def background(self):
        g = self.grid
        w = Watercolor(W, H, seed=self.seed)
        w.paper()
        w.gradient_wash(0, H, top=hexc('#1a1d4a'), bottom=hexc('#5a3f7e'), strength=0.96, soft_bottom=1, gran=0.35)
        w.gradient_wash(0, 900, top=hexc('#262a66'), bottom=hexc('#4a4a8a'), strength=0.35, gran=0.3)
        # the moon and its halo lifted back out of the wash, then a warm glaze
        moon = w.shape(blob_pts(930, 160, 62, 62, 0.02, 90, 3), soft=1.5, ragged=0.08)
        w.lift(w.soften(np.clip(1 - np.hypot(w.XX - 930, w.YY - 160) / 190, 0, 1), 20, 0.3), 0.22)
        w.lift(moon, 0.92)
        w.glaze(moon, hexc('#f5e2a6'), 0.45, edge=0.6, gran=0.3)
        w.glaze(w.blobs([(915, 150, 14, 10), (950, 180, 9, 7), (905, 190, 7, 5)]), hexc('#d8c48a'), 0.35, edge=0.5)
        # wisps of cloud lifted out
        w.lift(w.blobs([(250, 120, 160, 22), (380, 140, 120, 16), (700, 1480, 200, 18)], rough=0.3, soft=10), 0.18)
        # stars: tiny lifts
        r = np.random.default_rng(5)
        st = np.zeros((H, W), np.float32)
        for _ in range(90):
            x, y = r.uniform(0, W), r.uniform(0, 520) if r.random() < 0.7 else r.uniform(1390, 1560)
            st = np.maximum(st, np.clip(r.uniform(1.0, 2.4) - np.hypot(w.XX - x, w.YY - y), 0, 1))
        w.lift(st, 0.75)
        # hills, a bare tree and the graveyard at the bottom
        hill = np.clip((w.YY - (1640 + 50 * np.sin(w.XX / 210 + 1.3) + 25 * np.sin(w.XX / 90))) / 3, 0, 1)
        w.glaze(w.soften(hill, 3, 0.3), hexc('#2b2048'), 0.9, edge=0.7, gran=0.4)
        hill2 = np.clip((w.YY - (1730 + 40 * np.sin(w.XX / 160 + 4.1))) / 3, 0, 1)
        w.glaze(w.soften(hill2, 3, 0.3), hexc('#17122b'), 0.95, edge=0.7, gran=0.4)
        for x, y, ww, hh in ((150, 1700, 46, 70), (260, 1690, 38, 56), (820, 1720, 44, 64), (930, 1700, 36, 52)):
            pts = [(x - ww / 2, y + hh / 2)] + [(x + ww / 2 * np.cos(a), y - hh / 2 + ww / 2 - ww / 2 * np.sin(a))
                                                 for a in np.linspace(np.pi, 0, 20)] + [(x + ww / 2, y + hh / 2)]
            w.glaze(w.shape(pts, soft=1.2), hexc('#120d22'), 1.1, edge=0.5)
        for pts, wd in (([(60, 1700), (70, 1560), (60, 1460), (90, 1380)], 9), ([(68, 1560), (120, 1500), (170, 1480)], 5),
                        ([(64, 1480), (30, 1420)], 4), ([(1010, 1720), (1000, 1600), (1030, 1500)], 8),
                        ([(1003, 1600), (960, 1550), (930, 1540)], 4)):
            w.stroke(pts, wd, hexc('#120d22'), 1.0, dry=0.15, taper=(0.0, 0.8))
        return w.composite()

    def draw(self, img, t, rev):
        g = self.grid
        for (c, r), st in self.cell.items():
            s = self.pop(t, c, r)
            if s <= 0.01: continue
            x, y = g.centre(c, r)
            a = self.alpha(st, t)
            fy = 3.5 * np.sin(2 * np.pi * (t * st['f'] + st['ph']))
            fx = 2.0 * np.sin(2 * np.pi * (t * st['sway'] + st['ph'] * 0.7))
            put(img, self.shadow, x, y + 34, sx=s * (1 - fy / 30), alpha=a)
            put(img, self.sprites[st['kind']], x + fx, y - 2 + fy, sx=s, alpha=a)


if __name__ == '__main__':
    main(Ghosts())
