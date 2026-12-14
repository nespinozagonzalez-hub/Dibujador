"""m01 -- RITMO CON EL CUERPO: a body-percussion play-along (a classroom brain break). Notes fall down four lanes;
when a note reaches the line, everyone does that move:
    PIERNAS  pat your thighs        PALMAS  clap
    ARRIBA   clap above your head   AL LADO clap to one side
Levels add moves and speed up. The music and every percussion sound are synthesized here (original, no samples).
Background: DreamHills at night (examples/dreamhills_long_walk.py, the 'night' preset).
    python3 m01_ritmo.py                      reel, ~50 s, 1080x1920
    python3 m01_ritmo.py --layout h --long    YouTube / projector, ~2.5 min, 1920x1080
    python3 m01_ritmo.py --stills 3,8.5       check frames
    python3 m01_ritmo.py --layout h --long --thumb    the YouTube thumbnail (1280x720)
"""
import math
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import engine as E
import quiz as Q
from engine import BRAND, FPS, SR, back_out, clamp01, ease_out, text_layer, _place, _tone

LANES = [  # label, emoji, colour, code used in the patterns
    ('PIERNAS', '🦵', '#2fc983', 'M'),
    ('PALMAS', '👏', '#ff5c8a', 'P'),
    ('ARRIBA', '🙌', '#45c8ff', 'A'),
    ('AL LADO', '👐', '#a57bff', 'L'),
]
CODE = {c[3]: i for i, c in enumerate(LANES)}

# (title, subtitle, bpm, bars): a bar is 8 eighth-note slots, '.' = rest
SHORT = [
    ('NIVEL 1', 'Piernas y palmas', 92, ['M.P.M.P.'] * 4),
    ('NIVEL 2', '¡Arriba!', 92, ['M.P.A...', 'M.P.A...', 'M.P.M.A.', 'M.P.M.A.']),
    ('NIVEL 3', 'Al lado', 100, ['M.P.L.A.', 'M.P.L.A.', 'MMP.L.A.', 'MMP.L.A.']),
    ('NIVEL 4', '¡Más rápido!', 112, ['MMP.MMP.', 'MMP.A.A.', 'MMP.L.L.', 'M.P.L.A.']),
]
LONG = [
    ('NIVEL 1', 'Piernas y palmas', 90, ['M.P.M.P.'] * 4 + ['M.M.P...'] * 2 + ['M.P.M.P.'] * 2),
    ('NIVEL 2', '¡Arriba!', 92, ['M.P.A...'] * 4 + ['M.P.M.A.'] * 2 + ['MMP.A...'] * 2),
    ('NIVEL 3', 'Al lado', 96, ['M.P.L...'] * 2 + ['M.P.L.A.'] * 4 + ['MMP.L.A.'] * 2),
    ('NIVEL 4', '¡Más rápido!', 108, ['MMP.MMP.'] * 2 + ['MMP.A.A.'] * 2 + ['MMP.L.L.'] * 2 + ['M.P.L.A.'] * 2),
    ('RETO FINAL', '¡Todo junto!', 120, ['M.P.L.A.'] * 2 + ['MMP.L.A.'] * 2 + ['MMPPA.L.'] * 2 + ['M.P.L.A.'] * 2),
]
INTRO, OUTRO, LEAD = 3.0, 4.0, 1.6          # LEAD: seconds a note takes from the top of its lane to the line


class Layout:
    def __init__(self, kind):
        self.v = kind == 'v'
        if self.v:
            self.W, self.H = 1080, 1920
            self.title = [(190, 84), (282, 70)]
            self.pill_y = 388
            self.lane_x0, self.lane_w, self.lane_gap = 74, 214, 12
            self.top, self.hit, self.label_y = 450, 1330, 1446
            self.brand_y = 1530
            self.note = (176, 112, 80)                  # note w, h, emoji size (taller notes overlap at 120 bpm)
            self.target_r = 74
        else:
            self.W, self.H = 1920, 1080
            self.title = [(62, 60), (118, 44)]
            self.pill_y = 176
            self.lane_x0, self.lane_w, self.lane_gap = 470, 236, 14
            self.top, self.hit, self.label_y = 214, 860, 952
            self.brand_y = 1040
            self.note = (184, 92, 66)
            self.target_r = 66

    def lane_cx(self, i):
        return self.lane_x0 + i * (self.lane_w + self.lane_gap) + self.lane_w / 2

    @property
    def lanes_x1(self):
        return self.lane_x0 + 4 * self.lane_w + 3 * self.lane_gap


