"""c06_sala.py -- Cápsula 06, organización del aula: the same room, nine paper desks, three layouts.
Script: GamiAula, «La misma sala, tres formas de usarla» (44 s). Source: Wannarka y Ruhl (2008)."""
import math

from PIL import Image

import capsula as K
from capsula import C, Pad, comp, text

ROOM = (90, 510, 950, 1320)              # the classroom floor, world pixels
CX = (ROOM[0] + ROOM[2]) / 2
BOARD_Y = 566


def desk_unit(k, sheet=False, scale=1.0):
    """a desk, a chair and the student who sits there, facing up (towards the board)"""
    s = scale
    w, h = int(132 * s), int(172 * s)
    p = Pad(w, h)
    p.rrect((6 * s, 4 * s, w - 6 * s, 74 * s), 10 * s, C['kraft'])                 # desk top
    p.rrect((30 * s, 118 * s, w - 30 * s, 166 * s), 12 * s, C['teal'])              # chair
    im = p.done()
    av = K.avatar_top(k, 0.62 * s)
    comp(im, av, (w - av.width) / 2, 64 * s)
    if sheet:
        q = Pad(54 * s, 40 * s)
        q.rrect((0, 0, 54 * s, 40 * s), 4 * s, C['white'])
        for j in range(3):
            q.line([(9 * s, (10 + 9 * j) * s), ((44 - 8 * (j == 2)) * s, (10 + 9 * j) * s)], C['grey'], 2.4 * s)
        sh = q.done(grain=0.02)
        sh = sh.rotate(-6, Image.BICUBIC, expand=True)
        comp(im, sh, (w - sh.width) / 2, 14 * s)
    return im


def room_img():
    w, h = ROOM[2] - ROOM[0], ROOM[3] - ROOM[1]
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 30, C['paper'])
    for j in range(1, 8):                                                        # floor boards
        y = h * j / 8
        p.line([(26, y), (w - 26, y)], (210, 196, 170, 70), 2)
    p.rrect((-6, 150, 16, 330), 6, C['sky'])                                     # windows on the left wall
    p.rrect((-6, 420, 16, 600), 6, C['sky'])
    p.rrect((w - 18, h - 190, w + 6, h - 60), 6, C['coral'])                     # door
    return p.done(grain=0.035)


def board_img(chalk_text=None):
    w, h = 600, 104
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 14, C['kraft'])
    p.rrect((10, 10, w - 10, h - 10), 8, C['board'])
    im = p.done(grain=0.05)
    if chalk_text:
        t = K.text_lines(chalk_text, 40, (244, 246, 236), w - 60, 'bold', max_lines=1)
        comp(im, t, (w - t.width) / 2, (h - t.height) / 2)
    else:
        q = Pad(w, h)
        q.line([(70, 40), (250, 36)], (240, 240, 230, 150), 4)
        q.line([(70, 64), (190, 66)], (240, 240, 230, 120), 4)
        comp(im, q.done(grain=0, rim=0), 0, 0)
    return im


def poster_img(k):
    w, h = 116, 86
    cols = [C['yellow'], C['sky'], '#f6b8c8']
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 8, cols[k % 3])
    p.circle(34, 34, 16, C['coral'] if k != 1 else C['teal'])
    p.line([(58, 26), (98, 26)], C['ink'], 5)
    p.line([(58, 44), (90, 44)], C['ink'], 5)
    p.line([(20, 66), (96, 66)], C['white'], 6)
    return p.done(grain=0.03)


def facing(cx, cy, x, y):
    """rotation (clockwise degrees) that turns a desk unit at x, y to face the point cx, cy"""
    th = math.atan2(y - cy, x - cx)
    return math.degrees(math.atan2(-math.cos(th), math.sin(th)))


# ---------------------------------------------------------------- the four layouts (x, y, rotation)
SCATTER = [(250, 760, -14), (500, 708, 11), (790, 790, 24), (330, 975, 31), (560, 930, -8), (815, 1020, -26),
           (235, 1190, 12), (520, 1180, -32), (770, 1215, 7)]
