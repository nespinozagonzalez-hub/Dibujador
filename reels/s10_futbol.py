"""s10 -- FÚTBOL DE BOLITAS: two countries, four marbles each, one ball, 30 seconds. Every player chases the
ball and tries to push it towards the other goal; the physics does the rest. After a goal everyone goes back
to their places. A series: each episode is a new match.

    python3 s10_futbol.py                 # -> videos/s10_futbol.mp4   (Chile vs Argentina)
    python3 s10_futbol.py --seeds 0-30    # score for each seed
    python3 s10_futbol.py --stills 2,12,24
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import quiz as Q
import sim as S
from sim import W, INK, GOLD, CORAL, clamp01, ease_out, back_out, text_layer, fit_text

TEAMS = [('🇨🇱', 'CHILE'), ('🇦🇷', 'ARGENTINA')]       # team 0 attacks up, team 1 attacks down
X0, X1, Y0, Y1 = 80, 1000, 540, 1400
GOAL = 330                    # goal mouth width
MATCH = 30.0
RB, RBALL = 32, 24
FORM = [(-0.3, 0.30), (0.3, 0.30), (0, 0.17), (0, 0.42)]    # kick-off places (x, y as fractions from the middle)


class Futbol(S.Short):
    name = 's10_futbol'
    title = 'FÚTBOL DE BOLITAS'
    ask = '¿Quién gana? Comenta tu resultado 👇'
    series = 'PARTIDO #1'
    seed = 6                      # 2-1: Chile scores, Argentina levels, Chile wins it at 24 s
    hit_f = (260, 520)
    after = 0.3
    t_max = MATCH + 1

    def setup(self):
        w, rng = self.w, self.rng
        w.e_ball = 0.9
        w.fric = 0.0
        cx = (X0 + X1) / 2
        gl, gr = cx - GOAL / 2, cx + GOAL / 2
        e = 0.85
        # the field with a gap in the middle of the top and bottom lines, and a net behind each gap
        for a, b in (((X0, Y0), (gl, Y0)), ((gr, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (gr, Y1)),
                     ((gl, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0)),
                     ((gl, Y0), (gl, Y0 - 60)), ((gl, Y0 - 60), (gr, Y0 - 60)), ((gr, Y0 - 60), (gr, Y0)),
                     ((gl, Y1), (gl, Y1 + 60)), ((gl, Y1 + 60), (gr, Y1 + 60)), ((gr, Y1 + 60), (gr, Y1))):
            w.segs.append(S.Seg(a, b, 10, e=e, draw=False))
        self.team = []
        for k in range(2):
            for fx, fy in FORM:
                w.add_ball(self.home(k, fx, fy), (0, 0), RB, m=1.0)
                self.team.append(k)
        self.ball = w.add_ball(((X0 + X1) / 2, (Y0 + Y1) / 2), (rng.uniform(-60, 60), rng.uniform(-30, 30)), RBALL, m=0.35)
        self.team = np.array(self.team)
        self.score = [0, 0]
        self.goals = []           # (t, team)
        self.pause = -1
        self.t_now = 0
        self.touch = (0, -1)
        self.phase = rng.uniform(0, 6.28, (8, 2))

    def home(self, k, fx, fy):
        cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
        hw, hh = (X1 - X0) / 2, (Y1 - Y0) / 2
        return np.array((cx + fx * hw * 1.6, cy + (fy if k == 0 else -fy) * hh * 1.6))

    def reset(self):
        w = self.w
        j = 0
        for k in range(2):
            for fx, fy in FORM:
                w.P[j] = self.home(k, fx, fy); w.V[j] = 0
                j += 1
        w.P[self.ball] = ((X0 + X1) / 2, (Y0 + Y1) / 2)
        w.V[self.ball] = (self.rng.uniform(-80, 80), 0)

    def on_pair(self, i, j, speed):
        """a player touching the ball kicks it towards the other goal (not always well aimed)"""
        if self.ball not in (i, j) or self.pause > 0: return
        p = j if i == self.ball else i
        w, rng = self.w, self.rng
        k = self.team[p]
        goal = np.array(((X0 + X1) / 2 + rng.uniform(-GOAL / 2, GOAL / 2), Y0 - 40 if k == 0 else Y1 + 40))
        aim = goal - w.P[self.ball]
        far = clamp01(np.linalg.norm(aim) / 900)          # close to goal = better aim
        ang = math.atan2(aim[1], aim[0]) + rng.normal(0, self.spray * (0.35 + 0.65 * far))
        if p % 4 == 3: ang = math.atan2(aim[1], aim[0]) + rng.normal(0, 0.9)   # the keeper just clears it
        sp = rng.uniform(*self.kick)
        w.V[self.ball] = np.array((math.cos(ang), math.sin(ang))) * sp
        self.touch = (self.t_now, p)

    spray = 0.55                  # how badly aimed a kick is (radians)
    kick = (520, 820)

    def logic(self, t):
        w = self.w
        self.t_now = t
        if t < self.pause:                      # celebrating a goal: everyone still
            w.V[:] = 0
            return
        if self.pause > 0 and t >= self.pause:
            self.pause = -1
            self.reset()
        if t >= MATCH:
            w.V[:] *= 0.9
            return
        b = w.P[self.ball]
        for i in range(8):
            k = self.team[i]
            goal = np.array(((X0 + X1) / 2, Y0 - 30 if k == 0 else Y1 + 30))
            aim = goal - b
            aim /= max(np.linalg.norm(aim), 1)
            target = b - aim * (RB + RBALL)          # get behind the ball, then push through it
            if i % 4 == 3:                            # the keeper stays near its own goal
                own = np.array(((X0 + X1) / 2, Y1 - 70 if k == 0 else Y0 + 70))
                target = own + (b - own) * 0.18
            d = target - w.P[i]
            dist = max(np.linalg.norm(d), 1)
            ph = self.phase[i]
            jit = np.array([math.sin(t * 2.3 + ph[0]), math.cos(t * 1.9 + ph[1])]) * 0.5
            acc = d / dist + jit
            w.V[i] += acc / max(np.linalg.norm(acc), 1e-6) * 900 * S.DT
            sp = np.linalg.norm(w.V[i])
            cap = 240 if i % 4 == 3 else 420
            if sp > cap: w.V[i] *= cap / sp
            w.V[i] *= (1 - 1.2 * S.DT)
        w.V[self.ball] *= (1 - 0.5 * S.DT)
        sp = np.linalg.norm(w.V[self.ball])
        if sp > 900: w.V[self.ball] *= 900 / sp
        y = w.P[self.ball][1]
        if y < Y0 - RBALL * 0.8: self.goal(t, 0)
        elif y > Y1 + RBALL * 0.8: self.goal(t, 1)

    def goal(self, t, k):
        self.score[k] += 1
        self.goals.append((t, k))
        self.events.append((t, 'goal', k))
        self.pause = t + 1.6

    def over(self, t):
        if t < MATCH: return None
        a, b = self.score
        return 0 if a > b else 1 if b > a else -1

    def describe(self):
        return f'{self.score[0]}-{self.score[1]}  goals ' + ' '.join(f'{t:.1f}{"CA"[k]}' for t, k in self.goals)

    def state(self):
        return dict(score=tuple(self.score))

    # ------------------------------------------------------------ drawing
    def prepare(self):
        super().prepare()
        self.spr = [S.flag_ball(f, RB) for f, _ in TEAMS]
        self.ball_spr = S.emoji_ball('⚽', RBALL)
        self.flags = [S.flag_ball(f, 40) for f, _ in TEAMS]
        self.gol = S.tight(text_layer('¡GOOOL!', 120, GOLD, 'black', stroke=8))
        self.num_cache = {}
        a, b = self.score
        if self.result == -1:
            self.win_txt = fit_text('¡EMPATE!', 960, 120, fill=GOLD, weight='black', shadow=(0, 6))
        else:
            self.win_txt = fit_text(f'¡GANA {TEAMS[self.result][1]}!', 980, 112, fill=GOLD, weight='black', shadow=(0, 6))
        self.names = [self.txt(n, 40, INK) for _, n in TEAMS]
        self.score_box = Q.rrect_img(1020, 100, 50, (0, 0, 0, 120), outline=(255, 255, 255, 90), width=3)
        self.clock_box = Q.rrect_img(300, 64, 32, (0, 0, 0, 110))
        self.big_flags = [S.flag_ball(f, 90) for f, _ in TEAMS]
        self.final = S.tight(text_layer(f'{a} - {b}', 120, INK, 'black'))
        self.cta1 = S.mixed('¿Acertaste el resultado? Comenta 👇', 46, (200, 210, 255), 'bold')
        self.cta2 = fit_text('Partido #2 en el próximo short · más juegos en el canal', 900, 36, fill=(200, 210, 255), weight='bold')
        field = Image.new('RGBA', (W, S.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(field)
        for j in range(8):          # stripes of grass
            y = Y0 + j * (Y1 - Y0) / 8
            d.rectangle((X0, y, X1, y + (Y1 - Y0) / 8), fill=(46, 150, 82, 255) if j % 2 else (54, 166, 92, 255))
        lw = (255, 255, 255, 220)
        cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
        d.rectangle((X0, Y0, X1, Y1), outline=lw, width=6)
        d.line([(X0, cy), (X1, cy)], fill=lw, width=5)
        d.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), outline=lw, width=5)
        for yy, s in ((Y0, 1), (Y1, -1)):
            d.rectangle((cx - 230, min(yy, yy + s * 150), cx + 230, max(yy, yy + s * 150)), outline=lw, width=5)
            gy = yy - s * 60
            d.rectangle((cx - GOAL / 2, min(yy, gy), cx + GOAL / 2, max(yy, gy)), fill=(255, 255, 255, 60), outline=(255, 255, 255, 255), width=6)
            for k in range(1, 7):     # the net
                x = cx - GOAL / 2 + k * GOAL / 7
                d.line([(x, min(yy, gy)), (x, max(yy, gy))], fill=(255, 255, 255, 120), width=2)
        self.field = field

    def txt(self, s, size, colour):
        key = (s, size, colour)
        if key not in self.num_cache:
            self.num_cache[key] = S.tight(text_layer(s, size, colour, 'black'))
        return self.num_cache[key]

    def draw_world(self, img, snap, t):
        img.alpha_composite(self.field)
        P = snap['P']
        for i in range(8):
            Q.comp_c(img, self.spr[self.team[i]], P[i][0], P[i][1])
        Q.comp_c(img, self.ball_spr, P[self.ball][0], P[self.ball][1])
        for (te, kind, k) in self.events:
            dt = t - te
            if kind == 'goal' and 0 <= dt < 1.6:
                Q.comp_c(img, self.gol, W / 2, (Y0 + Y1) / 2, scale=back_out(clamp01(dt / 0.3)) * (1 + 0.04 * math.sin(dt * 20)),
                         alpha=1 - clamp01((dt - 1.3) / 0.3))
                Q.comp_c(img, self.flags[k], W / 2, (Y0 + Y1) / 2 + 110, alpha=1 - clamp01((dt - 1.3) / 0.3))

    def board(self, img, snap, t):
        a, b = snap['score']
        y = 420
        Q.comp_c(img, self.score_box, W / 2, y)
        Q.comp_c(img, self.flags[0], 92, y)
        Q.comp_c(img, self.flags[1], W - 92, y)
        n0, n1 = self.names
        img.alpha_composite(n0, (148, int(y - n0.height / 2)))
        img.alpha_composite(n1, (W - 148 - n1.width, int(y - n1.height / 2)))
        Q.comp_c(img, self.txt(f'{a} - {b}', 60, GOLD), W / 2, y)
        left = int(math.ceil(max(0, MATCH - t)))
        Q.comp_c(img, self.clock_box, W / 2, Y1 + 100)
        Q.comp_c(img, self.txt(f'TIEMPO  {left}"', 38, INK if left > 5 else CORAL), W / 2, Y1 + 100)

    def card(self, img, t, u):
        a = clamp01(u / 0.4)
        Q.comp_c(img, self.big_flags[0], W / 2 - 250, 760, scale=back_out(a))
        Q.comp_c(img, self.big_flags[1], W / 2 + 250, 760, scale=back_out(a))
        Q.comp_c(img, self.final, W / 2, 760, alpha=a)
        b_ = clamp01((u - 0.3) / 0.3)
        Q.comp_c(img, self.win_txt, W / 2, 960, alpha=b_, scale=0.9 + 0.1 * b_)
        Q.comp_c(img, self.cta1, W / 2, 1080, alpha=clamp01((u - 0.7) / 0.3))
        Q.comp_c(img, self.cta2, W / 2, 1160, alpha=clamp01((u - 1.0) / 0.3))

    def extra_sound(self, buf, rng):
        for (t, kind, k) in self.events:
            if kind == 'goal':
                S._place(buf, S.applause(rng, 1.4, 90), t, 1.0)
                S._place(buf, S._tone([523.25, 659.25, 783.99], 0.8, 0.005, 0.3, [1, 0.6, 0.4]), t, 0.35)
        S._place(buf, whistle(), 0.05, 0.25)
        S._place(buf, whistle(1.0), MATCH, 0.3)


def whistle(dur=0.45):
    n = int(dur * S.SR)
    tt = np.arange(n) / S.SR
    f = 2800 + 120 * np.sin(2 * np.pi * 28 * tt)
    s = np.sin(2 * np.pi * np.cumsum(f) / S.SR)
    return s * np.minimum(1, tt / 0.02) * np.minimum(1, (dur - tt) / 0.05)


if __name__ == '__main__':
    S.main(Futbol)
