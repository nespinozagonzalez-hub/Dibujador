"""ganchos.py -- the hook series: the hook is the title from the very first frame, then the countdown, the reveal and
a closing call to comment. The guessing reels play four or five rounds (about 50-60 s): their `round` returns a list
and `label` names the pill ("DICHO 2/5"); the others are a single challenge (15-30 s). g01 is already published:
leave it as it is. Each reel is a block of data
below: change the emojis, the words or the answers and render again (a saying becomes a film, a singer a footballer ...).

    python3 ganchos.py g01                 # one reel  -> videos/g01_dicho_emoji.mp4 (+ _portada.jpg)
    python3 ganchos.py all                 # the whole series
    python3 ganchos.py g05 --stills 2,9,16 # check a few frames
    python3 ganchos.py list                # what there is
  g08 (sigue el pulso) is a rhythm reel and lives in g08_pulso.py.

Backgrounds are painted with the drawing skill, a different style per reel (lib/*.py), cached in .cache/.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import engine as E
import hooks as H
import quiz as Q

BRAND = Q.BRAND


def outro(icon, line1, line2, line3=None):
    return (icon, [(line1, 'big', 'ink'), (line2, 'mid', 'accent'), (line3 or f'Más retos en {BRAND}', 'small', 'soft')])


# ================================================================ the series: one block per reel
REELS = {
    'g01': dict(                                    # five sayings, like the first dichos reel
        file='g01_dicho_emoji', style='editorial', hook=('¿QUÉ DICHO SE ESCONDE', 'EN ESTOS EMOJIS?'),
        label='DICHO',
        round=lambda: [Q.EmojiRound(e, a, category='', think=6, show=3.5) for e, a in [
            ('🦐 😴 🌊', 'Camarón que se duerme, se lo lleva la corriente'),
            ('👄 💀 🐟', 'Por la boca muere el pez'),
            ('👀 🚫 ❤️ 🚫', 'Ojos que no ven, corazón que no siente'),
            ('⏰ 🌅 🙏', 'Al que madruga, Dios lo ayuda'),
            ('🐒 👗 = 🐒', 'Aunque la mona se vista de seda, mona se queda')]],
        outro=outro('🏠', '¿Cuántos adivinaste? __ / 5', '¿Cómo los dicen en tu casa?')),
    'g01b': dict(                                   # the same reel with films instead of sayings
        file='g01b_pelicula_emoji', style='pastel_blue', hook=('¿QUÉ PELÍCULA SE ESCONDE', 'EN ESTOS EMOJIS?'),
        label='PELÍCULA',
        round=lambda: [Q.EmojiRound(e, a, category='', think=5, show=3.0) for e, a in [
            ('❄️ 👸 👸 ⛄', 'Frozen'),
            ('🦁 👑', 'El rey león'),
            ('🚢 🧊 💔', 'Titanic'),
            ('🧸 🤠 🚀', 'Toy Story'),
            ('🏠 🎈 🎈 👴', 'Up')]],
        outro=outro('🍿', '¿Cuántas adivinaste? __ / 5', 'Deja otra película en emojis')),
    'g02': dict(
        file='g02_pelicula_sin_vocales', style='aurora', hook=('¿RECONOCES ESTAS PELÍCULAS', 'CON PURAS CONSONANTES?'),
        label='PELÍCULA',
        round=lambda: [Q.NoVowelRound(a, '', think=6, show=3.5, hint=t) for a, t in [
            ('UNA NOCHE EN EL MUSEO', 'Las exhibiciones cobran vida'),
            ('HARRY POTTER', 'Un niño mago con gafas'),
            ('LA BELLA Y LA BESTIA', 'Una rosa encantada'),
            ('MI VILLANO FAVORITO', 'Unos ayudantes amarillos'),
            ('EL SEÑOR DE LOS ANILLOS', 'Un anillo que hay que destruir')]],
        outro=outro('🎬', '¿Cuántas adivinaste? __ / 5', 'Comenta cuántas sacaste sin pista')),
    'g03': dict(                                    # five famous people, three emoji clues each
        file='g03_quien_es', style='synthwave', hook=('¿CON CUÁNTOS EMOJIS', 'ADIVINAS AL PERSONAJE?'),
        label='¿QUIÉN ES?',
        round=lambda: [H.ClueRound(c, a, sub=sub, think=7.2, show=3.6) for c, a, sub in [
            (['🇨🇴', '🎤', '🐺'], 'Shakira', 'Cantante colombiana'),
            (['🇦🇷', '⚽', '🐐'], 'Lionel Messi', 'Futbolista argentino'),
            (['🇲🇽', '🎨', '🌺'], 'Frida Kahlo', 'Pintora mexicana'),
            (['🧑‍🔬', '👅', 'E=mc²'], 'Albert Einstein', 'Físico, el de la relatividad'),
            (['🇨🇱', '📝', '👩‍🏫'], 'Gabriela Mistral', 'Poeta y profesora chilena, Premio Nobel')]],
        outro=outro('🎤', '¿Cuántos adivinaste? __ / 5', '¿Con cuántas pistas? Comenta')),
    'g04': dict(                                    # four words in context, each one acted out at the reveal
        file='g04_palabra_justa', style='notebook', hook=('¿QUÉ SIGNIFICA', 'LA PALABRA DESTACADA?'),
        label='PALABRA',
        round=lambda: [
            H.SentenceRound('La sala estaba *abarrotada*.', ['Llena', 'Silenciosa', 'Desordenada'], 0,
                            prompt='Elige lo que significa', note='Abarrotada = llena a tope', think=7, show=5.5),
            H.SentenceRound('El gato entró *sigiloso*.', ['Muy rápido', 'Sin hacer ruido', 'Mojado'], 1,
                            prompt='Elige lo que significa', note='Sigiloso = sin hacer ruido', think=7, show=4.5,
                            pic='🐈 🤫'),
            H.SentenceRound('La sopa estaba *insípida*.', ['Muy salada', 'Muy caliente', 'Sin sabor'], 2,
                            prompt='Elige lo que significa', note='Insípida = sin sabor', think=7, show=4.5,
                            pic='🥣 😐'),
            H.SentenceRound('El arcoíris fue *efímero*.', ['Duró poco', 'Fue enorme', 'Tuvo muchos colores'], 0,
                            prompt='Elige lo que significa', note='Efímero = que dura poco', think=7, show=4.5,
                            pic='🌈 ⏱️')],
        outro=outro('📚', '¿Cuántas acertaste? __ / 4', 'Comenta una frase con una de ellas')),
    'g05': dict(
        file='g05_mercado', style='chalk', hook=('¿CUÁNTO VALE', 'EL JAMÓN?'),
        round=lambda: Q.EquationRound(
            [['🍞🍞', '=', '🪙🪙🪙🪙'], ['🍞🍐', '=', '🪙🪙🪙🪙🪙'], ['🍐🍖', '=', '🪙🪙🪙🪙'], ['🍖', '=', '?']], '🪙',
            [['🍞🍞', '=', '🪙🪙🪙🪙', '→', '🍞', '=', '🪙🪙'],
             ['🍞🍐', '=', '🪙🪙🪙🪙🪙', '→', '🍐', '=', '🪙🪙🪙'],
             ['🍐🍖', '=', '🪙🪙🪙🪙', '→', '🍖', '=', '🪙']],
            category='SIN NÚMEROS', think=12),
        outro=outro('🛒', '¿Cuánto te dio?', 'Comenta cuántas monedas')),
    'g06': dict(
        file='g06_robot_intruso', style='blueprint', hook=('UNO DE ESTOS ROBOTS', 'JAMÁS PRENDE SU LUZ'),
        round=lambda: H.BlinkGridRound(answer=(2, 2), think=12, show=7.0, category='¿EN QUÉ CASILLA ESTÁ?'),
        outro=outro('🤖', '¿Lo encontraste?', 'Comenta la casilla: letra y número')),
    'g07': dict(
        file='g07_que_desaparecio', style='watercolor', hook=('MIRA BIEN ESTA MOCHILA', 'ALGO VA A DESAPARECER'),
        round=lambda: H.MemoryRound(['🔑', '✏️', '📒', '🍎', '📏', '🧃'], 0, '¡Faltaba la llave!', bag='🎒',
                                    study=5.0, think=5, show=6.0, category='MEMORIA'),
        outro=outro('🎒', '¿Te diste cuenta?', 'Comenta qué faltaba sin mirar')),
    'g09': dict(
        file='g09_si_no_prohibidos', style='pop', hook=('RESPONDE SIN DECIR', '«SÍ» NI «NO»'),
        round=lambda: H.RapidRound(['¿Estás viendo este video?', '¿Te gusta ganar?', '¿Volverías a jugar?'],
                                   ['Lo estoy viendo ahora mismo', '¡Me encanta ganar!', '¡Por supuesto!'],
                                   per=2, show=5.5, category='3 PREGUNTAS · 2 SEGUNDOS'),
        outro=outro('🙊', '¿Se te escapó alguno?', 'Comenta tu mejor respuesta')),
    'g10': dict(                                    # four sea animals: the background is the octopus sun print
        file='g10_dos_verdades', style='cyanotype', hook=('¿CUÁL ES INVENTADA?', 'ANIMALES DEL MAR'),
        label='ANIMAL',
        round=lambda: [
            H.TruthsRound('🐙', [('❤️❤️❤️', 'Tiene tres corazones'), ('💙', 'Su sangre es azul'),
                                 ('🦴', 'Tiene huesos en los brazos')], 2,
                          note='El pulpo no tiene ni un hueso: por eso pasa por rendijas diminutas.',
                          category='PULPO', think=8, show=4.5),
            H.TruthsRound('🐢', [('🏠', 'Puede salir de su caparazón'), ('🏖️', 'Vuelve a la playa donde nació para poner sus huevos'),
                                 ('🎂', 'Puede vivir más de 50 años')], 0,
                          note='Su caparazón está unido a la columna: no puede salir de él.',
                          category='TORTUGA MARINA', think=8, show=4.5),
            H.TruthsRound('🐋', [('📏', 'Es el animal más grande que ha existido'), ('🦈', 'Come tiburones'),
                                 ('💨', 'Respira por un orificio en la cabeza')], 1,
                          note='Come kril, unos crustáceos diminutos: ¡toneladas al día!',
                          category='BALLENA AZUL', think=8, show=4.5),
            H.TruthsRound('🦈', [('🦷', 'Le salen dientes nuevos toda la vida'), ('✋', 'Su piel raspa como una lija'),
                                 ('🍼', 'Es un mamífero, como la ballena')], 2,
                          note='Es un pez: respira por branquias. La ballena sí es mamífero.',
                          category='TIBURÓN', think=8, show=4.5)],
        outro=outro('🐙', '¿Cuántas te engañaron? __ / 4', 'Comenta otro animal para la serie')),
}


# ================================================================ themes (colours for text, timer, options ...)
THEMES = {
    'editorial': dict(title='#26335c', title2='#ff6b57', ink='#26335c', soft='#5e6788', accent='#ff6b57',
                      marker=(255, 201, 74, 200), pill_fill='#2a9d8f', pill_ink='#fffaf0', bar='#ff6b57',
                      badge='#26335c', track=(38, 51, 92, 40), brand='#26335c'),
    'pastel_blue': dict(title='#1b1b1f', title2='#1f6fd6', ink='#1b1b1f', soft='#5d6472', accent='#1f6fd6',
                        marker=(255, 214, 92, 200), pill_fill='#1b1b1f', pill_ink='#ffffff', bar='#1f8ff0',
                        bar_hot='#f25c92', badge='#1b1b1f', track=(27, 27, 31, 30), brand='#1b1b1f'),
    'aurora': dict(title='#1d2250', title2='#6a3df0', ink='#1d2250', soft='#4d5385', accent='#ff3f86',
                   vowel='#ff3f86', pill_fill='#1d2250', pill_ink='#ffffff', bar='#6a3df0', bar_hot='#ff3f86',
                   badge='#1d2250', track=(29, 34, 80, 40), brand='#1d2250'),
    'synthwave': dict(title='#fff2fb', title_stroke='#2a0a44', title_stroke_w=3, title2='#3ff3ff', ink='#ffffff',
                      soft='#d9ccff', accent='#ff4fd8', marker=(255, 79, 216, 120), good='#57f2a5',
                      pill_fill='#ff4fd8', pill_ink='#ffffff', bar='#3ff3ff', bar_hot='#ff4f6d',
                      track=(255, 255, 255, 55), badge='#ffffff', badge_ink='#2a0a44', brand='#d9ccff',
                      option_fill='#2a1052', option_edge='#3ff3ff', option_ink='#ffffff'),
    'notebook': dict(title='#ffffff', title2='#ffe14d', ink='#26313c', soft='#5b6673', accent='#d6483e',
                     marker=(255, 230, 77, 170), good='#1fa866', pill_fill='#26313c', pill_ink='#ffffff',
                     bar='#ffe14d', bar_hot='#ff6b57', track=(255, 255, 255, 60), badge='#ffffff',
                     badge_ink='#26313c', brand='#e8edf1', option_fill='#ffffff', option_edge='#26313c',
                     option_badge='#d6483e', option_ink='#26313c', room_wall='#fff3d6', room_floor='#e9c99a',
                     room_seat='#3f8fb8', room_door='#d6483e'),
    'chalk': dict(title='#f4f1e6', title2='#ffd166', ink='#f4f1e6', soft='#cfe3d6', accent='#ffd166',
                  good='#ffd166', bad='#ff8a7a', pill_fill='#ffd166', pill_ink='#20352b', bar='#ffd166',
                  bar_hot='#ff8a7a', track=(255, 255, 255, 50), badge='#f4f1e6', badge_ink='#20352b',
                  brand='#cfe3d6'),
    'blueprint': dict(title='#f3f6ff', title2='#ffd84a', ink='#f3f6ff', soft='#c9d6ff', accent='#ffd84a',
                      good='#ffd84a', bad='#ff7b6b', pill_fill='#ffd84a', pill_ink='#173a8a', bar='#ffd84a',
                      bar_hot='#ff7b6b', badge='#f3f6ff', badge_ink='#173a8a', track=(243, 246, 255, 60),
                      brand='#f3f6ff'),
    'watercolor': dict(title='#2d3142', title2='#d9624a', ink='#2d3142', soft='#5c6178', accent='#d9624a',
                       good='#2a9d6f', pill_fill='#3d5a80', pill_ink='#ffffff', bar='#3d5a80', bar_hot='#d9624a',
                       badge='#2d3142', track=(45, 49, 66, 36), brand='#2d3142', mat='#fff6e3', cloth='#3d5a80',
                       cloth2='#ffffff'),
    'pop': dict(title='#1d1d1f', title2='#e63946', ink='#1d1d1f', soft='#4a4a55', accent='#e63946', bad='#e63946',
                good='#1fa866', pill_fill='#1d1d1f', pill_ink='#ffd23f', bar='#3a86ff', bar_hot='#e63946',
                badge='#1d1d1f', track=(29, 29, 31, 40), brand='#1d1d1f', option_fill='#ffffff',
                option_edge='#1d1d1f', option_ink='#1d1d1f'),
    'cyanotype': dict(title='#ffffff', title2='#bfe3ff', ink='#173a6b', soft='#45618c', accent='#1f5fbf',
                      good='#1fa866', bad='#d8483b', pill_fill='#ffffff', pill_ink='#173a6b', bar='#ffffff',
                      bar_hot='#ffcf5a', track=(255, 255, 255, 70), badge='#ffffff', badge_ink='#173a6b',
                      brand='#e3f1ff', option_fill='#ffffff', option_edge='#173a6b', option_badge='#1f5fbf',
                      option_ink='#173a6b'),
}


# ================================================================ painters (background + card, per style)
def paper_card(img, L, fill=(255, 251, 242), outline=None, width=10, shadow=None, grain=0.015, seed=3):
    """lay a paper card over the painted background (optionally with a soft shadow and an ink outline)"""
    W, H = img.size
    x0, y0, x1, y1 = L.card
    img = img.convert('RGBA')
    if shadow:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 22, x1 + 10, y1 + 22), L.radius, fill=shadow)
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    card = Image.new('L', (W, H), 0)
    ImageDraw.Draw(card).rounded_rectangle((x0, y0, x1, y1), L.radius, fill=255)
    rng = np.random.default_rng(seed)
    paper = np.ones((H, W, 3), np.float32) * np.array(fill[:3], np.float32)
    paper *= (1 - grain + grain * rng.random((H, W)))[..., None]
    img.paste(Image.fromarray(paper.astype(np.uint8)), (0, 0), card)
    if outline:
        ol = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
        ImageDraw.Draw(ol).rounded_rectangle((x0 * 2, y0 * 2, x1 * 2, y1 * 2), L.radius * 2, outline=Q.rgba(outline),
                                             width=width)
        img.alpha_composite(ol.resize((W, H), Image.LANCZOS))
    return img.convert('RGB')


def p_editorial(L, pal=None, seed=21):
    """risograph print: sun, arch, ground and a printed shadow block behind a paper card"""
    from editorial import Editorial
    P = dict(nav='#26335c', cor='#ff6b57', yel='#ffc94a', tea='#2a9d8f', pnk='#f2a3b3', stock='#f4eee3')
    P.update(pal or {})
    W, H = L.W, L.H
    x0, y0, x1, y1 = L.card
    e = Editorial(W, H, seed=seed, stock=P['stock'], misreg=2.5)
    sx, sy, sr = (968, 132, 190) if L.v else (1790, 120, 170)
    sun = e.circle(sx, sy, sr)
    e.fill(sun, P['yel'])
    e.halftone(sun * np.clip((e.XX - sx + e.YY - sy) / (sr * 1.4), 0, 1), P['cor'], cell=11, angle=0.6, amount=0.6)
    arch = np.maximum(e.rrect(-60, 1180, 250, 1920, 20) * (e.YY > 1180), e.circle(95, 1180, 155)) if L.v else \
        np.maximum(e.rrect(40, 560, 330, 1080, 20) * (e.YY > 560), e.circle(185, 560, 145))
    e.fill(arch, P['pnk'])
    if L.v:
        gnd = e.poly([(0, 1720), (1080, 1690), (1080, 1920), (0, 1920)])
        e.fill(gnd, P['tea'])
        e.halftone(gnd * np.clip((e.YY - 1700) / 200, 0, 1), P['nav'], cell=10, angle=0.3, amount=0.5)
    else:
        gnd = e.blob(1890, 1100, 330, 230, rough=0.06)
        e.fill(gnd, P['tea'])
    blk = e.rrect(x0 + 20, y0 + 24, x1 + 20, y1 + 24, L.radius)
    e.fill(blk, P['tea'])
    e.halftone(blk, P['nav'], cell=9, angle=0.8, amount=0.35)
    if L.v:
        e.stars([(120, 150, 16), (640, 120, 12), (60, 440, 11), (1030, 455, 12), (1015, 1560, 13), (300, 1640, 10)],
                P['nav'], 3)
        e.dashes([(140, 1610), (420, 1560), (700, 1610), (900, 1560)], P['nav'], 3)
    else:
        e.stars([(120, 90, 14), (1460, 60, 11), (90, 380, 12), (1800, 420, 13)], P['nav'], 3)
    return paper_card(e.composite(), L, outline=P['nav'])


def p_pop(L):
    """the same risograph press in loud pop colours: red, lemon, electric blue and black"""
    return p_editorial(L, dict(nav='#1d1d1f', cor='#e63946', yel='#ffd23f', tea='#3a86ff', pnk='#ff8fab',
                               stock='#fbf3e4'), seed=33)


def p_pastel(L, field='blue', seed=6):
    from pastelui import PastelUI
    W, H = L.W, L.H
    x0, y0, x1, y1 = L.card
    ui = PastelUI(W, H, seed=seed, keep_stages=False)
    ui.field(field, glow=(W * 0.28, H * 0.12), glow_size=(W * 0.9, H * 0.5))
    ui.layer('cloud', z=5)
    ui.cloud(x0 + 110, y0 - 34, 150 if L.v else 130, rot=-6)
    ui.cloud(x1 - 60, y1 + 30, 120 if L.v else 100, rot=8)
    ui.layer('spark', z=5)
    ui.spark(x1 - 30, y0 + 40, 130 if L.v else 110, spin=10)
    ui.layer('critter', z=6)
    px = 11 if L.v else 10
    ui.critter(x0 + 150, y0 - 5.2 * px, px)
    ui.layer('card', z=10)
    ui.card(x0, y0, x1 - x0, y1 - y0, r=L.radius)
    ui.end()
    return ui.composite()


def p_aurora(L):
    import q02_sin_vocales
    return q02_sin_vocales.SinVocales.paint(None, L)


def p_synthwave(L):
    """a dusk grid: striped sun sinking behind the card, neon floor, palms; the card is dark glass with a neon rim"""
    from synthwave import Synthwave, MAGENTA, CYAN
    W, H = L.W, L.H
    x0, y0, x1, y1 = L.card
    hy = y1 + 120 if L.v else y1 - 40
    s = Synthwave(W, H, seed=19, horizon=hy, vp_x=W / 2, focal=1100 if L.v else 1000, eye=3.5, record=False)
    s.sky()
    s.stars(n=1500 if L.v else 1300, bright=16, y_max=hy - 40)
    s.sun(W / 2, hy - 30, 300 if L.v else 260, bands=8, band_top=0.36)
    s.skyline(-60, 60, 900, heights=(10, 50), widths=(10, 24), windows=0.2)
    s.floor(MAGENTA, spacing=(2.4, 2.4), width=0.07)
    for X, Z, h, lean in ((-8.0, 24, 11.0, -0.08), (8.4, 26, 10.5, 0.08), (-9.5, 44, 10.0, 0.05), (9.8, 48, 11.0, -0.05)):
        s.palm(X, Z, h, lean)
    img = s.composite().convert('RGBA')
    # dark glass card with a glowing cyan rim
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle((x0, y0, x1, y1), L.radius, outline=Q.rgba('#3ff3ff', 230), width=14)
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16)))
    pane = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(pane).rounded_rectangle((x0, y0, x1, y1), L.radius, fill=(22, 6, 44, 215))
    img.alpha_composite(pane)
    ol = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
    ImageDraw.Draw(ol).rounded_rectangle((x0 * 2, y0 * 2, x1 * 2, y1 * 2), L.radius * 2, outline=Q.rgba('#bffcff'), width=6)
    img.alpha_composite(ol.resize((W, H), Image.LANCZOS))
    return img.convert('RGB')


def p_notebook(L):
    """a top-bound wire-o lab notebook on a graphite desk: the page is the card"""
    from notebook import Notebook, MINT
    W, H = L.W, L.H
    x0, y0, x1, y1 = L.card
    nb = Notebook(W, H, seed=27)
    nb.desk()
    nb.notebook(x0, y0, x1, y1, tabs=((MINT, y0 + 120), ('#efe596', y0 + 260), ('#e9a79f', y0 + 400)),
                margin=60, header=40)
    nb.stain(x1 - 40, y1 + 150 if L.v else y1 - 80, 64, strength=0.3)
    nb.binding()
    if L.v:
        nb.sticky(190, 1700, 210, 150, rot=-6)
        nb.pencil_prop(560, 1780, angle=4, length=760, width=30)
        nb.label_tape('VOCABULARIO', 700, 1690, size=26, rot=2)
    else:
        nb.pencil_prop(1790, 560, angle=82, length=700, width=30)
    return nb.composite()


def p_chalk(L):
    """the market's price board: green slate with the ghosts of yesterday's prices, a wooden frame, chalk on the
    ledge; the card is a chalk box"""
    from chalk import Chalkboard, WHITE, YELLOW, PINK, BLUE
    W, H = L.W, L.H
    x0, y0, x1, y1 = L.card
    cb = Chalkboard(W, H, seed=12)
    cb.slate()
    with cb.erased(keep=0.32, angle=3):
        cb.text('OFERTA', 90, y0 - 60 if L.v else 120, 54)
        cb.text('2 x 1', W - 280, H - 330 if L.v else 300, 48)
        cb.text('kilo  $', 120, H - 300, 44)
    for pts, w_, st in [([(40, 300), (500, 280), (1040, 320)], 140, 0.5), ([(40, H - 420), (600, H - 440), (W - 40, H - 400)], 150, 0.45)]:
        cb.swipe(pts, w_, st, haze=0.05)
    cb.dust()
    cb.frame()
    TY = cb.tray_y
    cb.crumbs(120, W - 120, 14)
    cb.chalk_stick(220, TY, 90, WHITE, rot=-1.2)
    cb.chalk_stick(330, TY, 56, YELLOW, rot=1.6, worn='left')
    cb.chalk_stick(420, TY, 72, PINK, rot=-0.5)
    cb.eraser(W - 260, TY + 2)
    cb.box(x0, y0, x1, y1, WHITE, width=4.2)
    # little coins drawn in chalk near the corners
    for cx, cy, r in ((x0 + 6, y0 - 70, 26), (x1 - 40, y1 + 70, 22)) if L.v else ((140, 150, 26), (W - 150, H - 220, 24)):
        cb.circle(cx, cy, r, YELLOW, width=3.6)
        cb.circle(cx, cy, r * 0.62, YELLOW, width=2.4, pressure=0.7)
    return cb.composite(vignette=0.2)


def p_blueprint(L):
    """an inked tracing on ferro-prussiate paper; the card is a drawing frame with a pencilled grid"""
    from blueprint import Blueprint
    W, H = L.W, L.H
    x0, y0, x1, y1 = L.card
    bp = Blueprint(W, H, seed=23)
    bp.border(34, 26, W - 34, H - 26, zones=(4, 8) if L.v else (8, 4))
    step = 46
    xx = x0 + step
    while xx < x1 - 4:
        bp.pencil([(xx, y0 + 6), (xx, y1 - 6)], 0.5); xx += step
    yy = y0 + step
    while yy < y1 - 4:
        bp.pencil([(x0 + 6, yy), (x1 - 6, yy)], 0.5); yy += step
    bp.box(x0, y0, x1, y1, 'heavy')
    bp.box(x0 + 10, y0 + 10, x1 - 10, y1 - 10, 'thin')
    if L.v:
        bp.north(150, 1660, 34)
        bp.circle(900, 1680, 64, 'medium'); bp.circle(900, 1680, 40, 'thin', dash=(8, 5))
        bp.centerline([(820, 1680), (980, 1680)]); bp.centerline([(900, 1600), (900, 1760)])
        bp.text('PROTOTIPOS SERIE R · 16 UNIDADES', 540, 1850, 13, 'mm')
    else:
        bp.north(130, 930, 30)
        bp.text('PROTOTIPOS SERIE R', 150, 300, 12, 'mm')
    bp.stain(W - 120, H - 140, 50)
    for x, y in ((18, 14), (W - 18, 14), (18, H - 14), (W - 18, H - 14)):
        bp.tack(x, y)
    return bp.render()


def p_watercolor(L):
    """loose watercolour washes on cold-press paper round a cream card"""
    from watercolor import Watercolor, hexc
    from core import blob_pts
    W, H = L.W, L.H
    x0, y0, x1, y1 = L.card
    p = Watercolor(W, H, seed=14)
    p.paper()
    p.gradient_wash(0, int(H * 0.28), top=hexc('#f3b49a'), bottom=hexc('#fbf3e6'), strength=0.6)
    blob = lambda cx, cy, rx, ry, rot=0.0: p.shape(blob_pts(cx, cy, rx, ry, rough=0.25, n=140, seed=p._seed(), rot=rot),
                                                   soft=14, ragged=0.4)
    p.glaze(blob(W * 0.05, H * 0.92, W * 0.5, H * 0.16), hexc('#7fb7a4'), 0.7, edge=0.7, gran=0.5, bloom=2)
    p.glaze(blob(W * 0.98, H * 0.96, W * 0.45, H * 0.12, 0.3), hexc('#3d5a80'), 0.6, edge=0.7, gran=0.6, bloom=1)
    p.glaze(blob(W * 0.95, H * 0.05, W * 0.3, H * 0.09), hexc('#f2cc8f'), 0.6, edge=0.6, gran=0.4)
    p.glaze(blob(W * 0.02, H * 0.3, W * 0.12, H * 0.14), hexc('#e07a5f'), 0.45, edge=0.8, gran=0.5)
    p.splatter(hexc('#3d5a80'), n=40, box=(0, int(H * 0.82), W, H), size=(1.5, 5), strength=0.6)
    p.splatter(hexc('#e07a5f'), n=26, box=(0, 0, W, int(H * 0.2)), size=(1.5, 5), strength=0.6)
    img = p.composite()
    return paper_card(img, L, fill=(255, 252, 244), outline='#2d3142', width=6, shadow=(61, 90, 128, 60))


def p_cyanotype(L):
    """a sun print: the card is a sheet of paper laid on the emulsion (it stays white), octopus arms curl in
    from the edges, seaweed and bubbles"""
    from cyanotype import Cyanotype
    W, H = L.W, L.H
    x0, y0, x1, y1 = L.card
    cy = Cyanotype(W, H, seed=8)
    cy.coat(24, 24, W - 24, H - 24)
    rng = cy.rng
    card = np.zeros((H, W), np.float32)
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), L.radius, fill=255)
    card = np.asarray(im, np.float32) / 255
    cy.place(card, opacity=0.97)

    def arm(p0, ang, length, w0, curl, n=60):
        pts, a = [], ang
        x, y = p0
        for i in range(n):
            pts.append((x, y))
            a += curl * (i / n) ** 1.5
            x += np.cos(a) * length / n
            y += np.sin(a) * length / n
        return pts
    arms = []
    if L.v:
        arms = [arm((-40, 1540), -0.25, 700, 40, 0.16), arm((-40, 1680), 0.05, 620, 36, -0.12),
                arm((1120, 1500), 3.3, 560, 36, -0.14), arm((1120, 1820), 3.3, 520, 34, 0.12),
                arm((1120, 70), 3.2, 380, 28, -0.1)]
    else:
        arms = [arm((-40, 900), -0.3, 560, 36, 0.16), arm((1960, 200), 3.3, 520, 34, -0.12)]
    for pts in arms:
        cy.line(pts, 34, opacity=0.9, taper=True)
        for i in range(4, len(pts) - 8, 5):                         # suckers
            x, y = pts[i]
            r = 9 * (1 - i / len(pts)) + 3
            cy.place(cy.circle(x + rng.uniform(-3, 3), y + 24 * (1 - i / len(pts)) + 6, r), opacity=0.55)
    for k in range(5):                                              # seaweed
        bx = rng.uniform(40, W - 40)
        if x0 - 20 < bx < x1 + 20 and L.v: bx = rng.choice([50, W - 50])
        leaves = [Cyanotype.leaf_pts(bx + rng.uniform(-10, 10), H - 30 - j * 46, -90 + rng.uniform(-30, 30), 70, 18)
                  for j in range(4)]
        cy.place(cy.shapes(leaves), opacity=0.8, texture=0.15)
    for k in range(26):                                             # bubbles
        bx, by = rng.uniform(30, W - 30), rng.uniform(30, H - 30)
        if x0 - 10 < bx < x1 + 10 and y0 - 10 < by < y1 + 10: continue
        cy.place(cy.circle(bx, by, rng.uniform(5, 14)), opacity=0.45, lift=1.5)
    return paper_card(cy.composite(), L, fill=(248, 246, 238), grain=0.02)


PAINTERS = dict(editorial=p_editorial, pastel_blue=p_pastel, aurora=p_aurora, synthwave=p_synthwave,
                notebook=p_notebook, chalk=p_chalk, blueprint=p_blueprint, watercolor=p_watercolor, pop=p_pop,
                cyanotype=p_cyanotype)


# ================================================================ glue
def make(key):
    spec = REELS[key]

    class Reel(Q.Quiz):
        name = spec['file']
        title = spec['hook']
        label = spec.get('label', '')
        hook = True
        theme = THEMES[spec['style']]
        outro_show = 3.0

        def rounds(self, long=False):
            r = spec['round']()
            return r if isinstance(r, list) else [r]

        def paint(self, L):
            return PAINTERS[spec['style']](L)

        def outro_lines(self, n):
            return spec['outro'][1]

    Reel.outro_icon = spec['outro'][0]
    Reel.__name__ = 'Reel_' + key
    return Reel


def main():
    a = sys.argv[1:]
    if not a or a[0] == 'list':
        for k, s in REELS.items():
            print(f'{k:5s} {s["file"]:28s} {s["style"]:12s} {" / ".join(s["hook"])}')
        return
    keys = list(REELS) if a[0] == 'all' else a[0].split(',')
    rest = a[1:]
    opt = lambda k, d=None: rest[rest.index(k) + 1] if k in rest else d
    for key in keys:
        q = make(key)(opt('--layout', 'v'))
        if '--times' in rest:
            for g in q.segs:
                print(f'{key} {g.t0:6.1f} {type(g.r).__name__:14s} think@{g.t_think} rev@{g.t_rev} end {g.t1:.1f}')
            continue
        stills = [float(x) for x in opt('--stills').split(',')] if '--stills' in rest else None
        q.render(opt('--out'), stills)


if __name__ == '__main__':
    main()
