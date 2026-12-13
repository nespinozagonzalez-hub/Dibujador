"""c05_roles.py -- Cápsula 05, cooperación y roles: one student builds the whole tower; rewind, a common goal,
three roles that need each other, each one explains a decision, the roles rotate.
Script: GamiAula, «Cuando el trabajo grupal lo hace una persona» (45 s). Source: Johnson y Johnson (2009)."""
from PIL import Image

import capsula as K
from capsula import C, Pad, comp

BLOCK_COLS = [C['yellow'], C['coral'], C['teal'], C['sky'], '#f39cba', '#8fcb84']
TABLE_Y = 1000                                   # front view: top surface of the table
AV_X = [230, 540, 830]                           # the three students, front view
AV_Y = 780
TOWER_X = 390
PILE = [(650, 1004), (772, 1004), (712, 1000), (840, 1006), (600, 1002), (700, 950)]
FLOORS = [TABLE_Y + 12 - 29 - 56 * k for k in range(4)]


def block_front(k):
    w, h = 118, 56
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 8, BLOCK_COLS[k % 6])
    p.rrect((6, 5, w - 6, 15), 5, (255, 255, 255, 80))
    return p.done()


def block_top(k, size=92):
    p = Pad(size, size)
    p.rrect((0, 0, size, size), 10, BLOCK_COLS[k % 6])
    p.rrect((12, 12, size - 12, size - 12), 7, (255, 255, 255, 60))
    return p.done()


def table_front():
    w, h = 850, 260
    p = Pad(w, h)
    p.rrect((0, 0, w, 74), 16, C['kraft'])                            # top surface
    p.rrect((10, 60, w - 10, 118), 10, '#c79c63')                     # apron
    for x in (60, w - 96):
        p.rrect((x, 110, x + 36, h), 8, '#b9894f')                    # legs
    return p.done()


def table_top():
    w, h = 700, 520
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 34, C['kraft'])
    p.rrect((18, 18, w - 18, h - 18), 26, '#e8c895')
    return p.done()


def mitt(k):
    p = Pad(64, 56)
    skin = K.SKIN[k % len(K.SKIN)]
    p.ellipse((6, 6, 58, 54), skin)
    p.ellipse((0, 20, 22, 40), skin)
    return p.done()


def sketch_card():
    """the proposal: a little drawing of a wide base"""
    w, h = 220, 160
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 14, C['white'])
    ink = C['ink']
    p.line([(40, 128), (180, 128)], ink, 5)
    p.line([(56, 128), (56, 100), (164, 100), (164, 128)], ink, 4)
    p.line([(74, 100), (74, 74), (146, 74), (146, 100)], ink, 4)
    p.line([(88, 74), (88, 50), (132, 50), (132, 74)], ink, 4)
    p.line([(98, 50), (98, 30), (122, 30), (122, 50)], ink, 4)
    p.line([(30, 140), (190, 140)], C['coral'], 4)
    return p.done(grain=0.02)


def rewind_tag():
    t = K.text('Rebobinamos', 34, C['white'])
    w, h = t.width + 110, t.height + 30
    p = Pad(w, h)
    p.rrect((0, 0, w, h), h / 2, C['ink'])
    cy = h / 2
    for x0 in (26, 52):
        p.poly([(x0 + 24, cy - 14), (x0 + 24, cy + 14), (x0, cy)], C['white'])
    im = p.done(grain=0.02)
    comp(im, t, 90, 15)
    return im


def panel(w=840, h=250):
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 28, C['white'])
    return p.done(grain=0.03)


ROLE = [('Propone', C['coral'], C['white']), ('Construye', C['teal'], C['white']), ('Comprueba', C['yellow'], C['ink'])]


