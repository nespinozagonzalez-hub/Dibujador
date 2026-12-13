"""q04 -- ¿CUÁNTO VALE CADA COSA?: equations whose unknowns are emojis. After the countdown the answer replaces
the '?', the equations shrink to the top and the worked solution appears line by line, so the reel doubles as a
short explainer. Background: Blueprint (an inked tracing contact-printed on ferro-prussiate paper; the card is a
drawing frame with a pencilled grid).
    python3 q04_ecuaciones.py [--layout v|h]"""
import quiz as Q

WHITE, YEL, RED = '#f3f6ff', '#ffd84a', '#ff7b6b'

ROUNDS = [
    dict(category='NIVEL 1 · FÁCIL', think=12,
         rows=['🍎 + 🍎 + 🍎 = 30', '🍎 + 🍌 + 🍌 = 18', '🍌 − 🥥 = 2', '🥥 + 🍎 + 🍌 = ?'],
         answer=16,
         steps=[['🍎', '= 30 ÷ 3 =', '10'], ['🍌', '= (18 − 10) ÷ 2 =', '4'], ['🥥', '= 4 − 2 =', '2'],
                ['2 + 10 + 4 =', '16']]),
    dict(category='NIVEL 2 · DIFÍCIL', think=15,
         rows=['🍎 + 🍐 = 7', '🍐 + 🍞 = 9', '🍞 + 🍖 = 10', '🍖 + 🍎 = ?'],
         answer=8,
         steps=[['Fila 1 − fila 2 + fila 3'], ['🍐', 'y', '🍞', 'se cancelan'], ['🍎 + 🍖 =', '7 − 9 + 10 =', '8']]),
]


class Ecuaciones(Q.Quiz):
    name = 'q04_ecuaciones_emoji'
    title = ('¿CUÁNTO VALE', 'CADA COSA?')
    label = 'RETO'
    intro_icon, outro_icon = '🧮', '🏆'
    theme = dict(title=WHITE, title2=YEL, ink=WHITE, soft='#c9d6ff', accent=YEL, good=YEL, bad=RED,
                 pill_fill=YEL, pill_ink='#173a8a', bar=YEL, bar_hot=RED, badge=WHITE, badge_ink='#173a8a',
                 track=(243, 246, 255, 60), brand=WHITE)

    def rounds(self, long=False):
        return [Q.EquationRound(d['rows'], d['answer'], d['steps'], d['category'], think=d['think']) for d in ROUNDS]

    def intro_lines(self, n):
        return [('Cada emoji es un número', 'big', 'ink'), ('Nivel fácil y nivel difícil', 'mid', 'accent')]

    def outro_lines(self, n):
        return [('¿Te salieron las dos?', 'big', 'ink'), ('Comenta cómo lo resolviste', 'mid', 'accent'),
                (f'Más retos en {Q.BRAND}', 'small', 'soft')]

    def paint(self, L):
        from blueprint import Blueprint
        W, H = L.W, L.H
        x0, y0, x1, y1 = L.card
        bp = Blueprint(W, H, seed=17)
        if L.v:
            bp.border(34, 26, W - 34, H - 26, zones=(4, 8))
        else:
            bp.border(40, 26, W - 40, H - 26, zones=(8, 4))
        # the card: a drawing frame with a pencilled grid
        step = 46
        xx = x0 + step
        while xx < x1 - 4:
            bp.pencil([(xx, y0 + 6), (xx, y1 - 6)], 0.7)
            xx += step
        yy = y0 + step
        while yy < y1 - 4:
            bp.pencil([(x0 + 6, yy), (x1 - 6, yy)], 0.7)
            yy += step
        bp.box(x0, y0, x1, y1, 'heavy')
        bp.box(x0 + 10, y0 + 10, x1 - 10, y1 - 10, 'thin')
        # dimensions and drafting furniture around it
        bp.dim((x0, y1), (x1, y1), -34, text=f'{x1 - x0}', size=12)
        bp.dim((x1, y1), (x1, y0), -30 if L.v else -32, text=f'{y1 - y0}', size=12)
        if L.v:
            bp.north(150, 1640, 34)
            bp.circle(900, 1660, 70, 'medium'); bp.circle(900, 1660, 46, 'thin', dash=(8, 5))
            bp.centerline([(810, 1660), (990, 1660)]); bp.centerline([(900, 1570), (900, 1750)])
            bp.text('HOJA 1 DE 2', 540, 1840, 13, 'mm')
            bp.red_text('¡sin calculadora!', 300, 1730, 34, rot=4)
        else:
            bp.north(130, 930, 30)
            bp.circle(1790, 330, 62, 'medium'); bp.circle(1790, 330, 40, 'thin', dash=(8, 5))
            bp.centerline([(1710, 330), (1870, 330)]); bp.centerline([(1790, 250), (1790, 410)])
            bp.text('HOJA 1 DE 2', 140, 300, 12, 'mm')
            bp.red_text('¡sin calculadora!', 1700, 560, 28, rot=8)
        bp.stain(W - 120, H - 140, 50)
        for x, y in ((18, 14), (W - 18, 14), (18, H - 14), (W - 18, H - 14)):
            bp.tack(x, y)
        return bp.render()


if __name__ == '__main__':
    Q.main(Ecuaciones)