class Ritmo:
    name = 'm01_ritmo_cuerpo'
    lanes = LANES
    preset = 'night'                        # DreamHills preset: dawn, night or noon
    crf = 22                                # x264 quality; the hills scroll all the time, so long videos weigh a lot
    aac = ()                                # extra AAC encoder options
    title_text = ('RITMO CON', 'EL CUERPO')
    hint_text = 'Cuando la nota toque la línea, ¡haz el movimiento!'
    hook = False                            # True: the title is on screen from the first frame
    note_labels = False                     # True: the falling notes carry the move's name under the emoji

    def plan(self, long):
        return LONG if long else SHORT

    def layout(self, kind):
        return Layout(kind)

    def __init__(self, kind='v', long=False):
        self.L = self.layout(kind)
        self.long = long
        self.code = {c[3]: i for i, c in enumerate(self.lanes)}
        self.sections = []
        self.notes = []                     # (time, lane)
        self.rests = []                     # times of marked rests ('R' in a pattern)
        self.beats = []                     # (time, beat index in bar, bpm)
        t = INTRO
        plan = self.plan(long)
        bpm0 = plan[0][2]
        self.count = [t + i * 60 / bpm0 for i in range(4)]       # count-in: 4, 3, 2, 1
        for i, ct in enumerate(self.count):
            self.beats.append((ct, i, bpm0, -1))
        t += 4 * 60 / bpm0
        for si, (title, sub, bpm, bars) in enumerate(plan):
            beat = 60 / bpm
            sec = dict(title=title, sub=sub, bpm=bpm, t0=t, lanes=set(), bars=[])
            for bi, bar in enumerate(bars):
                sec['bars'].append((t, bar))
                for k, ch in enumerate(bar):
                    if ch == 'R':
                        self.rests.append(t + k * beat / 2)
                    elif ch != '.':
                        self.notes.append((t + k * beat / 2, self.code[ch]))
                        sec['lanes'].add(self.code[ch])
                for b in range(4):
                    self.beats.append((t + b * beat, b, bpm, len(self.beats)))
                t += 4 * beat
            sec['t1'] = t
            self.sections.append(sec)
        self.t_end_music = t
        self.total = t + OUTRO
        self.build()

    # ------------------------------------------------------------ pictures
    def background(self):
        os.makedirs(Q.CACHE, exist_ok=True)
        p = os.path.join(Q.CACHE, f'{self.name}_{"v" if self.L.v else "h"}.png')
        if os.path.exists(p): return Image.open(p).convert('RGB')
        t0 = time.time()
        sys.path.insert(0, os.path.join(E.HERE, '..', 'examples'))
        import dreamhills_long_walk as DL
        from dreamhills import DreamHills
        S = DL.SCENES[(self.preset, 'page' if self.L.v else 'wide')]
        W, H = S['size']
        g = DreamHills(W, H, seed=S['seed'], palette=S['palette'], keep_stages=False)
        g.finish(bloom=S.get('bloom', 0.3))
        DL.scene(g, S, lambda name: None)
        im = g.composite()
        if self.L.v:        # 1200 x 2400 wallpaper -> 1080 x 1920: fit the width, keep the hills, trim the sky
            im = im.resize((1080, 2160), Image.LANCZOS).crop((0, 240, 1080, 2160))
        im = im.convert('RGB')
        im.save(p)
        print(f'[{self.name}] background painted in {time.time() - t0:.1f}s', flush=True)
        return im

    def build(self):
        L = self.L
        bg = self.background().convert('RGBA')
        W, H = L.W, L.H
        # darken the sky a little behind the lanes so the notes read; lane columns of dark glass
        over = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(over)
        pad = 18
        d.rounded_rectangle((L.lane_x0 - pad, L.top - pad, L.lanes_x1 + pad, L.label_y + 46), 40, fill=(8, 12, 40, 120))
        over = over.filter(ImageFilter.GaussianBlur(6))
        bg.alpha_composite(over)
        self.col_imgs = []
        for i, (lab, emo, col, _) in enumerate(self.lanes):
            cx = L.lane_cx(i)
            colimg = Q.rrect_img(L.lane_w, L.hit - L.top + 40, 28, Q.rgba(col, 34), Q.rgba(col, 90), 2)
            bg.alpha_composite(colimg, (int(cx - L.lane_w / 2), L.top - 20))
        # the hit line and the targets
        line = Q.rrect_img(L.lanes_x1 - L.lane_x0 + 20, 8, 4, (255, 255, 255, 150))
        bg.alpha_composite(line, (L.lane_x0 - 10, L.hit - 4))
        self.targets, self.flash, self.labels, self.labels_hot, self.notes_img, self.dim = [], [], [], [], [], []
        nw, nh, es = L.note
        for i, (lab, emo, col, _) in enumerate(self.lanes):
            cx = L.lane_cx(i)
            r = L.target_r
            tgt = Q.circle_img(r, (12, 16, 48, 190), Q.rgba(col), 6)
            e = E.emoji(emo, int(r * 1.0))
            e = Q.with_alpha(e, 0.45)
            tgt.alpha_composite(e, (int(r - e.width / 2), int(r - e.height / 2)))
            bg.alpha_composite(tgt, (int(cx - r), int(L.hit - r)))
            fl = Q.circle_img(r, Q.rgba(col), (255, 255, 255, 255), 6)
            e2 = E.emoji(emo, int(r * 1.05))
            fl.alpha_composite(e2, (int(r - e2.width / 2), int(r - e2.height / 2)))
            self.flash.append(fl)
            glow = Q.circle_img(r * 1.9, Q.rgba(col, 110)).filter(ImageFilter.GaussianBlur(r * 0.35))
            self.targets.append(glow)
            ls = 30 if L.v else 28
            self.labels.append(text_layer(lab, ls, (235, 238, 255), 'black'))
            self.labels_hot.append(text_layer(lab, ls, col, 'black', stroke=3, stroke_fill=(16, 20, 60)))
            bg.alpha_composite(Q.with_alpha(self.labels[-1], 0.85),
                               (int(cx - self.labels[-1].width / 2), int(L.label_y - self.labels[-1].height / 2)))
            note = Q.rrect_img(nw, nh, 30, col, (255, 255, 255), 5)
            if self.note_labels:
                e3 = E.emoji(emo, int(nh * 0.5))
                lt = Q.tight(text_layer(lab, int(nh * 0.2), '#ffffff', 'black', stroke=3, stroke_fill=(16, 20, 60)))
                if lt.width > nw - 16: lt = lt.resize((nw - 16, int(lt.height * (nw - 16) / lt.width)), Image.LANCZOS)
                note.alpha_composite(e3, (int(nw / 2 - e3.width / 2), int(nh * 0.08)))
                note.alpha_composite(lt, (int(nw / 2 - lt.width / 2), int(nh * 0.9 - lt.height)))
            else:
                e3 = E.emoji(emo, es)
                note.alpha_composite(e3, (int(nw / 2 - e3.width / 2), int(nh / 2 - e3.height / 2)))
            self.notes_img.append(note)
            self.dim.append(Q.rrect_img(L.lane_w + 8, L.label_y + 40 - L.top + 20, 28, (6, 8, 26, 170)))
        # titles and brand
        self.titles = [E.fit_text(self.title_text[0], W - 100, L.title[0][1], fill='#ffffff', weight='black',
                                  stroke=4, stroke_fill=(20, 24, 70), shadow=(0, 4), shadow_fill=(0, 0, 30, 160)),
                       E.fit_text(self.title_text[1], W - 100, L.title[1][1], fill='#ffd84a', weight='black',
                                  stroke=4, stroke_fill=(20, 24, 70), shadow=(0, 4), shadow_fill=(0, 0, 30, 160))]
        self.bg = bg.convert('RGB')
        base = bg.copy()
        for im, (cy, _) in zip(self.titles, L.title):
            base.alpha_composite(im, (int(W / 2 - im.width / 2), int(cy - im.height / 2)))
        brand = text_layer(f'Juega en {BRAND}', 30 if L.v else 26, (230, 234, 255), 'bold')
        base.alpha_composite(brand, (int(W / 2 - brand.width / 2), int(L.brand_y - brand.height / 2)))
        self.base = base.convert('RGB')
        self.pills = [self.pill(f"{s['title']} · {s['sub']}") for s in self.sections]
        self.big = {}
        for s in ('4', '3', '2', '1', '¡YA!'):
            self.big[s] = text_layer(s, 220 if L.v else 190, '#ffffff', 'black', stroke=10, stroke_fill=(20, 24, 70))
        for s in self.sections:
            self.big[s['title']] = E.fit_text(s['title'], L.lanes_x1 - L.lane_x0, 130 if L.v else 110, fill='#ffd84a',
                                              weight='black', stroke=8, stroke_fill=(20, 24, 70))
        hint = self.hint_text
        self.hint = Q.wrap_fit(hint, 46 if L.v else 40, (L.lanes_x1 - L.lane_x0) - 40, 2, 'bold')
        self.hint_imgs = [text_layer(l, self.hint[1], '#ffffff', 'bold', stroke=5, stroke_fill=(20, 24, 70))
                          for l in self.hint[0]]
        self.outro_imgs = [E.fit_text('¡LO LOGRASTE!', L.lanes_x1 - L.lane_x0, 110 if L.v else 96, fill='#ffd84a',
                                      weight='black', stroke=8, stroke_fill=(20, 24, 70)),
                           text_layer('¿Otra vez, más rápido?', 52 if L.v else 44, '#ffffff', 'black', stroke=5,
                                      stroke_fill=(20, 24, 70)),
                           text_layer(f'Más juegos en {BRAND}', 38 if L.v else 34, '#cfd6ff', 'bold', stroke=4,
                                      stroke_fill=(20, 24, 70))]
        self.clap = E.emoji('👏', 170 if L.v else 150)

    def pill(self, txt):
        v = self.L.v
        t = Q.tight(text_layer(txt, 36 if v else 30, (20, 24, 70), 'black'))
        h = 68 if v else 56
        im = Q.rrect_img(t.width + 60, h, h / 2, '#ffd84a')
        Q.comp(im, t, (im.width - t.width) / 2, (h - t.height) / 2)
        return im

    # ------------------------------------------------------------ frames
    def section_at(self, t):
        for i, s in enumerate(self.sections):
            if s['t0'] <= t < s['t1']: return i
        return None

    def frame(self, t):
        L = self.L
        if t < 0.9 and not self.hook:
            img = self.bg.copy()
            for i, (im, (cy, _)) in enumerate(zip(self.titles, L.title)):
                k = (t - 0.04 - 0.16 * i) / 0.45
                if k > 0: E.paste_centered(img, im, L.W / 2, cy, scale=back_out(k), alpha=clamp01(k * 3))
        else:
            img = self.base.copy()
        si = self.section_at(t)
        # lanes not used yet in this level are dimmed
        active = self.sections[si]['lanes'] if si is not None else (
            self.sections[0]['lanes'] if t < self.sections[0]['t0'] else set(range(4)))
        for i in range(4):
            if i not in active:
                d = self.dim[i]
                img.paste(d, (int(L.lane_cx(i) - d.width / 2), L.top - 30), d)
        # level pill
        if si is not None or t < self.sections[0]['t0']:
            k = si if si is not None else 0
            a = clamp01((t - INTRO + 0.5) / 0.4) if si is None else 1.0
            E.paste_centered(img, self.pills[k], L.W / 2, L.pill_y, alpha=a)
        # hits: glow + flashing target + hot label
        for tn, lane in self.notes:
            dt = t - tn
            if 0 <= dt < 0.32:
                u = dt / 0.32
                cx = L.lane_cx(lane)
                E.paste_centered(img, self.targets[lane], cx, L.hit, scale=1 + 0.3 * u, alpha=1 - u)
                E.paste_centered(img, self.flash[lane], cx, L.hit, scale=1.12 - 0.12 * u, alpha=1 - u * 0.7)
                lab = self.labels_hot[lane]
                E.paste_centered(img, lab, cx, L.label_y, scale=1.12 - 0.12 * u, alpha=1 - u * 0.5)
        # falling notes
        for tn, lane in self.notes:
            dt = tn - t
            if dt > LEAD or dt < 0: continue
            y = L.hit - dt / LEAD * (L.hit - L.top)
            a = clamp01((LEAD - dt) / 0.25)
            E.paste_centered(img, self.notes_img[lane], L.lane_cx(lane), y, alpha=a)
        # intro hint, count-in, level banners, outro
        mid_y = (L.top + L.hit) / 2
        lane_cx = (L.lane_x0 + L.lanes_x1) / 2
        if 0.6 < t < self.count[0]:
            a = clamp01((t - 0.6) / 0.4) * (1 - clamp01((t - self.count[0] + 0.3) / 0.3))
            for j, im in enumerate(self.hint_imgs):
                E.paste_centered(img, im, lane_cx, mid_y - 60 + j * im.height * 0.9, alpha=a)
        for j, ct in enumerate(self.count):
            dt = t - ct
            beat = self.count[1] - self.count[0]
            if 0 <= dt < beat:
                u = dt / beat
                E.paste_centered(img, self.big['4321'[j]], lane_cx, mid_y - 80, scale=back_out(min(1, u * 4)) * (1 - 0.15 * u),
                                 alpha=1 - clamp01((u - 0.6) / 0.4))
        for s in self.sections:
            dt = t - s['t0']
            if 0 <= dt < 1.4:
                big = self.big['¡YA!'] if s is self.sections[0] else self.big[s['title']]
                E.paste_centered(img, big, lane_cx, mid_y - 80, scale=back_out(min(1, dt / 0.35)),
                                 alpha=1 - clamp01((dt - 1.0) / 0.4))
        if t >= self.t_end_music:
            dt = t - self.t_end_music
            E.paste_centered(img, self.clap, lane_cx, mid_y - 200, scale=back_out(min(1, dt / 0.4)) * (1 + 0.06 * math.sin(dt * 12)),
                             alpha=clamp01(dt / 0.2))
            for j, im in enumerate(self.outro_imgs):
                u = ease_out((dt - 0.25 - 0.2 * j) / 0.4)
                if u > 0:
                    E.paste_centered(img, im, lane_cx, mid_y - 20 + j * (L.H * (0.075 if L.v else 0.1)) + (1 - u) * 30, alpha=u)
        return img

    # ------------------------------------------------------------ sound
    def soundtrack(self, path):
        rng = np.random.default_rng(7)
        n = int(self.total * SR) + SR
        buf = np.zeros(n)
        mus = np.zeros(n)
        kick = make_kick()
        hat = make_hat(rng)
        chords = [(261.63, 329.63, 392.00), (220.00, 261.63, 329.63), (174.61, 220.00, 261.63), (196.00, 246.94, 293.66)]
        roots = [65.41, 55.00, 43.65, 49.00]
        # count-in: wood clicks
        for i, ct in enumerate(self.count):
            _place(buf, E._tick(high=(i == 0), rng=rng), ct, 0.9)
        # music, bar by bar
        bar_i = 0
        for s in self.sections:
            beat = 60 / s['bpm']
            t = s['t0']
            while t < s['t1'] - 1e-6:
                c, r = chords[bar_i % 4], roots[bar_i % 4]
                if s.get('calm'):            # a rest: long soft chords and a bell, no drums
                    for f in c:
                        _place(mus, _tone([f, f * 2], 4 * beat, 0.4, 4 * beat * 0.8, [1, 0.2]), t, 0.09)
                    _place(mus, _tone([c[0] * 2, c[0] * 4], 2.0, 0.004, 0.7, [1, 0.3]), t, 0.06)
                    t += 4 * beat
                    bar_i += 1
                    continue
                for b in range(4):
                    tb = t + b * beat
                    _place(mus, kick, tb, 0.55)
                    _place(mus, hat, tb + beat / 2, 0.12)
                    _place(mus, hat, tb, 0.05)
                    _place(mus, _tone([r * 2, r * 4, r * 6], beat * 0.9, 0.006, beat * 0.5, [1, 0.35, 0.12]), tb, 0.26)
                _place(mus, _tone([r * 3], beat * 0.5, 0.004, beat * 0.25), t + 3.5 * beat, 0.16)
                for f in c:
                    _place(mus, _tone([f, f * 2], 4 * beat, 0.08, 4 * beat * 0.6, [1, 0.25]), t, 0.06)
                for k in (1, 3, 5, 7):
                    _place(mus, _tone([c[k % 3] * 2, c[k % 3] * 4], 0.3, 0.003, 0.09, [1, 0.2]), t + k * beat / 2, 0.035)
                t += 4 * beat
                bar_i += 1
            _place(buf, Q.swoosh(rng, 0.5), s['t0'] - 0.25, 0.45)
        # the moves themselves: loud, so everyone can follow by ear
        sounds = [make_pat(rng), make_clap(rng), make_clap(rng, bright=True), make_snap_clap(rng)]
        for tn, lane in self.notes:
            _place(buf, sounds[lane], tn, 0.95 if lane else 1.1)
        # applause at the end
        te = self.t_end_music
        for _ in range(140):
            _place(buf, make_clap(rng), te + rng.uniform(0, 2.6) ** 1.3, rng.uniform(0.05, 0.22))
        for j, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
            _place(buf, _tone([f, f * 2.01], 1.5, 0.004, 0.5, [1, 0.3]), te + 0.05 + j * 0.09, 0.3)
        fade = int(1.0 * SR)
        mus[:fade] *= np.linspace(0, 1, fade)
        buf += mus
        buf = buf[:int(self.total * SR)]
        buf[-fade:] *= np.linspace(1, 0, fade)
        buf = np.tanh(buf / (np.max(np.abs(buf)) + 1e-9) * 1.4) * 0.85
        Q.write_wav(path, buf)

    def render(self, outdir=None, stills=None):
        t0 = time.time()
        outdir = outdir or os.path.join(E.HERE, 'videos')
        os.makedirs(outdir, exist_ok=True)
        base = os.path.join(outdir, self.name + ('_largo' if self.long else '') + ('' if self.L.v else '_16x9'))
        if stills:
            for t in stills:
                self.frame(t).save(f'{base}_t{t:05.2f}.png')
            print(f'[{self.name}] stills in {time.time() - t0:.1f}s (total {self.total:.1f}s)')
            return
        wav = base + '.wav'
        self.soundtrack(wav)
        w = E.Writer(base + '.mp4', wav, crf=self.crf, size=(self.L.W, self.L.H), aac=self.aac)
        cover_t = self.sections[1]['t0'] + 0.6
        for i in range(int(round(self.total * FPS))):
            t = i / FPS
            im = self.frame(t)
            w.write(im)
            if abs(t - cover_t) < 0.5 / FPS: im.save(base + '_portada.jpg', quality=90)
        w.close()
        os.remove(wav)
        print(f'[{self.name}] {self.total:.1f}s video in {time.time() - t0:.1f}s -> {base}.mp4', flush=True)


