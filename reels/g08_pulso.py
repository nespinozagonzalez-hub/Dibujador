"""g08 -- SIGUE EL PULSO: the hook-series version of the body-percussion game (m01_ritmo.py). The hook is on screen
from the first frame; a demo round (palmas · muslos · palmas · pausa) and a second round that adds clapping above
the head and to one side. It can be followed with the sound off: every falling token carries an icon and the move's
name, the pause falls as a token of its own, and a strip above the lanes shows the bar being played with the
current beat lit. Background: DreamHills at dawn.
    python3 g08_pulso.py [--stills 2,9,20]
Patterns: 8 eighth-note slots per bar; P palmas, M muslos, A arriba, L al lado, R a marked pause, '.' nothing.
"""
import math
import sys

from PIL import Image

import engine as E
import m01_ritmo as M
import quiz as Q
from engine import back_out, clamp01, text_layer

LANES = [('MUSLOS', '🦵', '#2fc983', 'M'), ('PALMAS', '👏', '#ff5c8a', 'P'),
         ('ARRIBA', '🙌', '#45c8ff', 'A'), ('AL LADO', '👐', '#a57bff', 'L')]
PLAN = [
    ('DEMO', 'Palmas · muslos · palmas · pausa', 88, ['P.M.P.R.'] * 4),
    ('RONDA 2', '¡Ahora arriba y al lado!', 96, ['P.M.A.R.', 'P.M.L.R.', 'P.M.A.L.', 'P.M.A.L.']),
]
REST = ('🤫', 'PAUSA', '#8a93b8')


class PulsoLayout(M.Layout):
    def __init__(self, kind):
        super().__init__(kind)
        if self.v:
            self.title = [(150, 64), (232, 58)]
            self.pill_y = 314
            self.strip_y = 404
            self.top = 486
        else:
            self.title = [(58, 52), (112, 40)]
            self.pill_y = 160
            self.strip_y = 160
            self.lane_x0 = 560
            self.top = 214


class Pulso(M.Ritmo):
    name = 'g08_sigue_el_pulso'
    lanes = LANES
    preset = 'dawn'
    title_text = ('CUANDO LA FICHA LLEGUE', 'A LA LÍNEA, ¡HAZ EL GESTO!')
    hint_text = 'Sigue los iconos: ¡también sin sonido!'
    hook = True
    note_labels = True

    def plan(self, long):
        return PLAN

    def layout(self, kind):
        return PulsoLayout(kind)

    def build(self):
        super().build()
        L = self.L
        v = L.v
        cw, ch = (200, 84) if v else (190, 74)
        self.cell_w = cw
        self.cells = {}
        info = {c[3]: (c[1], c[0], c[2]) for c in self.lanes}
        info['R'] = REST
        for code, (emo, lab, col) in info.items():
            for hot in (False, True):
                im = Q.rrect_img(cw, ch, 22, Q.rgba(col, 255 if hot else 120), (255, 255, 255, 255 if hot else 110),
                                 5 if hot else 2)
                e = E.emoji(emo, int(ch * 0.58))
                t = Q.tight(text_layer(lab, int(ch * 0.3), '#ffffff', 'black', stroke=3, stroke_fill=(16, 20, 60)))
                if t.width > cw - e.width - 30:
                    t = t.resize((cw - e.width - 30, int(t.height * (cw - e.width - 30) / t.width)), Image.LANCZOS)
                gx = (cw - e.width - 10 - t.width) / 2
                Q.comp(im, e, gx, (ch - e.height) / 2)
                Q.comp(im, t, gx + e.width + 10, (ch - t.height) / 2)
                self.cells[(code, hot)] = im
        # the pause token: a wide translucent bar across all lanes
        w = L.lanes_x1 - L.lane_x0
        self.rest_img = Q.rrect_img(w, 74 if v else 64, 26, (255, 255, 255, 60), (255, 255, 255, 200), 3)
        lab = Q.tight(text_layer('PAUSA', 34 if v else 30, '#ffffff', 'black', stroke=3,
                                 stroke_fill=(16, 20, 60)))
        e = E.emoji('🤫', 48 if v else 42)
        gx = (w - e.width - 12 - lab.width) / 2
        Q.comp(self.rest_img, e, gx, (self.rest_img.height - e.height) / 2)
        Q.comp(self.rest_img, lab, gx + e.width + 12, (self.rest_img.height - lab.height) / 2)

    def bar_at(self, t):
        """(section, bar start, beat length, pattern) for the bar playing at t (the first bar before the start)"""
        if t < self.sections[0]['t0']:
            s = self.sections[0]
            return s, None, 60 / s['bpm'], s['bars'][0][1]
        for s in self.sections:
            beat = 60 / s['bpm']
            for t0, bar in s['bars']:
                if t0 <= t < t0 + 4 * beat:
                    return s, t0, beat, bar
        s = self.sections[-1]
        return s, None, 60 / s['bpm'], s['bars'][-1][1]

    def frame(self, t):
        img = super().frame(t)
        L = self.L
        if t >= self.t_end_music: return img
        # falling pause tokens
        cx = (L.lane_x0 + L.lanes_x1) / 2
        for tr in self.rests:
            dt = tr - t
            if -0.35 <= dt <= M.LEAD:
                if dt >= 0:
                    y = L.hit - dt / M.LEAD * (L.hit - L.top)
                    E.paste_centered(img, self.rest_img, cx, y, alpha=clamp01((M.LEAD - dt) / 0.25))
                else:
                    u = -dt / 0.35
                    E.paste_centered(img, self.rest_img, cx, L.hit, scale=1 + 0.08 * u, alpha=1 - u)
        # the strip: this bar's four beats, the current one lit
        s, t0, beat, bar = self.bar_at(t)
        cur = int((t - t0) / beat) if t0 is not None else -1
        a = clamp01((t - 0.4) / 0.4)
        n = 4
        gap = 14
        x0 = L.W / 2 - (n * self.cell_w + (n - 1) * gap) / 2 + self.cell_w / 2
        if not L.v:
            return img
        for k in range(n):
            code = bar[2 * k]
            if code == '.': continue
            hot = k == cur
            im = self.cells[(code, hot)]
            sc = 1.0
            if hot:
                u = (t - t0 - k * beat) / beat
                sc = 1.12 - 0.08 * clamp01(u * 2)
            E.paste_centered(img, im, x0 + k * (self.cell_w + gap), L.strip_y, scale=sc, alpha=a)
        return img


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    r = Pulso(opt('--layout', 'v'))
    stills = [float(x) for x in opt('--stills').split(',')] if '--stills' in a else None
    r.render(opt('--out'), stills)


if __name__ == '__main__':
    main()
