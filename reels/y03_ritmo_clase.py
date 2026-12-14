"""y03 -- PAUSA ACTIVA: RITMO CON EL CUERPO, the long class for YouTube and the classroom projector (16:9, ~10 min).
The body-percussion play-along of m01_ritmo.py (notes fall down four lanes; when one reaches the line, everyone
does that move) turned into a whole class:

  practice: each move on its own (piernas, palmas, arriba, al lado), only its lane lit;
  eight levels that add moves and speed up (88 -> 116 bpm), each about 45 s;
  a guided rest after every second level: the lanes go dark, the music turns soft and a circle breathes
  (inhale for a bar, exhale for a bar);
  a final challenge at 124 bpm and a slow cool-down.

    python3 y03_ritmo_clase.py                   # -> videos/y03_ritmo_clase_16x9.mp4 (+ _portada, _miniatura)
    python3 y03_ritmo_clase.py --stills 5,40,300 # check a few frames
    python3 y03_ritmo_clase.py --times           # duration and chapters for the YouTube description
    python3 y03_ritmo_clase.py --thumb           # the YouTube thumbnail, 1280x720
A bar is 8 eighth-note slots: M piernas, P palmas, A arriba, L al lado, '.' nothing. Change PLAN and render again.
"""
import os
import sys

import engine as E
import quiz as Q
from engine import clamp01, ease_inout, text_layer
import clase as C
import m01_ritmo as M

REST = ('DESCANSO', 'Respira hondo', 80, ['........'] * 7)
PLAN = [  # (title, subtitle, bpm, bars)
    ('PIERNAS', 'Palmada en los muslos', 84, ['M...M...', 'M.M.M.M.', 'M.M.M.M.']),
    ('PALMAS', 'Aplauso', 84, ['P...P...', 'P.P.P.P.', 'P.P.P.P.']),
    ('ARRIBA', 'Aplauso sobre la cabeza', 84, ['A...A...', 'A.A.A.A.', 'A.A.A.A.']),
    ('AL LADO', 'Aplauso hacia un lado', 84, ['L...L...', 'L.L.L.L.', 'L.L.L.L.']),
    ('NIVEL 1', 'Piernas y palmas', 88, ['M.P.M.P.'] * 8 + ['M.M.P...'] * 4 + ['M.P.M.P.'] * 4 + ['M.M.P.P.'] * 4),
    ('NIVEL 2', '¡Arriba!', 90, ['M.P.A...'] * 8 + ['M.P.M.A.'] * 6 + ['M.P.A.P.'] * 6),
    REST,
    ('NIVEL 3', 'Al lado', 92, ['M.P.L...'] * 6 + ['M.P.L.A.'] * 8 + ['M.P.A.L.'] * 6),
    ('NIVEL 4', 'Los cuatro', 96, ['M.P.A.L.'] * 6 + ['M.P.L.A.'] * 6 + ['MMP.A.L.'] * 8),
    REST,
    ('NIVEL 5', 'Contratiempo', 100, ['M..PM.P.'] * 8 + ['M..PA...'] * 6 + ['M..PL.A.'] * 6),
    ('NIVEL 6', '¡Más rápido!', 108, ['M.P.A.L.'] * 8 + ['MMP.MMP.'] * 6 + ['M.P.L.A.'] * 6),
    REST,
    ('NIVEL 7', 'Dobles', 112, ['MMPPA.A.'] * 8 + ['MMPPL.L.'] * 6 + ['MMPPA.L.'] * 6),
    ('NIVEL 8', 'Al revés', 116, ['L.A.P.M.'] * 8 + ['A.L.P.M.'] * 6 + ['L.A.P.M.'] * 6),
    REST,
    ('RETO FINAL', '¡Todo junto y rápido!', 124, ['M.P.A.L.'] * 4 + ['MMP.A.L.'] * 4 + ['MMPPA.L.'] * 4 +
     ['M.P.L.A.'] * 4 + ['MMPPAALL'] * 4 + ['M.P.A.L.'] * 4),
    ('VUELTA A LA CALMA', 'Despacio…', 76, ['M...P...'] * 6 + ['A.......'] * 2),
]