# ================================================================ percussion (all synthesized)
def _lp(x, k):
    return np.convolve(x, np.ones(k) / k, 'same')


def make_kick():
    n = int(0.32 * SR)
    t = np.arange(n) / SR
    f = 46 + 90 * np.exp(-t / 0.03)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.11)


def make_hat(rng):
    n = int(0.05 * SR)
    x = rng.normal(0, 1, n)
    x = x - _lp(x, 6)
    return x * np.exp(-np.arange(n) / (0.012 * SR)) * 0.6


def make_clap(rng, bright=False):
    """three quick bursts of band-passed noise and a short tail, like two hands"""
    n = int(0.22 * SR)
    out = np.zeros(n)
    t = np.arange(n) / SR
    for k, d in enumerate((0.0, 0.011, 0.023)):
        i = int(d * SR)
        m = n - i
        burst = rng.normal(0, 1, m) * np.exp(-np.arange(m) / ((0.006 if k < 2 else 0.05) * SR))
        out[i:] += burst
    out = out - _lp(out, 18 if bright else 26)
    out = _lp(out, 2 if bright else 3)
    if bright:
        out += _tone([1320, 2640], 0.22, 0.002, 0.08, [1, 0.3]) * 0.25
    return out / (np.max(np.abs(out)) + 1e-9) * 0.9


