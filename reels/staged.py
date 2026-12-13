"""staged — cells painted by a style canvas in stages (chalk, notebook, letterpress ...).

The style paints the empty board (stage 0), then every cell, then an answer mark (circle, loop ...). The reel
writes the rows on during the intro with a left-to-right wipe, keeps the finished board during the countdown,
and at the reveal lets the answer mark appear above the dimming (only the pixels the mark changed).
"""
import numpy as np
from PIL import Image, ImageFilter

from engine import Puzzle, ease_inout


class StagedPuzzle(Puzzle):
    write_start = 0.35      # s: first row starts
    write_step = 0.11       # s between rows
    write_dur = 0.32        # s for one row's wipe
    mark_dur = 0.7          # s for the answer mark to wipe on

    def stages(self):
        """return (empty board, finished board, board with the answer mark) as PIL RGB images"""
        raise NotImplementedError

    def background(self):
        empty, done, mark = self.stages()
        self.done = done.convert('RGB')
        self.mark = mark.convert('RGB') if mark is not None else None
        g = self.grid
        self.strips = []
        for r in range(g.rows):
            y0 = int(g.y0 + r * g.ch - 6) if r else int(g.y0 - 10)
            y1 = int(g.y0 + (r + 1) * g.ch + (14 if r == g.rows - 1 else -6))
            box = (int(g.x0 - 30), y0, int(g.x1 + 30), y1)
            self.strips.append((box, self.done.crop(box)))
        if self.mark is not None:
            x0, y0, x1, y1 = g.box(*self.answer, pad=0)
            pad = max(g.cw, g.ch) * 0.75
            self.mbox = tuple(int(v) for v in (x0 - pad, y0 - pad, x1 + pad, y1 + pad))
            a = np.asarray(self.mark.crop(self.mbox), np.float32)
            b = np.asarray(self.done.crop(self.mbox), np.float32)
            d = np.abs(a - b).max(2)
            m = np.clip((d - 6) / 30, 0, 1)
            self.mmask = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
            self.mcrop = self.mark.crop(self.mbox)
            self.mx = np.linspace(0, 1, self.mcrop.width)[None, :]
        self._full_after = self.write_start + (g.rows - 1) * self.write_step + self.write_dur
        return empty.convert('RGB')

    def draw(self, img, t, rev):
        if t >= self._full_after:
            img.paste(self.done)
            return
        for r, (box, strip) in enumerate(self.strips):
            u = (t - self.write_start - r * self.write_step) / self.write_dur
            if u <= 0: continue
            if u >= 1:
                img.paste(strip, box[:2])
                continue
            w = strip.width
            x = np.arange(w, dtype=np.float32)[None, :]
            edge = ease_inout(u) * (w + 60) - 30
            m = np.clip((edge - x) / 30 + 0.5, 0, 1)
            mask = Image.fromarray((np.repeat(m, strip.height, 0) * 255).astype(np.uint8))
            img.paste(strip, box[:2], mask)

    def overlay(self, img, t, rev):
        if self.mark is None: return
        u = ease_inout((t - self.timing.t_rev - 0.15) / self.mark_dur)
        if u <= 0: return
        m = np.asarray(self.mmask, np.float32) / 255
        if u < 1:
            m = m * np.clip((u * 1.3 - self.mx) / 0.15 + 0.5, 0, 1)
        img.paste(self.mcrop, self.mbox[:2], Image.fromarray((m * 255).astype(np.uint8)))
