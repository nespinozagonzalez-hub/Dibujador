"""hooks.py -- round types for the one-question "hook" reels (ganchos.py), on top of quiz.py.

  ClueRound      emoji clues turn over one by one (flag, microphone, wolf ...); guess the person, film, place
  SentenceRound  a sentence with a hard word and three meanings; at the reveal a little scene acts the word out
  MemoryRound    study the objects, a cloth covers them, one disappears: which one? then before / after
  RapidRound     quick-fire questions with a forbidden word (no "sí", no "no"), then answers that would have won
  TruthsRound    two truths and a lie: three statements with icons, the invented one gets stamped
  BlinkGridRound a grid of robots; each lights its bulb once, except one. At the reveal the lights replay, fast

Every round draws into a card-sized RGBA layer; s.t is the time since the round started, the countdown runs from
self.lead to self.lead + self.think, and s.rev is the time since the reveal (negative before it).
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import engine as E
from quiz import is_text as Q_is_text, token as Q_token
from engine import back_out, clamp01, ease_inout, ease_out, text_layer
from quiz import (IN, Round, circle_img, comp, comp_c, emoji_run, lerp, mark_img, rgba, row_image, rrect_img, tight,
                  token, with_alpha, wrap_fit)


def text_block(s, size, colour, max_w, max_lines=3, weight='black', step=0.92, align='c'):
    """wrapped text as one RGBA image"""
    lines, sz = wrap_fit(s, size, max_w, max_lines, weight)
    ims = [text_layer(l, sz, colour, weight) for l in lines]
    lh = sz * 1.12 * step
    w = max(i.width for i in ims)
    h = int(lh * (len(ims) - 1) + ims[-1].height)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for j, im in enumerate(ims):
        x = (w - im.width) / 2 if align == 'c' else 0
        comp(out, im, x, j * lh)
    return out


def tag_img(txt, size, fill, ink, pad=(26, 12), weight='black'):
    t = tight(text_layer(txt, size, ink, weight))
    h = t.height + 2 * pad[1]
    im = rrect_img(t.width + 2 * pad[0], h, h / 2, fill)
    comp(im, t, pad[0], pad[1])
    return im


def marker_under(im, colour, h_frac=0.55):
    """a highlighter swipe the size of a text image"""
    return rrect_img(im.width + 18, im.height * h_frac, im.height * 0.14, colour)


def wipe(im, u):
    if u <= 0: return None
    if u >= 1: return im
    return im.crop((0, 0, max(1, int(im.width * u)), im.height))


def ring_arc(r, frac, colour, track, width, ss=3):
    """a countdown ring: a faint full circle and an arc for the time left (clockwise from 12 o'clock)"""
    d = int(r * 2 * ss)
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    pad = width * ss / 2 + 1
    box = (pad, pad, d - pad, d - pad)
    dr.ellipse(box, outline=rgba(track), width=int(width * ss))
    if frac > 0.002:
        dr.arc(box, -90, -90 + 360 * frac, fill=rgba(colour), width=int(width * ss))
    return im.resize((d // ss, d // ss), Image.LANCZOS)


# ================================================================ clues
class ClueRound(Round):
    """emoji clues turn over one at a time during the countdown; the answer is a name"""

    def __init__(self, clues, answer, sub='', ask='', category='', think=9, show=5.0):
        self.clues, self.answer, self.sub, self.ask = clues, answer, sub, ask
        self.category, self.think, self.show = category, think, show

    def build(self, Q, w, h):
        v, th = Q.L.v, Q.th
        n = len(self.clues)
        gap = 34 if v else 40
        ts = int(min((w - 90 - gap * (n - 1)) / n, 260 if v else 250))
        self.ts, self.gap = ts, gap
        self.backs, self.fronts, self.labels = [], [], []
        for j, c in enumerate(self.clues):
            b = rrect_img(ts, ts, ts * 0.2, th['accent'])
            q = tight(text_layer('?', int(ts * 0.62), th['pill_ink'], 'black'))
            comp(b, q, (ts - q.width) / 2, (ts - q.height) / 2)
            f = rrect_img(ts, ts, ts * 0.2, th['option_fill'], th['option_edge'], 5)
            if Q_is_text(c):                                     # a text clue such as 'E=mc²'
                e = Q_token(c, int(ts * 0.5), th['option_ink'])
                if e.width > ts * 0.84: e = e.resize((int(ts * 0.84), int(e.height * ts * 0.84 / e.width)), Image.LANCZOS)
            else:
                e = emoji_run(c, int(ts * 0.64))
            comp(f, e, (ts - e.width) / 2, (ts - e.height) / 2)
            self.backs.append(b)
            self.fronts.append(f)
            self.labels.append(tag_img(f'PISTA {j + 1}', 28 if v else 26, th['pill_fill'], th['pill_ink']))
        self.xs = [w / 2 + (j - (n - 1) / 2) * (ts + gap) for j in range(n)]
        self.y_q, self.y_a, self.s_a = h * 0.40, h * 0.2, 0.62
        self.per = self.think / n
        self.ans = text_block(self.answer.upper(), 104 if v else 96, th['ink'], w - 120, 2)
        self.ans_y = h * 0.53
        self.mark = marker_under(self.ans, th['marker'], 0.5)
        self.sub_img = text_block(self.sub, 44 if v else 40, th['soft'], w - 140, 2, 'bold') if self.sub else None
        self.sub_y = self.ans_y + self.ans.height / 2 + (58 if v else 48)
        self.ask_img = text_block(self.ask, 46 if v else 42, th['accent'], w - 120, 2) if self.ask else None
        self.ask_y = h * 0.86

    def draw(self, layer, Q, s):
        w = layer.width
        rv = s.rev
        m = ease_inout(clamp01(rv / 0.45)) if rv > 0 else 0.0
        cy, sc = lerp(self.y_q, self.y_a, m), lerp(1.0, self.s_a, m)
        for j, x in enumerate(self.xs):
            k = (s.t - 0.05 - 0.12 * j) / 0.38
            if k <= 0: continue
            x = w / 2 + (x - w / 2) * sc
            u = (s.t - (self.lead + j * self.per)) / 0.4             # the flip
            if u <= 0:
                im = self.backs[j]
                sx = 1.0
            else:
                u = min(1.0, u)
                im = self.fronts[j] if u >= 0.5 else self.backs[j]
                sx = max(0.04, abs(math.cos(math.pi * u)))
            bob = 6 * math.sin(2 * math.pi * (0.5 * s.t + 0.23 * j)) * (1 - m)
            scale = back_out(k) * sc
            if u > 0.5 and u < 1.0:
                scale *= 1 + 0.08 * math.sin(math.pi * (u - 0.5) * 2)
            src = im.resize((max(1, int(im.width * sx * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
            comp_c(layer, src, x, cy + bob, clamp01(k * 3))
            lab = self.labels[j]
            comp_c(layer, lab, x, cy + bob + (self.ts / 2 + 40) * sc, clamp01(k * 3), sc)
        if rv > 0:
            u = (rv - 0.3) / 0.4
            if u > 0:
                mk = wipe(self.mark, ease_out((rv - 0.55) / 0.4))
                if mk is not None:
                    comp(layer, mk, w / 2 - self.mark.width / 2, self.ans_y - self.mark.height / 2 + self.ans.height * 0.18)
                comp_c(layer, self.ans, w / 2, self.ans_y, clamp01(u * 2.5), lerp(0.7, 1, back_out(u)))
            if self.sub_img is not None:
                comp_c(layer, self.sub_img, w / 2, self.sub_y, clamp01((rv - 0.8) / 0.35))
            if self.ask_img is not None:
                k = (rv - 1.4) / 0.4
                if k > 0:
                    comp_c(layer, self.ask_img, w / 2, self.ask_y, clamp01(k * 2.5), lerp(0.8, 1, back_out(k)))

    def sfx(self):
        return [(-self.think + j * self.per + 0.2, 'pop') for j in range(len(self.clues))]


# ================================================================ sentence + scene
class SentenceRound(Round):
    """a sentence whose key word is written *between asterisks*, a prompt and three options. At the reveal the
    right option goes green, the others leave, and the word is acted out: by default a little room fills with
    people (for «abarrotada»); with pic='🐈 🤫' a panel shows those emojis popping in instead"""

    def __init__(self, sentence, options, correct, prompt='¿Qué significa?', note='', category='', think=7,
                 show=6.0, crowd=('🧑', '👩', '👨', '👧', '👦', '👵', '👴', '🙋', '🧒', '👱', '👩‍🦱', '🧔'), pic=None):
        self.sentence, self.options, self.correct, self.prompt, self.note = sentence, options, correct, prompt, note
        self.category, self.think, self.show, self.crowd, self.pic = category, think, show, crowd, pic
        self.note_at = 1.5 if pic else 3.4

    def build(self, Q, w, h):
        v, th = Q.L.v, Q.th
        # the sentence, word by word, the key word in the accent colour on a highlighter swipe
        size = 74 if v else 70
        words = self.sentence.split()
        while True:
            ims = []
            for wd in words:
                key = '*' in wd
                ims.append((text_layer(wd.replace('*', ''), size, th['accent'] if key else th['ink'], 'black'), key))
            sp = size * 0.3
            lines, cur, cw = [], [], 0
            for im, key in ims:
                ww = im.width - 16
                if cur and cw + sp + ww > w - 110:
                    lines.append(cur); cur, cw = [], 0
                cw = cw + (sp if cur else 0) + ww
                cur.append((im, key))
            lines.append(cur)
            if len(lines) <= 2 or size < 50: break
            size = int(size * 0.92)
        lh = size * 1.18
        self.sent = Image.new('RGBA', (w, int(lh * len(lines) + size * 0.4)), (0, 0, 0, 0))
        for li, ln in enumerate(lines):
            tw = sum(im.width - 16 for im, _ in ln) + sp * (len(ln) - 1)
            x = (w - tw) / 2
            for im, key in ln:
                if key:
                    mk = rrect_img(im.width - 4, size * 0.5, size * 0.12, th['marker'])
                    comp(self.sent, mk, x - 6, li * lh + size * 0.62)
                comp(self.sent, im, x - 8, li * lh)
                x += im.width - 16 + sp
        self.sent_y = h * 0.16
        self.prompt_img = text_layer(self.prompt, 42 if v else 38, th['soft'], 'bold')
        self.prompt_y = self.sent_y + self.sent.height / 2 + (34 if v else 26)
        # option pills
        ph = 104 if v else 88
        pw = w - 140 if v else min(900, w - 240)
        self.pill_ys = [h * f for f in ((0.45, 0.6, 0.75) if v else (0.44, 0.6, 0.76))]
        self.pills = []
        for i, opt in enumerate(self.options):
            states = {}
            for st in ('idle', 'ok'):
                fill = th['good'] if st == 'ok' else th['option_fill']
                im = rrect_img(pw, ph, ph / 2, fill, th['option_edge'] if st != 'ok' else th['good'], 4)
                r = ph * 0.34
                if st == 'idle':
                    badge = circle_img(r, th.get('option_badge') or th['option_edge'])
                    lt = tight(text_layer('ABC'[i], int(r * 1.15), th['option_fill'], 'black'))
                    comp(badge, lt, r - lt.width / 2, r - lt.height / 2)
                else:
                    badge = mark_img('ok', r, '#ffffff', th['good'])
                comp(im, badge, ph * 0.52 - r, ph / 2 - r)
                t = tight(E.fit_text(opt, pw - ph * 1.3 - 30, 50 if v else 44, fill='#ffffff' if st == 'ok' else th['option_ink'],
                                     weight='bold'))
                comp(im, t, ph * 1.06, ph / 2 - t.height / 2 - 2)
                states[st] = im
            self.pills.append(states)
        self.ok_y = h * (0.39 if v else 0.40)
        # the scene: a room with rows of seats
        sw, sh = (w - 90, int(h * 0.42)) if v else (int(w * 0.62), int(h * 0.44))
        self.scene_w, self.scene_h = sw, sh
        self.scene_y = h - sh / 2 - (28 if v else 24)
        self.note_img = text_block(self.note, 38 if v else 34, th['ink'], sw - 80, 2, 'bold') if self.note else None
        self.ems = {}
        if self.pic:                                             # a plain panel and a few big emojis
            self.room = self.paint_panel(sw, sh, th)
            toks = self.pic.split()
            size = int(min(sh * 0.46, (sw - 120) / len(toks) / 1.15))
            gap = size * 0.18
            ims = [emoji_run(t, size) for t in toks]
            tw = sum(i.width for i in ims) + gap * (len(ims) - 1)
            x = (sw - tw) / 2
            self.pic_items = []
            for i in ims:
                self.pic_items.append((i, x + i.width / 2))
                x += i.width + gap
            self.people = []
            return
        self.room = self.paint_room(sw, sh, th)
        rng = np.random.default_rng(4)
        rows = 3
        self.people = []
        for ri in range(rows):                                   # back row first: smaller, higher
            sz = int(sh * (0.17 + 0.045 * ri))
            n = 8 if v else 9
            y = sh * (0.40 + 0.17 * ri)
            for c in range(n):
                x = sw * (0.12 + 0.76 * c / (n - 1)) + rng.uniform(-6, 6)
                self.people.append([x, y, sz, None])
        for x in (0.045, 0.955):                                  # standing at the sides, packed in
            for y in (0.42, 0.62, 0.82):
                self.people.append([sw * x, sh * y, int(sh * 0.2), None])
        order = rng.permutation(len(self.people))
        for i, p in enumerate(self.people):
            p[3] = self.crowd[int(rng.integers(len(self.crowd)))]
        self.people = [self.people[i] for i in order]
        self.people.sort(key=lambda p: p[1])                       # draw back to front
        self.pop_at = {id(p): 1.0 + 2.2 * (k / len(self.people)) for k, p in enumerate(
            [self.people[i] for i in rng.permutation(len(self.people))])}

    def paint_panel(self, sw, sh, th):
        ss = 2
        im = Image.new('RGBA', (sw * ss, sh * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, sw * ss - 1, sh * ss - 1), 34 * ss, fill=rgba(th.get('room_wall', '#fff4dc')),
                            outline=rgba(th['ink']), width=5 * ss)
        fy = int(sh * 0.86 * ss)                                   # a floor line, like the room's
        d.line((40 * ss, fy, sw * ss - 40 * ss, fy), fill=rgba(th['ink']), width=3 * ss)
        return im.resize((sw, sh), Image.LANCZOS)

    def paint_room(self, sw, sh, th):
        ss = 2
        im = Image.new('RGBA', (sw * ss, sh * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        wall, floor_c = th.get('room_wall', '#fff4dc'), th.get('room_floor', '#e6c79a')
        line = rgba(th['ink'])
        R = 34 * ss
        d.rounded_rectangle((0, 0, sw * ss - 1, sh * ss - 1), R, fill=rgba(wall), outline=line, width=5 * ss)
        fy = int(sh * 0.36 * ss)
        d.rectangle((5 * ss, fy, sw * ss - 5 * ss, sh * ss - R), fill=rgba(floor_c))
        d.rounded_rectangle((5 * ss, sh * ss - 2 * R, sw * ss - 5 * ss, sh * ss - 5 * ss), R - 5 * ss, fill=rgba(floor_c))
        d.line((5 * ss, fy, sw * ss - 5 * ss, fy), fill=line, width=3 * ss)
        # a door and a window on the back wall
        dw, dh = sw * 0.09, sh * 0.28
        d.rounded_rectangle((sw * 0.06 * ss, fy - dh * ss, (sw * 0.06 + dw) * ss, fy), 6 * ss, fill=rgba(th.get('room_door', '#ff9a76')),
                            outline=line, width=3 * ss)
        d.ellipse(((sw * 0.06 + dw * 0.75) * ss, fy - dh * 0.5 * ss, (sw * 0.06 + dw * 0.75 + 8) * ss, fy - dh * 0.5 * ss + 8 * ss), fill=line)
        wx = sw * 0.8
        d.rounded_rectangle((wx * ss, sh * 0.08 * ss, (wx + sw * 0.13) * ss, sh * 0.26 * ss), 6 * ss, fill=rgba('#bfe6ff'), outline=line, width=3 * ss)
        d.line((((wx + sw * 0.065) * ss), sh * 0.08 * ss, ((wx + sw * 0.065) * ss), sh * 0.26 * ss), fill=line, width=3 * ss)
        # rows of seat backs
        for ri in range(3):
            y = sh * (0.46 + 0.17 * ri)
            hh = sh * (0.07 + 0.01 * ri)
            for c in range(9):
                x = sw * (0.12 + 0.76 * c / 8)
                ww = sw * 0.07
                d.rounded_rectangle(((x - ww / 2) * ss, y * ss, (x + ww / 2) * ss, (y + hh) * ss), 8 * ss,
                                    fill=rgba(th.get('room_seat', '#d8483b')), outline=line, width=2 * ss)
        return im.resize((sw, sh), Image.LANCZOS)

    def em(self, ch, size):
        k = (ch, size)
        if k not in self.ems: self.ems[k] = emoji_run(ch, size)
        return self.ems[k]

    def draw(self, layer, Q, s):
        w, h = layer.size
        rv = s.rev
        k = (s.t - 0.05) / 0.4
        if k > 0: comp_c(layer, self.sent, w / 2, self.sent_y, clamp01(k * 3), lerp(0.7, 1, back_out(k)))
        leave = ease_inout(clamp01((rv - 0.7) / 0.45)) if rv > 0 else 0.0
        comp_c(layer, self.prompt_img, w / 2, self.prompt_y, clamp01((s.t - 0.3) / 0.3) * (1 - leave))
        for i, (st, y) in enumerate(zip(self.pills, self.pill_ys)):
            k = ease_out((s.t - 0.35 - 0.12 * i) / 0.4)
            if k <= 0: continue
            x = w / 2 + (1 - k) * 90
            if rv <= 0:
                comp_c(layer, st['idle'], x, y, k)
                continue
            if i == self.correct:
                u = clamp01(rv / 0.3)
                pulse = 1 + 0.06 * math.sin(math.pi * clamp01(rv / 0.5))
                yy = lerp(y, self.ok_y, leave)
                comp_c(layer, st['idle'], x, yy, 1 - u, pulse)
                comp_c(layer, st['ok'], x, yy, u, pulse)
            else:
                comp_c(layer, st['idle'], x + leave * 60, y, (1 - clamp01(rv / 0.3) * 0.5) * (1 - leave))
        if rv > 0.6:
            u = ease_out((rv - 0.6) / 0.5)
            cx, cy = w / 2, self.scene_y + (1 - u) * 80
            room = with_alpha(self.room, u)
            comp(layer, room, cx - self.scene_w / 2, cy - self.scene_h / 2)
            x0, y0 = cx - self.scene_w / 2, cy - self.scene_h / 2
            if self.pic:
                for j, (im, px) in enumerate(self.pic_items):
                    k = (rv - 0.9 - 0.3 * j) / 0.35
                    if k <= 0: continue
                    bob = 7 * math.sin(2 * math.pi * (0.8 * s.t + 0.3 * j))
                    comp_c(layer, im, x0 + px, y0 + self.scene_h * 0.6 + bob, clamp01(k * 3), back_out(k))
            for p in self.people:
                k = (rv - self.pop_at[id(p)]) / 0.3
                if k <= 0: continue
                im = self.em(p[3], p[2])
                jig = 3 * math.sin(2 * math.pi * (1.3 * s.t + p[0] * 0.01))
                comp_c(layer, im, x0 + p[0], y0 + p[1] + jig, clamp01(k * 3), back_out(k))
            if self.note_img is not None:
                k = (rv - self.note_at) / 0.4
                if k > 0:
                    bub = rrect_img(self.note_img.width + 50, self.note_img.height + 30, 26, '#ffffff', Q.th['ink'], 3)
                    comp(bub, self.note_img, 25, 15)
                    comp_c(layer, bub, cx, y0 + self.scene_h * 0.17, clamp01(k * 2.5), lerp(0.7, 1, back_out(k)))

    def sfx(self):
        if self.pic:
            return [(0.9 + 0.3 * j, 'pop') for j in range(len(self.pic.split()))]
        return [(1.0 + 0.55 * j, 'pop') for j in range(4)]


# ================================================================ memory
class MemoryRound(Round):
    """study the objects (with a countdown bar), a cloth drops over them, one is taken away and the rest are
    shuffled; which one is missing? At the reveal it pops back, then the two layouts are shown side by side"""

    def __init__(self, items, missing, answer, bag='🎒', study=5.0, cover=1.5, think=5, show=6.0,
                 study_text='Memoriza los {n} objetos', ask='¿Qué desapareció?', category=''):
        self.items, self.missing, self.answer, self.bag = items, missing, answer, bag
        self.study, self.cover, self.think, self.show = study, cover, think, show
        self.study_text, self.ask, self.category = study_text.format(n=len(items)), ask, category
        self.lead = IN + study + cover

    def build(self, Q, w, h):
        v, th = Q.L.v, Q.th
        self.mat_box = (40, h * 0.2, w - 40, h * 0.86) if v else (w * 0.14, h * 0.2, w * 0.86, h * 0.86)
        x0, y0, x1, y1 = self.mat_box
        self.mat = rrect_img(x1 - x0, y1 - y0, 40, th.get('mat', '#fff4dc'), th['ink'], 4)
        self.cloth = self.paint_cloth(int(x1 - x0 + 24), int(y1 - y0 + 24), th)
        mw, mh = x1 - x0, y1 - y0
        sz = int(min(mw / 3.4, mh / 2.4, 170 if v else 150))
        self.sz = sz
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = mw / 3.3, mh / 2.3
        self.before = [(cx + (i % 3 - 1) * dx, cy + (i // 3 - 0.5) * dy) for i in range(len(self.items))]
        rest = [i for i in range(len(self.items)) if i != self.missing]
        rng = np.random.default_rng(9)
        rest = list(rng.permutation(rest))
        pos = [(cx + (c - 1) * dx, cy - 0.5 * dy) for c in range(3)] + [(cx + (c - 0.5) * dx, cy + 0.5 * dy) for c in range(2)]
        self.after = list(zip(rest, pos[:len(rest)]))
        self.ims = [emoji_run(it, sz) for it in self.items]
        self.small = [emoji_run(it, int(sz * 0.48)) for it in self.items]
        self.bag_img = emoji_run(self.bag, 120 if v else 110)
        self.head_y = h * 0.09
        self.t_study = text_layer(self.study_text, 46 if v else 42, th['ink'], 'black')
        self.t_ask = text_layer(self.ask, 52 if v else 46, th['accent'], 'black')
        self.t_ans = text_layer(self.answer, 56 if v else 50, th['good'], 'black')
        self.bar_w = int(mw * 0.62)
        self.bar_track = rrect_img(self.bar_w, 18, 9, th['track'])
        self.bar_y = y1 - 40
        self.ring = circle_img(sz * 0.72, None, th['good'], 8)
        self.ring_s = circle_img(sz * 0.36, None, th['good'], 5)
        self.lab_before = tag_img('ANTES', 30 if v else 28, th['pill_fill'], th['pill_ink'])
        self.lab_after = tag_img('AHORA', 30 if v else 28, th['accent'], th['pill_ink'])
        # the two small layouts for the comparison
        half = mw / 2
        self.cmp_c = [(x0 + half / 2 + 10, cy + 20), (x0 + half * 1.5 - 10, cy + 20)]
        self.cdx, self.cdy = half / 3.4, mh / 4.2
        self.divider = rrect_img(5, mh * 0.62, 2, th['track'])

    def paint_cloth(self, cw, ch, th):
        ss = 2
        im = Image.new('RGBA', (cw * ss, ch * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        a, b = rgba(th.get('cloth', th['accent'])), rgba(th.get('cloth2', '#ffffff'))
        d.rounded_rectangle((0, 0, cw * ss - 1, ch * ss - 1), 40 * ss, fill=a)
        st = 60 * ss
        for k in range(-ch * ss // st - 2, cw * ss // st + 2):              # diagonal stripes
            x = k * st
            d.polygon([(x, 0), (x + st / 2, 0), (x + st / 2 + ch * ss, ch * ss), (x + ch * ss, ch * ss)], fill=b[:3] + (70,))
        mask = Image.new('L', im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw * ss - 1, ch * ss - 1), 40 * ss, fill=255)
        im.putalpha(Image.fromarray(np.minimum(np.array(im.getchannel('A')), np.array(mask))))
        ImageDraw.Draw(im).rounded_rectangle((0, 0, cw * ss - 1, ch * ss - 1), 40 * ss, outline=rgba(th['ink']), width=4 * ss)
        im = im.resize((cw, ch), Image.LANCZOS)
        q = tight(text_layer('?', int(ch * 0.4), '#ffffff', 'black', stroke=8, stroke_fill=th['ink']))
        comp(im, q, (cw - q.width) / 2, (ch - q.height) / 2)
        return im

    def draw(self, layer, Q, s):
        w, h = layer.size
        rv = s.rev
        x0, y0, x1, y1 = self.mat_box
        t_cover = IN + self.study                 # the cloth comes down
        t_up = self.lead - 0.35                   # and goes up
        k = ease_out((s.t - 0.05) / 0.4)
        comp_c(layer, self.mat, (x0 + x1) / 2, (y0 + y1) / 2 + (1 - k) * 40, k)
        # heading: the bag and a line of text, depending on the phase
        comp_c(layer, self.bag_img, x0 + 84, self.head_y, clamp01(k * 2), 1 + 0.04 * math.sin(2 * math.pi * 0.8 * s.t))
        if s.t < t_cover:
            txt, a = self.t_study, clamp01((s.t - 0.2) / 0.3)
        elif rv <= 0:
            txt, a = self.t_ask, clamp01((s.t - self.lead + 0.2) / 0.3)
        else:
            txt, a = self.t_ans, clamp01((rv - 0.2) / 0.3)
        comp(layer, txt, x0 + 170, self.head_y - txt.height / 2, a)
        # objects
        split = ease_inout(clamp01((rv - 1.9) / 0.6)) if rv > 0 else 0.0
        if s.t < t_cover + 0.4:
            for i, (px, py) in enumerate(self.before):
                kk = (s.t - 0.3 - 0.1 * i) / 0.35
                if kk <= 0: continue
                bob = 5 * math.sin(2 * math.pi * (0.6 * s.t + 0.17 * i))
                comp_c(layer, self.ims[i], px, py + bob, clamp01(kk * 3), back_out(kk))
            # study bar
            frac = 1 - clamp01((s.t - IN) / self.study)
            ba = clamp01((s.t - 0.4) / 0.3) * (1 - clamp01((s.t - t_cover) / 0.2))
            comp_c(layer, self.bar_track, (x0 + x1) / 2, self.bar_y, ba)
            if frac > 0:
                bar = rrect_img(max(18, self.bar_w * frac), 18, 9, Q.th['bar'])
                comp(layer, bar, (x0 + x1) / 2 - self.bar_w / 2, self.bar_y - 9, ba)
        elif s.t >= t_up:
            for j, (i, (px, py)) in enumerate(self.after):
                if split > 0:
                    cx, cy = self.cmp_c[1]
                    qx, qy = cx + (j % 3 - 1) * self.cdx, cy + (j // 3 - 0.5) * self.cdy * (1 if j < 3 else 1)
                    if j >= 3: qx = cx + (j - 3 - 0.5) * self.cdx
                    px, py = lerp(px, qx, split), lerp(py, qy, split)
                bob = 5 * math.sin(2 * math.pi * (0.6 * s.t + 0.17 * j)) * (1 - split)
                dim = 1 - 0.7 * clamp01(rv / 0.3) * (1 - split) if rv > 0 else 1.0
                comp_c(layer, self.ims[i], px, py + bob, dim, lerp(1, 0.48, split))
        # the cloth
        if t_cover - 0.05 <= s.t < self.lead + 0.1:
            down = ease_out((s.t - t_cover) / 0.35)
            up = ease_inout(clamp01((s.t - t_up) / 0.4))
            cy = lerp(y0 - (y1 - y0), (y0 + y1) / 2, down) - up * (y1 - y0 + 100)
            box = Image.new('RGBA', self.cloth.size, (0, 0, 0, 0))       # the cloth only shows over the mat
            comp(box, self.cloth, 0, cy - (y0 + y1) / 2)
            comp_c(layer, box, (x0 + x1) / 2, (y0 + y1) / 2)
        # the reveal: the missing object pops back at the centre, then the comparison
        if rv > 0:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            a = (rv - 0.15) / 0.4
            if a > 0 and split < 1:
                comp_c(layer, self.ring, cx, cy, clamp01(a * 2) * (1 - split), back_out(a) * 1.15)
                comp_c(layer, self.ims[self.missing], cx, cy, clamp01(a * 2.5) * (1 - split), back_out(a) * 1.15)
            if split > 0:
                comp_c(layer, self.divider, (x0 + x1) / 2, cy + 20, split)
                bx, by = self.cmp_c[0]
                comp_c(layer, self.lab_before, bx, y0 + 70, split)
                comp_c(layer, self.lab_after, self.cmp_c[1][0], y0 + 70, split)
                for i in range(len(self.items)):
                    qx, qy = bx + (i % 3 - 1) * self.cdx, by + (i // 3 - 0.5) * self.cdy
                    kk = (rv - 2.2 - 0.07 * i) / 0.3
                    if kk <= 0: continue
                    comp_c(layer, self.small[i], qx, qy, clamp01(kk * 3), back_out(kk))
                    if i == self.missing:
                        comp_c(layer, self.ring_s, qx, qy, clamp01((rv - 2.9) / 0.3), back_out((rv - 2.9) / 0.4))

    def sfx(self):
        return [(-self.think - self.cover, 'whoosh'), (-self.think - 0.35, 'whoosh'), (0.2, 'pop'), (1.9, 'whoosh')]


# ================================================================ rapid questions
class RapidRound(Round):
    """quick-fire questions, one every `per` seconds, each with its own ring; a forbidden-words banner above.
    The reveal shows answers that would have been fine"""

    def __init__(self, questions, answers, banner=('🚫', 'SÍ', '🚫', 'NO'), per=2, show=6.0, category='',
                 head='Respuestas que sí valen'):
        self.questions, self.answers, self.banner, self.per = questions, answers, banner, per
        self.think, self.show, self.category, self.head = per * len(questions), show, category, head
        self.lead = 1.5

    def build(self, Q, w, h):
        v, th = Q.L.v, Q.th
        toks = list(self.banner)
        ims = []
        for t in toks:
            ims.append(token(t, 78 if v else 70, th['bad']))
        bw = sum(i.width for i in ims) + 16 * len(ims) + 50
        self.banner_img = Image.new('RGBA', (bw, 100 if v else 90), (0, 0, 0, 0))
        x = 0
        for j, i in enumerate(ims):
            comp(self.banner_img, i, x, (self.banner_img.height - i.height) / 2)
            x += i.width + (16 if j % 2 == 0 else 60)
        self.banner_y = h * 0.1
        self.ready = text_block('¿Listo? ¡Responde rápido!', 64 if v else 58, th['ink'], w - 120, 2)
        self.q_imgs = [text_block(q, 82 if v else 74, th['ink'], w - 120, 3) for q in self.questions]
        self.q_y = h * 0.47
        self.nums = [tag_img(f'{j + 1} / {len(self.questions)}', 32 if v else 28, th['pill_fill'], th['pill_ink'])
                     for j in range(len(self.questions))]
        self.ring_r = 62 if v else 56
        self.ring_y = h * 0.8
        self.head_img = text_block(self.head, 54 if v else 48, th['good'], w - 120, 2)
        self.head_y = h * 0.1
        self.bubbles = []
        for j, (q, a) in enumerate(zip(self.questions, self.answers)):
            qi = text_block(q, 32 if v else 30, th['soft'], w - 220, 2, 'bold')
            ai = text_block(f'«{a}»', 50 if v else 44, th['ink'], w - 220, 2)
            bw = max(qi.width, ai.width) + 150
            bh = qi.height + ai.height + 54
            b = rrect_img(bw, bh, 34, th['option_fill'], th['option_edge'], 4)
            comp(b, qi, (bw - qi.width) / 2 + 30, 18)
            comp(b, ai, (bw - ai.width) / 2 + 30, 18 + qi.height + 12)
            ok = mark_img('ok', 30, th['good'], '#ffffff')
            comp(b, ok, 24, bh / 2 - 30)
            self.bubbles.append(b)
        gap = 26
        tot = sum(b.height for b in self.bubbles) + gap * (len(self.bubbles) - 1)
        y = h * 0.55 - tot / 2 + 30
        self.bub_y = []
        for b in self.bubbles:
            self.bub_y.append(y + b.height / 2)
            y += b.height + gap

    def draw(self, layer, Q, s):
        w, h = layer.size
        rv = s.rev
        th = Q.th
        out = ease_inout(clamp01(rv / 0.35)) if rv > 0 else 0.0
        k = (s.t - 0.05) / 0.4
        if k > 0 and out < 1:
            shake = 6 * math.sin(2 * math.pi * 3 * s.t) * clamp01(1 - (s.t - 0.4) / 0.6)
            comp_c(layer, self.banner_img, w / 2 + shake, self.banner_y, clamp01(k * 3) * (1 - out), back_out(k))
        tq = s.t - self.lead
        if tq < 0:
            comp_c(layer, self.ready, w / 2, self.q_y, clamp01((s.t - 0.3) / 0.3) * clamp01(-tq / 0.25))
        elif rv <= 0:
            j = min(len(self.questions) - 1, int(tq // self.per))
            u = tq - j * self.per
            kin = ease_out(u / 0.3)
            kout = ease_inout(clamp01((u - self.per + 0.2) / 0.2)) if j < len(self.questions) - 1 else 0.0
            x = w / 2 + (1 - kin) * 260 - kout * 260
            comp_c(layer, self.q_imgs[j], x, self.q_y, kin * (1 - kout))
            comp_c(layer, self.nums[j], x, self.q_y - self.q_imgs[j].height / 2 - 60, kin * (1 - kout))
            frac = 1 - clamp01(u / self.per)
            ring = ring_arc(self.ring_r, frac, th['bar_hot'] if frac < 0.5 else th['bar'], th['track'], 14)
            comp_c(layer, ring, w / 2, self.ring_y, 1)
            n = tight(text_layer(str(int(math.ceil(frac * self.per - 1e-6)) or ''), 56, th['ink'], 'black')) \
                if frac > 0 else None
            if n is not None: comp_c(layer, n, w / 2, self.ring_y)
        if rv > 0:
            k = (rv - 0.2) / 0.4
            if k > 0: comp_c(layer, self.head_img, w / 2, self.head_y, clamp01(k * 3), lerp(0.7, 1, back_out(k)))
            for j, (b, y) in enumerate(zip(self.bubbles, self.bub_y)):
                k = (rv - 0.6 - 0.8 * j) / 0.4
                if k <= 0: continue
                comp_c(layer, b, w / 2 + (1 - ease_out(k)) * (120 if j % 2 else -120), y, clamp01(k * 2.5))

    def sfx(self):
        return [(-self.think + j * self.per, 'whoosh') for j in range(len(self.questions))] + \
               [(0.6 + 0.8 * j, 'pop') for j in range(len(self.answers))]


# ================================================================ two truths and a lie
class TruthsRound(Round):
    """an icon, three statements (each with its own emojis); the invented one gets stamped"""

    def __init__(self, icon, statements, false_idx, note='', category='', think=8, show=6.0,
                 stamp_false='INVENTADA', stamp_true='VERDAD'):
        self.icon, self.statements, self.false_idx, self.note = icon, statements, false_idx, note
        self.category, self.think, self.show = category, think, show
        self.stamp_false, self.stamp_true = stamp_false, stamp_true

    def build(self, Q, w, h):
        v, th = Q.L.v, Q.th
        self.icon_img = emoji_run(self.icon, 150 if v else 120)
        self.icon_y = h * 0.1
        cw = w - 70 if v else min(1060, w - 120)
        ch = 132 if v else 116
        self.cards = []
        for j, (em, txt) in enumerate(self.statements):
            c = rrect_img(cw, ch, 36, th['option_fill'], th['option_edge'], 4)
            r = 30 if v else 26
            b = circle_img(r, th.get('option_badge') or th['option_edge'])
            lt = tight(text_layer('ABC'[j], int(r * 1.15), th['option_fill'], 'black'))
            comp(b, lt, r - lt.width / 2, r - lt.height / 2)
            comp(c, b, 22, ch / 2 - r)
            e = emoji_run(em, 76 if v else 64)
            if e.width > 200: e = e.resize((200, int(e.height * 200 / e.width)), Image.LANCZOS)
            ex = 22 + 2 * r + 18
            comp(c, e, ex, ch / 2 - e.height / 2)
            tx = ex + max(e.width, 80) + 22
            tb = text_block(txt, 44 if v else 40, th['option_ink'], cw - tx - 26, 2, 'bold', align='l')
            comp(c, tb, tx, ch / 2 - tb.height / 2 - 4)
            self.cards.append(c)
            if j == self.false_idx:
                self.bad_edge = rrect_img(cw, ch, 36, None, th['bad'], 7)
        top = h * 0.2                                   # room between cards for the stamps on their bottom edge
        gap = (h * 0.8 - top - ch * 3) / 2
        self.card_ys = [top + ch / 2 + j * (ch + gap) for j in range(3)]
        self.stamp_f = self.stamp(self.stamp_false, th['bad'], 50 if v else 44, -8)
        self.stamp_t = self.stamp(self.stamp_true, th['good'], 34 if v else 30, 6)
        self.cw = cw
        self.note_img = text_block(self.note, 36 if v else 34, th['soft'], w - 120, 2, 'bold') if self.note else None
        self.note_y = h * 0.92

    def stamp(self, txt, colour, size, rot):
        t = tight(text_layer(txt, size, colour, 'black'))
        pad = int(size * 0.35)
        im = Image.new('RGBA', (t.width + 2 * pad, t.height + 2 * pad), (0, 0, 0, 0))
        fr = rrect_img(im.width, im.height, size * 0.25, (255, 255, 255, 215), colour, max(4, size // 9))
        comp(im, fr, 0, 0)
        comp(im, t, pad, pad)
        return im.rotate(rot, Image.BICUBIC, expand=True)

    def draw(self, layer, Q, s):
        w, h = layer.size
        rv = s.rev
        k = (s.t - 0.05) / 0.4
        if k > 0:
            bob = 8 * math.sin(2 * math.pi * 0.6 * s.t)
            comp_c(layer, self.icon_img, w / 2, self.icon_y + bob, clamp01(k * 3), back_out(k))
        xs = []
        for j, (c, y) in enumerate(zip(self.cards, self.card_ys)):
            k = ease_out((s.t - 0.3 - 0.18 * j) / 0.4)
            if k <= 0:
                xs.append(None); continue
            x = w / 2 + (1 - k) * (100 if j % 2 else -100)
            a = k
            if rv > 0 and j != self.false_idx:
                a *= 1 - 0.25 * clamp01((rv - 0.6) / 0.3)
            if rv > 0 and j == self.false_idx:
                x += 12 * math.sin(2 * math.pi * 9 * rv) * clamp01(1 - abs(rv - 0.45) / 0.25)
            comp_c(layer, c, x, y, a)
            if rv > 0 and j == self.false_idx:
                u = (rv - 0.5) / 0.25
                if u > 0: comp_c(layer, self.bad_edge, x, y, clamp01(u * 2))
            xs.append(x)
        for j, (x, y) in enumerate(zip(xs, self.card_ys)):               # stamps go on top of every card
            if x is None or rv <= 0: continue
            yb = y + self.cards[j].height / 2 - 4
            if j == self.false_idx:
                u = (rv - 0.5) / 0.25
                if u > 0:
                    sc = lerp(1.8, 1.0, ease_out(min(1, u)))
                    comp_c(layer, self.stamp_f, w / 2 + self.cw / 2 - self.stamp_f.width / 2 + 16, yb + 10, clamp01(u * 2), sc)
            else:
                u = (rv - 0.15 - 0.15 * j) / 0.35
                if u > 0:
                    comp_c(layer, self.stamp_t, w / 2 + self.cw / 2 - self.stamp_t.width / 2 + 10, yb,
                           clamp01(u * 2.5), back_out(u))
        if self.note_img is not None and rv > 0:
            k = (rv - 1.3) / 0.4
            if k > 0: comp_c(layer, self.note_img, w / 2, self.note_y, clamp01(k * 2.5))

    def sfx(self):
        return [(0.2, 'pop'), (0.35, 'pop'), (0.5, 'buzz')]


# ================================================================ blink grid (the robot that never lights)
def robot_sprite(size, lit, variant=0, line='#f3f6ff', body=(243, 246, 255, 46), lamp='#ffd84a', ss=3):
    """a little robot drawn the way a draughtsman would: white line on a pale wash; the bulb on its antenna is
    dark when off and glows yellow when lit (the eyes light up too)"""
    S = size * ss
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    L = rgba(line)
    lw = max(2, int(size * 0.028)) * ss
    cx = S / 2
    # body
    bw, bh, by = S * 0.5, S * 0.28, S * 0.66
    d.rounded_rectangle((cx - bw / 2, by, cx + bw / 2, by + bh), S * 0.06, fill=body, outline=L, width=lw)
    d.rounded_rectangle((cx - bw * 0.2, by + bh * 0.25, cx + bw * 0.2, by + bh * 0.62), S * 0.02, outline=L, width=lw // 2)
    for k in range(3):
        xx = cx - bw * 0.12 + k * bw * 0.12
        d.ellipse((xx - S * 0.016, by + bh * 0.74, xx + S * 0.016, by + bh * 0.74 + S * 0.032), fill=L)
    # arms
    d.line((cx - bw / 2, by + bh * 0.3, cx - bw / 2 - S * 0.08, by + bh * 0.75), fill=L, width=lw)
    d.line((cx + bw / 2, by + bh * 0.3, cx + bw / 2 + S * 0.08, by + bh * 0.75), fill=L, width=lw)
    # neck and head
    d.line((cx, by - S * 0.03, cx, by), fill=L, width=lw)
    hw, hh, hy = S * (0.5 if variant != 1 else 0.44), S * 0.27, S * 0.34
    if variant == 2:
        d.ellipse((cx - hw / 2, hy, cx + hw / 2, hy + hh), fill=body, outline=L, width=lw)
    else:
        d.rounded_rectangle((cx - hw / 2, hy, cx + hw / 2, hy + hh), S * (0.05 if variant == 0 else 0.11), fill=body,
                            outline=L, width=lw)
    # ears
    for sgn in (-1, 1):
        ex = cx + sgn * hw / 2
        d.rounded_rectangle((min(ex, ex + sgn * S * 0.05), hy + hh * 0.3, max(ex, ex + sgn * S * 0.05), hy + hh * 0.7),
                            S * 0.012, fill=L)
    # eyes and mouth
    er = S * 0.05
    eye_fill = rgba(lamp) if lit else body
    for sgn in (-1, 1):
        ex, ey = cx + sgn * hw * 0.22, hy + hh * 0.45
        if variant == 1:
            d.rounded_rectangle((ex - er, ey - er * 0.6, ex + er, ey + er * 0.6), er * 0.4, fill=eye_fill, outline=L, width=lw // 2 + 1)
        else:
            d.ellipse((ex - er, ey - er, ex + er, ey + er), fill=eye_fill, outline=L, width=lw // 2 + 1)
    my = hy + hh * 0.78
    d.line((cx - hw * 0.18, my, cx + hw * 0.18, my), fill=L, width=lw // 2 + 1)
    # antenna and bulb
    br = S * 0.07
    top = hy - S * 0.13
    d.line((cx, hy, cx, top + br), fill=L, width=lw)
    if lit:
        glow = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((cx - br * 3.2, top - br * 3.2, cx + br * 3.2, top + br * 3.2), fill=rgba(lamp, 150))
        glow = glow.filter(ImageFilter.GaussianBlur(br * 1.3))
        im = Image.alpha_composite(glow, im)
        d = ImageDraw.Draw(im)
        d.ellipse((cx - br, top - br, cx + br, top + br), fill=rgba(lamp), outline=rgba('#fff6c8'), width=lw)
        d.ellipse((cx - br * 0.45, top - br * 0.55, cx - br * 0.05, top - br * 0.15), fill=(255, 255, 255, 220))
    else:
        d.ellipse((cx - br, top - br, cx + br, top + br), fill=(20, 40, 90, 160), outline=L, width=lw)
    return im.resize((size, size), Image.LANCZOS)


class BlinkGridRound(Round):
    """a cols x rows grid (columns A.., rows 1..); during the countdown every cell lights once, except the answer.
    At the reveal the answer is ringed and the lights replay three times faster"""
    tall = True

    def __init__(self, answer=(2, 2), cols=4, rows=4, think=12, show=6.5, sprite=robot_sprite, seed=3,
                 never='¡Nunca se encendió!', category=''):
        self.answer, self.cols, self.rows, self.think, self.show = answer, cols, rows, think, show
        self.sprite, self.seed, self.never, self.category = sprite, seed, never, category

    def build(self, Q, w, h):
        v, th = Q.L.v, Q.th
        lab = 64 if v else 60
        cell = int(min((w - lab - 30) / self.cols, (h - lab - 30) / self.rows))
        self.cell = cell
        gw, gh = cell * self.cols, cell * self.rows
        self.gx = (w - gw - lab) / 2 + lab
        self.gy = (h - gh - lab) / 2 + lab
        self.labels = []
        for c in range(self.cols):
            self.labels.append((text_layer('ABCDEFGH'[c], 44 if v else 40, th['ink'], 'black'),
                                self.gx + (c + 0.5) * cell, self.gy - lab / 2 - 4))
        for r in range(self.rows):
            self.labels.append((text_layer(str(r + 1), 44 if v else 40, th['ink'], 'black'),
                                self.gx - lab / 2 - 4, self.gy + (r + 0.5) * cell))
        size = int(cell * 0.92)
        self.off = [self.sprite(size, False, k) for k in range(3)]
        self.on = [self.sprite(size, True, k) for k in range(3)]
        rng = np.random.default_rng(self.seed)
        cells = [(c, r) for r in range(self.rows) for c in range(self.cols) if (c, r) != tuple(self.answer)]
        order = rng.permutation(len(cells))
        span = self.think - 1.6
        self.flash = {}
        for k, idx in enumerate(order):                        # evenly spread, a little jitter: one light at a time
            t = 0.5 + span * (k + 0.5) / len(cells) + rng.uniform(-0.12, 0.12)
            self.flash[cells[idx]] = t
        self.variant = {(c, r): int(rng.integers(3)) for c in range(self.cols) for r in range(self.rows)}
        self.dur = 0.75
        self.ring = rrect_img(cell - 6, cell - 6, cell * 0.16, None, th['bad'], 7)
        self.cell_lit = rrect_img(cell - 10, cell - 10, cell * 0.14, (255, 216, 74, 70), (255, 216, 74, 230), 4)
        self.cell_box = rrect_img(cell - 10, cell - 10, cell * 0.14, (255, 255, 255, 18), (255, 255, 255, 60), 2)
        name = 'ABCDEFGH'[self.answer[0]] + str(self.answer[1] + 1)
        self.name_tag = tag_img(name, 40 if v else 36, th['bad'], '#ffffff')
        self.never_tag = tag_img(self.never, 34 if v else 30, th['accent'], th['pill_ink'])
        self.replay_at, self.speed = 1.2, 3.0

    def lit(self, cell, s):
        """how lit a cell is now (0..1)"""
        t0 = self.flash.get(cell)
        if t0 is None: return 0.0
        rv = s.rev
        if rv < 0:
            u = s.t - self.lead - t0
        else:
            u = (rv - self.replay_at) * self.speed - t0
            if rv < self.replay_at: return 0.0
        d = self.dur if rv < 0 else self.dur
        if u < 0 or u > d: return 0.0
        return clamp01(min(u / 0.08, (d - u) / 0.15))

    def draw(self, layer, Q, s):
        w, h = layer.size
        rv = s.rev
        cell = self.cell
        for im, x, y in self.labels:
            comp_c(layer, im, x, y, clamp01((s.t - 0.1) / 0.3))
        for r in range(self.rows):
            for c in range(self.cols):
                cx, cy = self.gx + (c + 0.5) * cell, self.gy + (r + 0.5) * cell
                k = (s.t - 0.05 - 0.035 * (r * self.cols + c)) / 0.35
                if k <= 0: continue
                comp_c(layer, self.cell_box, cx, cy, clamp01(k * 3))
                vnt = self.variant[(c, r)]
                bob = 4 * math.sin(2 * math.pi * (0.7 * s.t + 0.31 * c + 0.17 * r))
                L = self.lit((c, r), s)
                sc = back_out(k)
                comp_c(layer, self.off[vnt], cx, cy + bob, clamp01(k * 3) * (1 - L), sc)
                if L > 0:
                    comp_c(layer, self.cell_lit, cx, cy, L)
                    comp_c(layer, self.on[vnt], cx, cy + bob, L, sc * (1 + 0.05 * L))
        if rv > 0:
            c, r = self.answer
            cx, cy = self.gx + (c + 0.5) * cell, self.gy + (r + 0.5) * cell
            u = (rv - 0.1) / 0.4
            if u > 0:
                pulse = 1 + 0.04 * math.sin(2 * math.pi * 1.5 * rv)
                comp_c(layer, self.ring, cx, cy, clamp01(u * 2.5), back_out(u) * pulse)
                comp_c(layer, self.name_tag, cx, cy - cell / 2 - 4, clamp01(u * 2.5), back_out(u))
            end = self.replay_at + (self.think - 1.0) / self.speed
            k = (rv - end) / 0.4
            if k > 0:
                ty = cy + cell / 2 + 6
                comp_c(layer, self.never_tag, min(max(cx, self.never_tag.width / 2 + 10), w - self.never_tag.width / 2 - 10),
                       ty, clamp01(k * 2.5), back_out(k))

    def sfx(self):
        out = [(-self.think + t, 'blip') for t in self.flash.values()]
        out += [(self.replay_at + t / self.speed, 'blip') for t in self.flash.values()]
        return out + [(0.1, 'pop')]
