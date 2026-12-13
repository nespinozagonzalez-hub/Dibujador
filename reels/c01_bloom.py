"""c01_bloom.py -- Cápsula 01, taxonomía de Bloom: how do we know someone understood the rules of a game?
A card «Comprender las reglas» turns into actions we can see: explain, apply, create.
Script: GamiAula, «¿Cómo sabemos que alguien entendió?» (44 s). Source: Krathwohl (2002)."""
from PIL import Image

import capsula as K
from capsula import C, Pad, comp

BOARD = (520, 1010, 860, 560)                    # centre x, y, width, height (the game table seen from above)
SQ_Y = 880
SQ = 160
SQ_X = [520 + (k - 1.5) * (SQ + 22) for k in range(4)]
CARD_Y = 1142
P1, P2 = (300, 668), (740, 668)                  # the two players behind the board


def board_img():
    w, h = BOARD[2], BOARD[3]
    p = Pad(w, h)
    p.rrect((0, 0, w, h), 34, C['kraft'])
    p.rrect((16, 16, w - 16, h - 16), 26, '#ecd3a6')
    p.rrect((40, CARD_Y - (BOARD[1] - h / 2) - 104, w - 40, CARD_Y - (BOARD[1] - h / 2) + 104), 22,
            None, (190, 150, 100, 120), 4)                             # where the card goes
    return p.done()


def square(k):
    cols = [C['green'], C['yellow'], C['red'], C['teal']]
    p = Pad(SQ, SQ)
    p.rrect((0, 0, SQ, SQ), 22, cols[k])
    if k == 2:                                                          # pause symbol
        for x in (54, 88):
            p.rrect((x, 46, x + 20, 114), 6, C['white'])
    if k == 3:                                                          # a flag
        p.line([(62, 120), (62, 38)], C['white'], 7)
        p.poly([(64, 40), (112, 54), (64, 70)], C['white'])
    im = p.done()
    if k in (0, 3):
        t = K.text(['SALIDA', '', '', 'META'][k], 24, C['white'])
        comp(im, t, (SQ - t.width) / 2, SQ - t.height - 12)
    return im


def rule_card(txt, fill, ink, kicker=None, w=600, h=176):
    im = K.card(w, h, '', fill, ink)
    t = K.text_lines(txt, 46, ink, w - 60, 'black', max_lines=2)
    if kicker:
        kk = K.text(kicker, 22, C['soft'] if fill == C['white'] else (255, 255, 255, 200), 'black')
        tot = kk.height + 12 + t.height
        comp(im, kk, (w - kk.width) / 2, (h - tot) / 2)
        comp(im, t, (w - t.width) / 2, (h - tot) / 2 + kk.height + 12)
    else:
        comp(im, t, (w - t.width) / 2, (h - t.height) / 2)
    return im


def written_card(txt, w=600, h=176):
    """a blank card on which the text gets written; returns fn(p) -> image"""
    base = K.card(w, h, '', C['white'])
    lines = ['Crea una regla', 'de desempate']
    ims = [K.text(l, 46, C['ink'], 'black') for l in lines]
    lh = 58
    top = (h - (lh + ims[1].height)) / 2
    tot = sum(i.width for i in ims)

    def fn(p):
        im = base.copy()
        left = p * tot
        for k, li in enumerate(ims):
            show = max(0, min(li.width, left))
            left -= li.width
            if show <= 0: break
            comp(im, li.crop((0, 0, int(show), li.height)), (w - li.width) / 2, top + k * lh)
        return im
    return fn


def pencil():
    w, h = 40, 210
    p = Pad(w, h)
    p.rrect((4, 30, w - 4, h - 40), 6, C['yellow'])
    p.rrect((4, 6, w - 4, 34), 8, '#f39cba')
    p.rect((4, 28, w - 4, 40), C['grey'])
    p.poly([(4, h - 42), (w - 4, h - 42), (w / 2, h - 2)], '#f3d9b0')
    p.poly([(w / 2 - 6, h - 16), (w / 2 + 6, h - 16), (w / 2, h - 2)], C['ink'])
    return p.done()


def die(v, size=96):
    p = Pad(size, size)
    p.rrect((0, 0, size, size), 18, C['white'])
    pips = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
            5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}
    for a, b in pips[v]:
        p.circle(size / 2 + a * size * 0.26, size / 2 + b * size * 0.26, size * 0.08, C['ink'])
    return p.done()


def star(size=70):
    import math
    pts = []
    for k in range(10):
        r = size / 2 if k % 2 == 0 else size * 0.22
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((size / 2 + r * math.cos(a), size / 2 + r * math.sin(a)))
    p = Pad(size, size)
    p.poly(pts, C['yellow'])
    return p.done()


