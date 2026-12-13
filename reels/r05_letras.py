"""Reto 5 · ¿Dónde se esconde la letra d?  — estilo imprenta de tipos móviles (lib/letterpress.py)

Noventa letras «b» de imprenta, en negro y rojo, con la tinta fuera de registro y la huella del tipo en el
papel; una sola es una «d» (su imagen en el espejo). En la solución la rodea un anillo rojo impreso.
(Para clase: discriminación visual b / d.)
    python3 r05_letras.py [--out DIR] [--stills 3,8,15]
"""
import numpy as np

from engine import main
from staged import StagedPuzzle
from letterpress import Letterpress, RED, BLACK

W, H = 1080, 1920


class Letters(StagedPuzzle):
    name = 'r05_letras'
    title = ('¿DÓNDE SE ESCONDE', 'LA LETRA d?')
    cols, rows = 9, 10
    answer = (6, 2)                     # G3
    seed = 51
    title_fill = '#f4e9cc'
    accent = '#d4402f'
    ink = '#1d1a17'
    label_fill = '#1d1a17'
    label_stroke = '#ecdfbd'
    dim = (236, 224, 192)
    explain = 'La «d» es la «b» en el espejo'
    ring = False
    write_step = 0.09

    def setup(self):
        rng = self.rng
        self.cell = {cr: (RED if rng.random() < 0.3 else BLACK, rng.uniform(-4, 4), rng.uniform(-2, 2),
                          rng.uniform(-2.5, 2.5)) for cr in self.grid.cells()}
        self.cell[self.answer] = (BLACK,) + self.cell[self.answer][1:]       # colour must not give it away

    def stages(self):
        g = self.grid
        lp = Letterpress(W, H, seed=self.seed, misreg=2.6)
        lp.register(BLACK, 0, 0, 0)
        lp.register(RED, 2.6, -1.8, 0.04)
        lp.paper(tone=0.45)
        lp.border(34, 34, W - 34, H - 34, BLACK, weight=4.5)
        lp.rule(80, W - 80, 506, 'double', BLACK, 3.0)
        lp.rule(80, W - 80, g.y1 + 26, 'double', BLACK, 3.0)
        lp.press(BLACK)
        for x, y in ((70, 70), (W - 70, 70), (70, H - 70), (W - 70, H - 70)):
            lp.star(x, y, 13, RED)
        lp.press(RED)
        empty = lp.composite()
        for (c, r), (ink, rot, dx, dy) in self.cell.items():
            x, y = g.centre(c, r)
            ch = 'd' if (c, r) == self.answer else 'b'
            lp.text(ch, x + dx, y + dy + 26, 76, 'clarendon', ink, anchor='ms', rot=rot)
        lp.press(BLACK)
        lp.press(RED)
        done = lp.composite()
        x, y = g.centre(*self.answer)
        ring = np.clip(lp.ellipse(x, y, g.cw * 0.56, g.ch * 0.56) - lp.ellipse(x, y, g.cw * 0.56 - 7, g.ch * 0.56 - 7), 0, 1)
        lp.lock(ring, RED)
        lp.press(RED)
        mark = lp.composite()
        return empty, done, mark


if __name__ == '__main__':
    main(Letters())
