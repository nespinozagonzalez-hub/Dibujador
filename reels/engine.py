"""engine — vertical "find the odd one" reels (1080x1920, 30 fps, MP4 with sound effects).

A puzzle supplies the art (a background painted with one of the drawing styles in ../lib and the cells:
sprites painted on sticker.Art sheets, or stage snapshots of a style canvas); the engine supplies the
reel around it: the two-line title, the A..I / 1..10 coordinates, the countdown, "¡TIEMPO!", the reveal
(everything else dims, a ring pulses round the answer, "¡Es la F7!"), the closing card and the audio.

One render writes two videos:
    <name>_solucion.mp4   play -> time's up -> reveal -> closing card     (class, or a second post)
    <name>_reto.mp4       play -> time's up -> "comenta dónde está"       (the post that collects comments)
and a cover frame <name>_portada.jpg.

    from engine import Puzzle, Grid, run
    class Owls(Puzzle):
        title = ('¿QUÉ BÚHO', 'NO PARPADEA NUNCA?')
        ...
        def background(self): return PIL RGB image (W x H)
        def draw(self, img, t, rev): paint the cells for time t into img (PIL RGB, in place)
    run(Owls(), 'out/')
"""
import glob
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))

# handwriting for the styles that letter by hand (notebook, chalk ...): reels/fonts/Kalam-*.ttf if present
# (fetch it with get_fonts.sh; without it they fall back to the system sans)
for _style, _file in (('HAND', 'Kalam-Regular.ttf'), ('HAND_BOLD', 'Kalam-Bold.ttf')):
    _p = os.path.join(HERE, 'fonts', _file)
    if os.path.exists(_p) and not os.environ.get('INKPAINT_FONT_' + _style):
        os.environ['INKPAINT_FONT_' + _style] = _p

W, H, FPS = 1080, 1920, 30
BRAND = os.environ.get('REELS_BRAND', 'GamiAula')
SR = 44100                                       # audio sample rate


# ================================================================ timeline
class Timing:
    """seconds. intro: title and cells pop in; play: the countdown; up: '¡TIEMPO!'; reveal: the answer;
    outro: closing card (solution video) / comment card (challenge video)"""
    def __init__(self, intro=1.6, play=10.0, up=1.1, reveal=4.6, outro=2.2):
        self.intro, self.play, self.up, self.reveal, self.outro = intro, play, up, reveal, outro
        self.t_play = intro
        self.t_up = intro + play
        self.t_rev = self.t_up + up
        self.t_out = self.t_rev + reveal
        self.total = self.t_out + outro           # solution video
        self.total_reto = self.t_rev + outro      # challenge video: no reveal


# ================================================================ easing
def clamp01(x):
    return max(0.0, min(1.0, x))


def ease_out(u):
    u = clamp01(u)
    return 1 - (1 - u) ** 3


