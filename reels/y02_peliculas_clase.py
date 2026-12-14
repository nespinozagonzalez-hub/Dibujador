"""y02 -- ADIVINA LA PELÍCULA SIN VOCALES, the long class game for YouTube and the classroom projector (16:9, ~10 min).
Same look as the no-vowels reels (Aurora: a mesh-gradient aurora and a frosted-glass card, see q02_sin_vocales.py),
played as a team game (the shared pieces are in clase.py):

  a how-to-play card, then 36 films in four levels that are worth 1, 2, 3 and 5 points;
  the title with every vowel taken out; half-way through the countdown a clue drops in;
  at the reveal the consonants slide apart, the vowels fall into place, the film's emojis pop in and a "+N"
  sticker shows the points to add up; a "write down your points" card after each level, the result at the end.

    python3 y02_peliculas_clase.py                    # -> videos/y02_peliculas_clase_16x9.mp4 (+ _portada, _miniatura)
    python3 y02_peliculas_clase.py --stills 5,30,60   # check a few frames
    python3 y02_peliculas_clase.py --times            # duration and chapters for the YouTube description
    python3 y02_peliculas_clase.py --thumb            # the YouTube thumbnail, 1280x720
Change a film, its clue or its emojis in LEVELS below and render again.
"""
from PIL import Image, ImageFilter

import engine as E
import quiz as Q
from quiz import back_out, clamp01, comp, comp_c, rrect_img, circle_img, text_layer, tight
import clase as C
import q02_sin_vocales as S

