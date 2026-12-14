"""c06_sala.py -- Cápsula 06, organización del aula: the same room, nine paper desks, three layouts.
Script: GamiAula, «La sala cambia con la actividad» (46 s, second version of the direction document).
Source: Wannarka y Ruhl (2008).

Shots: P01 0-5 nine desks jump up to three heights (their shadows stay on the floor) and a big «?» pops;
P02 5-14 they land in rows, row after row, and a sheet appears on each; P03 14-24 a U open towards the board,
the side desks turn 90 degrees, two speech bubbles face each other; P04 24-35 three islands, trio by trio without
crossing the central aisle, a project cut-out on each; P05 35-46 the room shrinks into the third of three small
plans that keep the same board, each with its task."""
import math

from PIL import Image

import capsula as K
from capsula import C, Pad, comp

ROOM = (90, 510, 950, 1320)              # the classroom floor, world pixels
CX, CY = (ROOM[0] + ROOM[2]) / 2, (ROOM[1] + ROOM[3]) / 2
BOARD_Y = 566


def desk_unit(k, sheet=False):
    """a desk, a chair and the student who sits there, seen from above and a little in front (so the desk and
    the chair show their front edge), facing up towards the board"""
    w, h = 132, 186
    p = Pad(w, h)
    dark = K.shade_of(C['kraft'], 0.78)
    p.rrect((8, 50, w - 8, 86), 9, dark)                                         # desk front edge
    top = (6, 4, w - 6, 72)
    p.rrect(top, 10, C['kraft'])                                                 # desk top
    p.hatch(K._rrect_pts(top, 10), K.shade_of(C['kraft'], 0.6), frac=0.4, alpha=0.6)
    p.rrect((32, 150, w - 32, 182), 10, K.shade_of(C['teal'], 0.72))              # chair front edge
    p.rrect((30, 122, w - 30, 168), 12, C['teal'])                                # chair seat
    im = p.done()
    av = K.avatar_top(k, 0.62)
    comp(im, av, (w - av.width) / 2, 70)
    if sheet:
        q = Pad(56, 42)
        q.rrect((0, 0, 56, 42), 4, C['white'])
        for j in range(3):
            q.line([(10, 11 + 9 * j), (44 - 9 * (j == 2), 11 + 9 * j)], C['grey'], 2.2)
        sh = q.done(grain=0.02).rotate(-6, Image.BICUBIC, expand=True)
        comp(im, sh, (w - sh.width) / 2, 14)
    return im


def room_img():
    """the floor of a paper classroom model: a soft pencil grid, windows on the left, the door on the right"""
    w, h = ROOM[2] - ROOM[0], ROOM[3] - ROOM[1]
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 30, '#eef3ef')                                         # wall
    p.rrect((16, 16, w - 16, h - 16), 22, C['paper'])                            # floor
    for j in range(1, 15):                                                       # floor grid
        x = 16 + (w - 32) * j / 15
        p.line([(x, 26), (x, h - 26)], (150, 178, 200, 70), 1.6, amp=0.5)
    for j in range(1, 14):
        y = 16 + (h - 32) * j / 14
        p.line([(26, y), (w - 26, y)], (150, 178, 200, 70), 1.6, amp=0.5)
    p.rrect((4, 160, 22, 330), 6, C['sky'])                                      # windows
    p.rrect((4, 420, 22, 590), 6, C['sky'])
    p.rrect((w - 24, h - 200, w - 4, h - 70), 6, C['coral'])                     # door
    return p.done(grain=0.03)


def board_img():
    w, h = 600, 104
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 14, C['kraft'])
    p.rrect((12, 12, w - 12, h - 12), 8, C['board'])
    for (x0, y0, x1, y1) in ((70, 42, 250, 38), (70, 64, 190, 66), (330, 46, 520, 44)):
        p.line([(x0, y0), (x1, y1)], (236, 240, 228, 170), 4)
    return p.done(grain=0.05)


def poster_img(k):
    """a cut-out of a project piece: a small poster with a picture and a title"""
    w, h = 120, 90
    cols = [C['yellow'], C['sky'], '#f6b8c8']
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 8, cols[k % 3])
    p.circle(34, 36, 17, C['coral'] if k != 1 else C['teal'])
    p.line([(60, 28), (100, 28)], C['ink'], 5)
    p.line([(60, 46), (92, 46)], C['ink'], 5)
    p.line([(20, 70), (98, 70)], C['white'], 6)
    return p.done(grain=0.03)


def question_img():
    """the big coral «?» of the hook, a sticker with an ink outline"""
    t = K.text('?', 230, C['coral'], 'black')
    w, h = t.width + 60, t.height + 60
    p = Pad(w, h)
    p.circle(w / 2, h / 2, min(w, h) / 2 - 6, C['white'])
    im = p.done()
    comp(im, t, (w - t.width) / 2, (h - t.height) / 2 + 4)
    return im


def facing(cx, cy, x, y):
    """rotation (clockwise degrees) that turns a desk unit at x, y to face the point cx, cy"""
    th = math.atan2(y - cy, x - cx)
    return math.degrees(math.atan2(-math.cos(th), math.sin(th)))


