"""q01 -- ADIVINA EL DICHO CON EMOJIS: popular sayings written in emojis. Background: Editorial (risograph print:
spot inks on cream stock, halftone shading, a wobbly hand-drawn ink line).
  short (reel):   5 sayings, ~55 s          python3 q01_dichos.py
  long (YouTube): 20 sayings in 3 levels    python3 q01_dichos.py --layout h --long
The sayings can also come from a text file, one per line:  emojis | saying   (see dichos.txt)"""
import os

import numpy as np
from PIL import Image, ImageDraw

import quiz as Q

NAV, COR, YEL, TEA, PNK = '#26335c', '#ff6b57', '#ffc94a', '#2a9d8f', '#f2a3b3'

SHORT = [
    ('🦐 😴 🌊', 'Camarón que se duerme, se lo lleva la corriente'),
    ('🐶 🗣️ ❌ 🦷', 'Perro que ladra no muerde'),
    ('👄 🔒 🚫 🪰', 'En boca cerrada no entran moscas'),
    ('🐴 🎁 🚫 👀 🦷', 'A caballo regalado no se le mira el diente'),
    ('✋🐦 > 💯🐦💨', 'Más vale pájaro en mano que cien volando'),
]
LONG = [
    ('NIVEL 1', 'Fácil'),
    ('🍞 😋', 'Pan comido'),
    ('⏳ = 🪙', 'El tiempo es oro'),
    ('🌧️ 😀', 'Al mal tiempo, buena cara'),
    ('🐑 ❤️ 🐑', 'Cada oveja con su pareja'),
    ('🪵 ➡️ 🔥', 'Echar leña al fuego'),
    ('🎭 🤥', 'Las apariencias engañan'),
    ('NIVEL 2', 'Medio'),
] + SHORT[:3] + [
    ('👀 🚫 ❤️ 🚫', 'Ojos que no ven, corazón que no siente'),
    ('⏰ 🌅 🙏', 'Al que madruga, Dios lo ayuda'),
    ('😭 🍼', 'El que no llora, no mama'),
    ('🐒 👗 = 🐒', 'Aunque la mona se vista de seda, mona se queda'),
    ('NIVEL 3', 'Difícil'),
] + SHORT[3:] + [
    ('🏞️ 🔊 🪨', 'Cuando el río suena, piedras trae'),
    ('💬 ➡️ 🛠️ = 📏📏📏', 'Del dicho al hecho hay mucho trecho'),
    ('💧 🚫 🥤 🏃', 'Agua que no has de beber, déjala correr'),
    ('🌳 ↪️', 'Árbol que nace torcido, jamás su tronco endereza'),
    ('🐦 🐦 🎯 1', 'Matar dos pájaros de un tiro'),
]


def load(path):
    """emojis | saying, one per line ('#' comments, blank lines and 'NIVEL n | name' banners allowed)"""
    out = []
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#') or '|' not in line: continue
        a, b = (x.strip() for x in line.split('|', 1))
        out.append((a, b))
    return out


class Dichos(Q.Quiz):
    name = 'q01_dichos_emoji'
    title = ('ADIVINA EL DICHO', 'CON EMOJIS')
    label = 'DICHO'
    theme = dict(title=NAV, title2=COR, ink=NAV, soft='#5e6788', accent=COR, marker=(255, 201, 74, 200),
                 pill_fill=TEA, pill_ink='#fffaf0', bar=COR, badge=NAV, track=(38, 51, 92, 40), brand=NAV)
    source = os.environ.get('DICHOS_FILE')

    def rounds(self, long=False):
        items = load(self.source) if self.source else (LONG if long else SHORT)
        out = []
        for a, b in items:
            if a.startswith('NIVEL'):
                out.append(Q.Card('🎯', [(a, 'huge', 'accent'), (b, 'mid', 'ink')], show=2.0))
            else:
                out.append(Q.EmojiRound(a, b, category='', think=7 if long else 6, show=4.0 if long else 3.5))
        return out

    def intro_lines(self, n):
        return [(f'{n} dichos', 'big', 'ink'), ('¿Cuántos adivinas?', 'mid', 'accent')]

    def paint(self, L):
        from editorial import Editorial
        W, H = L.W, L.H
        x0, y0, x1, y1 = L.card
        e = Editorial(W, H, seed=21, stock='#f4eee3', misreg=2.5)
        v = L.v
        # the sun, top right, shaded with coral halftone
        sx, sy, sr = (968, 132, 190) if v else (1790, 120, 170)
        sun = e.circle(sx, sy, sr)
        e.fill(sun, YEL)
        e.halftone(sun * np.clip((e.XX - sx + e.YY - sy) / (sr * 1.4), 0, 1), COR, cell=11, angle=0.6, amount=0.6)
        # a pink arch on the left, behind the card
        if v:
            arch = np.maximum(e.rrect(-60, 1180, 250, 1920, 20) * (e.YY > 1180), e.circle(95, 1180, 155))
        else:
            arch = np.maximum(e.rrect(40, 560, 330, 1080, 20) * (e.YY > 560), e.circle(185, 560, 145))
        e.fill(arch, PNK)
        # teal ground (reels: under the caption; wide: bottom-right corner only)
        if v:
            gnd = e.poly([(0, 1720), (1080, 1690), (1080, 1920), (0, 1920)])
            e.fill(gnd, TEA)
            e.halftone(gnd * np.clip((e.YY - 1700) / 200, 0, 1), NAV, cell=10, angle=0.3, amount=0.5)
        else:
            gnd = e.blob(1890, 1100, 330, 230, rough=0.06)
            e.fill(gnd, TEA)
            e.halftone(gnd * np.clip((e.XX - 1600) / 300, 0, 1), NAV, cell=10, angle=0.3, amount=0.5)
        # the card's printed shadow block
        blk = e.rrect(x0 + 20, y0 + 24, x1 + 20, y1 + 24, L.radius)
        e.fill(blk, TEA)
        e.halftone(blk, NAV, cell=9, angle=0.8, amount=0.35)
        # sparkles and a dashed flight path
        if v:
            e.stars([(120, 150, 16), (640, 120, 12), (60, 440, 11), (1030, 455, 12), (1015, 1560, 13),
                     (300, 1640, 10)], NAV, 3)
            e.dashes([(140, 1610), (420, 1560), (700, 1610), (900, 1560)], NAV, 3)
        else:
            e.stars([(120, 90, 14), (1460, 60, 11), (90, 380, 12), (1800, 420, 13), (1720, 700, 10),
                     (210, 960, 11)], NAV, 3)
            e.dashes([(1690, 330), (1780, 420), (1760, 560), (1850, 640)], NAV, 3)
        img = e.composite().convert('RGBA')
        # the card: paper laid over the print, ink outline
        card = Image.new('L', (W, H), 0)
        ImageDraw.Draw(card).rounded_rectangle((x0, y0, x1, y1), L.radius, fill=255)
        rng = np.random.default_rng(3)
        paper = np.ones((H, W, 3), np.float32) * np.array([255, 251, 242], np.float32)
        paper *= (0.985 + 0.015 * rng.random((H, W)))[..., None]
        img.paste(Image.fromarray(paper.astype(np.uint8)), (0, 0), card)
        ol = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
        ImageDraw.Draw(ol).rounded_rectangle((x0 * 2, y0 * 2, x1 * 2, y1 * 2), L.radius * 2, outline=Q.rgba(NAV), width=10)
        ol = ol.resize((W, H), Image.LANCZOS)
        img.alpha_composite(ol)
        return img.convert('RGB')


if __name__ == '__main__':
    Q.main(Dichos)