def ease_inout(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


def back_out(u, k=1.9):
    """overshoots a little, then settles at 1"""
    u = clamp01(u)
    return 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ================================================================ fonts
_FONT_GLOBS = {
    'black': ['/usr/share/fonts/**/InterDisplay-Black.otf', '/usr/share/fonts/**/Inter-Black.otf',
              '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf', '/Library/Fonts/Arial Black.ttf',
              '/usr/share/fonts/**/DejaVuSans-Bold.ttf', 'C:/Windows/Fonts/ariblk.ttf'],
    'bold': ['/usr/share/fonts/**/InterDisplay-Bold.otf', '/usr/share/fonts/**/Inter-Bold.otf',
             '/System/Library/Fonts/HelveticaNeue.ttc', '/usr/share/fonts/**/DejaVuSans-Bold.ttf',
             'C:/Windows/Fonts/arialbd.ttf'],
    'semi': ['/usr/share/fonts/**/InterDisplay-SemiBold.otf', '/usr/share/fonts/**/Inter-SemiBold.otf',
             '/System/Library/Fonts/HelveticaNeue.ttc', '/usr/share/fonts/**/DejaVuSans.ttf',
             'C:/Windows/Fonts/arial.ttf'],
    'emoji': ['/usr/share/fonts/**/NotoColorEmoji.ttf', '/System/Library/Fonts/Apple Color Emoji.ttc'],
}
_font_cache = {}


def font_path(weight='black'):
    env = os.environ.get('REELS_FONT_' + weight.upper())
    if env and os.path.exists(env): return env
    for pat in _FONT_GLOBS[weight]:
        fs = glob.glob(pat, recursive=True)
        if fs: return fs[0]
    return None


def font(size, weight='black'):
    key = (int(size), weight)
    if key not in _font_cache:
        p = font_path(weight)
        _font_cache[key] = ImageFont.truetype(p, int(size)) if p else ImageFont.load_default()
    return _font_cache[key]


def emoji(ch, size):
    """a colour emoji as an RGBA image `size` px tall (Noto ships one bitmap size, 109 px), or None"""
    p = font_path('emoji')
    if not p: return None
    try:
        f = ImageFont.truetype(p, 109)
        im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, anchor='mm', embedded_color=True)
        bb = im.getbbox()
        if not bb: return None
        im = im.crop(bb)
        return im.resize((max(1, round(im.width * size / im.height)), size), Image.LANCZOS)
    except Exception:
        return None


