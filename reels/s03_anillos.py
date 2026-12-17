"""s03 -- ¿QUIÉN ROMPE MÁS ANILLOS? Four animals bounce inside eight rings that turn, each with a gap. The first
animal to slip out through a gap breaks that ring (a point for it) and everyone is then inside the next one.
When the last ring breaks, the animal with the most points wins (a tie goes to whoever broke the last ring).
Every ring that breaks plays the next note of a rising scale.

    python3 s03_anillos.py                 # -> videos/s03_anillos.mp4
    python3 s03_anillos.py --seeds 0-30    # winner and time for each seed
    python3 s03_anillos.py --stills 2,12,24
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import quiz as Q
import sim as S
from sim import W, INK, GOLD, clamp01, ease_out, back_out, text_layer, fit_text

ANIMALS = [('🐱', 'GATO', (255, 176, 72)), ('🐶', 'PERRO', (92, 172, 255)),
           ('🐸', 'RANA', (88, 212, 120)), ('🐵', 'MONO', (236, 112, 160))]
C = np.array((540.0, 895.0))
N_RINGS, R_IN, R_OUT = 8, 104, 492      # rings 56 px apart: a ball (36 px) must fit between two
RB, SPEED = 18, 430
SCALE = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33, 659.25, 783.99, 880.00, 1046.5]


def rainbow(u):
    stops = [(255, 92, 120), (255, 160, 70), (255, 220, 80), (90, 220, 140), (70, 190, 255), (160, 120, 255)]
    x = u * (len(stops) - 1)
    k = min(int(x), len(stops) - 2)
    f = x - k
    return tuple(int(a + (b - a) * f) for a, b in zip(stops[k], stops[k + 1]))


class Anillos(S.Short):
    name = 's03_anillos'
    title = '¿QUIÉN ROMPE MÁS ANILLOS?'
    ask = 'Elige tu animal y comenta 👇'
    series = 'RONDA 1'
    seed = 0
    hit_f = (500, 900)
    after = 1.4

    def setup(self):
        w, rng = self.w, self.rng
        w.e_ball = 1.0
        for k in range(N_RINGS):
            R = R_IN + (R_OUT - R_IN) * k / (N_RINGS - 1)
            spin = (1 if k % 2 else -1) * rng.uniform(0.7, 1.4)
            w.rings.append(S.Ring(C, R, th=9, gap=0.62, spin=spin, phase=rng.uniform(0, 2 * np.pi),
                                  colour=rainbow(k / (N_RINGS - 1)), e=1.0))
        for j in range(4):
            a = j * np.pi / 2 + np.pi / 4
            p = C + 48 * np.array([math.cos(a), math.sin(a)])
            v = rng.normal(0, 1, 2); v = v / np.linalg.norm(v) * SPEED
            w.add_ball(p, v, RB)
        self.points = np.zeros(4, int)
        self.next_ring = 0
        self.breaks = []          # (t, ring, ball)

    def logic(self, t):
        w = self.w
        A = w.alive
        sp = np.hypot(*w.V[A].T)
        w.V[A] *= (SPEED / np.maximum(sp, 1))[:, None] ** 0.05          # steady speed
        if self.next_ring >= N_RINGS: return
        rg = w.rings[self.next_ring]
        d = np.hypot(*(w.P - C).T)
        out = np.flatnonzero(A & (d > rg.R + rg.th / 2 + RB * 0.6))
        if len(out):
            i = int(out[0])
            rg.broken, rg.t_break = True, t
            self.points[i] += 1
            self.breaks.append((t, self.next_ring, i))
            self.events.append((t, 'break', (self.next_ring, i)))
            self.next_ring += 1

    def over(self, t):
        if self.next_ring < N_RINGS: return None
        best = self.points.max()
        top = [i for i in range(4) if self.points[i] == best]
        return top[0] if len(top) == 1 else self.breaks[-1][2] if self.breaks[-1][2] in top else top[0]

    def timeout(self):
        return int(np.argmax(self.points))

    def describe(self):
        return f'points {self.points.tolist()}'

    def state(self):
        return dict(points=self.points.copy())

    # ------------------------------------------------------------ drawing
    def prepare(self):
        super().prepare()
        self.spr = [S.emoji_ball(e, RB, bg=col, rim=(255, 255, 255)) for e, _, col in ANIMALS]
        self.icons = [S.emoji_ball(e, 34) for e, _, _ in ANIMALS]
        self.ring_imgs = [S.ring_image(rg.R, rg.th, rg.gap, rg.colour) for rg in self.w.rings]
        self.num_cache = {}
        k = self.result
        self.win_icon = S.emoji_ball(ANIMALS[k][0], 120, bg=ANIMALS[k][2], rim=(255, 255, 255))
        self.win_txt = fit_text(f'¡GANA {ANIMALS[k][1]}!', 960, 120, fill=GOLD, weight='black', shadow=(0, 6))
        self.win_sub = S.mixed(f'{self.points[k]} anillos de {N_RINGS}', 50, INK)
        self.cta1 = S.mixed('¿Elegiste bien? Comenta 👇', 50, (200, 210, 255), 'bold')
        self.cta2 = fit_text('Ronda 2 en el próximo short · más juegos en el canal', 900, 36, fill=(200, 210, 255), weight='bold')

    def draw_world(self, img, snap, t):
        d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse((C[0] - R_OUT - 24, C[1] - R_OUT - 24, C[0] + R_OUT + 24, C[1] + R_OUT + 24), fill=(8, 10, 34, 120))
        for k, (ang, broken) in enumerate(snap['rings']):
            rg = self.w.rings[k]
            if not broken:
                Q.comp_c(img, S.rotated(self.ring_imgs[k], -math.degrees(ang)), C[0], C[1])
            elif rg.t_break is not None and 0 <= t - rg.t_break < 0.5:      # it shatters outwards
                u = (t - rg.t_break) / 0.5
                im = self.ring_imgs[k]
                Q.comp_c(img, S.rotated(im, -math.degrees(ang)), C[0], C[1], alpha=1 - u, scale=1 + 0.12 * ease_out(u))
                rng = np.random.default_rng(k)
                for a in rng.uniform(0, 2 * np.pi, 26):
                    r_ = rg.R + 90 * ease_out(u)
                    x, y = C[0] + r_ * math.cos(a), C[1] + r_ * math.sin(a)
                    s_ = 7 * (1 - u)
                    d.ellipse((x - s_, y - s_, x + s_, y + s_), fill=rg.colour + (int(255 * (1 - u)),))
        P, A = snap['P'], snap['alive']
        for i in np.flatnonzero(A):
            Q.comp_c(img, self.spr[i], P[i][0], P[i][1])
        for (te, kind, (ring, i)) in self.events:     # a +1 rises from whoever broke a ring
            dt = t - te
            if 0 <= dt < 0.7:
                k = int(min(len(self.snaps) - 1, te * S.FPS))
                p = self.snaps[k]['P'][i]
                Q.comp_c(img, self.plus(i), p[0], p[1] - 50 - 50 * ease_out(dt / 0.7), alpha=1 - dt / 0.7)

    def plus(self, i):
        key = ('plus', i)
        if key not in self.num_cache:
            self.num_cache[key] = S.tight(text_layer('+1', 48, ANIMALS[i][2], 'black', stroke=4))
        return self.num_cache[key]

    def num(self, n, colour=INK):
        key = (n, colour)
        if key not in self.num_cache:
            self.num_cache[key] = S.tight(text_layer(str(n), 60, colour, 'black'))
        return self.num_cache[key]

    def board(self, img, snap, t):
        pts = snap['points']
        lead = pts.max()
        y = 1478
        for k in range(4):
            x = 150 + 260 * k
            box = Q.rrect_img(220, 100, 50, (255, 255, 255, 34 if pts[k] == lead and lead else 18),
                              outline=ANIMALS[k][2] + (255,), width=4)
            Q.comp_c(img, box, x, y)
            Q.comp_c(img, self.icons[k], x - 48, y)
            Q.comp_c(img, self.num(int(pts[k])), x + 44, y)

    def card(self, img, t, u):
        k = self.result
        d = ImageDraw.Draw(img, 'RGBA')
        rr = 150 + 12 * math.sin(u * 5)
        d.ellipse((W / 2 - rr, 740 - rr, W / 2 + rr, 740 + rr), fill=ANIMALS[k][2] + (70,))
        Q.comp_c(img, self.win_icon, W / 2, 740, scale=back_out(clamp01(u / 0.45)))
        a = clamp01((u - 0.25) / 0.3)
        Q.comp_c(img, self.win_txt, W / 2, 980, alpha=a, scale=0.9 + 0.1 * a)
        Q.comp_c(img, self.win_sub, W / 2, 1080, alpha=clamp01((u - 0.5) / 0.3))
        Q.comp_c(img, self.cta1, W / 2, 1170, alpha=clamp01((u - 0.8) / 0.3))
        Q.comp_c(img, self.cta2, W / 2, 1250, alpha=clamp01((u - 1.1) / 0.3))

    def extra_sound(self, buf, rng):
        for j, (t, ring, i) in enumerate(self.breaks):
            f = SCALE[min(j, len(SCALE) - 1)]
            S._place(buf, S._tone([f, f * 2, f * 3], 0.9, 0.003, 0.35, [1, 0.4, 0.15]), t, 0.42)
            S._place(buf, S.poof(rng, 0.18), t, 0.25)


if __name__ == '__main__':
    S.main(Anillos)
