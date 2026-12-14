"""quiz.py -- round-based quiz videos on backgrounds painted with the drawing skill.

A video is an intro card, a run of rounds (the question appears, a countdown runs, the answer is revealed) and an
outro card. Round types:
  EmojiRound     a saying / film / character written in emojis              (adivina el dicho con emojis)
  NoVowelRound   a word or phrase with its vowels taken out                  (adivina sin vocales)
  ChoiceRound    a word and three options                                    (sinónimos: rompehielos)
  EquationRound  equations whose unknowns are emojis, then the worked steps  (ecuaciones con emojis)
  Card           a plain card: intro, outro, or a level banner between groups of rounds in a long video
Two layouts: 'v' 1080x1920 (Reels, Shorts, TikTok) and 'h' 1920x1080 (YouTube, the classroom projector).

A series script (q01_dichos.py ...) subclasses Quiz with a theme, a painter for the background (the card is
painted into it, in the style of the series) and its rounds, then calls main(SeriesClass):
    python3 q01_dichos.py [--layout v|h] [--long] [--out DIR] [--stills t1,t2,...]
Every second of the timeline sits on a 120 bpm grid, so the countdown ticks land on the beat of the music bed.
"""
import math
import os
import sys
import time
import wave
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw

import engine as E
from engine import (BRAND, FPS, SR, back_out, clamp01, ease_inout, ease_out, font, hexrgb, text_layer,
                    _place, _tick, _tone)

CACHE = os.path.join(E.HERE, '.cache')
IN, OUT = 0.5, 0.5          # question entrance before the countdown starts; exit at the end of every segment


def lerp(a, b, u):
    return a + (b - a) * u


def rgba(c, a=255):
    if isinstance(c, str): return hexrgb(c) + (a,)
    return tuple(c) if len(c) == 4 else tuple(c) + (a,)


# ================================================================ layout
class Layout:
    def __init__(self, kind='v', tall=False):
        self.kind = kind
        self.v = kind == 'v'
        if self.v:
            self.W, self.H = 1080, 1920
            self.title = [(250, 86), (342, 64)]                  # (centre y, size) of the two title lines
            self.pill_y = 452
            self.card = (70, 490, 1010, 1400) if tall else (80, 505, 1000, 1335)
            self.timer_y = self.card[3] + 84
            self.brand_y = self.timer_y + 92
            self.timer_w = 720
            self.emoji_max = 170
            self.radius = 46
        else:
            self.W, self.H = 1920, 1080
            self.title = [(64, 58), (124, 40)]
            self.pill_y = 184
            self.card = (250, 218, 1670, 922) if tall else (300, 220, 1620, 900)
            self.timer_y = self.card[3] + 60
            self.brand_y = 1046
            self.timer_w = 860
            self.emoji_max = 180
            self.radius = 40
        x0, y0, x1, y1 = self.card
        self.cw, self.ch = x1 - x0, y1 - y0


# ================================================================ drawing helpers
THEME = dict(
    title='#26335c', title_stroke=None, title_stroke_w=0, title2='#ff6b57',
    ink='#26335c', soft='#6b7393', accent='#ff6b57', vowel='#ff6b57',
    good='#22a06b', bad='#d8483b', marker=(255, 206, 74, 190),
    pill_fill='#26335c', pill_ink='#fff8ea',
    track=(38, 51, 92, 46), bar='#ff6b57', bar_hot='#d8483b', badge='#26335c', badge_ink='#ffffff',
    brand='#26335c', option_fill='#ffffff', option_edge='#26335c', option_ink='#26335c',
)

_tok_cache = {}


def tight(im):
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def is_text(tok):
    return all(ord(ch) < 0x2000 or ch in '−–—…→←↑↓' for ch in tok)


def graphemes(s):
    """split a run of emojis into single emojis (keeping variation selectors, skin tones and ZWJ sequences)"""
    out, join, ri = [], False, False
    for ch in s:
        o = ord(ch)
        flag = 0x1F1E6 <= o <= 0x1F1FF                       # regional indicators pair up into a flag
        if out and (join or o in (0xFE0F, 0x200D, 0x20E3) or 0x1F3FB <= o <= 0x1F3FF or (flag and ri)):
            out[-1] += ch
            ri = False
        else:
            out.append(ch)
            ri = flag
        join = o == 0x200D
    return out