def text_layer(s, size, fill, weight='black', stroke=0, stroke_fill=(20, 16, 40), glow=0, glow_fill=None,
               shadow=(0, 0), shadow_fill=(0, 0, 0, 140), tracking=0):
    """a line of text as a tight RGBA image: optional outline, soft glow and drop shadow"""
    f = font(size, weight)
    s = s.replace(' ', '\u2004') if size >= 80 else s      # big display lines: wider word gaps
    pad = stroke + glow * 3 + max(abs(shadow[0]), abs(shadow[1])) + 8
    if tracking:
        widths = [f.getlength(ch) for ch in s]
        tw = sum(widths) + tracking * (len(s) - 1)
    else:
        tw = f.getlength(s)
    asc, desc = f.getmetrics()
    w, h = int(tw + 2 * pad), int(asc + desc + 2 * pad)

    def draw_text(d, xy, colour, sw=0, sf=None):
        if tracking:
            x = xy[0]
            for ch, cw in zip(s, widths):
                d.text((x, xy[1]), ch, font=f, fill=colour, stroke_width=sw, stroke_fill=sf)
                x += cw + tracking
        else:
            d.text(xy, s, font=f, fill=colour, stroke_width=sw, stroke_fill=sf)

    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if glow:
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        draw_text(ImageDraw.Draw(g), (pad, pad), glow_fill or fill, stroke + glow // 2, glow_fill or fill)
        g = g.filter(ImageFilter.GaussianBlur(glow))
        out = Image.alpha_composite(out, g)
    if shadow != (0, 0):
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        draw_text(ImageDraw.Draw(sh), (pad + shadow[0], pad + shadow[1]), shadow_fill, stroke, shadow_fill)
        sh = sh.filter(ImageFilter.GaussianBlur(2))
        out = Image.alpha_composite(out, sh)
    fg = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw_text(ImageDraw.Draw(fg), (pad, pad), fill, stroke, stroke_fill)
    return Image.alpha_composite(out, fg)


def fit_text(s, max_w, size, **kw):
    """text_layer shrunk until it fits max_w"""
    while True:
        im = text_layer(s, size, **kw)
        if im.width <= max_w or size < 30: return im
        size = int(size * 0.94)


def paste_centered(img, layer, cx, cy, scale=1.0, alpha=1.0):
    if layer is None or scale <= 0.01 or alpha <= 0.003: return
    if abs(scale - 1) > 1e-3:
        layer = layer.resize((max(1, round(layer.width * scale)), max(1, round(layer.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        a = layer.getchannel('A').point(lambda v: int(v * alpha))
        layer = layer.copy(); layer.putalpha(a)
    img.paste(layer, (int(round(cx - layer.width / 2)), int(round(cy - layer.height / 2))), layer)


# ================================================================ sprites
def art_rgba(art, crop=False):
    """sticker.Art sheet (premultiplied float rgb + alpha) -> PIL RGBA"""
    a = np.clip(art.a, 0, 1)
    rgb = np.clip(art.rgb / np.maximum(a, 1e-4)[..., None], 0, 1)
    arr = np.dstack([rgb * 255, a * 255]).astype(np.uint8)
    im = Image.fromarray(arr, 'RGBA')
    return im.crop(im.getbbox()) if crop else im


def put(img, sprite, x, y, sx=1.0, sy=None, alpha=1.0, anchor='center', rot=0.0):
    """paste an RGBA sprite at (x, y): anchor 'center' or 'bottom' (feet stay on y while squashing)"""
    sy = sx if sy is None else sy
    if sx <= 0.02 or sy <= 0.02 or alpha <= 0.003: return
    sp = sprite
    if abs(sx - 1) > 1e-3 or abs(sy - 1) > 1e-3:
        sp = sp.resize((max(1, round(sp.width * sx)), max(1, round(sp.height * sy))), Image.BICUBIC)
    if rot:
        sp = sp.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = np.asarray(sp.getchannel('A'), np.float32) * alpha
        sp = sp.copy(); sp.putalpha(Image.fromarray(a.astype(np.uint8)))
    ox = x - sp.width / 2
    oy = y - sp.height if anchor == 'bottom' else y - sp.height / 2
    img.paste(sp, (int(round(ox)), int(round(oy))), sp)


def soft_ellipse(rx, ry, colour=(0, 0, 0), alpha=0.35, blur_px=None):
    """soft contact shadow / glow as an RGBA sprite"""
    b = blur_px if blur_px is not None else max(2, ry * 0.5)
    pad = int(b * 3) + 2
    w, h = int(rx * 2 + pad * 2), int(ry * 2 + pad * 2)
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).ellipse((pad, pad, pad + rx * 2, pad + ry * 2), fill=int(255 * alpha))
    m = m.filter(ImageFilter.GaussianBlur(b))
    out = Image.new('RGBA', (w, h), tuple(colour) + (0,))
    out.putalpha(m)
    return out


def add_light(arr, sprite_arr, x, y, gain=1.0):
    """additive glow: arr (H, W, 3 float32 0..1) += sprite_arr (h, w, 3 float32) centred at (x, y)"""
    h, w = sprite_arr.shape[:2]
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    gx0, gy0, gx1, gy1 = max(0, x0), max(0, y0), min(arr.shape[1], x0 + w), min(arr.shape[0], y0 + h)
    if gx0 >= gx1 or gy0 >= gy1: return
    arr[gy0:gy1, gx0:gx1] += sprite_arr[gy0 - y0:gy1 - y0, gx0 - x0:gx1 - x0] * gain


# ================================================================ schedules
def events(rng, t0, t1, every=(1.6, 3.6), first=(0.0, 1.6), min_count=2):
    """random event start times in [t0, t1): gaps drawn from `every`, first one after `first`.
    Guarantees at least min_count events, so every non-answer cell visibly does its thing during the countdown."""
    while True:
        out, t = [], t0 + rng.uniform(*first)
        while t < t1:
            out.append(t)
            t += rng.uniform(*every)
        if len(out) >= min_count: return out


def pulse(t, starts, dur):
    """0..1 progress of the event running at time t (or None)"""
    for s in starts:
        if s <= t < s + dur: return (t - s) / dur
    return None


# ================================================================ grid
LETTERS = 'ABCDEFGHIJKL'


class Grid:
    """cols x rows cells inside the safe area of a reel (Instagram's buttons sit on the right edge, the
    caption on the bottom ~330 px)"""
    def __init__(self, cols, rows, x0=122, x1=958, y0=560, y1=1380):
        self.cols, self.rows = cols, rows
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.cw = (x1 - x0) / cols
        self.ch = (y1 - y0) / rows

    def centre(self, c, r):
        return self.x0 + (c + 0.5) * self.cw, self.y0 + (r + 0.5) * self.ch

    def box(self, c, r, pad=0):
        return (self.x0 + c * self.cw - pad, self.y0 + r * self.ch - pad,
                self.x0 + (c + 1) * self.cw + pad, self.y0 + (r + 1) * self.ch + pad)

    @staticmethod
    def name(c, r):
        return f'{LETTERS[c]}{r + 1}'

    def cells(self):
        for r in range(self.rows):
            for c in range(self.cols):
                yield c, r


# ================================================================ puzzle base
class Puzzle:
    """subclass and fill in. Colours are hex strings."""
    name = 'reto'
    title = ('¿QUÉ RANA', 'NO SALTA NUNCA?')
    cols, rows = 9, 10
    answer = (0, 0)                   # (col, row), 0-based
    seed = 1
    grid_box = (122, 958, 560, 1380)  # x0, x1, y0, y1
    title_fill = '#ffffff'
    accent = '#ffd23f'                # second title line, timer, ring
    ink = '#141028'                   # text outlines
    label_fill = '#c9cbe8'            # A..I / 1..10
    label_stroke = None               # outline of the labels (None: ink)
    cta = 'Comenta dónde está'
    explain = None                    # one line under "¡Es la F7!", e.g. '7 × 8 = 56'
    dim = (8, 8, 20)                  # colour of the reveal dimming
    ring = True                       # draw the engine's ring round the answer (off when the style marks it)
    timing = None

    def setup(self):
        """build sprites and schedules (called once, after grid and rng exist)"""

    def background(self):
        raise NotImplementedError

    def draw(self, img, t, rev):
        """paint every cell at time t into img (PIL RGB). rev: 0..1 how far the reveal has come"""
        raise NotImplementedError

    def overlay(self, img, t, rev):
        """optional: paint on top of the dimming (style-specific answer marks)"""

    # ---- helpers for subclasses
    def pop(self, t, c, r, start=0.35, spread=0.9, dur=0.45):
        """0..1(+overshoot) scale of cell (c, r) during the intro: cells pop in along the diagonal"""
        k = (c / max(1, self.cols - 1) + r / max(1, self.rows - 1)) / 2
        return back_out((t - start - k * spread) / dur)

    @property
    def answer_name(self):
        return Grid.name(*self.answer)


# ================================================================ reel
class Reel:
    def __init__(self, pz):
        self.pz = pz
        pz.timing = pz.timing or Timing()
        self.T = pz.timing
        x0, x1, y0, y1 = pz.grid_box
        pz.grid = self.grid = Grid(pz.cols, pz.rows, x0, x1, y0, y1)
        pz.rng = np.random.default_rng(pz.seed)
        pz.setup()
        self.bg = pz.background().convert('RGB')
        assert self.bg.size == (W, H), self.bg.size
        self._layers()

    # ---- static text layers
    def _layers(self):
        pz, g = self.pz, self.grid
        ink = hexrgb(pz.ink)
        self.t1 = fit_text(pz.title[0], 980, 112, fill=hexrgb(pz.title_fill), stroke=7, stroke_fill=ink,
                           glow=10, glow_fill=ink + (200,), shadow=(0, 6))
        self.t2 = fit_text(pz.title[1], 1000, 112, fill=hexrgb(pz.accent), stroke=7, stroke_fill=ink,
                           glow=14, glow_fill=hexrgb(pz.accent) + (110,), shadow=(0, 6))
        lab = hexrgb(pz.label_fill)
        ls = hexrgb(pz.label_stroke) if pz.label_stroke else ink
        self.col_labels = [text_layer(LETTERS[c], 40, lab, 'bold', stroke=3, stroke_fill=ls) for c in range(g.cols)]
        self.row_labels = [text_layer(str(r + 1), 40, lab, 'bold', stroke=3, stroke_fill=ls) for r in range(g.rows)]
        self.cta = fit_text(pz.cta, 820, 62, fill=(255, 255, 255), stroke=5, stroke_fill=ink, shadow=(0, 4))
        self.point = emoji('👇', 64)
        self.brand = text_layer(f'Juega en {BRAND}', 36, (255, 255, 255), 'bold', stroke=3, stroke_fill=ink)
        self.up = text_layer('¡TIEMPO!', 150, hexrgb(pz.accent), stroke=9, stroke_fill=ink, glow=16,
                             glow_fill=ink + (220,), shadow=(0, 8))
        self.found = fit_text(f'¡Es la {pz.answer_name}!', 900, 120, fill=hexrgb(pz.accent), stroke=8, stroke_fill=ink,
                              glow=14, glow_fill=ink + (220,), shadow=(0, 7))
        self.explain = (fit_text(pz.explain, 900, 58, fill=(255, 255, 255), stroke=5, stroke_fill=ink, shadow=(0, 4))
                        if pz.explain else None)
        self.outro1 = fit_text('¿Acertaste?', 900, 96, fill=(255, 255, 255), stroke=7, stroke_fill=ink, shadow=(0, 6))
        self.outro2 = fit_text(f'Más retos en {BRAND}', 900, 64, fill=hexrgb(pz.accent), stroke=5, stroke_fill=ink,
                               shadow=(0, 5))
        self.reto1 = fit_text('¿La encontraste?', 900, 92, fill=(255, 255, 255), stroke=7, stroke_fill=ink, shadow=(0, 6))
        self.reto2 = fit_text('Escribe la casilla en los comentarios', 920, 50, fill=hexrgb(pz.accent), stroke=5,
                              stroke_fill=ink, shadow=(0, 4))

    # ---- one frame
    def frame(self, t, mode='sol'):
        pz, g, T = self.pz, self.grid, self.T
        img = self.bg.copy()
        reto = mode == 'reto'
        rev = 0.0 if reto else ease_inout((t - T.t_rev) / 0.6)
        pz.draw(img, t, rev)
        # coordinates
        la = ease_out((t - 0.25) / 0.5)
        for c in range(g.cols):
            x, _ = g.centre(c, 0)
            paste_centered(img, self.col_labels[c], x, g.y0 - 34, alpha=la)
        for r in range(g.rows):
            _, y = g.centre(0, r)
            paste_centered(img, self.row_labels[r], g.x0 - 44, y, alpha=la)
        # reveal: dim everything but the answer, ring, label
        if rev > 0:
            self._dim(img, rev, t)
            pz.overlay(img, t, rev)
        # title
        s1 = back_out(t / 0.5); s2 = back_out((t - 0.18) / 0.5)
        paste_centered(img, self.t1, W / 2, 300, scale=s1)
        paste_centered(img, self.t2, W / 2, 420, scale=s2)
        # bottom block
        yb = g.y1 + 70
        if t < T.t_up + 0.3:
            a = ease_out((t - T.t_play + 0.4) / 0.4) * (1 - ease_out((t - T.t_up) / 0.3))
            self._cta(img, yb, a, t)
            self._timer(img, yb + 86, t, a)
        if T.t_up <= t < T.t_rev + 0.25 or (reto and t >= T.t_up):
            u = (t - T.t_up) / 0.35
            fade = 1.0 if reto else 1 - ease_out((t - T.t_rev) / 0.25)
            if not reto or t < T.t_rev + 0.25:
                paste_centered(img, self.up, W / 2, yb + 40, scale=back_out(u, 2.6) if u < 1 else 1.0, alpha=fade)
        if reto and t >= T.t_rev:
            u = (t - T.t_rev) / 0.4
            paste_centered(img, self.reto1, W / 2, yb + 30, scale=back_out(u), alpha=ease_out(u))
            paste_centered(img, self.reto2, W / 2, yb + 120, alpha=ease_out((t - T.t_rev - 0.2) / 0.4))
            if self.point:
                paste_centered(img, self.point, W / 2, yb + 200 + 10 * np.sin(t * 7), alpha=ease_out((t - T.t_rev - 0.3) / 0.4))
        if not reto and t >= T.t_rev:
            out = ease_out((t - T.t_out) / 0.4)
            u = (t - T.t_rev - 0.25) / 0.45
            paste_centered(img, self.found, W / 2, yb + 34, scale=back_out(u), alpha=ease_out(u) * (1 - out))
            if self.explain:
                paste_centered(img, self.explain, W / 2, yb + 128, alpha=ease_out((t - T.t_rev - 0.7) / 0.4) * (1 - out))
            if t >= T.t_out:
                u = (t - T.t_out) / 0.45
                paste_centered(img, self.outro1, W / 2, yb + 30, scale=back_out(u), alpha=ease_out(u))
                paste_centered(img, self.outro2, W / 2, yb + 120, alpha=ease_out((t - T.t_out - 0.2) / 0.4))
        # brand (only while the countdown runs: the closing cards name it themselves)
        paste_centered(img, self.brand, W / 2, yb + 150, alpha=ease_out((t - 0.6) / 0.5) * 0.92 * (1 - ease_out((t - T.t_up) / 0.3)))
        return img

    def _cta(self, img, y, a, t):
        if a <= 0: return
        if self.point:
            wx = self.cta.width + self.point.width + 16
            x0 = W / 2 - wx / 2
            paste_centered(img, self.cta, x0 + self.cta.width / 2, y, alpha=a)
            paste_centered(img, self.point, x0 + self.cta.width + 16 + self.point.width / 2, y + 4 + 6 * np.sin(t * 6), alpha=a)
        else:
            paste_centered(img, self.cta, W / 2, y, alpha=a)

    def _timer(self, img, y, t, a):
        """a draining bar with the seconds left in a badge"""
        if a <= 0: return
        T, pz = self.T, self.pz
        left = clamp01((T.t_up - t) / T.play)
        secs = int(np.ceil(max(0.0, T.t_up - t))) if t >= T.t_play else int(T.play)
        acc = hexrgb(pz.accent)
        hurry = secs <= 3 and t >= T.t_play
        col = (255, 92, 92) if hurry else acc
        ink = hexrgb(pz.ink)
        bw, bh = 640, 30
        layer = Image.new('RGBA', (bw + 140, 120), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        ox, oy = 110, 45
        d.rounded_rectangle((ox - 4, oy - 4, ox + bw + 4, oy + bh + 4), radius=19, fill=ink + (235,))
        d.rounded_rectangle((ox, oy, ox + bw, oy + bh), radius=15, fill=(255, 255, 255, 60))
        if left > 0.005:
            d.rounded_rectangle((ox, oy, ox + max(bh, bw * left), oy + bh), radius=15, fill=col + (255,))
        # badge
        beat = 1 + (0.12 * max(0.0, 1 - ((t - T.t_play) % 1.0) / 0.25) if hurry else 0)
        r = 46 * beat
        cx, cy = 58, oy + bh / 2
        d.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=ink + (255,))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
        d.text((cx, cy + 2), str(secs), font=font(int(52 * beat)), fill=ink + (255,), anchor='mm')
        paste_centered(img, layer, W / 2 - 30, y, alpha=a)

    def _dim(self, img, rev, t):
        pz, g = self.pz, self.grid
        x0, y0, x1, y1 = g.box(*pz.answer, pad=6)
        m = Image.new('L', (W, H), int(150 * rev))
        ImageDraw.Draw(m).rounded_rectangle((x0, y0, x1, y1), radius=22, fill=0)
        m = m.filter(ImageFilter.GaussianBlur(6))
        img.paste(Image.new('RGB', (W, H), pz.dim), (0, 0), m)
        if not pz.ring: return
        # ring
        cx, cy = g.centre(*pz.answer)
        k = 1 + 0.06 * np.sin((t - self.T.t_rev) * 6.0)
        rx, ry = g.cw * 0.62 * k * (2 - rev), g.ch * 0.62 * k * (2 - rev)
        rx, ry = max(rx, g.cw * 0.62), max(ry, g.ch * 0.62)
        ring = Image.new('RGBA', (int(rx * 2 + 60), int(ry * 2 + 60)), (0, 0, 0, 0))
        d = ImageDraw.Draw(ring)
        bx = (30, 30, 30 + rx * 2, 30 + ry * 2)
        d.ellipse(bx, outline=hexrgb(pz.ink) + (255,), width=16)
        d.ellipse((bx[0] + 4, bx[1] + 4, bx[2] - 4, bx[3] - 4), outline=hexrgb(pz.accent) + (255,), width=8)
        paste_centered(img, ring, cx, cy, alpha=rev)


# ================================================================ audio
def _env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)


def _tone(freqs, dur, attack=0.004, decay=0.25, amps=None):
    n = int(dur * SR)
    t = np.arange(n) / SR
    amps = amps or [1.0] * len(freqs)
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in zip(freqs, amps))
    return s * _env(n, attack, decay)


def _tick(high=False, rng=None):
    """a wood-block tick: a short pitched click plus a breath of noise"""
    rng = rng or np.random.default_rng(0)
    n = int(0.09 * SR)
    f = 1650 if high else 1180
    s = _tone([f, f * 2.76], 0.09, 0.001, 0.018, [1.0, 0.35])
    s = s + rng.normal(0, 1, n) * _env(n, 0.0005, 0.006) * 0.25
    return s * 0.55


def _place(buf, s, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(s))
    buf[i:j] += s[:j - i] * gain


def soundtrack(T, total, reveal, path, rng=None):
    """ticks through the countdown (faster and higher in the last three seconds), a buzzer at
    ¡TIEMPO!, a whoosh-and-chime at the reveal (solution video) and a pop on each card"""
    rng = rng or np.random.default_rng(3)
    n = int(total * SR) + SR // 2
    buf = np.zeros(n, np.float64)
    # intro pops
    for k, t in enumerate((0.0, 0.18)):
        _place(buf, _tone([520 + 160 * k, 1040 + 320 * k], 0.14, 0.002, 0.05), t, 0.28)
    # countdown
    for i in range(int(T.play)):
        t = T.t_play + i
        last = i >= T.play - 3
        _place(buf, _tick(high=last, rng=rng), t, 0.8 if last else 0.6)
        if last: _place(buf, _tick(high=True, rng=rng), t + 0.5, 0.45)
    # time's up: two short buzzy notes
    for k, f in enumerate((392, 311)):
        tt = T.t_up + k * 0.16
        s = _tone([f, f * 2, f * 3, f * 4], 0.32, 0.005, 0.16, [1, 0.5, 0.33, 0.2])
        _place(buf, np.tanh(s * 1.6) * 0.6, tt, 0.6)
    if reveal:
        # whoosh
        m = int(0.45 * SR)
        noise = rng.normal(0, 1, m)
        k = np.ones(40) / 40
        noise = np.convolve(noise, k, 'same')
        env = np.sin(np.linspace(0, np.pi, m)) ** 2
        _place(buf, noise * env * 0.6, T.t_rev - 0.1, 0.7)
        # chime (C major arpeggio, bell-ish partials)
        for j, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
            _place(buf, _tone([f, f * 2.01, f * 3.02], 1.6, 0.004, 0.55, [1, 0.32, 0.12]), T.t_rev + 0.25 + j * 0.09, 0.32)
        _place(buf, _tone([660, 990], 0.18, 0.002, 0.07), T.t_out, 0.25)
    else:
        _place(buf, _tone([600, 900], 0.18, 0.002, 0.07), T.t_rev, 0.25)
    buf = buf[:int(total * SR)]
    peak = np.max(np.abs(buf)) + 1e-9
    buf = buf / peak * 0.8
    pcm = (np.clip(buf, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ================================================================ writer
class Writer:
    def __init__(self, path, audio=None, crf=22, size=None, aac=()):
        w, h = size or (W, H)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}',
               '-r', str(FPS), '-i', '-']
        if audio: cmd += ['-i', audio]
        cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p',
                '-profile:v', 'high', '-movflags', '+faststart']
        if audio: cmd += ['-c:a', 'aac', '-b:a', '128k', *aac, '-shortest']
        cmd += [path]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def write(self, img):
        self.p.stdin.write(img.tobytes())

    def close(self):
        self.p.stdin.close()
        if self.p.wait() != 0: raise RuntimeError('ffmpeg failed')


def run(pz, outdir=None, only=None, frames=None):
    """render <name>_solucion.mp4, <name>_reto.mp4 and <name>_portada.jpg into outdir.
    frames: list of times -> just save PNG stills <name>_t<time>.png (for checking the look)"""
    import time
    t0 = time.time()
    outdir = outdir or os.path.join(HERE, 'videos')
    os.makedirs(outdir, exist_ok=True)
    reel = Reel(pz)
    T = reel.T
    base = os.path.join(outdir, pz.name)
    print(f'[{pz.name}] background + sprites ready in {time.time() - t0:.1f}s', flush=True)
    if frames:
        for t in frames:
            mode = 'reto' if t < 0 else 'sol'
            reel.frame(abs(t), mode).save(f'{base}_t{abs(t):05.2f}{"r" if t < 0 else ""}.png')
        print(f'[{pz.name}] stills in {time.time() - t0:.1f}s')
        return
    a_sol, a_reto = base + '_solucion.wav', base + '_reto.wav'
    soundtrack(T, T.total, True, a_sol)
    soundtrack(T, T.total_reto, False, a_reto)
    ws = Writer(base + '_solucion.mp4', a_sol) if only in (None, 'sol') else None
    wr = Writer(base + '_reto.mp4', a_reto) if only in (None, 'reto') else None
    n_sol, n_reto = int(round(T.total * FPS)), int(round(T.total_reto * FPS))
    n_shared = int(round(T.t_rev * FPS))
    cover_t = T.t_play + 2.2
    for i in range(max(n_sol, n_reto)):
        t = i / FPS
        if i < n_shared:
            im = reel.frame(t)
            if ws: ws.write(im)
            if wr: wr.write(im)
            if abs(t - cover_t) < 0.5 / FPS: im.save(base + '_portada.jpg', quality=90)
        else:
            if ws and i < n_sol: ws.write(reel.frame(t, 'sol'))
            if wr and i < n_reto: wr.write(reel.frame(t, 'reto'))
    for w_ in (ws, wr):
        if w_: w_.close()
    for a in (a_sol, a_reto):
        if os.path.exists(a): os.remove(a)
    print(f'[{pz.name}] done in {time.time() - t0:.1f}s -> {base}_solucion.mp4, {base}_reto.mp4', flush=True)


def main(pz):
    """command line for a puzzle script:  python3 rNN_x.py [--out DIR] [--stills t1,t2,...]"""
    args = sys.argv[1:]
    out = args[args.index('--out') + 1] if '--out' in args else None
    frames = None
    if '--stills' in args:
        frames = [float(x) for x in args[args.index('--stills') + 1].split(',')]
    run(pz, out, frames=frames)
