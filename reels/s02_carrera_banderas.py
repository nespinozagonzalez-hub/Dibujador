"""s02 -- CARRERA DE BANDERAS: Latin America's flags as marbles, a series. Every episode the marbles of the
countries still in the game roll down a zigzag of ramps with bumps, spinning bars and pegs; the last one to
cross the finish line is eliminated. The next episode starts with the ones left, on a new course (each
episode's course comes from its number), until one country wins.

    python3 s02_carrera_banderas.py                  # episode 1 -> videos/s02_carrera_banderas_ep01.mp4
    python3 s02_carrera_banderas.py --ep 2           # episode 2: replays episode 1 quickly to know who is out
    python3 s02_carrera_banderas.py --ep 1 --seeds 0-20   # how each layout plays (leader time, last time)
    python3 s02_carrera_banderas.py --ep 1 --stills 2,12,24
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

import quiz as Q
import sim as S
from sim import W, INK, GOLD, CORAL, clamp01, ease_out, back_out, text_layer, fit_text

COUNTRIES = [('🇦🇷', 'ARGENTINA'), ('🇧🇴', 'BOLIVIA'), ('🇧🇷', 'BRASIL'), ('🇨🇱', 'CHILE'), ('🇨🇴', 'COLOMBIA'),
             ('🇨🇷', 'COSTA RICA'), ('🇨🇺', 'CUBA'), ('🇪🇨', 'ECUADOR'), ('🇸🇻', 'EL SALVADOR'), ('🇬🇹', 'GUATEMALA'),
             ('🇭🇳', 'HONDURAS'), ('🇲🇽', 'MÉXICO'), ('🇳🇮', 'NICARAGUA'), ('🇵🇦', 'PANAMÁ'), ('🇵🇾', 'PARAGUAY'),
             ('🇵🇪', 'PERÚ'), ('🇵🇷', 'PUERTO RICO'), ('🇩🇴', 'REP. DOMINICANA'), ('🇺🇾', 'URUGUAY'), ('🇻🇪', 'VENEZUELA')]

X0, X1 = 40, 1040            # the course's side walls
TOP, FIN = 400, 1462         # first ramp, finish line
RB = 22                      # marble radius
GAP = 150                    # the hole at the low end of each ramp: wide, or the marbles wedge into an arch
LANE = (171, 182, 230)
RAMP_COLOURS = [(255, 107, 107), (255, 168, 76), (255, 214, 90), (86, 214, 150), (84, 176, 255), (170, 130, 255)]
SEEDS = {1: 4, 2: 28}        # the course of each episode (picked with --seeds: a close finish at 25-30 s)


def eliminated_before(ep):
    """replay episodes 1..ep-1 (quickly) and return the countries they eliminated, in order"""
    out = []
    for e in range(1, ep):
        g = Carrera(ep=e, out_before=list(out))
        g.simulate(quick=True)
        out.append(g.result)
    return out


class Carrera(S.Short):
    title = 'CARRERA DE BANDERAS'
    ask = 'El último queda eliminado 👇 ¡Comenta tu país!'
    hit_f = (300, 620)
    after = 1.4
    card_time = 4.0
    t_max = 45

    def __init__(self, ep=1, seed=None, out_before=None):
        self.ep = ep
        self.out_before = eliminated_before(ep) if out_before is None else out_before
        self.cast = [c for c in range(len(COUNTRIES)) if c not in self.out_before]
        self.name = f's02_carrera_banderas_ep{ep:02d}'
        self.series = f'EPISODIO {ep} · QUEDAN {len(self.cast)}'
        super().__init__(SEEDS.get(ep, 100 + ep) if seed is None else seed)

    # ------------------------------------------------------------ the course
    def setup(self):
        w, rng = self.w, self.rng
        w.g = 1500
        w.e_ball = 0.35
        w.fric = 0.15
        w.segs += [S.Seg((X0, TOP - 60), (X0, FIN + 40), 14, draw=False), S.Seg((X1, TOP - 60), (X1, FIN + 40), 14, draw=False)]
        n = 6
        dy = (FIN - 140 - TOP) / (n - 1)
        drop = 104
        self.ramps = []
        for k in range(n):
            y = TOP + k * dy
            if k % 2 == 0: a, b = (X0, y), (X1 - GAP, y + drop)       # slopes down to the right
            else: a, b = (X1, y), (X0 + GAP, y + drop)                 # slopes down to the left
            sg = S.Seg(a, b, 14, colour=RAMP_COLOURS[k % len(RAMP_COLOURS)], e=0.25)
            w.segs.append(sg)
            self.ramps.append(sg)
            # a bump on some ramps: a half-buried peg that makes marbles hop and swap places
            if rng.random() < 0.6:
                p = np.array(a) + (np.array(b) - np.array(a)) * rng.uniform(0.3, 0.7)
                w.pegs.append(S.Peg(p + (0, 2), 8, colour=GOLD, e=0.5))
            # a spinning bar over some ramps
            if k in (1, 3) or (k in (2, 4) and rng.random() < 0.5):
                u = rng.uniform(0.35, 0.65)
                c = np.array(a) + (np.array(b) - np.array(a)) * u + (0, -72)
                L = 44
                # a paddle wheel: its low tip sweeps the way the marbles go (the other way it would jam them)
                spin = (1 if k % 2 else -1) * rng.uniform(2.2, 3.2)
                w.segs.append(S.Seg(c - (L, 0), c + (L, 0), 10, colour=(255, 120, 160), e=0.6, pivot=c, spin=spin))
        # the funnel to the finish line
        yb = TOP + (n - 1) * dy + drop
        w.segs.append(S.Seg((X0 + GAP + 10, yb + 70), (W / 2 - 34, FIN - 20), 12, colour=LANE, e=0.3))
        w.segs.append(S.Seg((X1 - 10, yb + 60), (W / 2 + 34, FIN - 20), 12, colour=LANE, e=0.3))
        # the marbles fall in at the top in a random order
        order = rng.permutation(self.cast)
        self.who = []
        for j, c in enumerate(order):
            row, col = divmod(j, 10)
            p = (X0 + 40 + col * 46 + (row % 2) * 20 + rng.uniform(-4, 4), TOP - 40 - row * 44)
            w.add_ball(p, (rng.uniform(-20, 40), 0), RB)
            self.who.append(int(c))
        self.who = np.array(self.who)
        self.finished = []
        self.fin_t = []
        self.still = np.zeros(len(self.who))

    def logic(self, t):
        w = self.w
        A = w.alive
        if self.result is not None:        # decided: the last marble stops where it is, under its ELIMINADO label
            for i in np.flatnonzero(A):
                if getattr(self, 'pin', None) is None: self.pin = w.P[i].copy()
                w.P[i] = self.pin
                w.V[i] = 0
            return
        w.spin[A] -= w.V[A, 0] / RB * S.DT * 57.3
        w.V[A] *= (1 - 0.12 * S.DT)                     # air drag: no marble flies away
        # the machine shakes a little: a marble that has been still for a second gets a nudge down the slope
        sp = np.hypot(*w.V.T)
        self.still = np.where(A & (sp < 15), self.still + S.DT, 0)
        for i in np.flatnonzero(self.still > 1.0):
            w.V[i] += (self.rng.uniform(-140, 140), -120)
            self.still[i] = 0
        for i in np.flatnonzero(A & (w.P[:, 1] > FIN)):
            w.alive[i] = False
            self.finished.append(int(i))
            self.fin_t.append(t)
            self.events.append((t, 'fin', (int(i), len(self.finished))))

    def over(self, t):
        left = np.flatnonzero(self.w.alive)
        if len(left) == 1: return int(self.who[left[0]])
        return None

    def timeout(self):
        left = np.flatnonzero(self.w.alive)
        return int(self.who[left[np.argmin(self.w.P[left, 1])]]) if len(left) else int(self.who[self.finished[-1]])

    def describe(self):
        ft = self.fin_t
        left = np.flatnonzero(self.w.alive)
        gap = FIN - self.w.P[left[0], 1] if len(left) == 1 else -1
        return (f'first {ft[0]:.1f}s, 2nd-last {ft[-1]:.1f}s, out {COUNTRIES[self.result][1]}, '
                f'{gap:.0f}px from the line') if ft else ''

    def state(self):
        return dict(n_fin=len(self.finished))

    # ------------------------------------------------------------ drawing
    def prepare(self):
        super().prepare()
        self.spr = {int(c): S.flag_ball(COUNTRIES[c][0], RB) for c in self.cast}
        self.course = Image.new('RGBA', (W, S.H), (0, 0, 0, 0))
        ss = 2
        big = Image.new('RGBA', (W * ss, S.H * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        d.rounded_rectangle((X0 * ss, (TOP - 70) * ss, X1 * ss, (FIN + 30) * ss), 30 * ss, fill=(8, 12, 36, 150),
                            outline=(255, 255, 255, 60), width=3 * ss)
        for sg in self.w.segs:
            if sg.pivot is None and sg.draw:
                sh = (0, 7 * ss)          # a dark lip under each rail gives it some depth
                d.line([tuple(sg.a * ss + sh), tuple(sg.b * ss + sh)], fill=(0, 0, 0, 90), width=int(sg.th * ss))
                d.line([tuple(sg.a * ss), tuple(sg.b * ss)], fill=sg.colour + (255,), width=int(sg.th * ss))
                for p in (sg.a, sg.b):
                    r = sg.th * ss / 2
                    d.ellipse((p[0] * ss - r, p[1] * ss - r, p[0] * ss + r, p[1] * ss + r), fill=sg.colour + (255,))
        for pg in self.w.pegs:
            r = pg.r * ss
            d.ellipse((pg.c[0] * ss - r, pg.c[1] * ss - r, pg.c[0] * ss + r, pg.c[1] * ss + r), fill=pg.colour + (255,))
        # the finish line: a checkered strip
        for k in range(10):
            x = W / 2 - 60 + k * 12
            for r_ in range(2):
                if (k + r_) % 2 == 0:
                    d.rectangle((x * ss, (FIN - 6 + r_ * 8) * ss, (x + 12) * ss, (FIN + 2 + r_ * 8) * ss), fill=(255, 255, 255, 255))
        self.course = big.resize((W, S.H), Image.LANCZOS)
        self.meta = S.pill('META', 26, (20, 24, 60), GOLD)
        self.num_cache = {}
        self.out_name = fit_text(COUNTRIES[self.result][1], 900, 110, fill=CORAL, weight='black', shadow=(0, 6))
        self.out_flag = S.flag_ball(COUNTRIES[self.result][0], 110)
        self.cta1 = S.mixed(f'Episodio {self.ep + 1}: quedan {len(self.cast) - 1} 👉', 52, INK)
        self.cta2 = S.mixed('¿Quién cae después? Comenta 👇', 44, (200, 210, 255), 'bold')
        self.cta3 = fit_text('Más juegos para la clase en el canal', 900, 38, fill=(200, 210, 255), weight='bold')
        self.out_lbl = S.pill('ELIMINADO', 40, INK, CORAL)

    def header(self, img, t):
        Q.comp_c(img, self.series_img, W / 2, 96)
        Q.comp_c(img, self.title_img, W / 2, 176)
        pulse = 1 + 0.035 * math.sin(t * 7) if t < 5 else 1
        Q.comp_c(img, self.ask_img, W / 2, 262, scale=pulse)

    def draw_world(self, img, snap, t):
        img.alpha_composite(self.course)
        Q.comp_c(img, self.meta, W / 2, FIN + 52)
        for (a, b), sg in zip(snap['segs'], self.w.segs):
            if sg.pivot is not None:
                d = ImageDraw.Draw(img, 'RGBA')
                d.line([tuple(a), tuple(b)], fill=sg.colour + (255,), width=int(sg.th))
                for p in (a, b, sg.pivot):
                    d.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), fill=sg.colour + (255,))
        P, A, spin = snap['P'], snap['alive'], snap['spin']
        left = np.flatnonzero(A)
        danger = len(left) <= 3
        d = ImageDraw.Draw(img, 'RGBA')
        for i in left:
            if danger:
                rr = RB + 10 + 4 * math.sin(t * 12)
                d.ellipse((P[i][0] - rr, P[i][1] - rr, P[i][0] + rr, P[i][1] + rr), outline=CORAL + (230,), width=5)
            Q.comp_c(img, S.rotated(self.spr[int(self.who[i])], spin[i]), P[i][0], P[i][1])
        # the ones that just crossed the line: a flash and their place number
        for (te, kind, (i, place)) in self.events:
            dt = t - te
            if kind == 'fin' and 0 <= dt < 0.8:
                u = dt / 0.8
                Q.comp_c(img, self.place(place), W / 2 + (130 if place % 2 else -130), FIN + 50 - 40 * ease_out(u), alpha=1 - u)

    def place(self, n):
        if n not in self.num_cache:
            self.num_cache[n] = S.tight(text_layer(f'{n}º', 44, GOLD, 'black'))
        return self.num_cache[n]

    def board(self, img, snap, t):
        n = snap['n_fin']
        key = ('lleg', n)
        if key not in self.num_cache:
            self.num_cache[key] = S.pill(f'LLEGARON {n}/{len(self.cast)}', 34, INK, (60, 70, 130))
        Q.comp_c(img, self.num_cache[key], W / 2, 1585)
        if self.t_result is not None and t >= self.t_result and t < self.t_card:
            k = min(len(self.snaps) - 1, int(t * S.FPS))
            P, A = self.snaps[k]['P'], self.snaps[k]['alive']
            left = np.flatnonzero(A)
            if len(left):
                p = P[left[0]]
                Q.comp_c(img, self.out_lbl, min(max(p[0], 160), W - 160), p[1] - 70,
                         scale=back_out(clamp01((t - self.t_result) / 0.35)))

    def card(self, img, t, u):
        d = ImageDraw.Draw(img, 'RGBA')
        rr = 150 + 10 * math.sin(u * 5)
        d.ellipse((W / 2 - rr, 760 - rr, W / 2 + rr, 760 + rr), fill=CORAL + (60,))
        Q.comp_c(img, self.out_lbl, W / 2, 560, alpha=clamp01(u / 0.3))
        Q.comp_c(img, self.out_flag, W / 2, 760, scale=back_out(clamp01(u / 0.45)))
        a = clamp01((u - 0.25) / 0.3)
        Q.comp_c(img, self.out_name, W / 2, 990, alpha=a, scale=0.9 + 0.1 * a)
        Q.comp_c(img, self.cta1, W / 2, 1110, alpha=clamp01((u - 0.6) / 0.3))
        Q.comp_c(img, self.cta2, W / 2, 1200, alpha=clamp01((u - 0.9) / 0.3))
        Q.comp_c(img, self.cta3, W / 2, 1280, alpha=clamp01((u - 1.2) / 0.3))

    def extra_sound(self, buf, rng):
        for (t, kind, data) in self.events:
            if kind == 'fin':
                S._place(buf, S._tone([880 + 40 * min(data[1], 12), 1760], 0.18, 0.002, 0.06, [1, 0.3]), t, 0.22)
        if self.t_result is not None:
            S._place(buf, S._tone([220, 165], 0.6, 0.01, 0.25, [1, 0.6]), self.t_result, 0.45)


def main():
    a = sys.argv[1:]
    ep = int(a[a.index('--ep') + 1]) if '--ep' in a else 1
    if '--seeds' in a:
        out = eliminated_before(ep)
        lo, hi = (int(x) for x in a[a.index('--seeds') + 1].split('-'))
        for s in range(lo, hi + 1):
            g = Carrera(ep, seed=s, out_before=out)
            r, t = g.simulate(quick=True)
            print(f'seed {s:3d}: {g.describe()} (end {t:.1f}s)', flush=True)
        return
    seed = int(a[a.index('--seed') + 1]) if '--seed' in a else None
    g = Carrera(ep, seed=seed)
    stills = [float(x) for x in a[a.index('--stills') + 1].split(',')] if '--stills' in a else None
    g.render(stills)


if __name__ == '__main__':
    main()
