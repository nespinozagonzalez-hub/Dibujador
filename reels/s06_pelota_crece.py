"""s06 -- LA PELOTA QUE CRECE: a ball bounces inside a circle and grows a little with every bounce, leaving a
rainbow trail. How many bounces until it fills the circle? Each bounce plays the next note of the Ode to Joy
(Beethoven, public domain), so the tune speeds up as the ball grows. A guessing game: comment your number.

    python3 s06_pelota_crece.py                 # -> videos/s06_pelota_crece.mp4
    python3 s06_pelota_crece.py --seeds 0-20    # bounces and time for each seed
    python3 s06_pelota_crece.py --stills 2,14,26
"""
import colorsys
import math

import numpy as np
from PIL import Image, ImageDraw

import quiz as Q
import sim as S
from sim import W, INK, GOLD, clamp01, ease_out, back_out, text_layer, fit_text

C = np.array((540.0, 905.0))
RC = 440                       # the circle
R_START, GROW = 18, 3.4        # the ball, and how much it grows per bounce
# Ode to Joy (Beethoven, 9th symphony): note names -> Hz, looped
_HZ = dict(C4=261.63, D4=293.66, E4=329.63, F4=349.23, G4=392.00, A4=440.0, B4=493.88, C5=523.25, D5=587.33, G3=196.0)
ODE = ('E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 E4 D4 D4 '
       'E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 D4 C4 C4 '
       'D4 D4 E4 C4 D4 E4 F4 E4 C4 D4 E4 F4 E4 D4 C4 D4 G3 '
       'E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 D4 C4 C4').split()


class PelotaCrece(S.Short):
    name = 's06_pelota_crece'
    title = '¿CUÁNTOS REBOTES?'
    ask = 'Crece en cada rebote. Comenta tu número 👇'
    series = 'RETO #1'
    seed = 6           # fills the circle at about 27 s (--seeds to look at others)
    after = 0.8
    music_gain = 0.0           # the bounces play the tune
    t_max = 40

    def setup(self):
        w, rng = self.w, self.rng
        w.g = 1300
        w.e_ball = 1.0
        w.bowls.append(S.Bowl(C, RC, e=1.0, th=12))
        a = rng.uniform(0, 2 * np.pi)
        w.add_ball(C + (rng.uniform(-60, 60), -120), 520 * np.array([math.cos(a), math.sin(a)]), R_START)
        self.bounces = []          # times
        self.trail = []

    def logic(self, t):
        w = self.w
        if self.result is not None:          # full: it stops where it is
            w.V[0] *= 0; w.g = 0
            return
        while w.hits and w.hits[-1][0] >= t - 1e-9 and (not self.bounces or w.hits[-1][0] > self.bounces[-1] + 0.02):
            self.bounces.append(w.hits[-1][0])
            w.R[0] = min(RC - 8, w.R[0] + GROW)
            break
        # keep the energy up: the ball would otherwise settle into a small bounce at the bottom
        sp = math.hypot(*w.V[0])
        if sp < 700: w.V[0] *= 1 + 0.4 * S.DT

    def over(self, t):
        return len(self.bounces) if self.w.R[0] >= RC - 6 - 14 else None

    def timeout(self):
        return len(self.bounces)

    def describe(self):
        return f'radius {self.w.R[0]:.0f}'

    def state(self):
        return dict(r=float(self.w.R[0]), n=len(self.bounces))

    # ------------------------------------------------------------ drawing
    def prepare(self):
        super().prepare()
        self.num_cache = {}
        n = self.result
        self.win_txt = fit_text(f'¡{n} REBOTES!', 960, 130, fill=GOLD, weight='black', shadow=(0, 6))
        self.win_sub = S.mixed('¿Quién estuvo más cerca? 👇', 52, INK)
        self.cta1 = S.mixed('Reto #2: otra pelota, otro número 🔁', 44, (200, 210, 255), 'bold')
        self.cta2 = fit_text('Más juegos para la clase en el canal', 900, 38, fill=(200, 210, 255), weight='bold')
        self.lleno = S.pill('¡LLENO!', 60, (20, 24, 60), GOLD, pad=(40, 18))

    def colour(self, t):
        r, g, b = colorsys.hsv_to_rgb((t * 0.09) % 1, 0.62, 1.0)
        return int(r * 255), int(g * 255), int(b * 255)

    def draw_world(self, img, snap, t):
        d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse((C[0] - RC - 18, C[1] - RC - 18, C[0] + RC + 18, C[1] + RC + 18), fill=(255, 255, 255, 10))
        d.ellipse((C[0] - RC, C[1] - RC, C[0] + RC, C[1] + RC), fill=(8, 10, 34, 170), outline=(255, 255, 255, 240), width=12)
        k = min(len(self.snaps) - 1, int(t * S.FPS))
        # the trail: where the ball was over the last second, fading
        for j in range(max(0, k - 30), k, 2):
            s = self.snaps[j]
            p, r = s['P'][0], s['r']
            a = (j - (k - 30)) / 30
            col = self.colour(j / S.FPS)
            d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), outline=col + (int(170 * a),), width=4)
        p, r = snap['P'][0], snap['r']
        col = self.colour(t)
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col + (255,), outline=(255, 255, 255, 255), width=5)
        g = r * 0.3
        d.ellipse((p[0] - r * 0.5, p[1] - r * 0.6, p[0] - r * 0.5 + g, p[1] - r * 0.6 + g * 0.6), fill=(255, 255, 255, 70))
        if self.t_result is not None and self.t_result <= t < self.t_card:
            Q.comp_c(img, self.lleno, C[0], C[1], scale=back_out(clamp01((t - self.t_result) / 0.3)))

    def num(self, n):
        if n not in self.num_cache:
            self.num_cache[n] = S.tight(text_layer(str(n), 84, INK, 'black'))
        return self.num_cache[n]

    def board(self, img, snap, t):
        y = 1470
        box = Q.rrect_img(420, 112, 56, (255, 255, 255, 24), outline=(255, 255, 255, 90), width=3)
        Q.comp_c(img, box, W / 2, y)
        if not hasattr(self, 'lbl'):
            self.lbl = S.tight(text_layer('REBOTES', 34, (200, 210, 255), 'black'))
        Q.comp_c(img, self.lbl, W / 2 - 80, y)
        Q.comp_c(img, self.num(snap['n']), W / 2 + 110, y)

    def card(self, img, t, u):
        a = clamp01(u / 0.3)
        Q.comp_c(img, self.win_txt, W / 2, 820, alpha=a, scale=back_out(a))
        Q.comp_c(img, self.win_sub, W / 2, 960, alpha=clamp01((u - 0.5) / 0.3))
        Q.comp_c(img, self.cta1, W / 2, 1060, alpha=clamp01((u - 0.8) / 0.3))
        Q.comp_c(img, self.cta2, W / 2, 1140, alpha=clamp01((u - 1.1) / 0.3))

    def soundtrack(self, path):
        self.w.hits = []          # the bounces play notes instead of bumps (extra_sound)
        super().soundtrack(path)

    def extra_sound(self, buf, rng):
        last = -1
        for j, t in enumerate(self.bounces):
            if t >= self.t_card: break
            f = _HZ[ODE[j % len(ODE)]] * 2
            dur = 0.5 if t - last > 0.25 else 0.25
            S._place(buf, S._tone([f, f * 2, f * 3, f / 2], dur, 0.003, dur * 0.45, [1, 0.35, 0.12, 0.3]), t, 0.36)
            last = t


if __name__ == '__main__':
    S.main(PelotaCrece)