ROWS = [(x, y, 0) for y in (748, 944, 1140) for x in (290, 520, 750)]
U = ([(186, y, 90) for y in (744, 924, 1104)] + [(340, 1222, 0), (520, 1222, 0), (700, 1222, 0)] +
     [(854, y, -90) for y in (744, 924, 1104)])
ISLANDS = []
for icx, icy in ((310, 812), (730, 812), (520, 1100)):
    for ang in (90, 210, 330):
        a = math.radians(ang)
        x, y = icx + 104 * math.cos(a), icy + 104 * math.sin(a)
        ISLANDS.append((x, y, facing(icx, icy, x, y)))
ISLAND_CENTRES = [(310, 812), (730, 812), (520, 1100)]


def mini(layout, posters=False, sheet=False):
    """a small map of the room with one layout"""
    k = 0.30
    w, h = int((ROOM[2] - ROOM[0]) * k), int((ROOM[3] - ROOM[1]) * k)
    im = room_img().resize((w, h), Image.LANCZOS)
    b = board_img().resize((int(600 * k), int(104 * k)), Image.LANCZOS)
    comp(im, b, (w - b.width) / 2, (BOARD_Y - ROOM[1]) * k - b.height / 2)
    for j, (x, y, r) in enumerate(layout):
        u = desk_unit(j, sheet).resize((int(132 * k), int(172 * k)), Image.LANCZOS).rotate(-r, Image.BICUBIC, expand=True)
        comp(im, u, (x - ROOM[0]) * k - u.width / 2, (y - ROOM[1]) * k - u.height / 2)
    if posters:
        for j, (x, y) in enumerate(ISLAND_CENTRES):
            pst = poster_img(j).resize((int(116 * k), int(86 * k)), Image.LANCZOS)
            comp(im, pst, (x - ROOM[0]) * k - pst.width / 2, (y - ROOM[1]) * k - pst.height / 2)
    # a paper frame around the map
    fw, fh = w + 24, h + 24
    p = Pad(fw, fh)
    p.rrect((0, 0, fw, fh), 22, C['white'])
    fr = p.done(grain=0.02)
    comp(fr, im, 12, 12)
    return fr


