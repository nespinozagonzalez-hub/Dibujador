"""y01 -- ADIVINA EL DICHO CON EMOJIS, the long class game for YouTube and the classroom projector (16:9, ~9 min).
Same look as the dichos reels (Editorial: risograph print, see q01_dichos.py), played as a team game:

  a how-to-play card, then 36 sayings in four levels that are worth 1, 2, 3 and 5 points;
  under the emojis a blank for every letter (how many words, how long each one) and, half-way through the
  countdown, the first word writes itself in as a hint;
  at the reveal the saying, what it means, and a "+N" sticker with the points to add up;
  a "write down your points" card after each level and the team result at the end.

    python3 y01_dichos_clase.py                     # -> videos/y01_dichos_clase_16x9.mp4 (+ _portada.jpg)
    python3 y01_dichos_clase.py --stills 5,30,60    # check a few frames
    python3 y01_dichos_clase.py --times             # the timeline (chapters for the YouTube description)
    python3 y01_dichos_clase.py --thumb             # the YouTube thumbnail, 1280x720
Change a saying, its emojis or its meaning in LEVELS below and render again.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import engine as E
import quiz as Q
from quiz import back_out, clamp01, comp, comp_c, ease_out, rrect_img, circle_img, text_layer, tight
import q01_dichos as D

# (emojis, saying, what it means)
LEVELS = [
    dict(name='NIVEL 1', sub='Fácil', pts=1, think=7, icon='🌱', items=[
        ('🍞 😋', 'Pan comido', 'Algo muy fácil de hacer.'),
        ('🐶 ⚔️ 🐱', 'Llevarse como perro y gato', 'Pelear o discutir todo el tiempo.'),
        ('🐭 📚', 'Ser un ratón de biblioteca', 'Alguien a quien le encanta leer y estudiar.'),
        ('🔨 🧊', 'Romper el hielo', 'Hacer algo para empezar a conversar con confianza.'),
        ('😢 🐊', 'Lágrimas de cocodrilo', 'Un llanto falso, para dar pena.'),
        ('😴 = 🪵', 'Dormir como un tronco', 'Dormir profundamente, sin despertar.'),
        ('🧠 = 🐠', 'Tener memoria de pez', 'Olvidar las cosas muy rápido.'),
        ('😳 = 🍅', 'Ponerse rojo como un tomate', 'Sentir mucha vergüenza.'),
        ('🧑 ☁️ ☁️', 'Estar en las nubes', 'Estar distraído, pensando en otra cosa.'),
        ('😎 = 🐟 💧', 'Estar como pez en el agua', 'Sentirse cómodo y a gusto.'),
    ]),
    dict(name='NIVEL 2', sub='Medio', pts=2, think=8, icon='🔥', items=[
        ('🦐 😴 🌊', 'Camarón que se duerme, se lo lleva la corriente', 'Si te descuidas, pierdes la oportunidad.'),
        ('🐶 🗣️ ❌ 🦷', 'Perro que ladra no muerde', 'Quien amenaza mucho, rara vez cumple.'),
        ('👄 🔒 🚫 🪰', 'En boca cerrada no entran moscas', 'A veces es mejor quedarse callado.'),
        ('🚫 ✨ = 🪙', 'No todo lo que brilla es oro', 'Lo que se ve bien no siempre es bueno.'),
        ('🔍 🪡 🌾', 'Buscar una aguja en un pajar', 'Buscar algo casi imposible de encontrar.'),
        ('🏠 ➡️ 🪟', 'Tirar la casa por la ventana', 'Gastar mucho, sin medida, en una celebración.'),
        ('💸 = 👁️ 🙂', 'Costar un ojo de la cara', 'Ser carísimo.'),
        ('🔊🔊 🤏 🌰', 'Mucho ruido y pocas nueces', 'Mucho alboroto, pero poco resultado.'),
        ('🐱 ↔️ 🐇', 'Dar gato por liebre', 'Engañar dando algo peor de lo prometido.'),
        ('🗡️ 🧍 🧱', 'Estar entre la espada y la pared', 'Tener que elegir entre dos opciones difíciles.'),
    ]),
    dict(name='NIVEL 3', sub='Difícil', pts=3, think=9, icon='🧠', items=[
        ('🐴 🎁 🚫 👀 🦷', 'A caballo regalado no se le mira el diente', 'Un regalo se agradece, sin ponerle peros.'),
        ('✋🐦 > 💯🐦💨', 'Más vale pájaro en mano que cien volando', 'Mejor algo seguro que mucho por conseguir.'),
        ('🏞️ 🔊 🪨', 'Cuando el río suena, piedras trae', 'Si todos hablan de algo, por algo será.'),
        ('🏠 ⚒️ ➡️ 🔪 🪵', 'En casa de herrero, cuchillo de palo', 'Falta justo lo que uno sabe hacer o vende.'),
        ('🔍 5️⃣ 🐾 🐱', 'Buscarle la quinta pata al gato', 'Complicar algo que es simple.'),
        ('🧍 > 🧍 👹', 'Más vale solo que mal acompañado', 'Mejor estar solo que con quien te hace mal.'),
        ('👨 🪵 = 👦 🪵', 'De tal palo, tal astilla', 'Los hijos se parecen a sus padres.'),
        ('🐸 + 💇', 'Cuando las ranas críen pelo', 'Algo que nunca va a pasar.'),
        ('👕👖 ➡️ ☀️', 'Sacar los trapitos al sol', 'Contar en público los errores de alguien.'),
        ('🔥 👁️ 📖', 'Quemarse las pestañas', 'Estudiar muchísimo, hasta tarde.'),
    ]),
    dict(name='RONDA FINAL', sub='Experto', pts=5, think=10, icon='🏆', items=[
        ('🌱 💨 ➡️ ⛈️', 'Quien siembra vientos, recoge tempestades', 'Quien causa problemas, recibe problemas mayores.'),
        ('🙏 🍐 🌳', 'Pedirle peras al olmo', 'Esperar algo de quien no lo puede dar.'),
        ('🚫 ⏰⏰⏰ ➡️ 🌅 ⏩', 'No por mucho madrugar amanece más temprano', 'Apurarse no hace que las cosas lleguen antes.'),
        ('🤗🤗🤗 ➡️ 🤏', 'Quien mucho abarca, poco aprieta', 'Quien hace demasiado a la vez, hace todo a medias.'),
        ('🧠👍 = 🤏 💬', 'A buen entendedor, pocas palabras', 'Quien entiende rápido no necesita explicaciones.'),
        ('🦜👴 🚫 🗣️', 'Loro viejo no aprende a hablar', 'Cuesta cambiar costumbres de toda la vida.'),
    ]),
]
SHOW = 5.5                     # seconds the answer and its meaning stay
LOUD = -15.0                   # LUFS of the final mix
N_ITEMS = sum(len(lv['items']) for lv in LEVELS)
MAX_POINTS = sum(lv['pts'] * len(lv['items']) for lv in LEVELS)
RULES = [('👥', 'Formen equipos (o jueguen solos)'),
         ('🤫', 'Miren los emojis y piensen en silencio'),
         ('💡', 'A mitad de tiempo aparece la primera palabra'),
         ('✅', 'Con la respuesta, sumen sus puntos')]


def pts_word(n):
    return f'{n} punto' + ('s' if n != 1 else '')


# ================================================================ rounds
class ClassRound(Q.EmojiRound):
    """an EmojiRound for the class game: letter blanks with the first word as a hint half-way through the
    countdown, the meaning under the answer and a "+N" points sticker at the reveal"""

    def __init__(self, tokens, answer, meaning, pts, tag, think, show=SHOW):
        super().__init__(tokens, answer, category=tag, hint=False, think=think, show=show)
        self.meaning, self.pts = meaning, pts
        self.hint_at = self.lead + think // 2            # on a countdown tick

    def build(self, Q_, w, h):
        super().build(Q_, w, h)
        th = Q_.th
        # --- one blank per letter, words apart; two lines when it does not fit
        words = [''.join(ch for ch in wd if ch.isalnum()) for wd in self.answer.split()]
        words = [x for x in words if x]
        P, DW, WG = 36, 26, 34                           # letter pitch, dash width, gap between words
        ww = [len(x) * P - (P - DW) for x in words]
        maxw = w - 170
        lines = [list(range(len(words)))]
        if sum(ww) + WG * (len(words) - 1) > maxw:
            best = None
            for k in range(1, len(words)):
                a = sum(ww[:k]) + WG * (k - 1)
                b = sum(ww[k:]) + WG * (len(words) - k - 1)
                if best is None or max(a, b) < best[0]: best = (max(a, b), k)
            k = best[1]
            lines = [list(range(k)), list(range(k, len(words)))]
        row = 74
        top = self.hint_y - 6
        f = E.font(48, 'black')
        asc, _ = f.getmetrics()
        self.blank_img = Image.new('RGBA', (w, row * len(lines) + 20), (0, 0, 0, 0))
        self.blank_top = top
        dash = rrect_img(DW, 6, 3, th['soft'])
        self.first = None
        for li, idx in enumerate(lines):
            lw = sum(ww[i] for i in idx) + WG * (len(idx) - 1)
            x = (w - lw) / 2
            dy = 52 + li * row                           # the dashes' y inside blank_img
            for i in idx:
                for j, ch in enumerate(words[i]):
                    cx = x + j * P + DW / 2
                    comp(self.blank_img, dash, cx - DW / 2, dy)
                if i == 0:
                    im = text_layer(words[0], 48, th['accent'], 'black')
                    base = top + dy - 8                      # the word's baseline, layer pixels
                    self.first = (im, x + ww[0] / 2, base - (8 + asc) + im.height / 2)
                x += ww[i] + WG
        # --- the answer in balanced lines, breaking after a comma when it can
        sa = int(round(self.ans_step / 1.3))
        if len(self.ans) > 1:
            wd = self.answer.split()
            fa = E.font(sa, 'black')
            best = None
            n = len(self.ans)
            cuts = [(c,) for c in range(1, len(wd))] if n == 2 else \
                   [(c1, c2) for c1 in range(1, len(wd)) for c2 in range(c1 + 1, len(wd))]
            for c in cuts:
                parts = [' '.join(wd[a:b]) for a, b in zip((0,) + c, c + (len(wd),))]
                widths = [fa.getlength(x) for x in parts]
                if max(widths) > w - 130: continue
                cost = max(widths) - 90 * sum(wd[k - 1].endswith(',') for k in c)
                if best is None or cost < best[0]: best = (cost, parts)
            if best:
                self.ans = [text_layer(l, sa, th['ink'], 'black') for l in best[1]]
                self.marks = [rrect_img(im.width - 4, sa * 0.62, sa * 0.16, th['marker']) for im in self.ans]
        # --- the meaning under the answer, and the whole answer block centred in the space below the emojis
        lab = tight(text_layer('SIGNIFICA', 24, th['pill_ink'], 'black'))
        tag = rrect_img(lab.width + 28, lab.height + 16, (lab.height + 16) / 2, th['pill_fill'])
        comp(tag, lab, 14, 8)
        mlines, msz = Q.wrap_fit(self.meaning, 40, w - 260, 2, 'bold', 30)
        mims = [text_layer(l, msz, th['soft'], 'bold') for l in mlines]
        mh = tag.height + 10 + sum(im.height * 0.82 for im in mims)
        size = max(im.height for im, _, _ in self.items)
        block = self.items[-1][2] - self.items[0][2] + size * 1.2
        top_after = self.y_a + block * self.s_a / 2
        ans_h = self.ans_step * len(self.ans)
        gap = 22
        y0 = top_after + (h - 16 - top_after - (ans_h + gap + mh)) / 2
        self.ans_y = [y0 + self.ans_step * (j + 0.5) for j in range(len(self.ans))]
        y = y0 + ans_h + gap
        self.tag, self.tag_y = tag, y + tag.height / 2
        y += tag.height + 10
        self.mean = []
        for im in mims:
            self.mean.append((im, y + im.height * 0.41))
            y += im.height * 0.82
        # --- the points sticker
        r = 58
        st = circle_img(r, th['accent'])
        t = tight(text_layer(f'+{self.pts}', 56, '#ffffff', 'black'))
        comp(st, t, r - t.width / 2, r - t.height / 2 - 6)
        u = tight(text_layer('PUNTO' if self.pts == 1 else 'PUNTOS', 16, '#ffffff', 'black'))
        comp(st, u, r - u.width / 2, r + 26)
        self.sticker = st

    def draw(self, layer, Q_, s):
        super().draw(layer, Q_, s)
        w = layer.width
        rv = s.rev
        out = 1 - clamp01(rv / 0.25) if rv > 0 else 1.0
        a = clamp01((s.t - 0.7) / 0.3) * out
        if a > 0.003:
            comp(layer, self.blank_img, 0, self.blank_top, a)
            k = (s.t - self.hint_at) / 0.45
            if k > 0 and self.first:
                im, x, y = self.first
                cut = im.crop((0, 0, max(1, int(im.width * ease_out(k))), im.height))
                comp(layer, cut, x - im.width / 2, y - im.height / 2, out)
        if rv > 0:
            k = (rv - 0.85) / 0.4
            if k > 0:
                comp_c(layer, self.tag, w / 2, self.tag_y, clamp01(k * 3), back_out(min(k, 1.0)))
            for j, (im, y) in enumerate(self.mean):
                u = ease_out((rv - 1.0 - 0.12 * j) / 0.4)
                if u > 0: comp_c(layer, im, w / 2, y + (1 - u) * 16, u)
            k = (rv - 0.55) / 0.4
            if k > 0:
                comp_c(layer, self.sticker, w - 96, 96, clamp01(k * 3), back_out(min(k, 1.0)))

    def sfx(self):
        return [(self.hint_at - self.lead - self.think, 'blip'), (0.55, 'pop')]


class RulesCard(Q.Card):
    """how to play: a title, four rows (an emoji and a line), and what each level is worth"""

    def __init__(self, show=10.0):
        super().__init__(None, [], show)

    def build(self, Q_, w, h):
        th = Q_.th
        self.title = text_layer('CÓMO JUGAR', 72, th['accent'], 'black')
        self.rows = [(E.emoji(ic, 70), text_layer(tx, 46, th['ink'], 'bold')) for ic, tx in RULES]
        self.icon_w = max(ic.width for ic, _ in self.rows)
        bw = max(self.icon_w + 30 + tx.width for ic, tx in self.rows)
        self.row_x = (w - bw) / 2
        self.row_y = [196 + 94 * i for i in range(len(self.rows))]
        foot = '  ·  '.join(f'{"Final" if lv["name"] == "RONDA FINAL" else lv["name"].title()} = {pts_word(lv["pts"])}'
                            for lv in LEVELS)
        self.foot = E.fit_text(foot, w - 120, 34, fill=th['soft'], weight='bold')

    def draw(self, layer, Q_, s):
        w = layer.width
        k = (s.t - 0.05) / 0.45
        if k > 0: comp_c(layer, self.title, w / 2, 84, clamp01(k * 3), back_out(min(k, 1.0)))
        for i, ((ic, tx), y) in enumerate(zip(self.rows, self.row_y)):
            u = ease_out((s.t - 0.6 - 0.9 * i) / 0.4)
            if u <= 0: continue
            x = self.row_x - (1 - u) * 60
            comp(layer, ic, x + (self.icon_w - ic.width) / 2, y - ic.height / 2, u)
            comp(layer, tx, x + self.icon_w + 30, y - tx.height / 2, u)
        u = ease_out((s.t - 4.6) / 0.5)
        if u > 0: comp_c(layer, self.foot, w / 2, 590 + (1 - u) * 20, u)


# ================================================================ the video
class DichosClase(D.Dichos):
    name = 'y01_dichos_clase'
    title = ('ADIVINA EL DICHO CON EMOJIS', f'JUEGO PARA LA CLASE · {N_ITEMS} DICHOS · {len(LEVELS)} NIVELES')
    source = None
    intro_icon, outro_icon = '🧠', '🏆'
    outro_show = 7.0

    def rounds(self, long=False):
        out = [RulesCard(10.0)]
        k = 0
        for n, lv in enumerate(LEVELS):
            out.append(Q.Card(lv['icon'], [(lv['name'], 'huge', 'accent'),
                                           (f'{lv["sub"]} · cada dicho vale {pts_word(lv["pts"])}', 'mid', 'ink')],
                              show=3.0))
            for e, a, m in lv['items']:
                k += 1
                out.append(ClassRound(e, a, m, lv['pts'], lv['name'] if n < 3 else 'FINAL', lv['think']))
            if n < len(LEVELS) - 1:
                out.append(Q.Card('📝', [(f'¡Fin del {lv["name"].lower()}!', 'big', 'ink'),
                                         ('Anoten sus puntos', 'mid', 'accent'),
                                         ('Pausa el video si necesitan más tiempo', 'small', 'soft')], show=4.0))
        return out

    def intro_lines(self, n):
        return [(f'{n} dichos · {len(LEVELS)} niveles', 'big', 'ink'), ('¿Qué equipo gana?', 'mid', 'accent')]

    def outro_lines(self, n):
        return [('¿Qué equipo ganó?', 'big', 'ink'), (f'Puntaje máximo: {MAX_POINTS} · comenta el tuyo', 'mid', 'accent'),
                (f'Más juegos para la clase en {Q.BRAND}', 'small', 'soft')]

    def music(self, n):
        """the bed moves up a step at each level (C, D, E, F), crossfading at the level cards"""
        starts = [g.t0 for g in self.segs if g.r.kind == 'card' and g.r.lines and g.r.lines[0][1] == 'huge']
        bounds = [0.0] + starts[1:] + [n / E.SR]
        out = np.zeros(n)
        xf = int(1.0 * E.SR)
        for i, shift in enumerate((0, 2, 4, 5)[:len(bounds) - 1]):
            a, b = int(bounds[i] * E.SR), min(n, int(bounds[i + 1] * E.SR) + xf)
            seg = Q.music_bed(b - a, self.bpm, shift)
            if b < n: seg[-xf:] *= np.linspace(1, 0, xf)
            out[a:b] += seg
        return out

    def soundtrack(self, path, music=True):
        """the quiz mix brought up to about -15 LUFS with a true-peak limiter (YouTube turns loud videos down to
        its level but never turns quiet ones up; the classroom projector also likes it loud)"""
        import wave
        import capsula as K
        super().soundtrack(path, music)
        with wave.open(path) as f:
            x = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(np.float64) / 32767

        def limit(y, n=20 * E.SR, pad=int(0.05 * E.SR)):     # in 20 s pieces (the limiter works on whole FFTs)
            out = np.empty_like(y)
            for a in range(0, len(y), n):
                b = min(len(y), a + n)
                lo, hi = max(0, a - pad), min(len(y), b + pad)
                out[a:b] = K.soft_limit(y[lo:hi], ceiling=0.78)[a - lo:a - lo + b - a]   # AAC adds ~1 dB
            return out
        g = 10 ** ((LOUD - K.lufs(x)) / 20)
        y = limit(x * g)
        g *= 10 ** ((LOUD - K.lufs(y)) / 20)                    # the limiter takes a little level: measure again
        Q.write_wav(path, limit(x * g))

    def chapters(self):
        """(seconds, name) for the YouTube description"""
        ch = [(0.0, 'Cómo jugar')]
        for g in self.segs:
            r = g.r
            if r.kind == 'card' and r.lines and r.lines[0][1] == 'huge':
                lv = next(lv for lv in LEVELS if lv['name'] == r.lines[0][0])
                nm = 'Ronda final' if lv['name'] == 'RONDA FINAL' else f'{lv["name"].title()}'
                ch.append((g.t0, f'{nm} · {lv["sub"].lower()} ({pts_word(lv["pts"])} por dicho)'))
        ch.append((self.segs[-1].t0, 'Resultados: ¿qué equipo ganó?'))
        return ch

    def thumbnail(self, path):
        """1280x720: the print background, three big emojis on the card, the question and the count"""
        W, H = 1280, 720
        bg = self.bg.resize((W, H), Image.LANCZOS).convert('RGBA')
        th = self.th
        im = bg.copy()
        k = W / 1920
        x0, y0, x1, y1 = [v * k for v in self.L.card]
        emo = [E.emoji(e, 190) for e in ('🦐', '😴', '🌊')]
        tw = sum(e.width for e in emo) + 40 * 2
        x = (W - tw) / 2
        for e in emo:
            im.alpha_composite(e, (int(x), int(y0 + 40)))
            x += e.width + 40
        t1 = E.fit_text('¿QUÉ DICHO ES?', int((x1 - x0) - 60), 118, fill=th['ink'], weight='black')
        im.alpha_composite(t1, (int((W - t1.width) / 2), int(y0 + 250)))
        # a coral sticker with the count, over the card's corner
        r = 118
        st = circle_img(r, th['accent'])
        a = tight(text_layer(str(N_ITEMS), 112, '#ffffff', 'black'))
        b = tight(text_layer('DICHOS', 34, '#ffffff', 'black'))
        comp(st, a, r - a.width / 2, r - a.height / 2 - 20)
        comp(st, b, r - b.width / 2, r + 44)
        st = st.rotate(-10, Image.BICUBIC, expand=True)
        sh = Image.new('RGBA', st.size, (0, 0, 0, 0))
        sh.putalpha(st.getchannel('A').filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.35)))
        cx, cy = x1 - 20, y0 + 30
        im.alpha_composite(sh, (int(cx - st.width / 2 + 8), int(cy - st.height / 2 + 10)))
        im.alpha_composite(st, (int(cx - st.width / 2), int(cy - st.height / 2)))
        # the strip below: a game for the class
        lab = text_layer('JUEGO PARA LA CLASE', 50, '#fffaf0', 'black')
        pill = rrect_img(lab.width + 60, lab.height + 14, (lab.height + 14) / 2, th['pill_fill'])
        comp(pill, lab, 30, 7)
        im.alpha_composite(pill, (int((W - pill.width) / 2), int(y1 - pill.height / 2 + 8)))
        im.convert('RGB').save(path, quality=92)
        print(path)


def main():
    a = sys.argv[1:]
    q = DichosClase('h')
    if '--times' in a:
        print(f'total {q.total:.1f}s = {int(q.total // 60)}:{int(q.total % 60):02d}')
        for t, nm in q.chapters():
            print(f'{int(t // 60)}:{int(t % 60):02d} {nm}')
        return
    if '--thumb' in a:
        q.thumbnail(os.path.join(E.HERE, 'videos', q.name + '_16x9_miniatura.jpg'))
        return
    stills = [float(x) for x in a[a.index('--stills') + 1].split(',')] if '--stills' in a else None
    q.render(None, stills)
    if not stills:
        q.thumbnail(os.path.join(E.HERE, 'videos', q.name + '_16x9_miniatura.jpg'))


if __name__ == '__main__':
    main()
