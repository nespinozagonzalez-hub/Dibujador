"""s01 -- PIEDRA, PAPEL O TIJERA: the battle. Fifteen rocks, fifteen sheets of paper and fifteen pairs of scissors
bounce inside a circle. When two different ones touch, the loser disappears (rock beats scissors, scissors beat
paper, paper beats rock). The circle slowly closes so the battle always ends. The last kind standing wins.

    python3 s01_piedra_papel_tijera.py                 # -> videos/s01_piedra_papel_tijera.mp4
    python3 s01_piedra_papel_tijera.py --seeds 0-30    # who wins with each seed and when (to pick one)
    python3 s01_piedra_papel_tijera.py --stills 1,12,25
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import quiz as Q
import sim as S
from sim import W, INK, GOLD, clamp01, ease_out, back_out, text_layer, fit_text

KINDS = [('🪨', 'PIEDRA', (255, 150, 92)), ('📄', 'PAPEL', (92, 172, 255)), ('✂️', 'TIJERA', (186, 126, 255))]
BEATS = {0: 2, 1: 0, 2: 1}        # rock beats scissors, paper beats rock, scissors beat paper
C, R0, R1 = (540, 900), 450, 270
N_EACH, RB = 15, 30


class PiedraPapelTijera(S.Short):
    name = 's01_piedra_papel_tijera'
    title = 'PIEDRA, PAPEL O TIJERA'
    ask = '¿Quién gana? Comenta antes del final 👇'
    series = 'BATALLA #1'
    seed = 15          # one rock against six pairs of scissors in the last 15 s (--seeds to look at others)
    hit_f = (420, 820)

    def setup(self):
        w, rng = self.w, self.rng
        w.e_ball = 1.0
        w.bowls.append(S.Bowl(C, R0, e=1.0, th=10, R_of=lambda t: R0 - (R0 - R1) * clamp01((t - 3) / 23)))
        self.kind = []
        for k in range(3):
            placed = 0
            while placed < N_EACH:
                a = rng.uniform(-0.75, 0.75) + k * 2 * np.pi / 3 - np.pi / 2      # three camps with space between them
                rad = rng.uniform(170, R0 - 50)
                p = np.array(C) + rad * np.array([math.cos(a), math.sin(a)])
                if len(w.P) and np.min(np.hypot(*(w.P - p).T)) < 2 * RB + 6: continue
                v = rng.normal(0, 1, 2); v = v / np.linalg.norm(v) * 70
                w.add_ball(p, v, RB)
                self.kind.append(k)
                placed += 1
        self.kind = np.array(self.kind)

    def on_pair(self, i, j, speed):
        ki, kj = self.kind[i], self.kind[j]
        if ki == kj or self.result is not None: return
        lose = j if BEATS[ki] == kj else i
        self.w.alive[lose] = False
        self.events.append((self.w.t, 'out', (lose, self.w.P[lose].copy(), int(self.kind[lose]))))

    def logic(self, t):
        # keep everyone moving at about the same speed (no one parks in a corner)
        A = self.w.alive
        sp = np.hypot(*self.w.V[A].T)
        if len(sp):
            self.w.V[A] *= ((60 + 9 * t) / np.maximum(sp, 1))[:, None] ** 0.02      # slow at first, faster and faster
            # a little wobble: equal speeds in a round box settle into orbits along the wall that never meet
            th = self.rng.normal(0, 0.9 * S.DT ** 0.5, len(sp))
            c, s_ = np.cos(th), np.sin(th)
            V = self.w.V[A]
            self.w.V[A] = np.stack([c * V[:, 0] - s_ * V[:, 1], s_ * V[:, 0] + c * V[:, 1]], 1)

    def counts(self, alive=None):
        alive = self.w.alive if alive is None else alive
        return [int(((self.kind == k) & alive).sum()) for k in range(3)]

    def over(self, t):
        c = self.counts()
        left = [k for k in range(3) if c[k]]
        return left[0] if len(left) == 1 else None

    def timeout(self):
        c = self.counts()
        return int(np.argmax(c))

    def describe(self):
        return f'counts {self.counts()}'

    def state(self):
        return dict(counts=self.counts())

    # ------------------------------------------------------------ drawing
    def prepare(self):
        super().prepare()
        self.spr = [S.emoji_ball(e, RB, bg=col, rim=(255, 255, 255)) for e, _, col in KINDS]
        self.icons = [S.emoji_ball(e, 34) for e, _, _ in KINDS]
        self.win_icon = S.emoji_ball(KINDS[self.result][0], 120, bg=KINDS[self.result][2], rim=(255, 255, 255))
        self.num_cache = {}

    def num(self, n, colour=INK):
        key = (n, colour)
        if key not in self.num_cache:
            self.num_cache[key] = S.tight(text_layer(str(n), 64, colour, 'black'))
        return self.num_cache[key]

    def draw_world(self, img, snap, t):
        d = ImageDraw.Draw(img, 'RGBA')
        R = snap['bowls'][0]
        d.ellipse((C[0] - R - 30, C[1] - R - 30, C[0] + R + 30, C[1] + R + 30), fill=(255, 255, 255, 10))
        d.ellipse((C[0] - R, C[1] - R, C[0] + R, C[1] + R), fill=(10, 14, 40, 150), outline=(255, 255, 255, 235), width=8)
        if R < R0 - 1:      # where the wall used to be
            d.ellipse((C[0] - R0, C[1] - R0, C[0] + R0, C[1] + R0), outline=(255, 255, 255, 40), width=3)
        P, A = snap['P'], snap['alive']
        for i in np.flatnonzero(A):
            Q.comp_c(img, self.spr[self.kind[i]], P[i][0], P[i][1])
        for (te, kind, (i, p, k)) in self.events:
            dt = t - te
            if 0 <= dt < 0.45:
                u = dt / 0.45
                Q.comp_c(img, self.spr[k], p[0], p[1], alpha=1 - u, scale=1 - 0.6 * u)
                rr = RB * (1 + 1.6 * ease_out(u))
                d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), outline=KINDS[k][2] + (int(255 * (1 - u)),),
                          width=max(1, int(8 * (1 - u))))

    def board(self, img, snap, t):
        c = snap['counts']
        lead = max(c)
        xs = [230, 540, 850]
        y = 1430
        for k in range(3):
            box = Q.rrect_img(250, 104, 52, (255, 255, 255, 34 if c[k] == lead and c[k] else 18),
                              outline=KINDS[k][2] + (255,) if c[k] else (255, 255, 255, 60), width=4)
            Q.comp_c(img, box, xs[k], y)
            Q.comp_c(img, self.icons[k], xs[k] - 60, y, alpha=1 if c[k] else 0.35)
            Q.comp_c(img, self.num(c[k], INK if c[k] else (120, 130, 170)), xs[k] + 50, y)

    def card(self, img, t, u):
        k = self.result
        s = back_out(clamp01(u / 0.45))
        d = ImageDraw.Draw(img, 'RGBA')
        rr = 150 + 12 * math.sin(u * 5)
        d.ellipse((C[0] - rr, 760 - rr, C[0] + rr, 760 + rr), fill=KINDS[k][2] + (70,))
        Q.comp_c(img, self.win_icon, C[0], 760, scale=s)
        a = clamp01((u - 0.25) / 0.3)
        Q.comp_c(img, self.win_txt, W / 2, 1000, alpha=a, scale=0.9 + 0.1 * a)
        Q.comp_c(img, self.cta1, W / 2, 1110, alpha=clamp01((u - 0.6) / 0.3))
        Q.comp_c(img, self.cta2, W / 2, 1200, alpha=clamp01((u - 0.9) / 0.3))
        Q.comp_c(img, self.cta3, W / 2, 1290, alpha=clamp01((u - 1.2) / 0.3))

    def frame_at(self, t):
        if not hasattr(self, 'win_txt'):
            self.win_txt = fit_text(f'¡GANA {KINDS[self.result][1]}!', 960, 120, fill=GOLD, weight='black', shadow=(0, 6))
            self.cta1 = S.mixed('¿Acertaste? Comenta 👇', 56, INK)
            self.cta2 = S.mixed('Batalla #2 en el próximo short 🔁', 44, (200, 210, 255), 'bold')
            self.cta3 = fit_text('Más juegos para la clase en el canal', 900, 40, fill=(200, 210, 255), weight='bold')
        return super().frame_at(t)


if __name__ == '__main__':
    S.main(PiedraPapelTijera)
