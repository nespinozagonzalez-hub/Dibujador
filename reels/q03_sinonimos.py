"""q03 -- ¿CUÁL ES EL SINÓNIMO?: a hard word and three options; in class it is an icebreaker (everyone votes with
one, two or three fingers, or walks to a corner of the room). Background: PastelUI (a flat pastel field, a white
card with a tinted shadow, and the little companions peeking over its edges).
    python3 q03_sinonimos.py [--layout v|h]"""
import quiz as Q

INK, BLUE, GREEN, PINK = '#1b1b1f', '#1f8ff0', '#1fa866', '#f25c92'

ROUNDS = [
    ('EFÍMERO', ['eterno', 'pasajero', 'enorme'], 1, 'Una alegría efímera dura muy poco.'),
    ('PERSPICAZ', ['perezoso', 'despistado', 'agudo'], 2, 'Alguien perspicaz se da cuenta de todo.'),
    ('FRUGAL', ['austero', 'frutal', 'ruidoso'], 0, 'Una comida frugal es sencilla y escasa.'),
    ('INEFABLE', ['inútil', 'indescriptible', 'infiel'], 1, 'Lo inefable no se puede explicar con palabras.'),
    ('ACÉRRIMO', ['agrio', 'dudoso', 'incondicional'], 2, 'Un hincha acérrimo nunca deja a su equipo.'),
]


class Sinonimos(Q.Quiz):
    name = 'q03_sinonimos'
    title = ('¿CUÁL ES EL', 'SINÓNIMO?')
    label = 'PALABRA'
    intro_icon, outro_icon = '🤔', '🏆'
    theme = dict(title=INK, title2=BLUE, ink=INK, soft='#5d6472', accent=BLUE, good=GREEN, bad=PINK,
                 pill_fill=INK, pill_ink='#ffffff', bar=BLUE, bar_hot=PINK, badge=INK, track=(27, 27, 31, 30),
                 brand=INK, option_fill='#ffffff', option_edge='#dfe3ec', option_badge=BLUE, option_ink=INK)

    def rounds(self, long=False):
        return [Q.ChoiceRound(w, o, c, n, think=6, show=3.5) for w, o, c, n in ROUNDS]

    def intro_lines(self, n):
        return [('Elige la palabra', 'big', 'ink'), ('que significa lo mismo', 'mid', 'accent')]

    def outro_lines(self, n):
        return [('¿Cuántas acertaste?', 'big', 'ink'), (f'Comenta tu puntuación: __ / {n}', 'mid', 'accent'),
                (f'Más retos en {Q.BRAND}', 'small', 'soft')]

    def paint(self, L):
        from pastelui import PastelUI
        W, H = L.W, L.H
        x0, y0, x1, y1 = L.card
        ui = PastelUI(W, H, seed=6, keep_stages=False)
        ui.field('lilac', glow=(W * 0.28, H * 0.12), glow_size=(W * 0.9, H * 0.5))
        ui.layer('cloud', z=5)
        ui.cloud(x0 + 110, y0 - 34, 150 if L.v else 130, rot=-6)
        ui.layer('spark', z=5)
        ui.spark(x1 - 30, y1 - 10, 150 if L.v else 124, spin=10)
        ui.layer('critter', z=6)
        px = 11 if L.v else 10
        ui.critter(x1 - 260, y0 - 5.2 * px, px)
        ui.layer('card', z=10)
        ui.card(x0, y0, x1 - x0, y1 - y0, r=L.radius)
        ui.end()
        return ui.composite()


if __name__ == '__main__':
    Q.main(Sinonimos)
