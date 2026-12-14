"""clase.py -- the pieces shared by the long class games for YouTube (16:9, ~10 min): levels worth points, a
how-to-play card, a points sticker at each reveal, a "write down your points" card after each level, music that
moves up a step at each level, chapters for the description and a mix at about -15 LUFS.

A game is a Quiz subclass that also inherits ClassGame and sets:
    LEVELS   [dict(name='NIVEL 1', sub='Fácil', pts=1, think=7, icon='🌱', items=[...]), ...]
    RULES    [(emoji, line), ...] for the how-to-play card
    NOUN     what the items are called on the cards ('dichos', 'películas')
    make_round(level, item, tag) -> the Round for one item
See y01_dichos_clase.py and y02_peliculas_clase.py.
"""
import wave

import numpy as np

import engine as E
import quiz as Q
from quiz import back_out, clamp01, comp, comp_c, ease_out, circle_img, text_layer, tight

LOUD = -15.0                   # LUFS of the final mix (YouTube turns loud videos down, never quiet ones up)


def pts_word(n):
    return f'{n} punto' + ('s' if n != 1 else '')


def level_short(lv):
    return 'Final' if lv['name'] == 'RONDA FINAL' else lv['name'].title()


def sticker(pts, th, r=58):
    """the coral "+N PUNTOS" sticker of a reveal"""
    st = circle_img(r, th['accent'])
    t = tight(text_layer(f'+{pts}', 56, '#ffffff', 'black'))
    comp(st, t, r - t.width / 2, r - t.height / 2 - 6)
    u = tight(text_layer('PUNTO' if pts == 1 else 'PUNTOS', 16, '#ffffff', 'black'))
    comp(st, u, r - u.width / 2, r + 26)
    return st


def loudness(path, target=LOUD, ceiling=0.78):
    """bring a mono wav to `target` LUFS with a true-peak limiter (in 20 s pieces: the limiter works on whole FFTs).
    `ceiling` leaves room for the AAC encoder, which adds ~1 dB on music and more on loud claps"""
    import capsula as K
    with wave.open(path) as f:
        x = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(np.float64) / 32767

    def limit(y, n=20 * E.SR, pad=int(0.05 * E.SR)):
        out = np.empty_like(y)
        for a in range(0, len(y), n):
            b = min(len(y), a + n)
            lo, hi = max(0, a - pad), min(len(y), b + pad)
            out[a:b] = K.soft_limit(y[lo:hi], ceiling=ceiling)[a - lo:a - lo + b - a]
        return out
    g = 10 ** ((target - K.lufs(x)) / 20)
    y = limit(x * g)
    g *= 10 ** ((target - K.lufs(y)) / 20)                     # the limiter takes a little level: measure again
    Q.write_wav(path, limit(x * g))


class RulesCard(Q.Card):
    """how to play: a title, a row per rule (an emoji and a line), and what each level is worth"""

    def __init__(self, rules, levels, show=10.0):
        super().__init__(None, [], show)
        self.rules, self.levels = rules, levels

    def build(self, Q_, w, h):
        th = Q_.th
        self.title = text_layer('CÓMO JUGAR', 72, th['accent'], 'black')
        self.rows = [(E.emoji(ic, 70), text_layer(tx, 46, th['ink'], 'bold')) for ic, tx in self.rules]
        self.icon_w = max(ic.width for ic, _ in self.rows)
        bw = max(self.icon_w + 30 + tx.width for ic, tx in self.rows)
        self.row_x = (w - bw) / 2
        self.row_y = [196 + 94 * i for i in range(len(self.rows))]
        foot = '  ·  '.join(f'{level_short(lv)} = {pts_word(lv["pts"])}' for lv in self.levels)
        self.foot = E.fit_text(foot, w - 120, 34, fill=th['soft'], weight='bold')

    def draw(self, layer, Q_, s):
        w = layer.width
        k = (s.t - 0.05) / 0.45
        if k > 0: comp_c(layer, self.title, w / 2, 84, clamp01(k * 3), back_out(min(k, 1.0)))
        for i, ((ic, tx), y) in enumerate(zip(self.rows, self.row_y)):
            u = ease_out((s.t - 0.6 - 0.9 * i) / 0.4)
            if u <= 0: continue
            x = self.row_x - (1 - u) * 60
            comp(layer, ic, x + (self.icon_w - ic.width) / 2, y - ic.height / 2, u)
            comp(layer, tx, x + self.icon_w + 30, y - tx.height / 2, u)
        u = ease_out((s.t - 4.6) / 0.5)
        if u > 0: comp_c(layer, self.foot, w / 2, 590 + (1 - u) * 20, u)


