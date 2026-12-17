"""s04 -- GUERRA DE COLORES: four fruits paint the board. The board starts split in four; each fruit bounces
freely across its own colour and, when it hits a square of another colour, paints it its own and bounces back.
Every four seconds a star appears: the fruit that grabs it gets one more ball. After 28 seconds, the fruit with
the most squares wins. (Without the stars it is always a draw: whoever is behind has the bigger target.)

    python3 s04_guerra_colores.py                 # -> videos/s04_guerra_colores.mp4
    python3 s04_guerra_colores.py --seeds 0-30    # winner and shares for each seed
    python3 s04_guerra_colores.py --stills 2,14,27
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import quiz as Q
import sim as S
from sim import W, INK, GOLD, clamp01, ease_out, back_out, text_layer, fit_text

TEAMS = [('🍓', 'FRUTILLA', (240, 72, 96)), ('🫐', 'ARÁNDANO', (88, 110, 255)),
         ('🍋', 'LIMÓN', (255, 206, 58)), ('🥝', 'KIWI', (110, 200, 80))]
N = 24                        # cells per side
CELL = 40
GX, GY = 60, 420              # the board's top-left corner
RB, SPEED = 17, 620
PLAY = 28.0
STARS = [3.0, 7.0, 11.0, 15.0, 19.0, 23.0]
NOTES = [523.25, 659.25, 783.99, 1046.5]


class PaintWorld(S.World):
    """four balls on a grid of colours: a ball crosses its own colour and bounces off (and paints) any other"""
    def __init__(self, rng):
        super().__init__()
        self.rng = rng
        self.grid = np.zeros((N, N), int)
        h = N // 2
        self.grid[:h, :h], self.grid[:h, h:], self.grid[h:, :h], self.grid[h:, h:] = 0, 1, 2, 3
        self.team = []
        self.flips = []

    def step(self, dt=S.DT):
        self.t += dt
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)]
        for i in range(len(self.P)):
            self.P[i] += self.V[i] * dt
            k = self.team[i]
            for dx, dy in dirs:
                x, y = self.P[i][0] + dx * RB, self.P[i][1] + dy * RB
                cx, cy = int((x - GX) // CELL), int((y - GY) // CELL)
                if 0 <= cx < N and 0 <= cy < N and self.grid[cy, cx] != k:
                    if np.dot(self.V[i], (dx, dy)) <= 0: continue        # only what lies ahead
                    self.grid[cy, cx] = k
                    self.flips.append((self.t, k))
                    if abs(dx) > abs(dy): self.V[i][0] *= -1
                    elif abs(dy) > abs(dx): self.V[i][1] *= -1
                    else: self.V[i] *= -1
                    break
            # the board's edges
            for ax, lo, hi in ((0, GX, GX + N * CELL), (1, GY, GY + N * CELL)):
                if self.P[i][ax] - RB < lo: self.P[i][ax] = lo + RB; self.V[i][ax] = abs(self.V[i][ax])
                if self.P[i][ax] + RB > hi: self.P[i][ax] = hi - RB; self.V[i][ax] = -abs(self.V[i][ax])
            # a whisper of randomness, so no ball repeats the same path for ever
            a = self.rng.normal(0, 0.25 * dt ** 0.5)
            c, s = math.cos(a), math.sin(a)
            vx, vy = self.V[i]
            self.V[i] = (c * vx - s * vy, s * vx + c * vy)


class GuerraColores(S.Short):
    name = 's04_guerra_colores'
    title = 'GUERRA DE COLORES'
    ask = '¿Qué fruta pinta más? Comenta 👇'
    series = 'RONDA 1'
    seed = 9           # frutilla pulls ahead with two stars (--seeds to look at others)
    after = 0.6
    t_max = PLAY + 2

    def setup(self):
        self.w = PaintWorld(self.rng)
        h = N * CELL / 4
        for k, (cx, cy) in enumerate(((GX + h, GY + h), (GX + 3 * h, GY + h), (GX + h, GY + 3 * h), (GX + 3 * h, GY + 3 * h))):
            a = self.rng.uniform(0, 2 * np.pi)
            self.w.add_ball((cx, cy), (SPEED * math.cos(a), SPEED * math.sin(a)), RB)
            self.w.team.append(k)

    def logic(self, t):
        w = self.w
        if not hasattr(self, 'stars'): self.stars = []
        while len(self.stars) < len(STARS) and t >= STARS[len(self.stars)]:
            p = np.array((GX + CELL * self.rng.uniform(3, N - 3), GY + CELL * self.rng.uniform(3, N - 3)))
            self.stars.append(dict(t=t, p=p, by=None, t_by=None))
        for st in self.stars:
            if st['by'] is not None: continue
            d = np.hypot(*(w.P - st['p']).T)
            i = int(np.argmin(d))
            if d[i] < RB + 26:
                k = w.team[i]
                st['by'], st['t_by'] = k, t
                a = self.rng.uniform(0, 2 * np.pi)
                w.add_ball(st['p'].copy(), (SPEED * math.cos(a), SPEED * math.sin(a)), RB)
                w.team.append(k)
                self.events.append((t, 'star', (k, st['p'].copy())))

    def shares(self, grid=None):
        g = self.w.grid if grid is None else grid
        return np.bincount(g.ravel(), minlength=4) / (N * N)

    def over(self, t):
        return int(np.argmax(self.shares())) if t >= PLAY else None

    def describe(self):
        return 'shares ' + ' '.join(f'{x:.0%}' for x in self.shares())

    def state(self):
        st = [(x['p'].copy(), x['by'], x['t'], x['t_by']) for x in getattr(self, 'stars', [])]
        return dict(grid=self.w.grid.copy(), stars=st)

    # ------------------------------------------------------------ drawing
    def prepare(self):
        super().prepare()
        self.spr = [S.emoji_ball(e, RB + 4, bg=(255, 255, 255), rim=(30, 30, 50)) for e, _, _ in TEAMS]
        self.icons = [S.emoji_ball(e, 30) for e, _, _ in TEAMS]
        lines = Image.new('RGBA', (N * CELL, N * CELL), (0, 0, 0, 0))
        d = ImageDraw.Draw(lines)
        for j in range(N + 1):
            d.line([(j * CELL, 0), (j * CELL, N * CELL)], fill=(0, 0, 0, 40), width=2)
            d.line([(0, j * CELL), (N * CELL, j * CELL)], fill=(0, 0, 0, 40), width=2)
        self.lines = lines
        self.pal = np.array([c for _, _, c in TEAMS], np.uint8)
        self.num_cache = {}
        self.star = S.emoji_ball('⭐', 30)
        self.plus = S.tight(text_layer('+1 BOLA', 46, INK, 'black', stroke=5))
        k = self.result
        self.win_icon = S.emoji_ball(TEAMS[k][0], 120, bg=TEAMS[k][2], rim=(255, 255, 255))
        self.win_txt = fit_text(f'¡GANA {TEAMS[k][1]}!', 960, 116, fill=GOLD, weight='black', shadow=(0, 6))
        self.win_sub = S.mixed(f'{self.shares(self.snaps[-1]["grid"])[k]:.0%} del tablero', 50, INK)
        self.cta1 = S.mixed('¿Elegiste bien? Comenta 👇', 50, (200, 210, 255), 'bold')
        self.cta2 = fit_text('Ronda 2 en el próximo short · más juegos en el canal', 900, 36, fill=(200, 210, 255), weight='bold')

    def draw_world(self, img, snap, t):
        g = snap['grid']
        board = Image.fromarray(self.pal[g], 'RGB').resize((N * CELL, N * CELL), Image.NEAREST).convert('RGBA')
        board.alpha_composite(self.lines)
        sh = Q.rrect_img(N * CELL + 24, N * CELL + 24, 24, (0, 0, 0, 90))
        Q.comp(img, sh, GX - 12, GY - 4)
        mask = Q.rrect_img(N * CELL, N * CELL, 18, (255, 255, 255)).getchannel('A')
        board.putalpha(mask)
        img.alpha_composite(board, (GX, GY))
        for (p, by, ts, tb) in snap['stars']:
            if by is None:                     # a waiting star, pulsing
                sc = back_out(clamp01((t - ts) / 0.4)) * (1 + 0.08 * math.sin(t * 9))
                Q.comp_c(img, self.star, p[0], p[1], scale=sc)
        for (te, kind, (k, p)) in self.events:     # grabbed: '+1' and a ring in the team's colour
            dt = t - te
            if kind == 'star' and 0 <= dt < 0.9:
                u = dt / 0.9
                rr = 30 + 80 * ease_out(u)
                d = ImageDraw.Draw(img, 'RGBA')
                d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), outline=(255, 255, 255, int(255 * (1 - u))), width=6)
                Q.comp_c(img, self.plus, p[0], p[1] - 40 - 60 * ease_out(u), alpha=1 - u)
        P = snap['P']
        for i in range(len(P)):
            Q.comp_c(img, self.spr[self.w.team[i]], P[i][0], P[i][1])
        # the clock: a thin bar over the board that runs out
        u = clamp01(t / PLAY)
        d = ImageDraw.Draw(img, 'RGBA')
        d.rounded_rectangle((GX, GY - 34, GX + N * CELL, GY - 18), 8, fill=(255, 255, 255, 40))
        d.rounded_rectangle((GX, GY - 34, GX + max(16, N * CELL * (1 - u)), GY - 18), 8, fill=GOLD + (255,))

    def num(self, s):
        if s not in self.num_cache:
            self.num_cache[s] = S.tight(text_layer(s, 50, INK, 'black'))
        return self.num_cache[s]

    def board(self, img, snap, t):
        sh = self.shares(snap['grid'])
        lead = int(np.argmax(sh))
        y = 1468
        for k in range(4):
            x = 150 + 260 * k
            box = Q.rrect_img(226, 96, 48, (255, 255, 255, 40 if k == lead else 18),
                              outline=TEAMS[k][2] + (255,), width=5 if k == lead else 3)
            Q.comp_c(img, box, x, y)
            Q.comp_c(img, self.icons[k], x - 58, y)
            Q.comp_c(img, self.num(f'{round(sh[k] * 100)}%'), x + 34, y)

    def card(self, img, t, u):
        k = self.result
        d = ImageDraw.Draw(img, 'RGBA')
        rr = 150 + 12 * math.sin(u * 5)
        d.ellipse((W / 2 - rr, 740 - rr, W / 2 + rr, 740 + rr), fill=TEAMS[k][2] + (80,))
        Q.comp_c(img, self.win_icon, W / 2, 740, scale=back_out(clamp01(u / 0.45)))
        a = clamp01((u - 0.25) / 0.3)
        Q.comp_c(img, self.win_txt, W / 2, 980, alpha=a, scale=0.9 + 0.1 * a)
        Q.comp_c(img, self.win_sub, W / 2, 1080, alpha=clamp01((u - 0.5) / 0.3))
        Q.comp_c(img, self.cta1, W / 2, 1170, alpha=clamp01((u - 0.8) / 0.3))
        Q.comp_c(img, self.cta2, W / 2, 1250, alpha=clamp01((u - 1.1) / 0.3))

    def soundtrack(self, path):
        self.w.hits = []          # the painting makes its own sounds (extra_sound)
        super().soundtrack(path)

    def extra_sound(self, buf, rng):
        last = -1
        for (t, k) in self.w.flips:
            if t >= self.t_card: break
            if t - last < 0.06: continue
            last = t
            f = NOTES[k]
            S._place(buf, S._tone([f, f * 2], 0.12, 0.002, 0.04, [1, 0.3]), t, 0.14)
        for (t, kind, data) in self.events:
            if kind == 'star':
                S._place(buf, S._tone([784, 1175, 1568], 0.5, 0.003, 0.18, [1, 0.5, 0.3]), t, 0.4)
        for j in range(3):          # tick-tock over the last 3 seconds
            S._place(buf, S.E._tick(high=True), PLAY - 3 + j, 0.5)


if __name__ == '__main__':
    S.main(GuerraColores)