# ---------------------------------------------------------------- layouts, per desk j (x, y, rotation)
SCATTER = [(250, 760, -14), (500, 712, 11), (790, 790, 24), (330, 975, 31), (565, 935, -8), (815, 1030, -26),
           (235, 1190, 12), (520, 1185, -32), (770, 1215, 7)]
ROWS = [(x, y, 0) for y in (748, 944, 1140) for x in (290, 520, 750)]
# the U: left column <- left column of rows, right <- right, bottom <- middle column (short routes)
U = [None] * 9
for j, y in zip((0, 3, 6), (744, 924, 1104)): U[j] = (186, y, 90)
for j, y in zip((2, 5, 8), (744, 924, 1104)): U[j] = (854, y, -90)
for j, x in zip((1, 4, 7), (700, 340, 520)): U[j] = (x, 1222, 0)
# islands: each trio of the U becomes one island on its own side of the central aisle
ISLAND_CENTRES = {'L': (300, 800), 'R': (740, 800), 'B': (520, 1110)}
TRIOS = {'L': (0, 3, 6), 'R': (2, 5, 8), 'B': (1, 4, 7)}
ISLANDS = [None] * 9
for key, js in TRIOS.items():
    icx, icy = ISLAND_CENTRES[key]
    for j, ang in zip(js, (210, 330, 90) if key != 'B' else (150, 30, 270)):
        a = math.radians(ang)
        x, y = icx + 104 * math.cos(a), icy + 104 * math.sin(a)
        ISLANDS[j] = (x, y, facing(icx, icy, x, y))
LIFT = [0.75, 1.1, 1.45]                 # the three heights of the hook, by row


def mini(layout, posters=False, sheet=False, k=0.30):
    """a small plan of the room with one layout (same board, same orientation)"""
    w, h = int((ROOM[2] - ROOM[0]) * k), int((ROOM[3] - ROOM[1]) * k)
    im = room_img().resize((w, h), Image.LANCZOS)
    b = board_img().resize((int(600 * k), int(104 * k)), Image.LANCZOS)
    comp(im, b, (w - b.width) / 2, (BOARD_Y - ROOM[1]) * k - b.height / 2)
    for j, (x, y, r) in enumerate(layout):
        u = desk_unit(j, sheet).resize((int(132 * k), int(186 * k)), Image.LANCZOS).rotate(-r, Image.BICUBIC, expand=True)
        comp(im, u, (x - ROOM[0]) * k - u.width / 2, (y - ROOM[1]) * k - u.height / 2)
    if posters:
        for j, (x, y) in enumerate(ISLAND_CENTRES.values()):
            pst = poster_img(j).resize((int(120 * k), int(90 * k)), Image.LANCZOS)
            comp(im, pst, (x - ROOM[0]) * k - pst.width / 2, (y - ROOM[1]) * k - pst.height / 2)
    return im