# (title as it is known in Latin America, clue, emojis shown at the reveal)
LEVELS = [
    dict(name='NIVEL 1', sub='Fácil', pts=1, think=8, icon='🍿', items=[
        ('FROZEN', 'Una reina que congela todo lo que toca', '❄️ 👸 ⛄'),
        ('SHREK', 'Un ogro verde y su amigo el burro', '🟢 👹 🫏'),
        ('CARS', 'Un auto de carreras rojo muy veloz', '🏎️ ⚡'),
        ('TOY STORY', 'Los juguetes cobran vida cuando nadie los ve', '🤠 🚀 🧸'),
        ('ENCANTO', 'Una familia con dones mágicos en Colombia', '🏠 ✨ 🦋'),
        ('MADAGASCAR', 'Cuatro animales escapan del zoológico', '🦁 🦓 🦒 🦛'),
        ('KUNG FU PANDA', 'Un oso que aprende artes marciales', '🐼 🥋'),
        ('RATATOUILLE', 'Una rata que sueña con cocinar en París', '🐀 👨‍🍳'),
        ('MINIONS', 'Pequeños ayudantes amarillos', '🍌 💛 👓'),
        ('ALADDÍN', 'Una lámpara maravillosa y un genio', '🧞 🪔'),
    ]),
    dict(name='NIVEL 2', sub='Medio', pts=2, think=9, icon='🎬', items=[
        ('EL REY LEÓN', 'Un cachorro que un día será rey', '🦁 👑'),
        ('BUSCANDO A NEMO', 'Un pez payaso perdido en el océano', '🐠 🔍 🌊'),
        ('LA SIRENITA', 'Una sirena que quiere vivir en tierra', '🧜‍♀️ 🐚'),
        ('COCO', 'Un niño músico en el Día de Muertos', '🎸 💀 🌼'),
        ('MOANA', 'Una joven navegante del Pacífico', '🌊 ⛵ 🐓'),
        ('ZOOTOPIA', 'Una coneja policía en una ciudad de animales', '🐰 👮 🦊'),
        ('MONSTERS INC', 'Monstruos que asustan a niños para hacer energía', '👹 🚪 😱'),
        ('LOS INCREÍBLES', 'Una familia de superhéroes', '🦸 🦸 💥'),
        ('LA ERA DE HIELO', 'Un mamut, un perezoso y un tigre dientes de sable', '🦣 🦥 🧊'),
        ('MI VILLANO FAVORITO', 'Un villano que adopta a tres niñas', '🦹 🍌 👧'),
    ]),
    dict(name='NIVEL 3', sub='Difícil', pts=3, think=10, icon='🎥', items=[
        ('HARRY POTTER', 'Un niño mago con anteojos y una cicatriz', '🧙 ⚡ 👓'),
        ('LA BELLA Y LA BESTIA', 'Una rosa encantada en un castillo', '🌹 🏰 📚'),
        ('EL LIBRO DE LA SELVA', 'Un niño criado por lobos', '👦 🐺 🐻 🐯'),
        ('BLANCANIEVES', 'Una princesa y siete enanitos', '🍎 👸 7️⃣'),
        ('PIRATAS DEL CARIBE', 'Un capitán pirata y un barco maldito', '🏴‍☠️ ⚓ 🦜'),
        ('UNA NOCHE EN EL MUSEO', 'Las exhibiciones cobran vida de noche', '🌙 🏛️ 🦖'),
        ('CÓMO ENTRENAR A TU DRAGÓN', 'Un joven vikingo se hace amigo de un dragón', '🐉 🧒 🛡️'),
        ('JURASSIC PARK', 'Un parque lleno de dinosaurios', '🦖 🦕 🏝️'),
        ('VOLVER AL FUTURO', 'Un auto que viaja en el tiempo', '🚗 ⚡ ⏰'),
        ('SPIDER-MAN', 'Un joven picado por una araña', '🕷️ 🕸️ 🏙️'),
    ]),
    dict(name='RONDA FINAL', sub='Experto', pts=5, think=12, icon='🏆', items=[
        ('HARRY POTTER Y LA PIEDRA FILOSOFAL', 'El primer año del niño mago en la escuela de magia', '🧙 ⚡ 🪨'),
        ('CHARLIE Y LA FÁBRICA DE CHOCOLATE', 'Un boleto dorado y un chocolatero excéntrico', '🎫 🍫 🏭'),
        ('LAS CRÓNICAS DE NARNIA', 'Un armario que lleva a un mundo mágico', '🦁 🚪 ❄️'),
        ('EL VIAJE DE CHIHIRO', 'Una niña atrapada en un mundo de espíritus', '👧 🐉 🛁'),
        ('ALICIA EN EL PAÍS DE LAS MARAVILLAS', 'Una niña cae por la madriguera de un conejo', '👧 🐇 🎩 ☕'),
        ('LA GUERRA DE LAS GALAXIAS', 'Espadas de luz en una galaxia muy lejana', '⚔️ 🌌 🤖'),
    ]),
]
SHOW = 5.0                     # seconds the title and its emojis stay
RULES = [('👥', 'Formen equipos (o jueguen solos)'),
         ('🔤', 'Lean las consonantes y piensen en la película'),
         ('💡', 'A mitad de tiempo aparece una pista'),
         ('✅', 'Con la respuesta, sumen sus puntos')]
N_ITEMS = sum(len(lv['items']) for lv in LEVELS)