def emoji_run(s, size):
    parts = [E.emoji(g, size) for g in graphemes(s)]
    parts = [p for p in parts if p is not None]
    if len(parts) == 1: return parts[0]
    gap = int(size * 0.04)
    out = Image.new('RGBA', (sum(p.width for p in parts) + gap * (len(parts) - 1), size), (0, 0, 0, 0))
    x = 0
    for p in parts:
        out.alpha_composite(p, (x, (size - p.height) // 2))
        x += p.width + gap
    return out


def token(tok, size, colour, weight='black'):
    """one token of a row: an emoji or a run of emojis (size px tall) or a run of text (numbers, operators,
    words), tightly cropped"""
    key = (tok, size, colour if isinstance(colour, str) else tuple(colour), weight)
    if key not in _tok_cache:
        if is_text(tok):
            _tok_cache[key] = tight(text_layer(tok, int(size * 0.9), colour, weight))
        else:
            _tok_cache[key] = emoji_run(tok, size)
    return _tok_cache[key]


def row_image(tokens, size, colour, gap=None, weight='black', text_scale=1.0):
    """tokens laid out in a row, each centred on the row's midline -> (RGBA image, [x centre of each token])"""
    ims = [token(t, int(size * (text_scale if is_text(t) else 1.0)), colour, weight) for t in tokens]
    gap = int(size * 0.18) if gap is None else gap
    w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    h = max(i.height for i in ims)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    x, xs = 0, []
    for i in ims:
        out.alpha_composite(i, (x, (h - i.height) // 2))
        xs.append(x + i.width / 2)
        x += i.width + gap
    return out, xs


def rrect_img(w, h, r, fill, outline=None, width=0, ss=3):
    """anti-aliased rounded rectangle as an RGBA image"""
    w, h = int(round(w)), int(round(h))
    im = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), int(r * ss), fill=rgba(fill) if fill else None,
                        outline=rgba(outline) if outline else None, width=int(width * ss))
    return im.resize((w, h), Image.LANCZOS)


def circle_img(r, fill, outline=None, width=0, ss=3):
    d_ = int(round(r * 2))
    im = Image.new('RGBA', (d_ * ss, d_ * ss), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, d_ * ss - 1, d_ * ss - 1), fill=rgba(fill) if fill else None,
                               outline=rgba(outline) if outline else None, width=int(width * ss))
    return im.resize((d_, d_), Image.LANCZOS)


def mark_img(kind, r, fill, ink, ss=3):
    """round badge with a check (kind 'ok') or a cross ('no') drawn as strokes"""
    im = circle_img(r, fill, ss=ss)
    big = im.resize((im.width * ss, im.height * ss), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    R = r * ss
    w = int(R * 0.24)
    if kind == 'ok':
        pts = [(R * 0.52, R * 1.02), (R * 0.86, R * 1.36), (R * 1.5, R * 0.66)]
        d.line(pts, fill=rgba(ink), width=w, joint='curve')
        for p in (pts[0], pts[-1]):
            d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=rgba(ink))
    else:
        for a, b in (((0.6, 0.6), (1.4, 1.4)), ((1.4, 0.6), (0.6, 1.4))):
            d.line([(R * a[0], R * a[1]), (R * b[0], R * b[1])], fill=rgba(ink), width=w)
    return big.resize(im.size, Image.LANCZOS)


def with_alpha(im, alpha):
    if alpha >= 0.999: return im
    im = im.copy()
    im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    return im


def comp(dst, src, x, y, alpha=1.0):
    """alpha-composite src onto the RGBA dst with its top-left at (x, y): clipped, with extra opacity"""
    if src is None or alpha <= 0.003: return
    x, y = int(round(x)), int(round(y))
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(src.width, dst.width - x), min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0: return
    if (sx0, sy0, sx1, sy1) != (0, 0, src.width, src.height):
        src = src.crop((sx0, sy0, sx1, sy1))
    dst.alpha_composite(with_alpha(src, alpha), (x + sx0, y + sy0))


def comp_c(dst, src, cx, cy, alpha=1.0, scale=1.0):
    if src is None or scale <= 0.01: return
    if abs(scale - 1) > 1e-3:
        src = src.resize((max(1, round(src.width * scale)), max(1, round(src.height * scale))), Image.BICUBIC)
    comp(dst, src, cx - src.width / 2, cy - src.height / 2, alpha)


def wrap(s, size, max_w, weight='black'):
    f = font(size, weight)
    sp = (lambda q: q.replace(' ', ' ')) if size >= 80 else (lambda q: q)
    lines, cur = [], ''
    for wd in s.split():
        test = (cur + ' ' + wd).strip()
        if not cur or f.getlength(sp(test)) <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    return lines


def wrap_fit(s, size, max_w, max_lines, weight='black', min_size=34):
    while True:
        lines = wrap(s, size, max_w, weight)
        f = font(size, weight)
        if (len(lines) <= max_lines and all(f.getlength(l) <= max_w for l in lines)) or size <= min_size:
            return lines, size
        size = int(size * 0.93)


# ================================================================ rounds
class Round:
    kind = 'q'            # 'q': a question (counted, timed, revealed); 'card': a plain card
    category = ''
    think = 6             # seconds of countdown (whole seconds: the ticks sit on the beat)
    show = 3.0            # seconds the answer stays (multiple of 0.5)
    lead = IN             # seconds from the round's start to the start of the countdown (multiple of 0.5)
    tall = False

    def build(self, Q, w, h):
        pass

    def draw(self, layer, Q, s):
        pass

    def sfx(self):
        """extra sounds: (seconds after the reveal, kind)"""
        return []


class Card(Round):
    """a big emoji and up to three lines of text (intro, outro, level banners)"""
    kind = 'card'

    def __init__(self, icon, lines, show=2.5):
        self.icon, self.lines, self.show = icon, lines, show
        self.think = 0

    def build(self, Q, w, h):
        v = Q.L.v
        sizes = {'huge': 150 if v else 140, 'big': 84 if v else 78, 'mid': 56 if v else 50, 'small': 42 if v else 36}
        self.icon_img = E.emoji(self.icon, 220 if v else 190) if self.icon else None
        self.line_imgs = []
        for text, sz, col in self.lines:
            self.line_imgs.append(E.fit_text(text, w - 110, sizes[sz], fill=Q.th[col]))
        hs = [im.height * 0.86 for im in self.line_imgs]
        icon_h = (self.icon_img.height + 40) if self.icon_img else 0
        total = icon_h + sum(hs)
        y = (h - total) / 2
        self.icon_y = y + icon_h / 2 - 20
        y += icon_h
        self.line_y = []
        for hh in hs:
            self.line_y.append(y + hh / 2)
            y += hh

    def draw(self, layer, Q, s):
        w = layer.width
        if self.icon_img:
            k = (s.t - 0.05) / 0.45
            if k > 0:
                bob = 8 * math.sin(2 * math.pi * 0.6 * s.t)
                comp_c(layer, self.icon_img, w / 2, self.icon_y + bob, clamp01(k * 3), back_out(k))
        for i, (im, y) in enumerate(zip(self.line_imgs, self.line_y)):
            u = ease_out((s.t - 0.3 - 0.16 * i) / 0.4)
            if u > 0:
                comp_c(layer, im, w / 2, y + (1 - u) * 34, u)


class EmojiRound(Round):
    """a saying, a film, a character ... written in emojis. tokens: 'a b c' (space separated) or a list;
    text tokens (numbers, '>', '=') are allowed among the emojis"""

    def __init__(self, tokens, answer, category='DICHO', hint=True, think=6, show=3.5):
        self.tokens = tokens.split() if isinstance(tokens, str) else list(tokens)
        self.answer, self.category, self.hint_on, self.think, self.show = answer, category, hint, think, show

    def build(self, Q, w, h):
        v, th = Q.L.v, Q.th
        gap = 26
        maxw = w - 130

        def fit(r):                         # largest emoji size (<= emoji_max) at which row r fits maxw
            size = Q.L.emoji_max
            for _ in range(4):
                tw = sum(token(t, size, th['ink']).width for t in r) + gap * (len(r) - 1)
                if tw <= maxw: break
                size = int(size * maxw / tw)
            return size
        rows = [self.tokens]
        size = fit(self.tokens)
        if size < 128 and len(self.tokens) >= 4:
            half = (len(self.tokens) + 1) // 2
            rows = [self.tokens[:half], self.tokens[half:]]
            size = min(fit(r) for r in rows)
        row_h = size * 1.2
        self.items = []
        for ri, r in enumerate(rows):
            ims = [token(t, size, th['ink']) for t in r]
            tw = sum(im.width for im in ims) + gap * (len(ims) - 1)
            x = (w - tw) / 2
            for im in ims:
                self.items.append((im, x + im.width / 2, (ri - (len(rows) - 1) / 2) * row_h))
                x += im.width + gap
        block = row_h * len(rows)
        self.y_q = h * (0.40 if len(rows) == 1 else 0.40)
        self.y_a = h * (0.27 if len(rows) == 1 else 0.25)
        self.s_a = 0.8 if len(rows) == 1 else 0.62
        nw = len(self.answer.replace(',', ' ').split())
        self.hint = text_layer(f'{nw} palabra' + ('s' if nw != 1 else ''), 40 if v else 36, th['soft'], 'bold') \
            if self.hint_on else None
        self.hint_y = self.y_q + block / 2 + (64 if v else 56)
        lines, sa = wrap_fit(self.answer, 66 if v else 62, w - 130, 3)
        self.ans = [text_layer(l, sa, th['ink'], 'black') for l in lines]
        self.ans_step = sa * 1.3
        top_after = self.y_a + block * self.s_a / 2
        mid = (top_after + h) / 2 + 10
        self.ans_y = [mid + (j - (len(lines) - 1) / 2) * self.ans_step for j in range(len(lines))]
        self.marks = [rrect_img(im.width - 4, sa * 0.62, sa * 0.16, th['marker']) for im in self.ans]

    def draw(self, layer, Q, s):
        w = layer.width
        rv = s.rev
        m = ease_inout(clamp01(rv / 0.45)) if rv > 0 else 0.0
        cy, sc = lerp(self.y_q, self.y_a, m), lerp(1.0, self.s_a, m)
        for i, (im, x, dy) in enumerate(self.items):
            k = (s.t - 0.08 - 0.12 * i) / 0.38
            if k <= 0: continue
            bob = 7 * math.sin(2 * math.pi * (0.55 * s.t + 0.19 * i)) * (1 - m)
            comp_c(layer, im, w / 2 + (x - w / 2) * sc, cy + dy * sc + bob, clamp01(k * 2.5), back_out(k) * sc)
        if self.hint is not None:
            a = clamp01((s.t - 0.7) / 0.3) * (1 - clamp01(rv / 0.25) if rv > 0 else 1)
            comp_c(layer, self.hint, w / 2, self.hint_y, a)
        if rv > 0:
            for j, (im, mk, y) in enumerate(zip(self.ans, self.marks, self.ans_y)):
                u = (rv - 0.25 - 0.14 * j) / 0.35
                if u <= 0: continue
                wipe = ease_out((rv - 0.45 - 0.14 * j) / 0.4)
                if wipe > 0:
                    cut = mk.crop((0, 0, max(1, int(mk.width * wipe)), mk.height))
                    comp(layer, cut, w / 2 - mk.width / 2, y - mk.height / 2 + im.height * 0.16)
                comp_c(layer, im, w / 2, y, clamp01(u * 2.5), lerp(0.7, 1.0, back_out(u)))


VOWELS = set('AEIOUÁÉÍÓÚÜ')


class NoVowelRound(Round):
    """a word or phrase with every vowel removed; at the reveal the consonants slide apart and the vowels drop in"""

    def __init__(self, answer, category='PALABRA', think=6, show=3.5, hint=None):
        self.answer, self.category, self.think, self.show, self.hint = answer, category, think, show, hint

    def build(self, Q, w, h):
        v, th = Q.L.v, Q.th
        self.hint_img = None
        if self.hint:
            lab = tight(text_layer('PISTA', 30 if v else 28, th['pill_ink'], 'black'))
            tag = rrect_img(lab.width + 36, lab.height + 22, (lab.height + 22) / 2, th['accent'])
            comp(tag, lab, 18, 11)
            lines, hs = wrap_fit(self.hint, 46 if v else 42, w - 140, 2, 'bold')
            ims = [text_layer(l, hs, th['ink'], 'bold') for l in lines]
            hh = tag.height + 14 + int(sum(i.height * 0.86 for i in ims))
            ww = max([tag.width] + [i.width for i in ims])
            self.hint_img = Image.new('RGBA', (ww, hh), (0, 0, 0, 0))
            comp(self.hint_img, tag, (ww - tag.width) / 2, 0)
            yy = tag.height + 6
            for i in ims:
                comp(self.hint_img, i, (ww - i.width) / 2, yy)
                yy += i.height * 0.86
            self.hint_y = h * 0.8
        words = [''.join(ch for ch in wd if ch.isalpha()) for wd in self.answer.upper().split()]
        maxw = w - 100
        size = 132 if v else 124
        while True:
            f = font(size)
            trk = size * 0.04
            adv = lambda ch: f.getlength(ch) + trk
            gap = size * 0.42
            ww = [sum(adv(c) for c in wd) for wd in words]
            lines, cur, cw = [], [], 0.0
            for wd, wl in zip(words, ww):
                add = wl if not cur else cw + gap + wl
                if cur and add > maxw:
                    lines.append(cur); cur, cw = [wd], wl
                else:
                    cur.append(wd); cw = add
            lines.append(cur)
            if (len(lines) <= 3 and all(sum(sum(adv(c) for c in wd) for wd in ln) + gap * (len(ln) - 1) <= maxw
                                        for ln in lines)) or size < 60:
                break
            size = int(size * 0.92)
        self.size = size
        line_h = size * 1.22
        top = h * (0.38 if self.hint else 0.44) - line_h * len(lines) / 2
        self.chars = []                       # (char, vowel?, compact x, full x, y top, glyph, advance)
        cache = {}

        def glyph(c, vow):
            k = (c, vow)
            if k not in cache: cache[k] = text_layer(c, size, th['vowel'] if vow else th['ink'], 'black')
            return cache[k]
        for li, ln in enumerate(lines):
            y = top + li * line_h
            full_w = sum(sum(adv(c) for c in wd) for wd in ln) + gap * (len(ln) - 1)
            comp_words = [[c for c in wd if c not in VOWELS] for wd in ln]
            cgap = gap * 1.25
            comp_w = sum(sum(adv(c) for c in cw_) for cw_ in comp_words) + cgap * (len(ln) - 1)
            fx, cx = (w - full_w) / 2, (w - comp_w) / 2
            for wd in ln:
                for c in wd:
                    vow = c in VOWELS
                    self.chars.append((c, vow, cx, fx, y, glyph(c, vow), adv(c)))
                    fx += adv(c)
                    if not vow: cx += adv(c)
                fx += gap
                cx += cgap
        self.n_cons = sum(1 for c in self.chars if not c[1])

    def draw(self, layer, Q, s):
        rv = s.rev
        u = ease_inout(clamp01(rv / 0.5)) if rv > 0 else 0.0
        ci = vi = 0
        for (c, vow, cx, fx, y, g, a) in self.chars:
            if vow:
                k = (rv - 0.3 - 0.06 * vi) / 0.32 if rv > 0 else -1
                vi += 1
                if k <= 0: continue
                comp_c(layer, g, fx - 8 + g.width / 2, y - 8 + g.height / 2, clamp01(k * 3), back_out(k))
            else:
                k = (s.t - 0.1 - 0.045 * ci) / 0.3
                ci += 1
                if k <= 0: continue
                bob = 4 * math.sin(2 * math.pi * (0.5 * s.t + 0.13 * ci)) * (1 - u)
                x = lerp(cx, fx, u)
                comp(layer, g, x - 8, y - 8 - (1 - ease_out(k)) * 26 + bob, clamp01(k * 2))
        if self.hint_img is not None:
            at = self.lead + self.think / 2                     # the clue drops in halfway through the countdown
            k = (s.t - at) / 0.4
            if k > 0:
                comp_c(layer, self.hint_img, layer.width / 2, self.hint_y, clamp01(k * 2.5), lerp(0.7, 1, back_out(k)))

    def sfx(self):
        return [(-self.think / 2, 'pop')] if self.hint else []


class ChoiceRound(Round):
    """a word and three options; the right one turns green with a check, the others fade with a cross"""

    def __init__(self, word, options, correct, note='', prompt='¿Cuál es su sinónimo?', category='', think=6,
                 show=4.0):
        self.word, self.options, self.correct, self.note = word, options, correct, note
        self.prompt, self.category, self.think, self.show = prompt, category, think, show

    def build(self, Q, w, h):
        v, th = Q.L.v, Q.th
        self.word_img = E.fit_text(self.word, w - 100, 104 if v else 96, fill=th['ink'])
        self.prompt_img = text_layer(self.prompt, 40 if v else 36, th['soft'], 'bold')
        self.word_y, self.prompt_y = h * 0.15, h * (0.285 if v else 0.275)
        ph = 114 if v else 92
        pw = w - 120 if v else min(1000, w - 200)
        self.pill_ys = [h * f for f in ((0.44, 0.595, 0.75) if v else (0.415, 0.575, 0.735))]
        self.pills = []
        for i, opt in enumerate(self.options):
            states = {}
            for st in ('idle', 'ok', 'no'):
                fill = th['good'] if st == 'ok' else th['option_fill']
                im = rrect_img(pw, ph, ph / 2, fill, th['option_edge'] if st != 'ok' else th['good'], 4)
                r = ph * 0.34
                bx = ph * 0.52
                if st == 'idle':
                    badge = circle_img(r, th.get('option_badge') or th['option_edge'])
                    lt = tight(text_layer('ABC'[i], int(r * 1.15), th['option_fill'], 'black'))
                    badge.alpha_composite(lt, (int(r - lt.width / 2), int(r - lt.height / 2)))
                elif st == 'ok':
                    badge = mark_img('ok', r, '#ffffff', th['good'])
                else:
                    badge = mark_img('no', r, th['bad'], '#ffffff')
                comp(im, badge, bx - r, ph / 2 - r)
                tcol = '#ffffff' if st == 'ok' else th['option_ink']
                t = tight(E.fit_text(opt, pw - ph * 1.3 - 30, 52 if v else 46, fill=tcol, weight='bold'))
                comp(im, t, ph * 1.06, ph / 2 - t.height / 2 - 2)
                states[st] = im
            self.pills.append(states)
        self.note_img = None
        if self.note:
            lines, ns = wrap_fit(self.note, 36 if v else 34, w - 140, 2, 'semi')
            ims = [text_layer(l, ns, th['soft'], 'semi') for l in lines]
            hh = int(sum(i.height * 0.85 for i in ims)) + 20
            ww = max(i.width for i in ims)
            self.note_img = Image.new('RGBA', (ww, hh), (0, 0, 0, 0))
            yy = 0
            for i in ims:
                self.note_img.alpha_composite(i, ((ww - i.width) // 2, int(yy)))
                yy += i.height * 0.85
        self.note_y = h * (0.9 if v else 0.895)

    def draw(self, layer, Q, s):
        w = layer.width
        rv = s.rev
        k = (s.t - 0.05) / 0.4
        if k > 0: comp_c(layer, self.word_img, w / 2, self.word_y, clamp01(k * 3), lerp(0.6, 1, back_out(k)))
        comp_c(layer, self.prompt_img, w / 2, self.prompt_y, clamp01((s.t - 0.3) / 0.3))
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
                comp_c(layer, st['idle'], x, y, 1 - u, pulse)
                comp_c(layer, st['ok'], x, y, u, pulse)
            else:
                u = clamp01((rv - 0.15) / 0.3)
                comp_c(layer, st['idle'], x, y, 1 - u)
                comp_c(layer, st['no'], x, y, u * 0.55)
        if self.note_img is not None and rv > 0:
            comp_c(layer, self.note_img, w / 2, self.note_y, clamp01((rv - 0.6) / 0.4))


class EquationRound(Round):
    """rows of equations whose unknowns are emojis; the last row asks '?'. At the reveal the answer replaces
    the '?', the equations shrink to the top and the worked solution appears line by line"""
    tall = True

    def __init__(self, rows, answer, steps, category='', think=12, show=None):
        self.rows = [r.split() if isinstance(r, str) else list(r) for r in rows]
        self.steps = [r.split('  ') if isinstance(r, str) else list(r) for r in steps]
        self.answer, self.category, self.think = answer, category, think
        self.show = show if show is not None else 1.5 + 1.5 * len(self.steps) + 2.0

    def build(self, Q, w, h):
        v, th = Q.L.v, Q.th
        size = 100 if v else 86
        row_h = size * 1.32
        self.row_imgs, self.q_pos = [], None
        widest = 0
        for ri, r in enumerate(self.rows):
            toks = [t if t != '?' else ' ' for t in r]
            im, xs = row_image(toks, size, th['ink'], gap=int(size * 0.2), text_scale=0.95)
            if '?' in r:
                self.q_pos = (ri, xs[r.index('?')] - im.width / 2)
            self.row_imgs.append(im)
            widest = max(widest, im.width)
        self.size, self.row_h = size, row_h
        n = len(self.rows)
        self.block_h = row_h * n
        self.y_q, self.y_a = h * 0.45, h * 0.215
        self.s_a = min(0.68, (h * 0.40) / self.block_h)
        self.qmark = tight(text_layer('?', int(size * 1.0), th['accent'], 'black'))
        a = str(self.answer)
        self.ans_img = tight(text_layer(a, int(size * 1.0), th['good'], 'black')) if is_text(a) else emoji_run(a, size)
        self.ans_dx = (self.ans_img.width - self.qmark.width) / 2 + 4    # answer starts where the '?' starts
        self.ring = circle_img(max(self.ans_img.width, self.ans_img.height) / 2 + 18, None, th['good'], 6)
        ss = 60 if v else 52
        self.step_imgs = []
        for st in self.steps:
            im, _ = row_image(st, ss, th['ink'], gap=int(ss * 0.22), weight='bold', text_scale=0.95)
            if im.width > w - 80:
                im = im.resize((w - 80, int(im.height * (w - 80) / im.width)), Image.LANCZOS)
            self.step_imgs.append(im)
        top = self.y_a + self.block_h * self.s_a / 2 + (46 if v else 34)
        step_h = ss * (1.55 if v else 1.42)
        self.step_ys = [top + step_h * (j + 0.5) for j in range(len(self.steps))]
        self.bullet = circle_img(9, th['accent'])

    def row_y(self, ri, cy, sc):
        return cy + (ri - (len(self.rows) - 1) / 2) * self.row_h * sc

    def draw(self, layer, Q, s):
        w = layer.width
        rv = s.rev
        m = ease_inout(clamp01((rv - 0.7) / 0.6)) if rv > 0 else 0.0
        cy, sc = lerp(self.y_q, self.y_a, m), lerp(1.0, self.s_a, m)
        for ri, im in enumerate(self.row_imgs):
            k = ease_out((s.t - 0.05 - 0.35 * ri) / 0.4)
            if k <= 0: continue
            y = self.row_y(ri, cy, sc)
            comp_c(layer, im, w / 2 - (1 - k) * 120, y, k, sc)
            if self.q_pos and self.q_pos[0] == ri:
                qx = w / 2 + self.q_pos[1] * sc - (1 - k) * 120
                if rv <= 0:
                    pulse = 1 + 0.08 * math.sin(2 * math.pi * 1.4 * s.t)
                    comp_c(layer, self.qmark, qx, y, k, pulse * sc)
                else:
                    u = clamp01(rv / 0.25)
                    comp_c(layer, self.qmark, qx, y, 1 - u, sc)
                    a = (rv - 0.1) / 0.4
                    if a > 0:
                        ax = qx + self.ans_dx * sc
                        comp_c(layer, self.ring, ax, y, clamp01(a * 2), back_out(a) * sc)
                        comp_c(layer, self.ans_img, ax, y, clamp01(a * 2.5), back_out(a) * sc)
        for j, (im, y) in enumerate(zip(self.step_imgs, self.step_ys)):
            k = ease_out((rv - 1.4 - 1.5 * j) / 0.45) if rv > 0 else 0
            if k <= 0: continue
            comp_c(layer, im, w / 2 + (1 - k) * 60, y, k)

    def sfx(self):
        return [(1.4 + 1.5 * j, 'pop') for j in range(len(self.steps))]


# ================================================================ the video
class Quiz:
    name = 'q00'
    title = ('ADIVINA', 'EL DICHO')
    label = 'RETO'                     # pill: "RETO 2/5 · DICHO"
    theme = {}
    intro_icon, outro_icon = '🧠', '🏆'
    bpm = 120
    hook = False                       # a one-question reel: no intro card, the title is the hook from frame 0
    outro_show = 3.5

    # --- a series fills these in
    def rounds(self, long=False):
        return []

    def paint(self, L):
        """RGB background with the card painted in (L.card), in the series' style"""
        return Image.new('RGB', (L.W, L.H), (240, 236, 228))

    def intro_lines(self, n):
        return [(f'{n} retos', 'big', 'ink'), ('Cuenta tus aciertos', 'mid', 'soft')]

    def outro_lines(self, n):
        return [('¿Cuántos acertaste?', 'big', 'ink'), (f'Comenta tu puntuación: __ / {n}', 'mid', 'accent'),
                (f'Más retos en {BRAND}', 'small', 'soft')]

    # --- machinery
    def __init__(self, kind='v', long=False):
        self.long = long
        self.th = dict(THEME, **self.theme)
        qs = self.rounds(long)
        self.n_q = sum(1 for r in qs if r.kind == 'q')
        self.L = Layout(kind, tall=any(r.tall for r in qs))
        intro = [] if self.hook else [Card(self.intro_icon, self.intro_lines(self.n_q), show=2.0)]
        seq = intro + qs + [Card(self.outro_icon, self.outro_lines(self.n_q), show=self.outro_show)]
        self.segs, t, k = [], 0.0, 0
        for r in seq:
            if r.kind == 'q':
                k += 1
                seg = SimpleNamespace(r=r, t0=t, t_think=t + r.lead, t_rev=t + r.lead + r.think, k=k)
                seg.t1 = seg.t_rev + r.show + OUT
            else:
                seg = SimpleNamespace(r=r, t0=t, t_think=None, t_rev=None, k=0, t1=t + r.show)
            self.segs.append(seg)
            t = seg.t1
        self.total = t
        L = self.L
        for seg in self.segs:
            seg.r.build(self, L.cw, L.ch)
            seg.pill = None
            if seg.r.kind == 'q':
                if self.n_q == 1:
                    txt = seg.r.category or self.label
                else:
                    txt = f'{self.label} {seg.k}/{self.n_q}' + (f' · {seg.r.category}' if seg.r.category else '')
                seg.pill = self.pill_img(txt) if txt else None
        self.bg = self.background()
        self.titles = self.title_imgs()
        self.base = self.bg.copy()
        for im, (cy, _) in zip(self.titles, L.title):
            E.paste_centered(self.base, im, L.W / 2, cy)
        self.brand = text_layer(f'Juega en {BRAND}', 32 if L.v else 28, self.th['brand'], 'bold')
        E.paste_centered(self.base, self.brand, L.W / 2, L.brand_y)
        E.paste_centered(self.bg, self.brand, L.W / 2, L.brand_y)
        self.track = rrect_img(L.timer_w, 30 if L.v else 26, 15 if L.v else 13, self.th['track'])
        self.badges = {}

    def background(self):
        os.makedirs(CACHE, exist_ok=True)
        p = os.path.join(CACHE, f'{self.name}_{self.L.kind}{"_t" if self.L.card[1] in (490, 218) else ""}.png')
        if os.path.exists(p):
            return Image.open(p).convert('RGB')
        t0 = time.time()
        im = self.paint(self.L).convert('RGB')
        im.save(p)
        print(f'[{self.name}] background painted in {time.time() - t0:.1f}s', flush=True)
        return im

    def title_imgs(self):
        th, L = self.th, self.L
        out = []
        for i, (txt, (cy, size)) in enumerate(zip(self.title, L.title)):
            kw = dict(fill=th['title'] if i == 0 else th['title2'], weight='black')
            if th['title_stroke']:
                kw.update(stroke=th['title_stroke_w'], stroke_fill=th['title_stroke'])
            out.append(E.fit_text(txt, L.W - 120, size, **kw))
        return out

    def pill_img(self, txt):
        v = self.L.v
        t = tight(text_layer(txt, 34 if v else 30, self.th['pill_ink'], 'black'))
        h = 64 if v else 54
        im = rrect_img(t.width + 2 * (30 if v else 26), h, h / 2, self.th['pill_fill'])
        comp(im, t, (im.width - t.width) / 2, (h - t.height) / 2)
        return im

    def badge(self, n, hot):
        key = (n, hot)
        if key not in self.badges:
            r = 42 if self.L.v else 36
            b = circle_img(r, self.th['bar_hot'] if hot else self.th['badge'])
            t = tight(text_layer(str(n), int(r * 1.05), self.th['badge_ink'], 'black'))
            comp(b, t, r - t.width / 2, r - t.height / 2)
            self.badges[key] = b
        return self.badges[key]

    def draw_timer(self, img, seg, t, alpha):
        L = self.L
        r = seg.r
        left = max(0.0, seg.t_rev - t)
        frac = left / r.think
        hot = left <= 3
        cx = L.W / 2 + 34
        x0 = cx - L.timer_w / 2
        y = L.timer_y
        E.paste_centered(img, with_alpha(self.track, 1), cx, y, alpha=alpha)
        fw = max(L.timer_w * frac, self.track.height)
        if frac > 0:
            bar = rrect_img(fw, self.track.height, self.track.height / 2, self.th['bar_hot'] if hot else self.th['bar'])
            img.paste(with_alpha(bar, alpha), (int(x0), int(y - bar.height / 2)), with_alpha(bar, alpha))
        n = int(math.ceil(left - 1e-6))
        b = self.badge(n, hot)
        pulse = 1 + (0.12 * (1 - ((seg.t_rev - t) % 1.0)) if hot and left > 0 else 0)
        E.paste_centered(img, b, x0 - 54, y, scale=pulse, alpha=alpha)

    def frame(self, t):
        L = self.L
        if t < 0.9 and not self.hook:            # a hook reel shows its title from the very first frame
            img = self.bg.copy()
            for i, (im, (cy, _)) in enumerate(zip(self.titles, L.title)):
                k = (t - 0.04 - 0.16 * i) / 0.45
                if k > 0:
                    E.paste_centered(img, im, L.W / 2, cy, scale=back_out(k), alpha=clamp01(k * 3))
        else:
            img = self.base.copy()
        seg = next((g for g in self.segs if g.t0 <= t < g.t1), self.segs[-1])
        r = seg.r
        s = SimpleNamespace(t=t - seg.t0, rev=(t - seg.t_rev) if seg.t_rev is not None and t >= seg.t_rev else -1.0)
        exit_u = ease_inout(clamp01((t - (seg.t1 - OUT)) / OUT)) if seg is not self.segs[-1] else 0.0
        layer = Image.new('RGBA', (L.cw, L.ch), (0, 0, 0, 0))
        r.draw(layer, self, s)
        a = 1 - exit_u
        x0, y0 = L.card[:2]
        if a > 0.003:
            lay = with_alpha(layer, a)
            img.paste(lay, (x0, int(y0 - exit_u * 40)), lay)
        if seg.pill is not None:
            pa = clamp01(s.t / 0.3) * a
            E.paste_centered(img, seg.pill, L.W / 2, L.pill_y, alpha=pa)
        if r.kind == 'q':
            ta = clamp01((t - seg.t_think + 0.3) / 0.3) * (1 - clamp01((t - seg.t_rev - 0.1) / 0.35))
            if ta > 0.003:
                self.draw_timer(img, seg, t, ta)
        return img

    # --- sound
    def music(self, n):
        """the music bed under the whole video (n samples)"""
        return music_bed(n, self.bpm)

    def soundtrack(self, path, music=True):
        rng = np.random.default_rng(5)
        n = int(self.total * SR) + SR
        buf = np.zeros(n)
        pop = lambda f=620: _tone([f, f * 1.5, f * 2], 0.16, 0.002, 0.05, [1, 0.4, 0.2])
        for seg in self.segs:
            r = seg.r
            if r.kind == 'card':
                _place(buf, swoosh(rng), seg.t0, 0.5)
                _place(buf, pop(560), seg.t0 + 0.1, 0.3)
                continue
            _place(buf, pop(), seg.t0 + 0.1, 0.35)
            for i in range(int(r.think)):
                hot = i >= r.think - 3
                _place(buf, _tick(high=hot, rng=rng), seg.t_think + i, 0.55 if hot else 0.4)
            _place(buf, swoosh(rng), seg.t_rev - 0.12, 0.55)
            for j, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
                _place(buf, _tone([f, f * 2.01, f * 3.02], 1.4, 0.004, 0.5, [1, 0.3, 0.1]), seg.t_rev + 0.08 + j * 0.08, 0.26)
            for dt, kind in r.sfx():
                if kind == 'blip':
                    _place(buf, _tone([1318.5, 2637], 0.22, 0.003, 0.09, [1, 0.25]), seg.t_rev + dt, 0.22)
                elif kind == 'buzz':
                    _place(buf, _tone([155.6, 311.1, 466.2], 0.45, 0.01, 0.2, [1, 0.6, 0.3]), seg.t_rev + dt, 0.3)
                elif kind == 'whoosh':
                    _place(buf, swoosh(rng), seg.t_rev + dt, 0.45)
                else:
                    _place(buf, pop(700 + 60 * (dt % 3)), seg.t_rev + dt, 0.3)
        if music:
            buf += self.music(len(buf)) * 0.9
        buf = buf[:int(self.total * SR)]
        fade = int(0.8 * SR)
        buf[-fade:] *= np.linspace(1, 0, fade)
        buf = buf / (np.max(np.abs(buf)) + 1e-9) * 0.85
        write_wav(path, buf)

    # --- output
    def render(self, outdir=None, stills=None):
        t0 = time.time()
        outdir = outdir or os.path.join(E.HERE, 'videos')
        os.makedirs(outdir, exist_ok=True)
        tag = ('_largo' if self.long else '') + ('_16x9' if not self.L.v else '')
        base = os.path.join(outdir, self.name + tag)
        if stills:
            for t in stills:
                self.frame(t).save(f'{base}_t{t:05.2f}.png')
            print(f'[{self.name}] stills in {time.time() - t0:.1f}s  (total {self.total:.1f}s)')
            return
        wav = base + '.wav'
        self.soundtrack(wav)
        w = E.Writer(base + '.mp4', wav, size=(self.L.W, self.L.H))
        first = next(g for g in self.segs if g.r.kind == 'q')
        cover_t = first.t_think + 2.0
        for i in range(int(round(self.total * FPS))):
            t = i / FPS
            im = self.frame(t)
            w.write(im)
            if abs(t - cover_t) < 0.5 / FPS: im.save(base + '_portada.jpg', quality=90)
        w.close()
        os.remove(wav)
        print(f'[{self.name}] {self.total:.1f}s video in {time.time() - t0:.1f}s -> {base}.mp4', flush=True)


# ================================================================ audio helpers
def swoosh(rng, dur=0.42):
    m = int(dur * SR)
    noise = np.convolve(rng.normal(0, 1, m), np.ones(36) / 36, 'same')
    return noise * np.sin(np.linspace(0, np.pi, m)) ** 2 * 0.9


def pluck(f, dur=0.6, decay=0.22):
    return _tone([f, f * 2, f * 3, f * 4], dur, 0.003, decay, [1, 0.35, 0.12, 0.05])


def music_bed(n, bpm=120, shift=0):
    """a light, original loop: plucked arpeggios over a soft bass, C - G - Am - F, with a shaker on the offbeats
    (shift: semitones up, for a new key in each part of a long video)"""
    rng = np.random.default_rng(11)
    out = np.zeros(n)
    beat = 60 / bpm
    bar = 4 * beat
    k_ = 2 ** (shift / 12)
    chords = [tuple(f * k_ for f in c) for c in ((261.63, 329.63, 392.00, 523.25), (246.94, 293.66, 392.00, 493.88),
                                                 (220.00, 261.63, 329.63, 440.00), (220.00, 261.63, 349.23, 440.00))]
    bass = [f * k_ for f in (65.41, 49.00, 55.00, 43.65)]
    patt = [0, 1, 2, 3, 2, 1, 2, 1]
    shaker = np.convolve(rng.normal(0, 1, int(0.05 * SR)), [1, -1], 'same') * np.exp(-np.arange(int(0.05 * SR)) / (0.012 * SR))
    k = 0
    while k * bar < n / SR:
        c, b = chords[k % 4], bass[k % 4]
        t0 = k * bar
        for j, idx in enumerate(patt):
            _place(out, pluck(c[idx]), t0 + j * beat / 2, 0.075 if j % 2 == 0 else 0.055)
        for j in (0, 2):
            _place(out, _tone([b * 2, b * 4, b * 6], 0.9, 0.01, 0.35, [1, 0.3, 0.1]), t0 + j * beat, 0.2)
        for j in range(4):
            _place(out, shaker, t0 + j * beat + beat / 2, 0.035)
        k += 1
    fade = int(1.5 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    return out


def write_wav(path, buf):
    pcm = (np.clip(buf, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main(cls):
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    kind = opt('--layout', 'v')
    q = cls(kind, long='--long' in a)
    stills = [float(x) for x in opt('--stills').split(',')] if '--stills' in a else None
    if '--times' in a:
        for g in q.segs:
            print(f'{g.t0:6.1f}  {type(g.r).__name__:14s} think@{g.t_think} rev@{g.t_rev}  end {g.t1:.1f}')
        return
    q.render(opt('--out'), stills)
