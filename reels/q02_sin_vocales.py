"""q02 -- ADIVINA SIN VOCALES: a film, an animal, a saying, a country ... with every vowel taken out. At the reveal
the consonants slide apart and the vowels drop in. Background: Aurora (a mesh-gradient aurora with glossy orbs,
and the card a pane of frosted glass over it).
    python3 q02_sin_vocales.py [--layout v|h]"""
import quiz as Q

INK, VIOLET, PINK = '#1d2250', '#6a3df0', '#ff3f86'

ROUNDS = [
    ('EL REY LEÓN', 'PELÍCULA'),
    ('MURCIÉLAGO', 'ANIMAL'),
    ('MÁS VALE TARDE QUE NUNCA', 'DICHO'),
    ('GUATEMALA', 'PAÍS'),
    ('BUSCANDO A NEMO', 'PELÍCULA'),
]


class SinVocales(Q.Quiz):
    name = 'q02_sin_vocales'
    title = ('ADIVINA LA PALABRA', 'SIN VOCALES')
    label = 'RETO'
    intro_icon, outro_icon = '🔤', '🏆'
    theme = dict(title=INK, title2=VIOLET, ink=INK, soft='#4d5385', accent=PINK, vowel=PINK,
                 pill_fill=INK, pill_ink='#ffffff', bar=VIOLET, bar_hot=PINK, badge=INK,
                 track=(29, 34, 80, 40), brand=INK)

    def rounds(self, long=False):
        return [Q.NoVowelRound(a, c, think=6, show=3.5) for a, c in ROUNDS]

    def intro_lines(self, n):
        return [('Faltan las vocales', 'big', 'ink'), ('¿Sabes qué dice?', 'mid', 'accent')]

    def paint(self, L):
        from aurora import Aurora
        W, H = L.W, L.H
        x0, y0, x1, y1 = L.card
        a = Aurora(W, H, seed=8)
        if L.v:
            blobs = [(140, 180, 520, 420, '#ffb28c', 1.0), (980, 120, 520, 380, '#bba2ff', 1.0),
                     (540, 900, 600, 500, '#ff9cc9', 0.7), (100, 1500, 560, 520, '#86cbff', 1.0),
                     (1000, 1700, 560, 460, '#8feccd', 0.9), (900, 1050, 380, 360, '#a7bfff', 0.7)]
            ribbons = [([(-120, 700), (400, 640), (800, 760), (1200, 680)], 70, '#fff8f0', 1.3),
                       ([(-100, 1640), (500, 1580), (1200, 1620)], 60, '#c6b2ff', 1.0)]
            orbs = [(930, 520, 92, ('#fff0dc', '#ffa2b8', '#8e6bff')), (120, 1610, 84, ('#e3f7ff', '#6cc0ff', '#6a55ff')),
                    (985, 1560, 52, ('#f4fff9', '#8fe8c8', '#4f9dff'))]
        else:
            blobs = [(260, 150, 560, 380, '#ffb28c', 1.0), (980, 40, 640, 300, '#ffe29a', 0.8),
                     (1700, 220, 520, 440, '#bba2ff', 1.0), (880, 640, 520, 400, '#ff9cc9', 0.8),
                     (200, 930, 600, 400, '#86cbff', 1.0), (1640, 960, 620, 380, '#8feccd', 0.9)]
            ribbons = [([(-120, 560), (420, 520), (1000, 600), (1500, 600), (2040, 470)], 70, '#fff8f0', 1.4),
                       ([(-100, 1080), (600, 1020), (1300, 1010), (2040, 1000)], 60, '#c6b2ff', 1.0)]
            orbs = [(300, 250, 96, ('#fff0dc', '#ffa2b8', '#8e6bff')), (1640, 820, 100, ('#e3f7ff', '#6cc0ff', '#6a55ff')),
                    (1760, 250, 54, ('#f4fff9', '#8fe8c8', '#4f9dff'))]
        a.backdrop(base='#f6f2fb', blobs=blobs, ribbons=ribbons, grain=0.019)
        a.sparkles(50)
        for cx, cy, r, st in orbs:
            a.orb(cx, cy, r, st)
        a.glass(x0, y0, x1, y1, radius=L.radius, tint=0.62, blur=30)
        return a.composite()


if __name__ == '__main__':
    Q.main(SinVocales)
