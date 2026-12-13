"""Reto 3 · ¿Qué cuenta está mal?  — estilo pizarra y tiza (lib/chalk.py)

Cuarenta multiplicaciones de las tablas del 2 al 9 escritas con tiza; una tiene el resultado equivocado.
Las filas se escriben al empezar y en la solución un lazo de tiza amarilla rodea la cuenta mal hecha.
    python3 r03_cuentas.py [--out DIR] [--stills 3,8,15]
"""
import numpy as np

from engine import main
from staged import StagedPuzzle
from chalk import Chalkboard, WHITE, YELLOW, PINK, BLUE

W, H = 1080, 1920
WRONG = (7, 8, 54)


class Sums(StagedPuzzle):
    name = 'r03_cuentas'
    title = ('¿QUÉ CUENTA', 'ESTÁ MAL?')
    cols, rows = 4, 10
    answer = (2, 6)                     # C7
    seed = 31
    accent = '#f6e07a'
    ink = '#0d1a13'
    label_fill = '#e9ece2'
    dim = (16, 30, 22)
    explain = '7 × 8 = 56, ¡no 54!'
    grid_box = (112, 968, 560, 1380)
    ring = False

    def setup(self):
        rng = self.rng
        pairs = [(a, b) for a in range(2, 10) for b in range(2, 10) if a != b and {a, b} != {7, 8}]
        pick = rng.permutation(len(pairs))[:self.cols * self.rows]
        self.facts = {}
        for i, (c, r) in enumerate(self.grid.cells()):
            a, b = pairs[pick[i]]
            self.facts[c, r] = (a, b, a * b)
        self.facts[self.answer] = WRONG

    def stages(self):
        g = self.grid
        cb = Chalkboard(W, H, seed=self.seed)
        cb.slate()
        # the last lesson, wiped but not washed
        with cb.erased(keep=0.3, angle=3):
            cb.text('Fracciones', 120, 210, 64)
            cb.text('1/2 + 1/4 = 3/4', 560, 520, 44)
            cb.text('3 × (4 + 2) = 18', 110, 1520, 46)
            cb.text('½', 880, 1460, 90)
        with cb.erased(keep=0.22, angle=-2):
            cb.text('Deberes: pág. 27', 520, 160, 44)
            cb.text('2 · 5 · 10', 620, 1700, 54)
        for pts, w, st in [([(30, 300), (500, 280), (1050, 320)], 150, 0.45),
                           ([(30, 1560), (600, 1540), (1050, 1580)], 160, 0.5)]:
            cb.swipe(pts, w, st, haze=0.05)
        cb.smudge(880, 1280, 200, 80, rot=10, strength=0.35)
        cb.dust(0.8)
        cb.frame()
        TY = cb.tray_y
        cb.chalk_stick(180, TY, 90, WHITE, rot=-1.0)
        cb.chalk_stick(300, TY, 56, YELLOW, rot=1.4, worn='left')
        cb.chalk_stick(410, TY, 70, PINK, rot=-0.4)
        cb.eraser(860, TY + 2)
        empty = cb.composite()
        size = 50
        while max(cb.text_width(f'{a}×{b}={p}', size) for a, b, p in self.facts.values()) > g.cw * 0.8:
            size -= 1
        for (c, r), (a, b, p) in self.facts.items():
            x, y = g.centre(c, r)
            cb.text(f'{a}×{b}={p}', x, y, size, WHITE, anchor='mm', hand=1.0)
        done = cb.composite()
        x, y = g.centre(*self.answer)
        cb.loop(x, y + 2, g.cw * 0.56, g.ch * 0.5, YELLOW, width=5.5, rot=-3)
        mark = cb.composite()
        return empty, done, mark


if __name__ == '__main__':
    main(Sums())
