"""s08 -- BATALLA DE ÚTILES ESCOLARES: six school supplies with 100 points of life each bounce inside a circle.
Every crash costs both some life: the faster one hits harder, and now and then a hit is critical (double).
At zero, a supply breaks and is out. The last one standing wins.

    python3 s08_utiles.py                 # -> videos/s08_utiles.mp4
    python3 s08_utiles.py --seeds 0-30    # winner and time for each seed
    python3 s08_utiles.py --stills 2,12,24
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import quiz as Q
import sim as S
from sim import W, INK, GOLD, CORAL, clamp01, ease_out, back_out, text_layer, fit_text

TOOLS = [('✏️', 'LÁPIZ', (255, 196, 64)), ('📏', 'REGLA', (255, 150, 70)), ('✂️', 'TIJERA', (236, 92, 120)),
         ('🖍️', 'CRAYÓN', (120, 200, 255)), ('📐', 'ESCUADRA', (130, 220, 140)), ('📚', 'LIBROS', (176, 140, 255))]
C = np.array((540.0, 895.0))
RC = 450
RB = 50
HP = 100


class Utiles(S.Short):
    name = 's08_utiles'
    title = 'BATALLA DE ÚTILES'
    ask = '¿Qué útil escolar gana? Comenta 👇'
    series = 'BATALLA #1'
    seed = 10          # the crayon wins with 1 point of life left at 23 s (--seeds to look at others)
    hit_f = (200, 420)
    after = 1.3

    def setup(self):
        w, rng = self.w, self.rng
        w.e_ball = 1.0
        w.bowls.append(S.Bowl(C, RC, e=1.0, th=12, R_of=lambda t: RC - 120 * clamp01((t - 12) / 14)))
        for k in range(len(TOOLS)):
            a = k * 2 * np.pi / len(TOOLS) - np.pi / 2
            p = C + 270 * np.array([math.cos(a), math.sin(a)])
            b = rng.uniform(0, 2 * np.pi)
            w.add_ball(p, 300 * np.array([math.cos(b), math.sin(b)]), RB)
        self.hp = np.full(len(TOOLS), float(HP))
        self.speed = rng.uniform(270, 340, len(TOOLS))     # each one moves at its own pace
        self.hits_log = []        # (t, i, damage, crit)

    def on_pair(self, i, j, speed):
        if self.result is not None: return
        w = self.w
        before = self.hp.copy()
        for a, b in ((i, j), (j, i)):           # b hits a
            vb = math.hypot(*w.V[b])
            dmg = (3 + 6 * vb / 340 * self.rng.uniform(0.7, 1.2)) * 0.62
            crit = self.rng.random() < 0.12
            if crit: dmg *= 2
            dmg = max(1, int(round(dmg)))
            self.hp[a] = max(0, self.hp[a] - dmg)
            self.hits_log.append((w.t, a, dmg, crit))
            self.events.append((w.t, 'hit', (int(a), dmg, crit)))
        if self.hp[i] <= 0 and self.hp[j] <= 0 and w.alive.sum() == 2:     # no double knock-out in the final
            keep = i if before[i] >= before[j] else j
            self.hp[keep] = 1
        for a in (i, j):
            if self.hp[a] <= 0 and w.alive[a]:
                w.alive[a] = False
                self.events.append((w.t, 'out', (int(a), w.P[a].copy(), 0)))

    def logic(self, t):
        w = self.w
        A = w.alive
        sp = np.hypot(*w.V.T)
        k = (self.speed * (1 + t / 30)) / np.maximum(sp, 1)
        w.V[A] *= k[A][:, None] ** 0.05
        th = self.rng.normal(0, 0.6 * S.DT ** 0.5, len(sp))
        c, s = np.cos(th), np.sin(th)
        V = w.V.copy()
        w.V[A] = np.stack([c * V[:, 0] - s * V[:, 1], s * V[:, 0] + c * V[:, 1]], 1)[A]
        idx = np.flatnonzero(A)
        if 2 <= len(idx) <= 3:                  # the last ones go for each other (no endless orbits)
            turn = 1.6 * S.DT
            for i in idx:
                others = [j for j in idx if j != i]
                j = min(others, key=lambda j: np.hypot(*(w.P[j] - w.P[i])))
                want = math.atan2(*(w.P[j] - w.P[i])[::-1])
                have = math.atan2(w.V[i][1], w.V[i][0])
                da = (want - have + math.pi) % (2 * math.pi) - math.pi
                r = have + max(-turn, min(turn, da))
                w.V[i] = np.hypot(*w.V[i]) * np.array((math.cos(r), math.sin(r)))

    def over(self, t):
        A = np.flatnonzero(self.w.alive)
        return int(A[0]) if len(A) == 1 else None

    def timeout(self):
        return int(np.argmax(self.hp))

    def describe(self):
        outs = ' '.join(f'{e[0]:.1f}' for e in self.events if e[1] == 'out')
        return 'hp ' + ' '.join(f'{TOOLS[i][1]}:{int(h)}' for i, h in enumerate(self.hp)) + '  outs ' + outs

    def state(self):
        return dict(hp=self.hp.copy())

    # ------------------------------------------------------------ drawing
    def prepare(self):
        super().prepare()
        self.spr = [S.emoji_ball(e, RB, bg=col, rim=(255, 255, 255)) for e, _, col in TOOLS]
        self.icons = [S.emoji_ball(e, 26) for e, _, _ in TOOLS]
        self.num_cache = {}
        k = self.result
        self.win_icon = S.emoji_ball(TOOLS[k][0], 120, bg=TOOLS[k][2], rim=(255, 255, 255))
        self.win_txt = fit_text(f'¡GANA {TOOLS[k][1]}!', 960, 116, fill=GOLD, weight='black', shadow=(0, 6))
        self.win_sub = S.mixed(f'Con {int(self.snaps[-1]["hp"][k])} de vida ❤️', 50, INK)
        self.cta1 = S.mixed('¿Cuál elegiste? Comenta 👇', 50, (200, 210, 255), 'bold')
        self.cta2 = fit_text('Batalla #2 en el próximo short · más juegos en el canal', 900, 36, fill=(200, 210, 255), weight='bold')

    def txt(self, s, size, colour, stroke=4):
        key = (s, size, colour, stroke)
        if key not in self.num_cache:
            self.num_cache[key] = S.tight(text_layer(s, size, colour, 'black', stroke=stroke))
        return self.num_cache[key]

    def draw_world(self, img, snap, t):
        d = ImageDraw.Draw(img, 'RGBA')
        R = snap['bowls'][0]
        d.ellipse((C[0] - RC, C[1] - RC, C[0] + RC, C[1] + RC), outline=(255, 255, 255, 40), width=3)
        d.ellipse((C[0] - R, C[1] - R, C[0] + R, C[1] + R), fill=(10, 12, 40, 160), outline=(255, 255, 255, 235), width=10)
        P, A, hp = snap['P'], snap['alive'], snap['hp']
        for (te, kind, data) in self.events:
            dt = t - te
            if kind == 'out' and 0 <= dt < 0.6:                 # breaks apart
                i, p, _ = data
                u = dt / 0.6
                for a in np.linspace(0, 2 * np.pi, 9)[:-1]:
                    q = p + 90 * ease_out(u) * np.array([math.cos(a), math.sin(a)])
                    s_ = 12 * (1 - u)
                    d.ellipse((q[0] - s_, q[1] - s_, q[0] + s_, q[1] + s_), fill=TOOLS[i][2] + (int(255 * (1 - u)),))
                Q.comp_c(img, self.spr[i], p[0], p[1], alpha=1 - u, scale=1 + 0.3 * u)
        recent = {}
        for (te, kind, data) in self.events:
            if kind == 'hit' and 0 <= t - te < 0.2: recent[data[0]] = True
        for i in np.flatnonzero(A):
            shake = (math.sin(t * 90) * 5, 0) if i in recent else (0, 0)
            Q.comp_c(img, self.spr[i], P[i][0] + shake[0], P[i][1])
            # life bar
            x0, y0 = P[i][0] - 46, P[i][1] - RB - 22
            d.rounded_rectangle((x0, y0, x0 + 92, y0 + 12), 6, fill=(0, 0, 0, 160))
            f = hp[i] / HP
            col = (90, 220, 120) if f > 0.5 else (255, 200, 60) if f > 0.25 else CORAL
            d.rounded_rectangle((x0 + 2, y0 + 2, x0 + 2 + max(6, 88 * f), y0 + 10), 5, fill=col + (255,))
        for (te, kind, data) in self.events:                    # damage numbers float up
            dt = t - te
            if kind == 'hit' and 0 <= dt < 0.8:
                i, dmg, crit = data
                k = min(len(self.snaps) - 1, int(te * S.FPS))
                p = self.snaps[k]['P'][i]
                u = dt / 0.8
                im = self.txt(f'-{dmg}', 46 if crit else 36, GOLD if crit else INK)
                Q.comp_c(img, im, p[0] + 30, p[1] - 70 - 50 * ease_out(u), alpha=1 - u)
                if crit and dt < 0.6:
                    Q.comp_c(img, self.txt('¡CRÍTICO!', 30, CORAL), p[0] + 30, p[1] - 120 - 50 * ease_out(u), alpha=1 - dt / 0.6)

    def board(self, img, snap, t):
        hp, A = snap['hp'], snap['alive']
        y = 1478
        for k in range(len(TOOLS)):
            x = 115 + 170 * k
            box = Q.rrect_img(154, 96, 30, (255, 255, 255, 22), outline=TOOLS[k][2] + (255 if A[k] else 70,), width=3)
            Q.comp_c(img, box, x, y)
            Q.comp_c(img, self.icons[k], x - 38, y, alpha=1 if A[k] else 0.3)
            Q.comp_c(img, self.txt(str(int(hp[k])), 40, INK if A[k] else (120, 130, 170), 0), x + 30, y)

    def card(self, img, t, u):
        k = self.result
        d = ImageDraw.Draw(img, 'RGBA')
        rr = 150 + 12 * math.sin(u * 5)
        d.ellipse((W / 2 - rr, 740 - rr, W / 2 + rr, 740 + rr), fill=TOOLS[k][2] + (80,))
        Q.comp_c(img, self.win_icon, W / 2, 740, scale=back_out(clamp01(u / 0.45)))
        a = clamp01((u - 0.25) / 0.3)
        Q.comp_c(img, self.win_txt, W / 2, 980, alpha=a, scale=0.9 + 0.1 * a)
        Q.comp_c(img, self.win_sub, W / 2, 1080, alpha=clamp01((u - 0.5) / 0.3))
        Q.comp_c(img, self.cta1, W / 2, 1170, alpha=clamp01((u - 0.8) / 0.3))
        Q.comp_c(img, self.cta2, W / 2, 1250, alpha=clamp01((u - 1.1) / 0.3))

    def extra_sound(self, buf, rng):
        for (t, kind, data) in self.events:
            if kind == 'hit' and data[2]:
                S._place(buf, S._tone([880, 1320], 0.25, 0.002, 0.08, [1, 0.5]), t, 0.3)
            if kind == 'out':
                S._place(buf, S.poof(rng, 0.35), t, 0.55)
                S._place(buf, S._tone([330, 220], 0.5, 0.004, 0.2, [1, 0.6]), t, 0.3)


if __name__ == '__main__':
    S.main(Utiles)