def build():
    sc = K.Scene('c06_organizacion_aula', header='¿Y si movemos los pupitres?',
                 concept='Organización del aula', number=6, credit='Wannarka y Ruhl, 2008', duration=46,
                 cover='¿Y si movemos nueve pupitres?', cover_t=1.2)
    sc.credit_t = 36.2
    SPEED = 1.05

    room = sc.add(room_img(), CX, CY, z=0, shadow=True)
    board = sc.add(board_img(), CX, BOARD_Y, z=1)
    desks = []
    for j in range(9):
        x, y, r = SCATTER[j]
        d = sc.add([desk_unit(j), desk_unit(j, sheet=True)], x, y, z=5 + j * 0.01, r=r)
        desks.append(d)

    # P01 0-5: in the first six frames the desks jump to three heights and freeze; a «?» pops and wobbles
    sc.screen(0.0, '¿Y si movemos los pupitres?')
    for j, d in enumerate(desks):
        row = j // 3
        d.to(0.0, 0.07 + 0.065 * row, 'out', lift=LIFT[row])
    for row in range(3):
        sc.sound(0.07 + 0.065 * row, 'thump', 0.9 - 0.12 * row)
    sc.sound(0.0, 'whoosh', 0.7)
    qm = sc.add(question_img(), CX, 960, z=40, t_in=0.25, t_out=4.9)
    qm.pop(0.25, 0.45)
    for k in range(6):
        qm.to(0.75 + 0.6 * k, 0.6, 'inout', r=[-8, 7, -5, 6, -3, 0][k])
    qm.to(4.55, 0.3, 'in', s=0.0)
    sc.sound(0.27, 'pop', 0.9)
    sc.sound(0.62, 'scribble', 0.6)                          # the title underline
    sc.voice(0.5, '¿Puedes cambiar lo que pasa en una sala moviendo solo nueve pupitres?', speed=SPEED)

    # P02 5-14: they land in rows, row after row (3 frames apart); a sheet on every desk
    sc.screen(5.0, 'Filas', 'Trabajo individual', C['coral'], 76)
    for j, d in enumerate(desks):
        x, y, r = ROWS[j]
        t = 5.05 + 0.1 * (j // 3)
        d.to(t, 0.55, 'inout', x=x, y=y, r=r)
        d.to(t + 0.35, 0.22, 'in', lift=0.0)
        d.at(6.6 + 0.05 * j, face=1)
    for row in range(3):
        sc.sound(5.62 + 0.1 * row, 'thump', 0.7)
    sc.sound(5.05, 'whoosh', 0.45)
    sc.sound(6.62, 'paper', 0.8)
    sc.sound(5.25, 'scribble', 0.5)
    sc.voice(5.5, 'Si cada persona va a resolver por su cuenta, las filas pueden ordenar ese momento.', speed=SPEED)

    # P03 14-24: a U open towards the board; side desks turn 90 degrees; two bubbles face each other
    sc.screen(14.0, 'U', 'Conversación', C['teal'], 76)
    for j, d in enumerate(desks):
        d.at(14.0, face=0)
        x, y, r = U[j]
        delay = {7: 0.0, 4: 0.12, 1: 0.24}.get(j, 0.05 * (j % 3))
        d.to(14.15 + delay, 1.1, 'inout', x=x, y=y)
        d.to(14.55 + delay, 0.7, 'inout', r=r)
    sc.sound(14.15, 'slide', 0.8)
    sc.sound(14.5, 'slide', 0.6)
    sc.sound(14.25, 'scribble', 0.5)
    for k, (x, y, tail) in enumerate(((345, 890, 'l'), (695, 960, 'r'))):
        b = sc.add(K.bubble(150, 84, '···', size=52, tail=tail), x, y, z=20, t_out=23.8)
        b.pop(17.4 + 0.7 * k, 0.4)
        b.fade(23.3, 0.4)
        sc.sound(17.4 + 0.7 * k, 'pop', 0.5)
    sc.voice(14.6, 'Para una discusión, probemos una U. Así el grupo puede mirarse al hablar.', speed=SPEED)

    # P04 24-35: trio by trio into islands without crossing the aisle; a project cut-out on each island
    sc.screen(24.0, 'Islas', 'Proyecto en equipo', C['coral'], 76)
    for n, key in enumerate(('L', 'R', 'B')):
        for j in TRIOS[key]:
            x, y, r = ISLANDS[j]
            desks[j].to(24.2 + 0.45 * n, 1.0, 'inout', x=x, y=y, r=r)
        sc.sound(24.2 + 0.45 * n, 'slide', 0.7)
    sc.sound(24.25, 'scribble', 0.5)
    for k, key in enumerate(('L', 'R', 'B')):
        x, y = ISLAND_CENTRES[key]
        pst = sc.add(poster_img(k), x, y, z=15, r=[-8, 6, -4][k])
        pst.drop(27.4 + 0.3 * k, 0.4)
        sc.sound(27.5 + 0.3 * k, 'tap', 0.7)
    sc.sound(27.3, 'paper', 0.8)
    sc.voice(24.8, 'Si van a producir algo juntos, juntemos las mesas en islas y dejemos espacio para circular.',
             speed=SPEED)

    # P05 35-46: the room shrinks into the third small plan; rows and U come in beside it
    sc.screen(35.0, '¿Qué hará tu curso?')
    k = 0.31
    MX, MY = [205, 505, 805], 880
    cx, cy = CX - (MX[2] - 540) / k, CY - (MY - 960) / k        # camera that puts the room on the third plan
    sc.cam.to(35.0, 0.55, 'inout', x=CX, y=CY, zoom=k)              # shrink in place, then slide right
    sc.cam.to(35.55, 0.55, 'inout', x=cx, y=cy)
    sc.sound(35.0, 'whoosh', 0.5)
    sc.sound(35.2, 'scribble', 0.5)
    plans = [(mini(ROWS, sheet=True, k=k), 'Filas', C['coral'], C['white'], 'Trabajo individual'),
             (mini(U, k=k), 'U', C['teal'], C['white'], 'Conversación'),
             (None, 'Islas', C['yellow'], C['ink'], 'Proyecto en equipo')]
    for n, (img, name, fill, ink, task) in enumerate(plans):
        x = MX[n]
        if img is not None:
            m = sc.add(img, x, MY, z=30, cam=False)
            m.pop(35.7 + 0.35 * n, 0.4)
            sc.sound(35.7 + 0.35 * n, 'thump', 0.5)
        nm = sc.add(K.pill(name, fill, ink, 40), x, MY + 178, z=31, cam=False)
        nm.pop(36.3 + 0.3 * n, 0.35)
        tk = sc.add(K.pill(task, C['white'], C['ink'], 28, (16, 9)), x, MY + 248, z=31, cam=False)
        tk.pop(36.5 + 0.3 * n, 0.35)
        sc.sound(36.3 + 0.3 * n, 'pop', 0.4)
    sc.voice(36.0, 'Antes de mover un pupitre, decide qué quieres que haga el curso. '
                   '¿Cuál elegirías para tu próxima clase?', speed=SPEED)
    return sc


if __name__ == '__main__':
    K.main(build)
