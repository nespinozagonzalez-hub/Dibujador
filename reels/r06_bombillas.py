"""Reto 6 · ¿Qué bombilla no se enciende nunca?  — estilo synthwave retro (lib/synthwave.py)

Noventa bombillas sobre un cielo synthwave con sol rayado y suelo de neón. Se encienden y apagan al azar
(con su parpadeo al arrancar y su halo de luz); una no se enciende nunca.
    python3 r06_bombillas.py [--out DIR] [--stills 3,8,15]
"""
import numpy as np
from PIL import Image, ImageFilter

from engine import Puzzle, main, events, put, art_rgba
from sticker import Art
from synthwave import Synthwave, MAGENTA

W, H = 1080, 1920
HUES = ['#ffd84a', '#ff5ad1', '#46e8ff', '#ff8a3d']
SW, SH = 64, 84


def bulb(hue, on, seed=0):
    """an upright light bulb, base at the bottom: globe, neck, screw thread, contact"""
    a = Art(SW, SH, seed)
    cx = SW / 2
    globe = np.maximum(a.circle(cx, 30, 23), a.poly([(cx - 15, 44), (cx + 15, 44), (cx + 10, 58), (cx - 10, 58)]))
    if on:
        a.radial(globe, '#ffffff', hue, cx - 3, 26, 30)
        a.fill(a.ring(cx, 30, 21.5, 2.5), '#ffffff', 0.55, clip=True)
        fil = a.line([(cx - 7, 46), (cx - 6, 30), (cx - 3, 25), (cx, 30), (cx + 3, 25), (cx + 6, 30), (cx + 7, 46)], 2.4)
        a.fill(fil, '#fffbe6')
    else:
        a.radial(globe, '#3a2c63', '#1d1538', cx - 6, 22, 30)
        a.fill(a.ring(cx, 30, 21.5, 2.2), '#8f7bd0', 0.85, clip=True)
        a.fill(a.ellipse(cx - 9, 21, 4, 7, rot=20), '#cfc2ff', 0.55, clip=True)
        fil = a.line([(cx - 7, 46), (cx - 6, 30), (cx - 3, 25), (cx, 30), (cx + 3, 25), (cx + 6, 30), (cx + 7, 46)], 1.8)
        a.fill(fil, '#7d6a9a')
    # screw base
    for k, y in enumerate(range(58, 74, 4)):
        a.fill(a.rrect(cx - 11 + k * 0.4, y, cx + 11 - k * 0.4, y + 4.2, 2), '#b8b6c8' if k % 2 == 0 else '#7d7b92')
    a.fill(a.rrect(cx - 6, 73, cx + 6, 79, 3), '#3d3a4f')
    return art_rgba(a)


def halo(hue, r=58):
    """soft light round a lit bulb (pasted with alpha: on the night sky it reads as glow)"""
    s = int(r * 2.6)
    im = Image.new('RGBA', (s, s), hue)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    d = np.hypot(xx - s / 2, yy - s / 2) / r
    a = np.exp(-d ** 2 * 1.6) * 0.75 + np.exp(-d * 2.2) * 0.25
    a = np.clip(a * np.clip((1.28 - d) / 0.45, 0, 1) ** 2, 0, 1)      # fade to nothing before the square's edge
    im.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    return im


class Bulbs(Puzzle):
    name = 'r06_bombillas'
    title = ('¿QUÉ BOMBILLA', 'NO SE ENCIENDE NUNCA?')
    cols, rows = 9, 10
    answer = (7, 3)                     # H4
    seed = 61
    title_fill = '#ffffff'
    accent = '#ff5ad1'
    ink = '#12062a'
    label_fill = '#bfe9ff'
    dim = (6, 2, 18)
    explain = 'Todas se encienden... ¡menos esta!'

    def setup(self):
        rng = self.rng
        self.off = [bulb(h, False, k) for k, h in enumerate(HUES)]
        self.on = [bulb(h, True, k) for k, h in enumerate(HUES)]
        self.glow = [halo(h) for h in HUES]
        end = self.timing.total + 1
        self.cell = {}
        for c, r in self.grid.cells():
            hue = int(rng.integers(len(HUES)))
            if (c, r) == self.answer:
                ons = []
            else:
                ons = events(rng, self.timing.t_play - 0.6, end, (1.6, 3.6), (0.0, 2.2), 3)
            self.cell[c, r] = dict(hue=hue, ons=ons, durs=[rng.uniform(0.7, 1.5) for _ in ons])

    def level(self, st, t):
        """0..1 brightness: a stutter when it switches on, a quick fade when it goes off"""
        for s, d in zip(st['ons'], st['durs']):
            u = t - s
            if 0 <= u < d + 0.15:
                if u < 0.05: return 1.0
                if u < 0.09: return 0.0
                if u < 0.13: return 1.0
                if u < d: return 1.0
                return 1 - (u - d) / 0.15
        return 0.0

    def background(self):
        g = self.grid
        s = Synthwave(W, H, seed=self.seed, horizon=1500, vp_x=540, focal=900, eye=3.2, record=False)
        s.sky(stops=[(0.0, '#03010f'), (0.35, '#0b0428'), (0.62, '#1d0942'), (0.8, '#3c0f5c'), (0.93, '#8a1d6e'),
                     (1.0, '#ff6a6a')])
        s.stars(n=900, bright=10, y_max=g.y0 - 20)
        s.sun(540, 1500, 210, bands=7, band_top=0.3)
        s.floor(MAGENTA, spacing=(2.2, 2.4), width=0.07)
        img = s.composite()
        # a hook and a cord above every bulb: a string of fairground lights
        cord = Image.new('L', (W, H), 0)
        from PIL import ImageDraw
        d = ImageDraw.Draw(cord)
        for r in range(g.rows):
            y = g.y0 + r * g.ch + 6
            pts = []
            for i in range(0, 181):
                x = g.x0 - 30 + (g.x1 - g.x0 + 60) * i / 180
                u = ((x - g.x0) / g.cw) % 1.0
                pts.append((x, y + 7 * np.sin(np.pi * u) ** 2))
            d.line(pts, fill=150, width=2)
        cord = cord.filter(ImageFilter.GaussianBlur(0.6))
        img.paste(Image.new('RGB', (W, H), (120, 90, 170)), (0, 0), cord)
        return img

    def draw(self, img, t, rev):
        g = self.grid
        for (c, r), st in self.cell.items():
            s = self.pop(t, c, r)
            if s <= 0.01: continue
            x, y = g.centre(c, r)
            lv = self.level(st, t)
            h = st['hue']
            if lv > 0.02:
                put(img, self.glow[h], x, y - 4, sx=s, alpha=lv)
            put(img, self.off[h], x, y + 2, sx=s)
            if lv > 0.02:
                put(img, self.on[h], x, y + 2, sx=s, alpha=lv)


if __name__ == '__main__':
    main(Bulbs())
