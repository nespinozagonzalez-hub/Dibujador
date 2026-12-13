"""Reto 1 · ¿Qué búho no parpadea nunca?  — estilo vector plano nocturno (lib/flatvector.py)

Noventa búhos posados en ramas bajo la luna. Todos parpadean de vez en cuando y miran a los lados;
uno mira a los lados igual que los demás pero no parpadea nunca.
    python3 r01_buhos.py [--out DIR] [--stills 3,8,15]
"""
import numpy as np

from engine import Puzzle, main, events, pulse, soft_ellipse, put
from sheets import FVSheet
from flatvector import FlatVector, tone, mix, NIGHT, PLUM, BERRY, EMBER, SAND, PINE, CREAM

BODIES = [(PLUM, EMBER), (PINE, SAND), (EMBER, SAND), (BERRY, SAND)]   # body colour, beak colour
SW, SH = 100, 100                                                        # sprite sheet size


def owl(body, beak, openness=1.0, look=0, seed=0):
    """one owl, feet at (50, 95): flat layers, lit from the upper left, no outlines"""
    s = FVSheet(SW, SH, seed=seed)
    cx = 50
    dark = tone(body, -0.22)
    # ear tufts, then the body over them
    s.fill(s.poly([(20, 36), (25, 11), (40, 27)], round=[2, 3, 2]), tone(body, -0.12))
    s.fill(s.poly([(80, 36), (75, 11), (60, 27)], round=[2, 3, 2]), dark)
    b = s.ellipse(cx, 58, 31, 35)
    s.fill(b, body, lift=3)
    s.face(b, (57, 15), (61, 100), dark)
    # wings
    s.fill(s.ellipse(22, 64, 9, 21, rot=-12), tone(body, -0.1), lift=2)
    s.fill(s.ellipse(78, 64, 9, 21, rot=12), tone(body, -0.32), lift=2)
    # belly with chevrons
    belly = s.ellipse(cx, 72, 19, 20)
    s.fill(belly, tone(body, 0.55), lift=2, shadow=0.25)
    for row, (y, xs) in enumerate(((66, (42, 58)), (74, (38, 50, 62)), (82, (44, 56)))):
        for x in xs:
            s.fill(s.poly([(x - 4, y - 2), (x, y + 2), (x + 4, y - 2), (x + 4, y), (x, y + 4), (x - 4, y)]),
                   tone(body, 0.2), texture=0)
    # facial disc and eyes
    for ex in (37, 63):
        s.fill(s.circle(ex, 44, 15), tone(body, 0.32), lift=2, shadow=0.25)
    for ex in (37, 63):
        eye = s.circle(ex, 44, 11.5)
        s.fill(eye, CREAM)
        if openness > 0:
            px = ex + 3.2 * look
            s.fill(s.circle(px, 45, 6.2), NIGHT, texture=0)
            s.fill(s.circle(px - 2.2, 42.6, 2.0), CREAM, texture=0)
        if openness < 1:
            lid_bottom = 44 - 11.5 + 23 * (1 - openness)
            lid = eye & s.rect(ex - 13, 20, ex + 13, lid_bottom)
            s.fill(lid, tone(body, 0.32), texture=0)
            s.fill(s.capsule((ex - 9, lid_bottom), (ex + 9, lid_bottom), 1.3) & s.circle(ex, 44, 12), NIGHT, texture=0)
    # beak and feet
    s.fill(s.poly([(45, 51), (55, 51), (50, 61)], round=[1.5, 1.5, 2]), beak, lift=1, shadow=0.3)
    for fx in (41, 59):
        s.fill(s.capsule((fx - 4, 94), (fx + 4, 94), 3.2), beak)
    return s.rgba()