class RitmoClase(M.Ritmo):
    name = 'y03_ritmo_clase'
    preset = 'noon'
    crf = 25        # keeps the 10 minutes under 100 MB (GitHub's limit for one file)
    # ten minutes of loud claps: ffmpeg's AAC temporal noise shaping and noise substitution blow their peaks up
    # past 0 dB (+5 dBTP measured), so both go off and the limiter leaves more room
    aac = ('-aac_tns', '0', '-aac_pns', '0')
    title_text = ('PAUSA ACTIVA', 'RITMO CON EL CUERPO · 10 MINUTOS')

    def __init__(self, kind='h'):
        super().__init__(kind, long=False)
        for s in self.sections:
            s['calm'] = not s['lanes']
        L = self.L
        r = 210
        self.breath = Q.circle_img(r, (255, 255, 255, 70), (255, 255, 255, 200), 6)
        self.breath_txt = {w: text_layer(w, 64, '#ffffff', 'black', stroke=5, stroke_fill=(20, 24, 70))
                           for w in ('INHALA', 'EXHALA')}
        self.breath_y = (L.top + L.hit) / 2 + 40

    def plan(self, long):
        return PLAN

    def frame(self, t):
        img = super().frame(t)
        si = self.section_at(t)
        if si is None or not self.sections[si]['calm']: return img
        s = self.sections[si]
        bar = 4 * 60 / s['bpm']
        k = (t - s['t0']) / bar - 1                          # the first bar shows the banner
        if k < 0 or t > s['t1'] - 0.3: return img
        a = clamp01(k * 3) * clamp01((s['t1'] - 0.3 - t) / 0.4)
        inhale = int(k) % 2 == 0
        u = ease_inout(k % 1)
        sc = 0.5 + 0.5 * (u if inhale else 1 - u)
        cx = (self.L.lane_x0 + self.L.lanes_x1) / 2
        E.paste_centered(img, self.breath, cx, self.breath_y, scale=sc, alpha=a)
        E.paste_centered(img, self.breath_txt['INHALA' if inhale else 'EXHALA'], cx, self.breath_y, alpha=a)
        return img

    def soundtrack(self, path):
        super().soundtrack(path)
        C.loudness(path, ceiling=0.6)

    def chapters(self):
        names = {'PIERNAS': 'Práctica: los 4 movimientos', 'DESCANSO': 'Descanso: respira',
                 'RETO FINAL': 'Reto final', 'VUELTA A LA CALMA': 'Vuelta a la calma'}
        ch = []
        for i, s in enumerate(self.sections):
            if s['title'] in ('PALMAS', 'ARRIBA', 'AL LADO'): continue
            nm = names.get(s['title'], f'{s["title"].title()} · {s["sub"].lower()}')
            ch.append((0.0 if i == 0 else s['t0'], nm))
        return ch


def main():
    a = sys.argv[1:]
    r = RitmoClase('h')
    tpath = os.path.join(E.HERE, 'videos', r.name + '_16x9_miniatura.jpg')
    if '--times' in a:
        print(f'total {r.total:.1f}s = {int(r.total // 60)}:{int(r.total % 60):02d}')
        for t, nm in r.chapters():
            print(f'{int(t // 60)}:{int(t % 60):02d} {nm}')
        return
    if '--thumb' in a:
        M.thumbnail(r, tpath, 'UNA CLASE COMPLETA DE RITMO CON EL CUERPO')
        return
    stills = [float(x) for x in a[a.index('--stills') + 1].split(',')] if '--stills' in a else None
    r.render(None, stills)
    if not stills:
        M.thumbnail(r, tpath, 'UNA CLASE COMPLETA DE RITMO CON EL CUERPO')


if __name__ == '__main__':
    main()