def build():
    sc = K.Scene('c06_organizacion_aula', header='La misma sala, tres formas de usarla',
                 concept='Organización del aula', number=6, credit='Wannarka y Ruhl, 2008', duration=44,
                 cover='¿Filas, islas o una U?', cover_t=10.5)
    sc.credit_t = 35.4

    room = sc.add(room_img(), CX, (ROOM[1] + ROOM[3]) / 2, z=0, t_out=34.5)
    room.fade(34.0, 0.4)
    board = sc.add([board_img('¿Filas, islas o una U?'), board_img()], CX, BOARD_Y, z=1, t_out=34.5)
    board.at(5.0, face=1)
    board.fade(34.0, 0.4)

    desks = []
    for j in range(9):
        x, y, r = SCATTER[j]
        d = sc.add([desk_unit(j), desk_unit(j, sheet=True)], x, y, z=5 + j * 0.01, r=r, t_out=34.5)
        desks.append(d)
        d.fade(34.0, 0.4)

    # 0-5  one desk moves and stops
    desks[4].to(0.5, 0.8, 'inout', x=600, y=900, r=4)
    sc.sound(0.5, 'slide', 0.9)
    sc.sound(1.3, 'tap', 0.6)
    sc.say(0, 5, '¿Pondrías los pupitres igual para una prueba y para una discusión?')

    # 5-14 rows, a sheet on every desk
    for j, d in enumerate(desks):
        x, y, r = ROWS[j]
        t = 5.3 + 0.3 * (j // 3)
        d.to(t, 0.9, 'inout', x=x, y=y, r=r)
        d.at(7.4 + 0.05 * j, face=1)
    for k in range(3):
        sc.sound(6.2 + 0.3 * k, 'tap', 0.8)
    sc.sound(5.3, 'slide', 0.7)
    sc.sound(7.45, 'paper', 0.8)
    row_lab = sc.label(9.2, 14.0, 'Filas', x=380, y=452, size=44)
    sc.label(9.2, 14.0, '', x=640, y=452, img=K.pill('Trabajo individual', C['white'], C['ink'], 34))
    sc.say(5, 14, 'Si cada persona va a resolver por su cuenta, las filas son una opción para organizar ese momento.')

    # 14-24 a U, speech bubbles cross the middle
    for j, d in enumerate(desks):
        x, y, r = U[j]
        d.at(14.1, face=0)
        d.to(14.3 + 0.04 * j, 1.4, 'inout', x=x, y=y, r=r)
    sc.sound(14.3, 'slide', 0.8)
    sc.sound(14.9, 'slide', 0.6)
    sc.label(16.4, 24.0, 'U', x=430, y=452, size=44, fill=C['teal'])
    sc.label(16.4, 24.0, '', x=620, y=452, img=K.pill('Discusión', C['white'], C['ink'], 34))
    spots = [(330, 840, 'l'), (700, 920, 'r'), (520, 1050, 'bc'), (360, 1010, 'l'), (690, 780, 'r')]
    for k, (x, y, tail) in enumerate(spots):
        b = sc.add(K.bubble(96, 60, '···', size=40, tail=tail), x, y, z=20, t_out=23.9)
        b.pop(18.0 + 0.8 * k, 0.35)
        b.fade(23.4, 0.4)
        sc.sound(18.0 + 0.8 * k, 'pop', 0.35)
    sc.say(14, 24, 'Para una conversación de curso, la U puede ayudar a que el grupo se mire mientras intercambia ideas.')

    # 24-34 islands with a shared poster
    for j, d in enumerate(desks):
        x, y, r = ISLANDS[j]
        d.to(24.3 + 0.04 * j, 1.5, 'inout', x=x, y=y, r=r)
    sc.sound(24.3, 'slide', 0.8)
    sc.sound(24.9, 'slide', 0.6)
    for k, (x, y) in enumerate(ISLAND_CENTRES):
        pst = sc.add(poster_img(k), x, y, z=15, r=[-8, 6, -4][k], t_out=34.5)
        pst.drop(26.9 + 0.3 * k, 0.4)
        pst.fade(34.0, 0.4)
        sc.sound(26.9 + 0.3 * k, 'tap', 0.55)
    sc.sound(26.8, 'paper', 0.8)
    sc.label(27.8, 34.0, 'Islas', x=420, y=452, size=44, fill=C['yellow'], ink=C['ink'])
    sc.label(27.8, 34.0, '', x=630, y=452, img=K.pill('Proyecto', C['white'], C['ink'], 34))
    sc.say(24, 34, 'Cuando el reto es crear algo en conjunto, probemos islas. Los materiales y el trabajo caben en una mesa compartida.')

    # 34-44 the three maps side by side and the question
    q = sc.add(K.card(760, 116, '¿Qué hará tu curso?', C['white'], C['ink'], 56, 26), 500, 560, z=30, cam=False)
    q.pop(35.8, 0.45)
    sc.sound(35.8, 'pulse', 0.8)
    maps = [(ROWS, False, True, 'Filas', C['coral'], C['white'], 'Trabajo individual'),
            (U, False, False, 'U', C['teal'], C['white'], 'Discusión'),
            (ISLANDS, True, False, 'Islas', C['yellow'], C['ink'], 'Proyecto')]
    for k, (lay, post, sheet, name, fill, ink, task) in enumerate(maps):
        x = 200 + 290 * k
        m = sc.add(mini(lay, post, sheet), x, 870, z=30, cam=False)
        m.pop(34.4 + 0.4 * k, 0.4)
        sc.sound(34.4 + 0.4 * k, 'tap', 0.7)
        n = sc.add(K.pill(name, fill, ink, 38), x, 1062, z=31, cam=False)
        n.pop(34.7 + 0.4 * k, 0.35)
        tk = sc.add(K.pill(task, C['white'], C['ink'], 26, (18, 9)), x, 1130, z=31, cam=False)
        tk.pop(34.9 + 0.4 * k, 0.35)
    sc.music_down(41.5, 45, 0.35)
    sc.say(34, 44, 'Antes de mover una mesa, decide qué tienen que hacer las personas que estarán sentadas ahí. ¿Cuál usarías mañana?')
    return sc


if __name__ == '__main__':
    K.main(build)
