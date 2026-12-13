"""Reto 4 · ¿Qué palabra está mal escrita?  — estilo cuaderno de cuadrícula (lib/notebook.py)

Cincuenta veces «nube» escrita a mano con rotulador en un cuaderno de espiral; una de ellas dice «nuve».
En la solución, un lazo de bolígrafo rojo la rodea. (Para clase: ortografía de b / v.)
    python3 r04_palabras.py [--out DIR] [--stills 3,8,15]
"""
import numpy as np

from engine import main
from staged import StagedPuzzle
from notebook import Notebook, INK, RED, MINT

W, H = 1080, 1920
WORD, TYPO = 'nube', 'nuve'


class Words(StagedPuzzle):
    name = 'r04_palabras'
    title = ('¿QUÉ PALABRA', 'ESTÁ MAL ESCRITA?')
    cols, rows = 5, 10
    answer = (3, 7)                     # D8
    seed = 41
    grid_box = (140, 990, 610, 1400)
    accent = '#ffd84a'
    ink = '#1b2430'
    label_fill = '#2a3a52'
    label_stroke = '#f8f8f4'
    dim = (236, 238, 236)
    explain = 'Se escribe «nube», con B'
    ring = False

    def setup(self):
        rng = self.rng
        self.hand = {cr: (rng.uniform(-3.5, 3.5), rng.uniform(-5, 5), rng.uniform(-4, 4), rng.uniform(0.94, 1.06))
                     for cr in self.grid.cells()}

    def stages(self):
        g = self.grid
        nb = Notebook(W, H, seed=self.seed)
        nb.desk()
        nb.notebook(46, 488, 1034, 1890, tabs=((MINT, 760), ('#efe596', 900), ('#e9a79f', 1040)), margin=56,
                    header=60)
        nb.binding()
        nb.stain(930, 1700, 70, strength=0.22)
        nb.text('Dictado · martes', 1000, 548, 30, '#5d6a7c', 'hand', anchor='rs', medium='pencil')
        empty = nb.composite()
        for (c, r), (rot, dx, dy, k) in self.hand.items():
            x, y = g.centre(c, r)
            nb.text(TYPO if (c, r) == self.answer else WORD, x + dx, y + dy + 12, 54 * k, INK, 'hand', anchor='ms',
                    rot=rot)
        done = nb.composite()
        x, y = g.centre(*self.answer)
        nb.pen_loop(x, y + 2, g.cw * 0.5, g.ch * 0.48, width=4.6, colour=RED)
        mark = nb.composite()
        return empty, done, mark


if __name__ == '__main__':
    main(Words())
