"""s05 -- SUMO DE ANIMALES: eight animals on a round platform that keeps shrinking. Each one charges at the
nearest rival; bumps are hard. Whoever is pushed off the edge is out. The last animal on the platform wins.

    python3 s05_sumo.py                 # -> videos/s05_sumo.mp4
    python3 s05_sumo.py --seeds 0-30    # winner and time for each seed
    python3 s05_sumo.py --stills 2,12,24
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import quiz as Q
import sim as S
from sim import W, INK, GOLD, CORAL, clamp01, ease_out, back_out, text_layer, fit_text

ANIMALS = [('🐻', 'OSO', (196, 132, 88)), ('🦁', 'LEÓN', (255, 186, 64)), ('🐯', 'TIGRE', (255, 140, 60)),
           ('🐷', 'CHANCHO', (255, 150, 180)), ('🐨', 'KOALA', (160, 170, 190)), ('🐼', 'PANDA', (235, 235, 240)),
           ('🐸', 'RANA', (100, 210, 110)), ('🐰', 'CONEJO', (200, 180, 255))]
C = np.array((540.0, 900.0))
R0, R1 = 440, 190
RB = 44


class Sumo(S.Short):
    name = 's05_sumo'
    title = 'SUMO DE ANIMALES'
    ask = '¿Quién queda arriba? Comenta 👇'
    series = 'TORNEO #1'
    seed = 6           # two early falls, then a lion-tiger duel (--seeds to look at others)
    hit_f = (160, 320)
    after = 1.4

    def R(self, t):
        return R0 - (R0 - R1) * clamp01((t - 2) / 22)

    def setup(self):
        w, rng = self.w, self.rng
        w.e_ball = 1.15                     # a bump gives a little extra: sumo is about pushing
        for k in range(len(ANIMALS)):
            a = k * 2 * np.pi / len(ANIMALS) + rng.uniform(-0.15, 0.15)
            p = C + 250 * np.array([math.cos(a), math.sin(a)])
            w.add_ball(p, (0, 0), RB, m=rng.uniform(0.8, 1.25))
        self.out_t = np.full(len(ANIMALS), np.nan)
        self.wobble = rng.uniform(0, 2 * np.pi, (len(ANIMALS), 2))

    def logic(self, t):
        w = self.w
        A = np.flatnonzero(w.alive)
        if len(A) < 2: return
        dt = S.DT
        for i in A:
            others = A[A != i]
            d = w.P[others] - w.P[i]
            dist = np.hypot(*d.T)
            j = int(np.argmin(dist))
            to = d[j] / max(dist[j], 1)
            # charge at the nearest rival, wobbling a little, and lean back towards the middle when near the edge
            ph = self.wobble[i]
            jit = np.array([math.sin(t * 2.1 + ph[0]), math.cos(t * 1.7 + ph[1])]) * 0.6
            r = w.P[i] - C
            rr = math.hypot(*r)
            home = -r / max(rr, 1) * max(0, rr - self.R(t) * 0.55) / 120
            acc = (to + jit + home)
            acc = acc / max(np.linalg.norm(acc), 1e-6) * 620
            w.V[i] += acc * dt
            sp = math.hypot(*w.V[i])
            if sp > 420: w.V[i] *= 420 / sp
            w.V[i] *= (1 - 0.6 * dt)
            if rr > self.R(t):                      # off the edge
                w.alive[i] = False
                self.out_t[i] = t
                self.events.append((t, 'out', (int(i), w.P[i].copy(), w.V[i].copy())))

    def over(self, t):
        A = np.flatnonzero(self.w.alive)
        return int(A[0]) if len(A) == 1 else None

    def timeout(self):
        A = np.flatnonzero(self.w.alive)
        return int(A[np.argmin(np.hypot(*(self.w.P[A] - C).T))])

    def describe(self):
        order = np.argsort(self.out_t)
        return 'out: ' + ' '.join(f'{ANIMALS[i][1]}@{self.out_t[i]:.0f}' for i in order if not np.isnan(self.out_t[i]))

    def state(self):
        return dict(R=self.R(self.w.t))

    # ------------------------------------------------------------ drawing
    def prepare(self):
        super().prepare()
        self.spr = [S.emoji_ball(e, RB, bg=col, rim=(255, 255, 255)) for e, _, col in ANIMALS]
        self.icons = [S.emoji_ball(e, 30) for e, _, _ in ANIMALS]
        self.x_mark = Q.mark_img('no', 17, CORAL, (255, 255, 255))
        self.fuera = S.pill('¡FUERA!', 34, INK, CORAL)
        k = self.result
        self.win_icon = S.emoji_ball(ANIMALS[k][0], 120, bg=ANIMALS[k][2], rim=(255, 255, 255))
        self.win_txt = fit_text(f'¡GANA {ANIMALS[k][1]}!', 960, 116, fill=GOLD, weight='black', shadow=(0, 6))
        self.win_sub = S.mixed('Último en la plataforma 🏆', 48, INK)
        self.cta1 = S.mixed('¿Elegiste bien? Comenta 👇', 50, (200, 210, 255), 'bold')
        self.cta2 = fit_text('Torneo #2 en el próximo short · más juegos en el canal', 900, 36, fill=(200, 210, 255), weight='bold')

    def draw_world(self, img, snap, t):
        R = snap['R']
        d = ImageDraw.Draw(img, 'RGBA')
        # the platform: a clay disc with a rope ring at its edge, and the old edge as a ghost
        d.ellipse((C[0] - R0, C[1] - R0, C[0] + R0, C[1] + R0), outline=(255, 255, 255, 30), width=3)
        d.ellipse((C[0] - R - 10, C[1] - R + 14, C[0] + R + 10, C[1] + R + 26), fill=(0, 0, 0, 90))
        d.ellipse((C[0] - R, C[1] - R, C[0] + R, C[1] + R), fill=(214, 178, 128, 255))
        d.ellipse((C[0] - R + 14, C[1] - R + 14, C[0] + R - 14, C[1] + R - 14), outline=(150, 110, 70, 255), width=10)
        d.ellipse((C[0] - 60, C[1] - 60, C[0] + 60, C[1] + 60), outline=(150, 110, 70, 120), width=4)
        if R < R0 - 2 and R > R1 + 2:      # a warning glow while it shrinks
            d.ellipse((C[0] - R - 4, C[1] - R - 4, C[0] + R + 4, C[1] + R + 4), outline=CORAL + (int(120 + 80 * math.sin(t * 8)),), width=6)
        P, A = snap['P'], snap['alive']
        for (te, kind, (i, p, v)) in self.events:       # the ones that fell: they drop away and shrink
            dt = t - te
            if 0 <= dt < 1.0:
                u = dt / 1.0
                q = p + v * dt * 0.6
                Q.comp_c(img, self.spr[i], q[0], q[1], alpha=1 - u, scale=1 - 0.7 * u)
                if dt < 0.8:
                    Q.comp_c(img, self.fuera, q[0], q[1] - 70, alpha=1 - dt / 0.8, scale=back_out(min(1, dt / 0.25)))
        for i in np.flatnonzero(A):
            Q.comp_c(img, self.spr[i], P[i][0], P[i][1])

    def board(self, img, snap, t):
        A = snap['alive']
        y = 1468
        box = Q.rrect_img(980, 96, 48, (255, 255, 255, 20), outline=(255, 255, 255, 60), width=3)
        Q.comp_c(img, box, W / 2, y)
        for k in range(len(ANIMALS)):
            x = 110 + 123 * k
            Q.comp_c(img, self.icons[k], x, y, alpha=1 if A[k] else 0.3)
            if not A[k]: Q.comp_c(img, self.x_mark, x + 22, y + 22)

    def card(self, img, t, u):
        k = self.result
        d = ImageDraw.Draw(img, 'RGBA')
        rr = 150 + 12 * math.sin(u * 5)
        d.ellipse((W / 2 - rr, 740 - rr, W / 2 + rr, 740 + rr), fill=ANIMALS[k][2] + (80,))
        Q.comp_c(img, self.win_icon, W / 2, 740, scale=back_out(clamp01(u / 0.45)))
        a = clamp01((u - 0.25) / 0.3)
        Q.comp_c(img, self.win_txt, W / 2, 980, alpha=a, scale=0.9 + 0.1 * a)
        Q.comp_c(img, self.win_sub, W / 2, 1080, alpha=clamp01((u - 0.5) / 0.3))
        Q.comp_c(img, self.cta1, W / 2, 1170, alpha=clamp01((u - 0.8) / 0.3))
        Q.comp_c(img, self.cta2, W / 2, 1250, alpha=clamp01((u - 1.1) / 0.3))

    def extra_sound(self, buf, rng):
        for (t, kind, data) in self.events:
            if kind == 'out':
                S._place(buf, S._tone([440, 330, 220], 0.7, 0.005, 0.3, [1, 0.6, 0.4]) * np.linspace(1, 0.3, int(0.7 * S.SR)), t, 0.35)
                S._place(buf, S.poof(rng, 0.3), t, 0.4)


if __name__ == '__main__':
    S.main(Sumo)