class ClassGame:
    """mixin for a Quiz: the levels, cards, music, mix and chapters of a class game"""
    LEVELS, RULES, NOUN, ONE = [], [], 'retos', 'reto'
    outro_show = 7.0

    @classmethod
    def n_items(cls):
        return sum(len(lv['items']) for lv in cls.LEVELS)

    @classmethod
    def max_points(cls):
        return sum(lv['pts'] * len(lv['items']) for lv in cls.LEVELS)

    def make_round(self, lv, item, tag):
        raise NotImplementedError

    def rounds(self, long=False):
        out = [RulesCard(self.RULES, self.LEVELS, 10.0)]
        last = len(self.LEVELS) - 1
        for n, lv in enumerate(self.LEVELS):
            out.append(Q.Card(lv['icon'], [(lv['name'], 'huge', 'accent'),
                                           (f'{lv["sub"]} · cada {self.ONE} vale {pts_word(lv["pts"])}', 'mid', 'ink')],
                              show=3.0))
            for item in lv['items']:
                out.append(self.make_round(lv, item, lv['name'] if n < last else 'FINAL'))
            if n < last:
                out.append(Q.Card('📝', [(f'¡Fin del {lv["name"].lower()}!', 'big', 'ink'),
                                         ('Anoten sus puntos', 'mid', 'accent'),
                                         ('Pausa el video si necesitan más tiempo', 'small', 'soft')], show=4.0))
        return out

    def intro_lines(self, n):
        return [(f'{n} {self.NOUN} · {len(self.LEVELS)} niveles', 'big', 'ink'), ('¿Qué equipo gana?', 'mid', 'accent')]

    def outro_lines(self, n):
        return [('¿Qué equipo ganó?', 'big', 'ink'),
                (f'Puntaje máximo: {self.max_points()} · comenta el tuyo', 'mid', 'accent'),
                (f'Más juegos para la clase en {Q.BRAND}', 'small', 'soft')]

    def level_segs(self):
        return [g for g in self.segs if g.r.kind == 'card' and g.r.lines and g.r.lines[0][1] == 'huge']

    def music(self, n):
        """the bed moves up a step at each level (C, D, E, F), crossfading at the level cards"""
        starts = [g.t0 for g in self.level_segs()]
        bounds = [0.0] + starts[1:] + [n / E.SR]
        out = np.zeros(n)
        xf = int(1.0 * E.SR)
        for i, shift in enumerate((0, 2, 4, 5, 7, 9)[:len(bounds) - 1]):
            a, b = int(bounds[i] * E.SR), min(n, int(bounds[i + 1] * E.SR) + xf)
            seg = Q.music_bed(b - a, self.bpm, shift)
            if b < n: seg[-xf:] *= np.linspace(1, 0, xf)
            out[a:b] += seg
        return out

    def soundtrack(self, path, music=True):
        super().soundtrack(path, music)
        loudness(path)

    def chapters(self):
        """(seconds, name) for the YouTube description"""
        ch = [(0.0, 'Cómo jugar')]
        for g in self.level_segs():
            lv = next(lv for lv in self.LEVELS if lv['name'] == g.r.lines[0][0])
            nm = 'Ronda final' if lv['name'] == 'RONDA FINAL' else lv['name'].title()
            ch.append((g.t0, f'{nm} · {lv["sub"].lower()} ({pts_word(lv["pts"])} por {self.ONE})'))
        ch.append((self.segs[-1].t0, 'Resultados: ¿qué equipo ganó?'))
        return ch


def game_main(cls, thumb=None):
    """python3 yNN_*.py [--times | --thumb | --stills t1,t2,...]"""
    import os
    import sys
    a = sys.argv[1:]
    q = cls('h')
    tpath = os.path.join(E.HERE, 'videos', q.name + '_16x9_miniatura.jpg')
    if '--times' in a:
        print(f'total {q.total:.1f}s = {int(q.total // 60)}:{int(q.total % 60):02d}')
        for t, nm in q.chapters():
            print(f'{int(t // 60)}:{int(t % 60):02d} {nm}')
        return
    if '--thumb' in a:
        q.thumbnail(tpath)
        return
    stills = [float(x) for x in a[a.index('--stills') + 1].split(',')] if '--stills' in a else None
    q.render(None, stills)
    if not stills:
        q.thumbnail(tpath)