class ClassNoVowelRound(Q.NoVowelRound):
    """a NoVowelRound for the class game: the clue drops in on a countdown tick and leaves at the reveal, where the
    film's emojis and a "+N" points sticker pop in"""

    def __init__(self, answer, hint, emojis, pts, tag, think, show=SHOW):
        super().__init__(answer, category=tag, think=think, show=show, hint=hint)
        self.emojis, self.pts = emojis.split(), pts
        self.hint_at = self.lead + think // 2

    def build(self, Q_, w, h):
        # lay the title out narrower than the card (the points sticker sits in its corner) and smaller until it
        # clears the clue below it, then centre it again
        cut = 240
        while True:
            super().build(Q_, w - cut, h)
            ys = [c[4] for c in self.chars]
            top, bot = min(ys) - 8, max(ys) + self.size * 1.22 - 8
            if (top >= 24 and bot <= self.hint_y - self.hint_img.height / 2 - 10) or cut >= 720: break
            cut += 120
        dx = cut / 2
        self.chars = [(c, v, cx + dx, fx + dx, y, g, a) for (c, v, cx, fx, y, g, a) in self.chars]
        self.clue, self.hint_img = self.hint_img, None        # drawn here, not by NoVowelRound
        self.emo = Q.row_image(self.emojis, 112, Q_.th['ink'])[0]
        self.sticker = C.sticker(self.pts, Q_.th)

    def draw(self, layer, Q_, s):
        super().draw(layer, Q_, s)
        w = layer.width
        rv = s.rev
        k = (s.t - self.hint_at) / 0.4
        out = 1 - clamp01(rv / 0.3) if rv > 0 else 1.0
        if k > 0 and out > 0:
            comp_c(layer, self.clue, w / 2, self.hint_y, clamp01(k * 2.5) * out, Q.lerp(0.7, 1, back_out(min(k, 1.0))))
        if rv > 0:
            k = (rv - 0.7) / 0.4
            if k > 0: comp_c(layer, self.emo, w / 2, self.hint_y, clamp01(k * 3), back_out(min(k, 1.0)))
            k = (rv - 0.55) / 0.4
            if k > 0: comp_c(layer, self.sticker, w - 96, 96, clamp01(k * 3), back_out(min(k, 1.0)))

    def sfx(self):
        return [(self.hint_at - self.lead - self.think, 'pop'), (0.55, 'pop'), (0.75, 'blip')]


class PeliculasClase(C.ClassGame, S.SinVocales):
    name = 'y02_peliculas_clase'
    title = ('ADIVINA LA PELÍCULA SIN VOCALES', f'JUEGO PARA LA CLASE · {N_ITEMS} PELÍCULAS · {len(LEVELS)} NIVELES')
    label = 'PELÍCULA'
    intro_icon, outro_icon = '🎬', '🏆'
    LEVELS, RULES, NOUN, ONE = LEVELS, RULES, 'películas', 'película'

    def make_round(self, lv, item, tag):
        a, hint, emo = item
        return ClassNoVowelRound(a, hint, emo, lv['pts'], tag, lv['think'])

    def thumbnail(self, path):
        """1280x720: the aurora and its glass card, a title without vowels in huge letters, the question, the count"""
        W, H = 1280, 720
        th = self.th
        im = self.bg.resize((W, H), Image.LANCZOS).convert('RGBA')
        k = W / 1920
        x0, y0, x1, y1 = [v * k for v in self.L.card]
        big = E.fit_text('FRZN', int(x1 - x0) - 120, 250, fill=th['ink'], weight='black')
        im.alpha_composite(big, (int((W - big.width) / 2), int(y0 + 10)))
        q = E.fit_text('¿QUÉ PELÍCULA ES?', int(x1 - x0) - 60, 100, fill=th['accent'], weight='black')
        im.alpha_composite(q, (int((W - q.width) / 2), int(y0 + 275)))
        r = 118
        st = circle_img(r, th['bar'])
        a = tight(text_layer(str(N_ITEMS), 112, '#ffffff', 'black'))
        b = tight(text_layer('PELÍCULAS', 28, '#ffffff', 'black'))
        comp(st, a, r - a.width / 2, r - a.height / 2 - 20)
        comp(st, b, r - b.width / 2, r + 44)
        st = st.rotate(-10, Image.BICUBIC, expand=True)
        sh = Image.new('RGBA', st.size, (0, 0, 0, 0))
        sh.putalpha(st.getchannel('A').filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.35)))
        cx, cy = x1 - 20, y0 + 30
        im.alpha_composite(sh, (int(cx - st.width / 2 + 8), int(cy - st.height / 2 + 10)))
        im.alpha_composite(st, (int(cx - st.width / 2), int(cy - st.height / 2)))
        lab = text_layer('JUEGO PARA LA CLASE', 50, '#ffffff', 'black')
        pill = rrect_img(lab.width + 60, lab.height + 14, (lab.height + 14) / 2, th['pill_fill'])
        comp(pill, lab, 30, 7)
        im.alpha_composite(pill, (int((W - pill.width) / 2), int(y1 - pill.height / 2 + 8)))
        im.convert('RGB').save(path, quality=92)
        print(path)


if __name__ == '__main__':
    C.game_main(PeliculasClase)