def make_pat(rng):
    """palms on thighs: a soft low thump with a slap of noise"""
    n = int(0.2 * SR)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (95 + 60 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.06)
    slap = _lp(rng.normal(0, 1, n), 10) * np.exp(-t / 0.018) * 0.8
    out = thump + slap
    return out / (np.max(np.abs(out)) + 1e-9)


def make_snap_clap(rng):
    """the side clap: a clap with a dry wooden click on top"""
    c = make_clap(rng)
    click = _tone([980, 1960], 0.06, 0.0005, 0.012, [1, 0.4])
    c[:len(click)] += click * 0.7
    return c / (np.max(np.abs(c)) + 1e-9) * 0.9


def thumbnail(r, path, sub='¡SIGUE EL RITMO CON EL CUERPO!'):
    """the YouTube thumbnail, 1280x720: the night hills, the big title, the four moves and a minutes sticker"""
    W, H = 1280, 720
    im = r.background().resize((W, H), Image.LANCZOS).convert('RGBA')
    veil = Image.new('RGBA', (W, H), (10, 16, 48, 0))
    a = np.clip((1 - np.linspace(0, 1, H)) * 150, 0, 150).astype(np.uint8)
    veil.putalpha(Image.fromarray(np.repeat(a[:, None], W, 1), 'L'))
    im.alpha_composite(veil)
    t1 = E.fit_text('PAUSA ACTIVA', 900, 150, fill='#ffd84d', weight='black', stroke=10, stroke_fill='#1a1f4a')
    t2 = E.fit_text(sub, W - 160, 58, fill='#ffffff', weight='black', stroke=6,
                    stroke_fill='#1a1f4a')
    E.paste_centered(im, t1, 575, 150)
    E.paste_centered(im, t2, W / 2, 268)
    n = len(LANES)
    for i, (label, emo, col, _) in enumerate(LANES):
        cx = W / 2 + (i - (n - 1) / 2) * 250
        disc = Q.circle_img(96, col)
        ring = Q.circle_img(104, '#ffffff')
        E.paste_centered(im, ring, cx, 470)
        E.paste_centered(im, disc, cx, 470)
        E.paste_centered(im, E.emoji(emo, 110), cx, 470)
        lab = E.fit_text(label, 230, 40, fill='#ffffff', weight='black', stroke=5, stroke_fill='#1a1f4a')
        E.paste_centered(im, lab, cx, 612)
    st = Q.circle_img(84, '#ff5c8a')
    m = Q.tight(text_layer(f'{int(round(r.total / 60))}', 84, '#ffffff', 'black'))
    u = Q.tight(text_layer('MIN', 30, '#ffffff', 'black'))
    Q.comp(st, m, 84 - m.width / 2, 84 - m.height / 2 - 16)
    Q.comp(st, u, 84 - u.width / 2, 84 + 34)
    st = st.rotate(12, Image.BICUBIC, expand=True)
    E.paste_centered(im, st, W - 125, 128)
    im.convert('RGB').save(path, quality=92)
    print(path)


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    r = Ritmo(opt('--layout', 'v'), long='--long' in a)
    if '--thumb' in a:            # python3 m01_ritmo.py --layout h --long --thumb
        thumbnail(r, os.path.join(E.HERE, 'videos', r.name + '_largo_16x9_miniatura.jpg'))
        return
    stills = [float(x) for x in opt('--stills').split(',')] if '--stills' in a else None
    r.render(opt('--out'), stills)


if __name__ == '__main__':
    main()