def build():
    sc = K.Scene('c05_cooperacion_roles', header='Cuando el trabajo grupal lo hace una persona',
                 concept='Cooperación y roles', number=5, credit='Johnson y Johnson, 2009', duration=45,
                 cover='Uno hace todo', cover_t=2.9)
    sc.credit_t = 38.4
    goal_txt = 'Torre de 4 pisos que se sostenga sola'

    # ================================================================ 0-14 front view: one does it all, rewind
    looks = [[(0.8, 0.5), (0.6, -0.7)], [(0.7, 1.0), (0.0, -1.0)], [(-0.7, 1.0), (-0.6, -0.7)]]
    avs = []
    for k, x in enumerate(AV_X):
        a = sc.add([K.avatar_front(k, 1.0, look=l) for l in looks[k]], x, AV_Y, z=2, t_out=14)
        a.at(7.2, face=1)
        avs.append(a)
    sc.add(table_front(), 512, TABLE_Y + 96, z=3, t_out=14)
    blocks = []
    for j, (x, y) in enumerate(PILE):
        b = sc.add(block_front(j), x, y, z=4 + 0.01 * j, r=[4, -6, 3, -3, 7, -4][j], t_out=14)
        blocks.append(b)
    hand_a = sc.add(mitt(0), PILE[0][0], 930, z=6, t_in=0.3, t_out=3.4)
    for k in range(4):                                   # 0-5: four blocks in a hurry
        t = 0.4 + 0.7 * k
        blocks[k].to(t, 0.55, 'inout', arc=110, x=TOWER_X, y=FLOORS[k], r=0)
        hand_a.to(t - 0.25, 0.25, 'inout', x=PILE[k][0], y=PILE[k][1] - 40)
        hand_a.to(t, 0.55, 'inout', arc=110, x=TOWER_X + 10, y=FLOORS[k] - 40)
        sc.sound(t + 0.55, 'block', 0.9)
    for k in range(4):                                   # tests it: the tower wobbles
        blocks[k].to(3.3, 0.2, 'inout', r=3, x=TOWER_X + 4 * (k + 1)).to(3.5, 0.25, 'inout', r=-2, x=TOWER_X - 3 * (k + 1))
        blocks[k].to(3.75, 0.25, 'inout', r=0, x=TOWER_X)
    sc.say(0, 5, 'Típico trabajo en grupo. Una persona termina haciendo todo. ¿Te pasó?')

    # 5-14 rewind to the first frame, then the goal in the middle
    rw = sc.add(rewind_tag(), 520, 470, z=40, cam=False, t_in=5.0, t_out=6.9)
    rw.pop(5.0, 0.3)
    sc.sound(5.0, 'rewind', 0.9)
    for k in reversed(range(4)):
        t = 5.1 + 0.3 * (3 - k)
        blocks[k].to(t, 0.3, 'inout', arc=60, x=PILE[k][0], y=PILE[k][1], r=[4, -6, 3, -3][k])
    blocks[5].to(6.5, 0.35, 'in', y=1004, x=740, r=90)  # one block tips over
    sc.sound(6.85, 'block', 0.8)
    centre = [(430, 1004), (548, 1004), (666, 1004), (488, 950), (606, 950), (548, 896)]
    for j, b in enumerate(blocks):
        b.to(7.3 + 0.06 * j, 0.6, 'inout', x=centre[j][0], y=centre[j][1], r=0)
    sc.sound(7.3, 'slide', 0.6)
    goal = sc.add(K.card(640, 150, goal_txt, C['white'], C['ink'], 48, 26), 520, 520, z=30, t_in=9.4, t_out=14)
    goal.drop(9.4, 0.4)
    sc.sound(9.5, 'tap', 0.8)
    sc.say(5, 14, 'Volvamos a empezar. La meta del grupo es construir una torre de cuatro pisos que se sostenga sola.')

    # ================================================================ 14-25 top view: three roles
    sc.add(table_top(), 520, 930, z=2, t_in=14, t_out=25)
    goal2 = sc.add(K.card(640, 130, goal_txt, C['white'], C['ink'], 44, 24), 520, 508, z=30, t_in=14, t_out=25)
    seats = [(132, 930, 90), (520, 1262, 0), (906, 930, -90)]
    for k, (x, y, r) in enumerate(seats):
        sc.add(K.avatar_top(k, 1.35), x, y, z=3, r=r, t_in=14, t_out=25)
    tb = []
    tpile = [(640, 1010), (720, 960), (690, 1060), (770, 1040)]
    for j, (x, y) in enumerate(tpile):
        tb.append(sc.add(block_top(j), x, y, z=4 + 0.01 * j, r=[8, -12, 20, -6][j], t_in=14, t_out=25))
    # proposes
    sk = sc.add(sketch_card(), 230, 930, z=6, t_in=14.6, t_out=25)
    sk.at(14.6, x=150, a=0.0).to(14.6, 0.25, a=1.0).to(14.6, 0.7, 'out', x=330, y=860, r=-6)
    sc.sound(14.7, 'paper', 0.8)
    sc.sound(14.9, 'pulse', 0.6)
    sc.label(14.9, 25.0, 'Propone', x=185, y=760, fill=C['coral'], size=36, cam=True)
    # builds: blocks rise in a stack (a little bigger and with more shadow at each floor)
    hb = sc.add(K.hand(0.55, 1, C['teal']), 520, 1190, z=7, t_in=16.0, t_out=19.4)
    for k in range(4):
        t = 16.2 + 0.75 * k
        hb.to(t - 0.3, 0.3, 'inout', x=tpile[k][0], y=tpile[k][1] + 70)
        tb[k].to(t, 0.5, 'inout', x=540, y=905 - 6 * k, r=[0, 6, -4, 3][k], s=1 + 0.07 * k)
        tb[k].z = 5 + 0.1 * k
        hb.to(t, 0.5, 'inout', x=540, y=975 - 6 * k)
        sc.sound(t + 0.5, 'block', 0.7)
    hb.to(19.0, 0.4, 'in', y=1300)
    sc.sound(16.1, 'pulse', 0.6)
    sc.label(16.1, 25.0, 'Construye', x=520, y=1146, fill=C['teal'], size=36, cam=True)
    # checks
    hc = sc.add(K.hand(0.55, 2, C['yellow']), 960, 900, z=7, r=-90, t_in=19.4, t_out=25)
    hc.to(19.4, 0.5, 'out', x=690, y=880)
    ck = sc.add(K.check_mark(96), 600, 830, z=9, t_in=20.1, t_out=25)
    ck.pop(20.1, 0.4)
    sc.sound(19.6, 'pulse', 0.6)
    sc.sound(20.2, 'reveal', 0.6)
    sc.label(19.6, 25.0, 'Comprueba', x=840, y=760, fill=C['yellow'], ink=C['ink'], size=36, cam=True)
    sc.say(14, 25, 'Una propone, otra construye y otra comprueba si la torre se sostiene. La solución necesita los tres aportes.')

    # ================================================================ 25-36 three close-ups, the roles rotate
    ys = [560, 830, 1100]
    says = ['Base ancha', 'Orden de las piezas', 'Se sostiene']
    for k, y in enumerate(ys):
        sc.add(panel(), 510, y, z=2, t_in=25, t_out=36)
        im = K.avatar_front(k, 0.82, look=(1, 0))
        crop = im.crop((0, 0, im.width, int(im.height * 0.76)))
        sc.add(crop, 220, y + 10, z=3, t_in=25, t_out=36, shadow=False)
        b = sc.add(K.bubble(420, 104, says[k], size=42, tail='l'), 620, y - 10, z=5, t_in=25.8 + 1.4 * k, t_out=36)
        b.pop(25.8 + 1.4 * k, 0.4)
        sc.sound(25.8 + 1.4 * k, 'pop', 0.6)
    pills = []
    for k, (name, fill, ink) in enumerate(ROLE):
        pl = sc.add(K.pill(name, fill, ink, 32, (22, 10)), 220, ys[k] + 92, z=8, t_in=25, t_out=36)
        pills.append(pl)
    sc.music_down(25.5, 36, 0.45)
    # arrows: 1 -> 2, 2 -> 3 down the left, 3 -> 1 back up on the right
    a1 = sc.add(K.arrow_img([(20, 0), (0, 40), (20, 90)], C['ink'], 7, 20), 70, ys[0] + 135, z=9, t_in=30.6, t_out=36)
    a2 = sc.add(K.arrow_img([(20, 0), (0, 40), (20, 90)], C['ink'], 7, 20), 70, ys[1] + 135, z=9, t_in=30.8, t_out=36)
    a3 = sc.add(K.arrow_img([(0, 560), (36, 300), (0, 30)], C['ink'], 7, 22, dashed=True), 900, 830, z=9, t_in=31.0, t_out=36)
    for k, a in enumerate((a1, a2, a3)):
        a.pop(30.6 + 0.2 * k, 0.35)
    for k, pl in enumerate(pills):
        dest = ys[(k + 1) % 3] + 92
        pl.to(31.6, 1.0, 'inout', arc=(-60 if k < 2 else 140), y=dest)
    sc.sound(31.6, 'paper', 0.7)
    sc.sound(32.6, 'tap', 0.6)
    sc.say(25, 36, 'Al final, cada integrante explica una decisión que tomó el equipo. Podemos rotar los roles en el siguiente reto.')

    # ================================================================ 36-45 the team and the tower
    looks5 = [(0.8, 0.5), (-0.8, 0.6), (-1.0, 0.4)]
    for k, x in enumerate(AV_X):
        sc.add(K.avatar_front(k, 1.0, look=looks5[k]), x, AV_Y, z=2, t_in=36)
    sc.add(table_front(), 512, TABLE_Y + 96, z=3, t_in=36)
    for k in range(4):
        b = sc.add(block_front(k), TOWER_X, FLOORS[k], z=4 + 0.01 * k, t_in=36)
        if k == 3: b.drop(36.3, 0.4)
    for j in (4, 5):
        sc.add(block_front(j), [700, 820][j - 4], 1004, z=4, r=[3, -4][j - 4], t_in=36)
    sc.sound(36.5, 'block', 0.8)
    for k, (name, fill, ink) in enumerate(ROLE):
        sc.add(K.pill(name, fill, ink, 28, (18, 9)), AV_X[k], 1190, z=8, t_in=36)
    m1 = sc.add(K.pill('Meta común.', C['teal'], C['white'], 50), 520, 470, z=30, cam=False, t_in=37.0)
    m1.pop(37.0, 0.4)
    m2 = sc.add(K.pill('Aporte visible.', C['coral'], C['white'], 50), 520, 565, z=30, cam=False, t_in=37.6)
    m2.pop(37.6, 0.4)
    sc.sound(37.0, 'pulse', 0.7)
    sc.music_down(42.5, 46, 0.35)
    sc.say(36, 45, 'Para el próximo trabajo, pregúntate qué hará cada integrante y cómo podrá mostrar lo que entendió.')
    return sc


if __name__ == '__main__':
    K.main(build)
