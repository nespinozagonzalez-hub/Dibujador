"""s07 -- EL BOSTEZO CONTAGIOSO: thirty students bounce around the classroom. One of them yawns; whoever touches
a yawner starts yawning too (once that one has been yawning for a moment). How many seconds until the whole class is yawning? A guessing game with a clock.

    python3 s07_bostezo.py                 # -> videos/s07_bostezo.mp4
    python3 s07_bostezo.py --seeds 0-20    # seconds for each seed
    python3 s07_bostezo.py --stills 2,10,20
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import quiz as Q
import sim as S
from sim import W, INK, GOLD, TEAL, clamp01, ease_out, back_out, text_layer, fit_text

FACES = ['🙂', '😀', '😃', '😄', '😊', '🤓', '😎', '🤗', '😁', '🙃']
YAWN = '🥱'
X0, Y0, X1, Y1 = 70, 440, 1010, 1400
N, RB, SPEED = 30, 27, 125
CATCHY = 1.5                  # a new yawner needs this long before it can pass it on


class Bostezo(S.Short):
    name = 's07_bostezo'
    title = 'EL BOSTEZO CONTAGIOSO'
    ask = '¿En cuántos segundos bosteza todo el curso? 👇'
    series = 'RETO #1'
    seed = 3           # the whole class yawns at 24,9 s (--seeds to look at others)
    after = 1.0
    hit_f = (500, 800)

    def setup(self):
        w, rng = self.w, self.rng
        w.e_ball = 1.0
        w.fric = 0.0
        for a, b in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))):
            w.segs.append(S.Seg(a, b, 10, e=1.0, draw=False))
        while len(w.R) < N:
            p = np.array((rng.uniform(X0 + 50, X1 - 50), rng.uniform(Y0 + 50, Y1 - 50)))
            if len(w.P) and np.min(np.hypot(*(w.P - p).T)) < 2 * RB + 8: continue
            a = rng.uniform(0, 2 * np.pi)
            w.add_ball(p, SPEED * np.array([math.cos(a), math.sin(a)]), RB)
        self.face = rng.integers(0, len(FACES), N)
        # patient zero: the one nearest the middle
        self.yawn = np.zeros(N, bool)
        z = int(np.argmin(np.hypot(*(w.P - ((X0 + X1) / 2, (Y0 + Y1) / 2)).T)))
        self.yawn[z] = True
        self.t_yawn = np.full(N, np.nan); self.t_yawn[z] = 0.0

    def on_pair(self, i, j, speed):
        if self.yawn[i] != self.yawn[j]:
            k, src = (j, i) if self.yawn[i] else (i, j)
            if self.w.t - self.t_yawn[src] < CATCHY: return
            self.yawn[k] = True
            self.t_yawn[k] = self.w.t
            self.events.append((self.w.t, 'yawn', int(k)))

    def logic(self, t):
        w = self.w
        sp = np.hypot(*w.V.T)
        w.V *= (SPEED / np.maximum(sp, 1))[:, None] ** 0.05
        th = self.rng.normal(0, 0.8 * S.DT ** 0.5, N)
        c, s = np.cos(th), np.sin(th)
        w.V[:] = np.stack([c * w.V[:, 0] - s * w.V[:, 1], s * w.V[:, 0] + c * w.V[:, 1]], 1)

    def over(self, t):
        return round(t, 1) if self.yawn.all() else None

    def timeout(self):
        return None

    def describe(self):
        return f'{int(self.yawn.sum())}/{N} yawning'

    def state(self):
        return dict(yawn=self.yawn.copy())

    # ------------------------------------------------------------ drawing
    def prepare(self):
        super().prepare()
        self.spr = [S.emoji_ball(f, RB, bg=(255, 236, 170), rim=(255, 255, 255)) for f in FACES]
        self.spr_y = S.emoji_ball(YAWN, RB, bg=(150, 200, 255), rim=(255, 255, 255))
        self.ahh = S.tight(text_layer('¡AHH!', 30, INK, 'black', stroke=4))
        self.num_cache = {}
        n = self.result
        sec = f'{n:.1f}'.replace('.', ',')
        self.win_txt = fit_text(f'¡{sec} SEGUNDOS!', 960, 120, fill=GOLD, weight='black', shadow=(0, 6))
        self.win_icon = S.emoji_ball(YAWN, 110, bg=(150, 200, 255), rim=(255, 255, 255))
        self.win_sub = S.mixed('¿Quién estuvo más cerca? 👇', 52, INK)
        self.cta1 = S.mixed('¿Y tu curso? Pruébalo en la sala 😄', 44, (200, 210, 255), 'bold')
        self.cta2 = fit_text('Más juegos para la clase en el canal', 900, 38, fill=(200, 210, 255), weight='bold')

    def draw_world(self, img, snap, t):
        d = ImageDraw.Draw(img, 'RGBA')
        d.rounded_rectangle((X0 - 6, Y0 - 6, X1 + 6, Y1 + 6), 28, fill=(10, 30, 40, 170), outline=(255, 255, 255, 230), width=8)
        # a blackboard line and a door, so it reads as a classroom
        d.rounded_rectangle((W / 2 - 220, Y0 + 16, W / 2 + 220, Y0 + 30), 6, fill=(255, 255, 255, 40))
        P, Y = snap['P'], snap['yawn']
        for i in range(N):
            Q.comp_c(img, self.spr_y if Y[i] else self.spr[self.face[i]], P[i][0], P[i][1])
        for (te, kind, i) in self.events:
            dt = t - te
            if 0 <= dt < 0.7:
                k = min(len(self.snaps) - 1, int(t * S.FPS))
                p = self.snaps[k]['P'][i]
                u = dt / 0.7
                rr = RB + 26 * ease_out(u)
                d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), outline=(150, 200, 255, int(255 * (1 - u))), width=5)
                Q.comp_c(img, self.ahh, p[0], p[1] - 52 - 20 * u, alpha=1 - u)

    def num(self, s, size=70, colour=INK):
        key = (s, size, colour)
        if key not in self.num_cache:
            self.num_cache[key] = S.tight(text_layer(s, size, colour, 'black'))
        return self.num_cache[key]

    def board(self, img, snap, t):
        n = int(snap['yawn'].sum())
        tt = min(t, self.t_result) if self.t_result is not None else t
        y = 1478
        for x, lbl, val, col in ((W / 2 - 245, 'TIEMPO', f'{tt:.1f}'.replace('.', ',') + ' s', GOLD),
                                 (W / 2 + 245, 'BOSTEZAN', f'{n}/{N}', (150, 200, 255))):
            box = Q.rrect_img(450, 112, 56, (255, 255, 255, 24), outline=col + (255,), width=4)
            Q.comp_c(img, box, x, y)
            Q.comp_c(img, self.num(lbl, 28, (200, 210, 255)), x - 105, y)
            Q.comp_c(img, self.num(val, 58, INK), x + 80, y)

    def card(self, img, t, u):
        d = ImageDraw.Draw(img, 'RGBA')
        rr = 140 + 12 * math.sin(u * 5)
        d.ellipse((W / 2 - rr, 720 - rr, W / 2 + rr, 720 + rr), fill=(150, 200, 255, 70))
        Q.comp_c(img, self.win_icon, W / 2, 720, scale=back_out(clamp01(u / 0.45)))
        a = clamp01((u - 0.25) / 0.3)
        Q.comp_c(img, self.win_txt, W / 2, 960, alpha=a, scale=0.9 + 0.1 * a)
        Q.comp_c(img, self.win_sub, W / 2, 1070, alpha=clamp01((u - 0.5) / 0.3))
        Q.comp_c(img, self.cta1, W / 2, 1160, alpha=clamp01((u - 0.8) / 0.3))
        Q.comp_c(img, self.cta2, W / 2, 1240, alpha=clamp01((u - 1.1) / 0.3))

    def extra_sound(self, buf, rng):
        last = -1
        for (t, kind, i) in self.events:
            if t - last < 0.08: continue
            last = t
            S._place(buf, yawn_sound(rng), t, 0.32)


def yawn_sound(rng, dur=0.55):
    """a little synthetic 'aaah': a buzzy voice gliding down, coloured like an open vowel"""
    n = int(dur * S.SR)
    tt = np.arange(n) / S.SR
    f0 = 330 * (1 - 0.35 * tt / dur) * (1 + rng.uniform(-0.15, 0.15))
    ph = 2 * np.pi * np.cumsum(f0) / S.SR
    s = sum(math.exp(-((h * 330 - 800) / 500) ** 2) * np.sin(h * ph) / h ** 0.3 for h in range(1, 9))
    env = np.minimum(1, tt / 0.06) * np.exp(-tt / (dur * 0.5))
    return s * env * 0.6


if __name__ == '__main__':
    S.main(Bostezo)