def build():
    sc = K.Scene('c01_taxonomia_bloom', header='¿Cómo sabemos que alguien entendió?', concept='Taxonomía de Bloom',
                 number=1, credit='Krathwohl, 2002', duration=44, cover='¿Entendió las reglas?', cover_t=9.5)
    sc.credit_t = 36.4

    p1 = sc.add([K.avatar_front(0, 0.86, look=(0.3, 1)), K.avatar_front(0, 0.86, look=(0.3, 1), mouth='o')],
                *P1, z=1)
    p2 = sc.add(K.avatar_front(2, 0.86, look=(-0.3, 1)), *P2, z=1)
    board = sc.add(board_img(), BOARD[0], BOARD[1], z=2)
    sqs = [sc.add(square(k), SQ_X[k], SQ_Y, z=3, shadow=False) for k in range(4)]
    t1 = sc.add(K.token(C['coral'], 34), SQ_X[0] - 32, SQ_Y - 20, z=6)
    t2 = sc.add(K.token(C['teal'], 34), SQ_X[0] + 30, SQ_Y + 28, z=6)
    scene_parts = [p1, p2, board, *sqs, t1, t2]

    # 0-5 a hand puts the card on the board; the token stays still
    card = sc.add([rule_card('Comprender las reglas', C['white'], C['ink'], 'OBJETIVO'),
                   rule_card('Explica cuándo pierdes un turno', C['teal'], C['white'], 'PÍDELE QUE')],
                  520, CARD_Y, z=8, t_in=0.0)
    card.at(0, x=900, y=1420, r=12, lift=1.0)
    card.to(0.15, 0.85, 'out', x=520, y=CARD_Y, r=-2)
    card.to(0.85, 0.3, 'out', lift=0.0)
    hnd = sc.add(K.hand(0.9, 3, C['coral']), 960, 1560, z=9, r=-20, t_in=0.0, t_out=2.2)
    hnd.to(0.15, 0.85, 'out', x=600, y=CARD_Y + 170)
    hnd.to(1.25, 0.7, 'in', x=980, y=1640)
    sc.sound(1.05, 'tap', 1.0)
    sc.say(0, 5, '¿Cómo sabes si alguien entendió las reglas de un juego?')

    # 5-12 the card turns over: explain; a speech bubble by the player
    card.to(7.0, 0.55, 'inout', flip=1.0)
    sc.sound(7.0, 'paper', 0.9)
    bub = sc.add(K.bubble(380, 116, 'Si caes en rojo, pierdes un turno.', size=34, tail='bl'), 500, 470, z=20,
                 t_in=8.6, t_out=12.3)
    bub.pop(8.6, 0.4)
    bub.fade(11.9, 0.35)
    p1.at(8.6, face=1).at(11.6, face=0)
    sc.sound(8.6, 'pop', 0.5)
    sc.say(5, 12, 'Pídele que explique qué pasa cuando cae en la casilla roja.')

    # 12-22 closer: a move on the board, the red square, the other player takes the turn
    sc.cam.to(12.1, 1.0, x=520, y=965, zoom=1.3)
    t1.to(13.4, 0.45, 'inout', arc=60, x=SQ_X[1] - 10, y=SQ_Y)
    t1.to(14.2, 0.45, 'inout', arc=60, x=SQ_X[2] - 10, y=SQ_Y)
    sc.sound(13.85, 'token', 1.0)
    sc.sound(14.65, 'token', 1.0)
    chip = sc.add(K.pill('TURNO', C['ink'], C['white'], 26, (16, 8)), SQ_X[2] - 10, SQ_Y - 70, z=12, t_in=15.6, t_out=22.0)
    chip.pop(15.6, 0.35)
    chip.to(16.9, 0.8, 'inout', arc=50, x=SQ_X[0] + 30, y=SQ_Y - 30)
    t2.to(17.9, 0.4, 'inout', arc=40, y=SQ_Y + 18)
    sc.sound(16.9, 'paper', 0.6)
    sc.sound(18.2, 'token', 0.7)
    sc.label(19.3, 22.0, 'Aplica la regla', x=540, y=470, size=46, fill=C['coral'])
    sc.say(12, 22, 'Ahora dale una jugada. Si cae en rojo y le cede el turno a la otra persona, podemos ver cómo aplica la regla.')

    # 22-33 a tie; a blank card: create a tie-break rule, then try it
    sc.cam.to(22.0, 0.8, x=540, y=960, zoom=1.0)
    t1.to(22.2, 0.55, 'inout', arc=70, x=SQ_X[3] - 30, y=SQ_Y - 22)
    t2.to(22.4, 0.7, 'inout', arc=90, x=SQ_X[3] + 30, y=SQ_Y + 26)
    sc.sound(22.75, 'token', 0.9)
    sc.sound(23.1, 'token', 0.9)
    tie = sc.add(K.pill('EMPATE', C['red'], C['white'], 28, (18, 9)), SQ_X[3], SQ_Y - 112, z=12, t_in=23.3, t_out=33.0)
    tie.pop(23.3, 0.35)
    card.to(23.6, 0.5, 'in', x=-300, r=-14)
    card.t_out = 24.2
    blank = sc.add(K.Sprite(None, 520, CARD_Y, z=8, fn=written_card('Crea una regla de desempate'), steps=40))
    blank.t_in = 24.0
    blank.at(24.0, x=1000, y=1400, r=10, lift=1.0)
    blank.to(24.0, 0.7, 'out', x=520, y=CARD_Y, r=1)
    blank.to(24.6, 0.25, 'out', lift=0.0)
    sc.sound(24.75, 'tap', 0.9)
    pen = sc.add(pencil(), 330, CARD_Y - 40, z=14, r=28, t_in=25.2, t_out=28.1)
    pen.at(25.2, a=0.0).to(25.2, 0.2, a=1.0)
    blank.to(25.4, 2.3, 'lin', p=1.0)
    pen.to(25.4, 1.15, 'lin', x=700, y=CARD_Y - 62)
    pen.at(26.55, x=360, y=CARD_Y - 4).to(26.55, 1.15, 'lin', x=690, y=CARD_Y - 4)
    pen.to(27.75, 0.3, 'in', a=0.0, y=CARD_Y - 80)
    sc.sound(25.4, 'pencil', 0.9)
    sc.sound(26.55, 'pencil', 0.9)
    seq1, seq2 = [6, 2, 4, 1, 3], [1, 4, 2, 6, 5]
    d1 = sc.add([die(v) for v in seq1], SQ_X[3] - 62, 1004, z=13, t_in=28.2, t_out=33.0)
    d2 = sc.add([die(v) for v in seq2], SQ_X[3] + 56, 1004, z=13, t_in=28.3, t_out=33.0)
    for d, t0 in ((d1, 28.2), (d2, 28.3)):
        d.at(t0, a=0.0, lift=1.0, r=-60).to(t0, 0.15, a=1.0)
        d.to(t0, 0.8, 'out', face=4.0, r=12, lift=0.0)
        sc.sound(t0 + 0.8, 'tap', 0.6)
    st = sc.add(star(70), SQ_X[3] + 30, SQ_Y + 26 - 70, z=15, t_in=29.6, t_out=33.0)
    st.pop(29.6, 0.4)
    t2.to(29.5, 0.4, 'out', lift=0.6)
    sc.sound(29.6, 'reveal', 0.7)
    sc.say(22, 33, 'También podemos pedirle que invente una regla de desempate y la pruebe en la mesa. Ahí estamos pidiendo otra tarea.')

    # 33-44 open shot: three cards under «Bloom»
    for sp in scene_parts + [blank]:
        sp.to(33.0, 0.6, 'inout', a=0.0)
    sc.cam.to(33.0, 0.8, x=540, y=960, zoom=0.96)
    head = sc.add(K.pill('Bloom', C['ink'], C['white'], 58, (44, 16)), 520, 560, z=30, cam=False)
    head.pop(33.5, 0.4)
    sc.sound(33.5, 'pulse', 0.8)
    verbs = [('Explica', 'Comprender', C['teal']), ('Aplica', 'Aplicar', C['coral']), ('Crea', 'Crear', C['yellow'])]
    for k, (v, lvl, fill) in enumerate(verbs):
        ink = C['ink'] if fill == C['yellow'] else C['white']
        im = K.card(262, 196, '', fill)
        tv = K.text(v, 54, ink)
        tl = K.text(lvl.upper(), 22, ink, 'black')
        comp(im, tv, (262 - tv.width) / 2, 52)
        comp(im, tl, (262 - tl.width) / 2, 128)
        c = sc.add(im, 222 + 290 * k, 880 - 70 * k, z=31, cam=False, r=[-3, 2, -2][k])
        c.drop(34.4 + 0.8 * k, 0.4)
        sc.sound(34.45 + 0.8 * k, 'tap', 0.8)
    sc.music_down(41.2, 45, 0.35)
    sc.say(33, 44, 'Bloom nos ayuda a definir qué queremos que la persona haga. Cuando armes una actividad, prueba escribir qué tendría que hacer para mostrarlo.')
    return sc


if __name__ == '__main__':
    K.main(build)