class Owls(Puzzle):
    name = 'r01_buhos'
    title = ('¿QUÉ BÚHO', 'NO PARPADEA NUNCA?')
    cols, rows = 9, 10
    answer = (5, 6)                    # F7
    seed = 7
    accent = '#ffcf4a'
    ink = '#10173a'
    label_fill = '#e9dfc6'
    dim = (6, 10, 30)
    explain = 'Mira bien: nunca cierra los ojos'

    def setup(self):
        g, rng = self.grid, self.rng
        self.sprites = {}
        for k, (body, beak) in enumerate(BODIES):
            for o in (1.0, 0.45, 0.0):
                for look in (-1, 0, 1):
                    self.sprites[k, o, look] = owl(body, beak, o, look, seed=k)
        self.shadow = soft_ellipse(30, 5, (5, 8, 25), 0.5)
        end = self.timing.total + 1
        self.cell = {}
        for c, r in g.cells():
            kind = int(rng.integers(len(BODIES)))
            blinks = [] if (c, r) == self.answer else events(rng, self.timing.t_play - 1.0, end, (1.3, 3.2), (0.0, 1.8), 3)
            looks = events(rng, 0.0, end, (1.0, 3.0), (0.3, 2.0), 3)
            look_dir = [int(v) for v in rng.integers(-1, 2, len(looks))]
            self.cell[c, r] = dict(kind=kind, blinks=blinks, looks=looks, look_dir=look_dir,
                                   phase=rng.uniform(0, 1), speed=rng.uniform(0.5, 0.8))

    def background(self):
        W, H = 1080, 1920
        fv = FlatVector(W, H, seed=self.seed)
        fv.backdrop(NIGHT)
        fv.glow(540, 1000, 900, 700, tone(NIGHT, 0.12), rings=4, alpha=0.18)
        fv.moon(938, 150, 46, rays=16)
        g = self.grid
        fv.stars(70, box=(0, 0, W, 520), avoid=[(938, 150, 140), (540, 360, 330)])
        fv.stars(40, box=(0, 1380, W, 1650), size=(1.0, 2.4))
        for x, y, r in ((70, 120, 9), (500, 90, 7), (1010, 470, 6), (40, 1460, 6), (1040, 1520, 7)):
            fv.sparkle(x, y, r)
        # a branch under every row
        bark = tone(EMBER, -0.62)
        for r in range(g.rows):
            y = g.y0 + (r + 1) * g.ch - 7
            wob = np.random.default_rng(r).uniform(-3, 3, 5)
            xs = np.linspace(g.x0 - 40, g.x1 + 60, 5)
            for i in range(4):
                fv.fill(fv.capsule((xs[i], y + wob[i]), (xs[i + 1], y + wob[i + 1]), 4.2 - i * 0.3, 4.2 - (i + 1) * 0.3),
                        bark if r % 2 == 0 else tone(bark, 0.06), lift=4, shadow=0.45)
            side = 1 if r % 2 == 0 else -1
            lx = g.x1 + 40 if side == 1 else g.x0 - 30
            for k, (dx, dy, rot) in enumerate(((0, -9, 30), (12, 4, -25))):
                fv.fill(fv.ellipse(lx + dx * side, y + dy, 11, 5, rot=rot * side), tone(PINE, -0.1 * k), lift=2)
        # hills at the bottom
        fv.land([(-60, 1600), (300, 1570), (700, 1615), (1140, 1580)], tone(PLUM, -0.45), lift=8)
        fv.land([(-60, 1690), (420, 1660), (820, 1700), (1140, 1672)], tone(BERRY, -0.5), lift=9)
        for x, h in ((80, 230), (150, 170), (950, 250), (1030, 180)):
            fv.pine(x, 1760, h, tone(PINE, -0.45), tiers=3)
        fv.land([(-60, 1760), (540, 1745), (1140, 1765)], tone(NIGHT, -0.25), lift=10)
        return fv.render()

    def draw(self, img, t, rev):
        g = self.grid
        for (c, r), st in self.cell.items():
            s = self.pop(t, c, r)
            if s <= 0.01: continue
            x, y = g.centre(c, r)
            base = g.y0 + (r + 1) * g.ch - 9
            p = pulse(t, st['blinks'], 0.32)
            o = 1.0 if p is None else (0.45 if p < 0.2 or p > 0.75 else 0.0)
            look = 0
            for tt, d in zip(st['looks'], st['look_dir']):
                if t >= tt: look = d
            bob = 1.6 * np.sin(2 * np.pi * (t * st['speed'] + st['phase']))
            put(img, self.shadow, x, base + 1, sx=s)
            put(img, self.sprites[st['kind'], o, look], x, base + 4 + bob * (o == 1.0), sx=s * 0.86, anchor='bottom')


if __name__ == '__main__':
    main(Owls())
