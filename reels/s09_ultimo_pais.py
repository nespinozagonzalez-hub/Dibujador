"""s09 -- EL ÚLTIMO PAÍS DENTRO: twenty Latin American flags bounce inside a turning ring with a gap. Whoever
slips out through the gap is out (and falls away). The gap slowly opens wider. The last flag inside wins.

    python3 s09_ultimo_pais.py                 # -> videos/s09_ultimo_pais.mp4
    python3 s09_ultimo_pais.py --seeds 0-30    # winner and time for each seed
    python3 s09_ultimo_pais.py --stills 2,12,24
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import quiz as Q
import sim as S
from sim import W, INK, GOLD, CORAL, clamp01, ease_out, back_out, text_layer, fit_text
from s02_carrera_banderas import COUNTRIES

C = np.array((540.0, 880.0))
RR = 430
RB, SPEED = 30, 300


class UltimoPais(S.Short):
    name = 's09_ultimo_pais'
    title = 'EL ÚLTIMO PAÍS DENTRO'
    ask = 'El que sale, queda fuera 👇 ¡Comenta tu país!'
    series = 'RONDA 1'
    seed = 4           # CHILE stays in at 28.3 s (--seeds to look at others)
    hit_f = (360, 700)
    after = 1.4
    t_max = 42

    def gap(self, t):
        return 0.4 + 1.6 * clamp01((t - 3) / 20) ** 1.5

    def setup(self):
        w, rng = self.w, self.rng
        w.e_ball = 1.0
        self.ring = S.Ring(C, RR, th=14, gap=self.gap(0), spin=1.1, phase=rng.uniform(0, 6.28), colour=(255, 255, 255), e=1.0)
        w.rings.append(self.ring)
        while len(w.R) < len(COUNTRIES):
            a, r = rng.uniform(0, 2 * np.pi), rng.uniform(0, RR - 80)
            p = C + r * np.array([math.cos(a), math.sin(a)])
            if len(w.P) and np.min(np.hypot(*(w.P - p).T)) < 2 * RB + 6: continue
            b = rng.uniform(0, 2 * np.pi)
            w.add_ball(p, SPEED * np.array([math.cos(b), math.sin(b)]), RB)
        self.out_t = np.full(len(COUNTRIES), np.nan)
        self.falling = {}

    def logic(self, t):
        w = self.w
        self.ring.gap = self.gap(t)
        A = w.alive
        sp = np.hypot(*w.V.T)
        w.V[A] *= (((SPEED + 6 * t) / np.maximum(sp, 1)) ** 0.05)[A][:, None]
        th = self.rng.normal(0, 0.7 * S.DT ** 0.5, len(sp))
        c, s = np.cos(th), np.sin(th)
        V = w.V.copy()
        w.V[A] = np.stack([c * V[:, 0] - s * V[:, 1], s * V[:, 0] + c * V[:, 1]], 1)[A]
        d = np.hypot(*(w.P - C).T)
        for i in np.flatnonzero(A & (d > RR + 14 + RB * 0.5)):
            if self.result is not None and w.alive.sum() <= 1: break
            w.alive[i] = False
            self.out_t[i] = t
            self.events.append((t, 'out', (int(i), w.P[i].copy(), w.V[i].copy())))

    def over(self, t):
        A = np.flatnonzero(self.w.alive)
        return int(A[0]) if len(A) == 1 else None

    def timeout(self):
        A = np.flatnonzero(self.w.alive)
        return int(A[0])

    def describe(self):
        return f'{int(self.w.alive.sum())} left, last out ' + (COUNTRIES[int(np.nanargmax(self.out_t))][1] if np.any(~np.isnan(self.out_t)) else '')

    def state(self):
        return dict(gap=self.ring.gap)

    # ------------------------------------------------------------ drawing
    def prepare(self):
        super().prepare()
        self.spr = [S.flag_ball(f, RB) for f, _ in COUNTRIES]
        self.num_cache = {}
        k = self.result
        self.win_flag = S.flag_ball(COUNTRIES[k][0], 110)
        self.win_txt = fit_text(f'¡GANA {COUNTRIES[k][1]}!', 980, 110, fill=GOLD, weight='black', shadow=(0, 6))
        self.win_sub = S.mixed('El último dentro del círculo 🏆', 46, INK)
        self.cta1 = S.mixed('¿Acertaste? Comenta tu país 👇', 48, (200, 210, 255), 'bold')
        self.cta2 = fit_text('Ronda 2 en el próximo short · más juegos en el canal', 900, 36, fill=(200, 210, 255), weight='bold')

    def txt(self, s, size, colour, stroke=0):
        key = (s, size, colour, stroke)
        if key not in self.num_cache:
            self.num_cache[key] = S.tight(text_layer(s, size, colour, 'black', stroke=stroke))
        return self.num_cache[key]

    def draw_world(self, img, snap, t):
        d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse((C[0] - RR, C[1] - RR, C[0] + RR, C[1] + RR), fill=(8, 10, 34, 150))
        ang, _ = snap['rings'][0]
        g = snap['gap']
        key = ('ring', round(g, 2))
        if key not in self.num_cache:
            self.num_cache = {k: v for k, v in self.num_cache.items() if k[0] != 'ring'}
            self.num_cache[key] = S.ring_image(RR, 14, g, (255, 255, 255))
        Q.comp_c(img, S.rotated(self.num_cache[key], -math.degrees(ang)), C[0], C[1])
        # the gap glows
        for sgn in (-1, 1):
            a = ang + sgn * g / 2
            p = C + RR * np.array([math.cos(a), math.sin(a)])
            d.ellipse((p[0] - 14, p[1] - 14, p[0] + 14, p[1] + 14), fill=CORAL + (255,))
        P, A = snap['P'], snap['alive']
        for (te, kind, (i, p, v)) in self.events:     # out: it keeps flying and fades, with its name
            dt = t - te
            if 0 <= dt < 1.2:
                u = dt / 1.2
                q = p + v * dt + np.array((0, 900)) * dt * dt / 2
                Q.comp_c(img, self.spr[i], q[0], q[1], alpha=1 - u)
                if dt < 1.0:
                    lab = self.txt(COUNTRIES[i][1], 34, CORAL, 4)
                    Q.comp_c(img, lab, min(max(q[0], 180), W - 180), q[1] - 56, alpha=1 - dt)
        for i in np.flatnonzero(A):
            Q.comp_c(img, self.spr[i], P[i][0], P[i][1])

    def board(self, img, snap, t):
        n = int(snap['alive'].sum())
        y = 1478
        box = Q.rrect_img(360, 104, 52, (255, 255, 255, 24), outline=(255, 255, 255, 90), width=3)
        Q.comp_c(img, box, W / 2, y)
        Q.comp_c(img, self.txt('QUEDAN', 34, (200, 210, 255)), W / 2 - 60, y)
        Q.comp_c(img, self.txt(str(n), 66, INK), W / 2 + 100, y)

    def card(self, img, t, u):
        k = self.result
        d = ImageDraw.Draw(img, 'RGBA')
        rr = 150 + 12 * math.sin(u * 5)
        d.ellipse((W / 2 - rr, 740 - rr, W / 2 + rr, 740 + rr), fill=GOLD + (60,))
        Q.comp_c(img, self.win_flag, W / 2, 740, scale=back_out(clamp01(u / 0.45)))
        a = clamp01((u - 0.25) / 0.3)
        Q.comp_c(img, self.win_txt, W / 2, 980, alpha=a, scale=0.9 + 0.1 * a)
        Q.comp_c(img, self.win_sub, W / 2, 1080, alpha=clamp01((u - 0.5) / 0.3))
        Q.comp_c(img, self.cta1, W / 2, 1170, alpha=clamp01((u - 0.8) / 0.3))
        Q.comp_c(img, self.cta2, W / 2, 1250, alpha=clamp01((u - 1.1) / 0.3))

    def extra_sound(self, buf, rng):
        for (t, kind, data) in self.events:
            if kind == 'out':
                S._place(buf, S._tone([660, 440], 0.35, 0.003, 0.12, [1, 0.5]) * np.linspace(1, 0.4, int(0.35 * S.SR)), t, 0.3)


if __name__ == '__main__':
    S.main(UltimoPais)
