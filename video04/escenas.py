"""Los 44 planos del video 4, armados con las piezas de arte. Cada función recibe (D, S): duración del bloque e inicio de cada frase,
y devuelve una lista de cortes [(segundo en que entra, Escena), …]. Las posiciones están en píxeles de 1920×1080."""
import math
import random
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from motor2d import (AMARILLO, H, HUESO, OLA, ORO, ROJO, W, Capa, Escena, Texto, arte, bgr, fondo, fu, funde, golpe_texto, haz, neblina, pantalla, polvo,
                     rebote, ss, tr, xx, yy)

FRIO = (1.18, .80, .60)       # luz de televisor
ROJA = (.34, .36, 1.05)       # cuarto oscuro
TELE = ((255, 214, 170), 0, 5)
SOL = ((120, 190, 255), -5, 4)
sen, cos = math.sin, math.cos


def temblor(t, k=1.0):
    """Parpadeo de luz de televisor."""
    v = 1 + k * (.07 * sen(t * 23) * sen(t * 9.1) + .05 * sen(t * 41 + 1))
    return (v, v, v)


def fila(noms, y, h, paso, p, x0=W / 2, sem=0, desv=10, **k):
    r = random.Random(sem)
    n = len(noms)
    return [Capa(q, x0 + (i - (n - 1) / 2) * paso + r.uniform(-desv, desv), y, h * r.uniform(.97, 1.03), p, resp=.004, fase=r.uniform(0, 6), **k) for i, q in enumerate(noms)]


def curso(pose, orden):
    return [f"curso_c{i}_{pose}" for i in orden]


def tiza(txt, x, y, tam, t0, vel, col=(232, 238, 236), p=1.0):
    """Texto a tiza que se escribe letra por letra. Devuelve (capas, función con la posición de la punta)."""
    f = fu("tiza", tam)
    capas, pun, r = [], [], np.random.default_rng(len(txt))
    for i, c in enumerate(txt):
        x0 = x + f.getlength(txt[:i])
        if c != " ":
            an = int(f.getlength(c) + tam * .5)
            im = Image.new("L", (an, int(tam * 1.7)))
            ImageDraw.Draw(im).text((tam * .25, tam * 1.15), c, font=f, fill=255, anchor="ls")
            a = np.asarray(im, np.float32)
            g = cv2.resize(r.random((a.shape[0] // 2, a.shape[1] // 2)).astype(np.float32), (a.shape[1], a.shape[0]))
            a = a * np.clip(.45 + g * .95, 0, 1)
            q = np.dstack([np.full(a.shape, v, np.float32) for v in col] + [a]).astype(np.uint8)
            capas.append(Capa(q, x0 - tam * .25 + an / 2, y - tam * 1.15 + a.shape[0] / 2, a.shape[0], p, "c", a=lambda t, s=t0 + i * vel: tr(t, s, s + vel * 1.2), zmax=1))
        pun.append((x0 + f.getlength(c), y - tam * .25))

    def punta(t):
        u = min(len(txt) - 1, max(0, (t - t0) / vel))
        i = int(u)
        a = (x, y - tam * .2) if i == 0 else pun[i - 1]
        w = u - i
        return a[0] + (pun[i][0] - a[0]) * w, a[1] + tam * .22 * sen(t * 26)
    return capas, punta


def plano(col, w=64, h=64):
    q = np.zeros((h, w, 4), np.uint8)
    q[..., :3] = bgr(col)
    q[..., 3] = 255
    return q


SALA = (1.30, 1.27, 1.25)


@lru_cache(None)
def sala_apagada():
    """El salón de actos con el televisor apagado."""
    q = arte("01_reunion_fondo").copy()
    e = q.shape[1] / W
    u, v = (np.arange(q.shape[1]) / e - TV[0]) / (TV[2] / 2 + 4), (np.arange(q.shape[0]) / e - TV[1]) / (TV[3] / 2 + 4)
    m = np.clip((1 - (np.abs(u)[None] ** 5 + np.abs(v)[:, None] ** 5)) * 5, 0, 1)[..., None]
    q[..., :3] = (q[..., :3] * (1 - m) + np.float32((26, 20, 17)) * m).astype(np.uint8)
    return q


def filas_ola(base=0, tinte=(.92, .70, .56), n=3):
    """El público de espaldas frente al televisor, tres filas."""
    a = fila(curso("espaldas_ola", (4, 7, 2, 8, 6, 5, 4, 2, 7)), 1010 + base, 330, 205, 1.12, sem=1, tinte=[v * .8 for v in tinte], rim=TELE)
    b = fila(curso("espaldas_ola", (8, 5, 4, 7, 2, 6, 3)), 1215 + base, 470, 282, 1.3, sem=2, tinte=[v * .66 for v in tinte], rim=TELE)
    c = fila(curso("espaldas_ola", (2, 6, 7, 4, 8)), 1500 + base, 700, 420, 1.6, sem=3, tinte=[v * .5 for v in tinte], rim=TELE)
    return (a + b + c) if n == 3 else (a + b)


TV = (937, 478, 150, 118)


# ------------------------------------------------------------------ A · la pantalla

def tele_cerca(z0, z1, D, encendido=lambda t: 1.0, luz=None):
    return Escena([Capa("01_reunion_fondo", W / 2, H / 2, 1500, 1, "c", blur=16, tinte=(.75, .64, .58), zmax=1), Capa("02_televisor", 1070, 876, 2400, 1, "c", tinte=(.95, .80, .70), zmax=1.1),
                   pantalla(960, 540, 800, 610, encendido, fuerza=1.35)], [(0, 960, 560, z0), (1, 960, 545, z1)], D, luz=luz)


def A00(D, S):
    return [(0, tele_cerca(1.0, 1.16, D, luz=lambda t: (tr(t, 0, .7),) * 3))]


def A01(D, S):
    return [(0, Escena([fondo("01_reunion_fondo", tinte=SALA), pantalla(*TV, fuerza=1.9)] + filas_ola(), [(0, 940, 480, 2.1), (.62, 955, 530, 1.10), (1, 960, 540, 1.0)], D, luz=lambda t: temblor(t, .6), post=[polvo(40, (255, 220, 190), fuerza=.3)]))]


def caras(D, x0, x1, z0=1.0, z1=1.06, h=1010, y=1100):
    return Escena([fondo("01_reunion_fondo", blur=18, tinte=(.62, .5, .42)), Capa("03_caras_a", W / 2, y, h, 1, dx=lambda t: x0 + (x1 - x0) * t / D, tinte=(1.0, .86, .78), resp=.003, zmax=1.4)],
                  [(0, 960, 560, z0), (1, 960, 545, z1)], D, luz=lambda t: temblor(t, 1.5), post=[polvo(30, (255, 220, 190), fuerza=.3)])


def A02(D, S):
    return [(0, caras(D, 215, -215))]


def A03(D, S):
    a, b, c = S[:3]
    e1 = Escena([fondo("19_pasillo", blur=12, tinte=(.8, .72, .66)), Capa("17_saludo_c", 1330, 1130, 1060, 1.1, rim=SOL, resp=.004)], [(0, 990, 520, 1.02), (1, 1010, 500, 1.10)], b,
                textos=[golpe_texto("UN", 110, 470, 150, HUESO, .2), golpe_texto("SALUDO", 110, 680, 235, HUESO, .2)])
    e2 = Escena([fondo("23_muro", blur=9, tinte=(.45, .42, .42)), Capa("21_tarjeta_x", 1320, 560, 540, 1.1, "c", esc=lambda t: 1.7 - .7 * rebote(t / .3), rot=lambda t: -.16 + .10 * tr(t, 0, .3) - .012 * t)],
                [(0, 960, 540, 1.0), (1, 990, 540, 1.09)], c - b, textos=[golpe_texto("UN", 110, 470, 150, HUESO, .12), golpe_texto("CARNÉ", 110, 680, 235, HUESO, .12)], vibra=lambda t: 9 * max(0, 1 - abs(t - .28) / .25))
    e3 = Escena([fondo("23_muro", blur=4, tinte=(.62, .55, .56)), Capa("23_delator_b", 1390, 1130, 960, 1.15, rim=SOL, resp=.004)], [(0, 960, 560, 1.0), (1, 1020, 520, 1.08)], D - c,
                textos=[golpe_texto("UN", 110, 470, 150, HUESO, .12), golpe_texto("DELATOR", 110, 680, 235, ROJO, .12)])
    return [(0, e1), (b - .05, e2), (c - .05, e3)]


def A04(D, S):
    return [(0, Escena([fondo("01_reunion_fondo", blur=2, tinte=SALA), pantalla(*TV, fuerza=1.9), Capa("31_silueta_a", 940, 1130, 860, 1.25, rim=((255, 205, 160), 3, 3), resp=.003)] + fila(curso("espaldas_ola", (5, 8, 2, 7, 4, 6)), 1420, 560, 360, 1.7, sem=8, tinte=(.2, .15, .12), blur=5),
                        [(0, 960, 560, 1.0), (1, 942, 470, 1.32)], D, luz=lambda t: temblor(t, .8)))]


def A05(D, S):
    return [(0, Escena([fondo("04_cuarto_fondo", blur=7), Capa("06_nora_camara", 1210, 1130, 1010, 1.15, resp=.004)], [(0, 940, 560, 1.0), (1, 1080, 500, 1.2)], D,
                       luz=lambda t: temblor(t, .3), post=[polvo(26, (90, 100, 255), fuerza=.35)], textos=[rot("NORA · 16 AÑOS · PERSONAJE FICTICIO", D)]))]


def rot(t, D):
    return Texto(t, 96, 118, fu("mono", 28), HUESO, 5, a=.35, z=min(D - .1, 5.2), caja=(12, 13, 17, 190))


def A06(D, S):
    sube = lambda t: 1 - rebote(min(1, t / 2.2)) if t < 2.2 else 0
    cap = [fondo("18_ola_fondo"),
           Capa("18_ola_3", 1375, 1010, 930, 1.05, dy=lambda t: 760 * sube(t) + 9 * sen(t * 1.6), dx=lambda t: 160 * sube(t) - 14 * t, rot=lambda t: .012 * sen(t * 1.3)),
           Capa("18_ola_2", 420, 1070, 420, 1.2, dy=lambda t: 320 * sube(t * .9) + 12 * sen(t * 1.8 + 1), dx=lambda t: 26 * t),
           Capa("18_ola_1", 1000, 1170, 390, 1.45, dy=lambda t: 200 * sube(t) + 14 * sen(t * 2 + 2), dx=lambda t: -30 * t, zmax=1.2)]
    f1, f2, txt = fu("bold", 190), fu("bold", 330), []
    x = 110
    for i, c in enumerate("LA TERCERA"):
        txt.append(Texto(c, x, 268, f1, "#1C3F47", a=1.0 + i * .07, fi=.12, sombra=False, sube=18)) if c != " " else 0
        x += f1.getlength(c)
    x = 104
    for i, c in enumerate("OLA"):
        txt.append(Texto(c, x, 545, f2, "#1C6670", a=1.85 + i * .12, fi=.14, sombra=False, sube=24))
        x += f2.getlength(c)
    txt.append(Texto("El profesor que convirtió su clase en una dictadura", W / 2, 1016, fu("semi", 58), HUESO, ancla="m", a=2.7, fi=.4))
    return [(0, Escena(cap, [(0, 960, 540, 1.0), (1, 960, 540, 1.07)], D, textos=txt, luz=lambda t: (tr(t, 0, .3) * (1 - tr(t, D - .4, D)),) * 3, vin=.4))]


# ------------------------------------------------------------------ B · una clase normal

def B01(D, S):
    es, _ = tiza("Historia", 1090, 345, 150, -9, .01)
    e = lambda cam, d, tx=(): Escena([fondo("13_pizarra")] + es + [Capa("26_mesa", 1010, 1010, 330, 1.05, sombra=330), Capa("ref_profe_sentado", 1050, 985, 660, 1.07, resp=.006, rot=lambda t: .012 * sen(t * 1.4), rim=SOL)]
                                    + fila(curso("espaldas", (6, 1, 4, 7, 8, 5)), 1420, 640, 350, 1.4, sem=4, desv=22, tinte=(.8, .8, .84), rim=((140, 205, 255), 4, 5)),
                                    cam, d, post=[haz((60, 120, 170), -120, -80, .55, 1900, .13, .55), polvo(50, (170, 215, 255), fuerza=.45)], textos=tx, luz=(lambda t: (tr(t, 0, .4),) * 3) if tx else None)
    return [(0, e([(0, 900, 560, 1.0), (1, 980, 540, 1.1)], S[2], [rot("PALO ALTO, CALIFORNIA · 1967", S[2] + .4)])), (S[2] - .1, e([(0, 1030, 520, 1.55), (1, 1045, 500, 1.75)], D - S[2]))]


def B02(D, S):
    a = Escena([fondo("10_sala_desorden", blur=6)] + fila(curso("suelto", (3, 6, 7, 2, 1)), 1520, 1130, 480, 1.2, sem=5, tinte=(.95, .95, .97), rim=SOL), [(0, 860, 540, 1.04), (1, 1060, 530, 1.10)], S[1],
               post=[polvo(40, (170, 215, 255), fuerza=.4)])
    f = [fondo("10_sala_desorden", blur=9, tinte=(.85, .85, .88)), Capa("11_pregunta_a", 1000, 1130, 1010, 1.15, rim=SOL, resp=.004, rot=lambda t: .008 * sen(t * 1.7))]
    b = Escena(f, [(0, 960, 560, 1.0), (1, 975, 530, 1.10)], S[3] - S[1], post=[polvo(30, (170, 215, 255), fuerza=.4)])
    c = Escena(f, [(0, 960, 420, 1.5), (1, 965, 400, 1.72)], D - S[3], luz=lambda t: (1 - .25 * tr(t, .3, 2),) * 3, color=.85)
    return [(0, a), (S[1] - .1, b), (S[3] - .1, c)]


def B03(D, S):
    return [(0, Escena([fondo("13_pizarra", blur=8), Capa("12_profe_c", 960, 1130, 990, 1.15, rim=SOL, resp=.004)], [(0, 930, 560, 1.0), (.4, 945, 520, 1.12), (1, 960, 420, 1.55)], D,
                       luz=lambda t: tuple(1 - k * tr(t, S[1] - .5, D - .8) for k in (.42, .52, .55))))]


# ------------------------------------------------------------------ C · disciplina

def C01(D, S):
    x = S[1] - .1
    return [(0, Escena([fondo("10_sala_desorden"), fondo("10_sala_orden", a=lambda t: tr(t, x, x + .55), tinte=(.94, .9, .9))], [(0, 960, 600, 1.12), (.45, 960, 590, 1.09), (1, 960, 560, 1.0)], D,
                       textos=[rot("DISCIPLINA", D)], post=[polvo(40, (170, 215, 255), fuerza=.35)], luz=lambda t: (tr(t, 0, .3),) * 3, vibra=lambda t: 5 * max(0, 1 - abs(t - x - .4) / .3)))]


def C02(D, S):
    b, c = S[1] - .1, S[2] - .1
    e1 = Escena([fondo("10_sala_orden", blur=7, tinte=(.72, .7, .74)), Capa("14_postura_c", 960, 1075, 880, 1.1, rim=SOL, resp=.003, sombra=0)], [(0, 960, 500, 1.02), (1, 960, 470, 1.14)], b)
    e2 = Escena([fondo("15_pies_a"), fondo("15_pies_b", a=lambda t: tr(t, .38, .50))], [(0, 960, 560, 1.12), (1, 960, 610, 1.2)], c - b, vibra=lambda t: 12 * max(0, 1 - abs(t - .5) / .2))
    e3 = Escena([fondo("15_manos")], [(0, 960, 520, 1.02), (1, 960, 560, 1.18)], D - c)
    return [(0, e1), (b, e2), (c, e3)]


def crono(t, D):
    im = cv2.resize(arte("16_cronometro"), (749, 965))
    return im


@lru_cache(None)
def aguja():
    q = np.zeros((600, 600, 4), np.uint8)
    im = Image.new("RGBA", (600, 600))
    d = ImageDraw.Draw(im)
    d.polygon([(292, 340), (308, 340), (303, 92), (297, 92)], fill=(168, 40, 38, 255))
    d.ellipse([282, 282, 318, 318], fill=(60, 44, 30, 255))
    q[:] = np.asarray(im)[..., [2, 1, 0, 3]]
    return q


def C03(D, S):
    c = S[2] - .1
    paso = lambda t: abs(sen(t * 3.6))
    e1 = Escena([fondo("13_pizarra", tinte=(.86, .84, .86)), Capa("ref_profe_cronometro", 960, 1000, 800, 1.1, dx=lambda t: -430 + 190 * t, dy=lambda t: -12 * paso(t), rot=lambda t: .014 * sen(t * 3.6), sombra=170, rim=SOL)]
                + fila(curso("espaldas", (2, 7, 8, 4, 6, 2, 7)), 1440, 640, 310, 1.42, sem=6, desv=2, tinte=(.74, .74, .8), rim=((140, 205, 255), 4, 5)), [(0, 800, 555, 1.04), (1, 1100, 545, 1.10)], c)
    k = 860 / 965
    e2 = Escena([fondo("13_pizarra", blur=9, tinte=(.55, .55, .6)), Capa("16_cronometro", 1370, 560, 860, 1.1, "c", rot=lambda t: .01 * sen(t * 2)),
                 Capa(aguja(), 1370, 560 + 96 * k, 520 * k, 1.1, "c", rot=lambda t: (int(t * 5) / 5 + .2 * rebote((t * 5 % 1) * 3)) * .75)], [(0, 960, 540, 1.0), (1, 1000, 540, 1.09)], D - c,
                textos=[golpe_texto("3", 170, 640, 520, ORO, .25), golpe_texto("PALABRAS", 420, 560, 150, HUESO, .45), golpe_texto("O MENOS", 420, 650, 84, HUESO, .75)])
    return [(0, e1), (c, e2)]


def C04(D, S):
    o = (3, 6, 1, 4, 7, 2, 5, 8)
    x = lambda t: 960 - 760 * (t / D)
    k = dict(sem=7, desv=4, rim=SOL)
    a = fila(curso("recto", o), 1560, 1180, 430, 1.15, x0=1340, **k)
    b = fila(curso("recto_ola", o), 1560, 1180, 430, 1.15, x0=1340, **k)
    for i, (p, q) in enumerate(zip(a, b)):
        p.dx = q.dx = lambda t: -780 * ss(t / D)
        q.a = lambda t, i=i: tr(t, S[1] - .5 + (i - 2.5) * .18, S[1] + (i - 2.5) * .18)
    cap = [fondo("10_sala_orden", blur=8, tinte=(.8, .78, .8))]
    for p, q in zip(a, b):
        cap += [p, q]
    return [(0, Escena(cap, [(0, 960, 520, 1.03), (1, 960, 520, 1.08)], D, post=[polvo(30, (170, 215, 255), fuerza=.35)]))]


def C05(D, S):
    c = .95
    fl = lambda t: math.exp(-max(0, t - .5) * 7) if t >= .5 else 0
    e1 = Escena([fondo("10_sala_orden", blur=12, tinte=(.6, .58, .6)), Capa("09_camara", 960, 600, 980, 1.1, "c", dy=lambda t: 8 * tr(t, .42, .5) - 8 * tr(t, .55, .75))], [(0, 960, 540, 1.0), (1, 960, 540, 1.08)], c,
                post=[lambda x, t: x + 255 * fl(t)])
    e2 = Escena([fondo("10_sala_orden", blur=8, tinte=(.85, .82, .84)), Capa("ref_nora_baja_camara", 960, 1500, 1330, 1.15, rim=SOL, resp=.004)], [(0, 960, 540, 1.0), (1, 960, 500, 1.13)], D - c, post=[lambda x, t: x + 150 * math.exp(-t * 6)])
    return [(0, e1), (c, e2)]


# ------------------------------------------------------------------ D · comunidad

def D01(D, S):
    v = .052
    l1, p1 = tiza("Fuerza por la disciplina", 330, 400, 158, S[1] - .1, v)
    l2, p2 = tiza("Fuerza por la comunidad", 330, 610, 158, S[2] - .1, v)

    def mano(t):
        if t < S[2] - .5:
            return p1(t)
        a, b = p1(t), p2(t)
        u = tr(t, S[2] - .5, S[2] - .1)
        return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
    h = 380
    w = h * 860 / 464
    m = Capa("13_mano_tiza", w * .48, h * .24, h, 1.0, "c", dx=lambda t: mano(t)[0] + 260 * (1 - tr(t, 0, S[1] - .1)), dy=lambda t: mano(t)[1] + 420 * (1 - tr(t, 0, S[1] - .1)) + 700 * tr(t, D - .9, D - .2))
    return [(0, Escena([fondo("13_pizarra")] + l1 + l2 + [m], [(0, 860, 420, 1.16), (.5, 960, 440, 1.12), (1, 980, 470, 1.04)], D, textos=[rot("COMUNIDAD", D)], vin=.65, luz=lambda t: (tr(t, 0, .3),) * 3))]


def D02(D, S):
    return [(0, Escena([fondo("23_muro", blur=2), Capa("20_bandera_a", 975, 62, 890, 1.0, "techo", a=.5, tinte=(0, 0, 0), blur=16, rot=lambda t: .015 * sen(t * 1.5), dy=lambda t: -1000 * (1 - rebote(t / .7))),
                        Capa("20_bandera_a", 950, 40, 890, 1.1, "techo", rot=lambda t: .018 * sen(t * 1.5), ex=lambda t: 1 + .012 * sen(t * 2.1), dy=lambda t: -1000 * (1 - rebote(t / .7)), zmax=1.4)],
                       [(0, 960, 540, 1.0), (1, 960, 520, 1.12)], D, post=[haz((40, 90, 130), 2000, -60, 2.6, 2300, .2, .5)]))]


def pasillo_filas(pose, orden, tinte=(1, 1, 1), nora=False, blur=0):
    c, j = [], 0
    for s in (.30, .40, .53, .72, 1.0, 1.42):
        for lado in (-1, 1):
            n = f"curso_c{orden[j % len(orden)]}_{pose}"
            if nora and s == 1.0 and lado == 1:
                n = "ref_nora_ola"
            c.append(Capa(n, 945 + lado * 520 * s, 545 + 470 * s, 610 * s, .55 + .75 * s, tinte=[v * (.72 + .28 * min(1, s)) for v in tinte], rim=SOL if s > .5 else None, resp=.004, fase=j, sombra=95 * s, blur=blur + (3 if s > 1.2 else 0)))
            j += 1
    return c


def D03(D, S):
    b = S[2] - .1
    e1 = Escena([fondo("23_muro", blur=6, tinte=(.9, .85, .85)), Capa("17_saludo_c", 960, 1140, 1060, 1.12, rim=SOL, resp=.004)], [(0, 960, 520, 1.0), (.3, 940, 530, 1.1), (1, 810, 600, 1.7)], b)
    e2 = Escena([fondo("19_pasillo")] + pasillo_filas("saludo_ola", (1, 4, 3, 6, 7, 8, 2, 5), nora=True), [(0, 945, 545, 1.0), (1, 945, 560, 1.22)], D - b, post=[polvo(40, (170, 215, 255), fuerza=.4)])
    return [(0, e1), (b, e2)]


# ------------------------------------------------------------------ E · acción

def E01(D, S):
    g, c = S[1] - .05, S[2] - .1
    cae = lambda i: (lambda t: 1.6 - .6 * rebote((t - .1 - i * .16) / .32))
    al = lambda i: (lambda t: tr(t, .1 + i * .16, .22 + i * .16))
    gir = lambda t: ss((t - g) / .55)
    cap = [fondo("23_muro", blur=10, tinte=(.46, .44, .46))]
    for i, x in enumerate((430, 960, 1490)):
        r = (-.07, .02, .06)[i]
        som = dict(tinte=(0, 0, 0), blur=16)
        if i != 1:
            cap += [Capa("21_tarjeta_frente", x + 14, 566, 300, 1, "c", a=lambda t, f=al(i): .5 * f(t), esc=cae(i), rot=lambda t, r=r: r, **som), Capa("21_tarjeta_frente", x, 545, 300, 1.0, "c", a=al(i), esc=cae(i), rot=lambda t, r=r: r, tinte=(.9, .92, .94))]
        else:
            cap += [Capa("21_tarjeta_x", x + 14, 566, 300, 1, "c", a=lambda t: .5 * al(1)(t), esc=cae(1), **som),
                    Capa("21_tarjeta_frente", x, 545, 300, 1.05, "c", a=lambda t: al(1)(t) * (gir(t) < .5), esc=cae(1), ex=lambda t: max(.03, cos(math.pi * gir(t))), rot=lambda t: .02),
                    Capa("21_tarjeta_x", x, 545, 300, 1.05, "c", a=lambda t: float(gir(t) >= .5), ex=lambda t: max(.03, -cos(math.pi * gir(t))), rot=lambda t: .02, zmax=2.6)]
    e1 = Escena(cap, [(0, 960, 540, 1.0), (.42, 960, 540, 1.03), (1, 960, 545, 1.75)], c, textos=[rot("ACCIÓN", c)], suave=True, luz=lambda t: (tr(t, 0, .3),) * 3, vibra=lambda t: 7 * max(0, 1 - abs(t - g - .5) / .2))
    fil = fila(curso("recto_ola", (4, 7, 1, 8, 5)), 1500, 1050, 390, 1.15, sem=9, desv=4, tinte=(.8, .8, .86), rim=SOL)
    lin = lambda t: 960 + 700 * sen((t - .2) * .95 - 1.2)

    def foco(x, t):
        m = np.exp(-(((xx - lin(t)) / 270) ** 2 + ((yy - 480) / 620) ** 2) * .9)
        return x * (.34 + 1.0 * m)[..., None]
    e2 = Escena([fondo("23_muro", blur=5, tinte=(.8, .75, .75))] + fil, [(0, 960, 540, 1.0), (1, 960, 520, 1.1)], D - c, post=[foco])
    return [(0, e1), (c, e2)]


def E02(D, S):
    b = S[2] - .1
    base = lambda: [fondo("23_muro", blur=1.5, tinte=(.85, .8, .8)),
                    Capa("23_delator_b", 1130, 1130, 900, .9, a=.62, tinte=(0, 0, 0), blur=14, esc=lambda t: 1.0 + .16 * t),
                    Capa("23_delator_b", 860, 1130, 900, 1.15, rim=SOL, resp=.004, zmax=1.9)]
    return [(0, Escena(base(), [(0, 960, 560, 1.0), (1, 940, 530, 1.13)], b)), (b, Escena(base(), [(0, 1030, 400, 1.75), (1, 1055, 390, 2.0)], D - b, luz=lambda t: (.95, .86, .84)))]


def E03(D, S):
    s = lambda t: sen(t * 5.2)
    return [(0, Escena([fondo("19_pasillo", blur=3)] + pasillo_filas("recto_ola" if 0 else "saludo_ola", (3, 6, 2, 8, 5, 4, 7, 1), blur=2)[:8] + [Capa("22_escolta_a", 950, 1420, 1240, 1.2, dy=lambda t: -14 * abs(s(t)), dx=lambda t: 5 * s(t), rot=lambda t: .008 * s(t), esc=lambda t: .86 + .055 * t, rim=SOL)],
                       [(0, 950, 550, 1.0), (1, 950, 540, 1.08)], D))]


@lru_cache(None)
def _disco():
    v, u = np.mgrid[-1:1:92j, -1:1:92j]
    q = np.zeros((92, 92, 4), np.uint8)
    q[..., :3] = bgr("#2F98A4")
    q[..., 3] = np.clip(1 - np.hypot(u, v), 0, 1) ** .8 * 235
    return q


def E04(D, S):
    r = random.Random(4)
    cap = [fondo("24_patio")]
    b = S[1] - .1
    pts = []
    for j in range(11):
        for i in range(22):
            x, y = 194 + i * 73, 172 + j * 73
            if (1180 < x < 1690 and y < 420) or (310 < x < 610 and 440 < y < 760):
                continue
            pts.append((x, y, math.hypot((x - 960), (y - 540) * 1.3)))
    pts.sort(key=lambda p: p[2] + r.uniform(-40, 40))
    for n, (x, y, d) in enumerate(pts):
        k = r.randint(1, 8)
        t0 = .1 + .02 * n if n < 28 else b - .3 + 2.2 * (n - 28) / len(pts)
        h, ro = 60, r.uniform(-.5, .5)
        sale = lambda t, t0=t0: rebote((t - t0) / .35)
        a = lambda t, t0=t0: float(t > t0)
        giro = lambda t, ro=ro: ro * (1 - tr(t, b, b + 1.5)) + math.pi
        tur = b + .1 + d / 520
        cap.append(Capa("24_figura_1", x + 14, y + 16, h, 1, "c", a=lambda t, a=a: .42 * a(t), tinte=(0, 0, 0), blur=7, esc=sale))
        cap.append(Capa(_disco(), x, y, 128, 1, "c", a=lambda t, a=a, u=tur: .75 * a(t) * tr(t, u, u + .3), zmax=1))
        cap.append(Capa(f"24_figura_{k}", x, y, h, 1.02, "c", a=lambda t, a=a, u=tur: a(t) * (1 - tr(t, u + .1, u + .25)), esc=sale, rot=giro))
        cap.append(Capa(f"24_figura_ola_{k}", x, y, h, 1.02, "c", a=lambda t, a=a, u=tur: a(t) * tr(t, u, u + .2), esc=sale, rot=giro))
    f = lambda t: 1.75 - .75 * ss(t / (b + 1.4))
    osc = lambda x, t: x * (1 - .55 * tr(t, S[2] - .2, S[2] + .2) * np.clip(1.15 - np.hypot((xx - 960) / 760, (yy - 560) / 330), 0, 1)[..., None])
    e = Escena(cap, [(0, 960, 560, 1.9), (.32, 960, 550, 1.5), (.75, 960, 540, 1.0), (1, 960, 540, 1.02)], D, post=[osc],
               textos=[golpe_texto("+200", 960, 640, 380, ORO, S[2] - .1, ancla="m"), Texto("ESTUDIANTES, SEGÚN JONES", 960, 730, fu("mono", 40), HUESO, 5, "m", a=S[2] + .15)])
    return [(0, e)]


# ------------------------------------------------------------------ F · los rompeolas

def F01(D, S):
    atras = fila(curso("recto_ola", (5, 2, 8, 3, 7, 4)), 1290, 900, 330, 1.05, sem=11, desv=6, blur=5, tinte=(.62, .62, .66))
    del atras[2:4]
    lado = [Capa("curso_c7_espaldas_ola", 250, 1650, 1320, 1.7, blur=11, tinte=(.42, .42, .46)), Capa("curso_c4_espaldas_ola", 1700, 1650, 1320, 1.7, blur=11, tinte=(.42, .42, .46))]
    return [(0, Escena([fondo("10_sala_orden", blur=9, tinte=(.75, .73, .76))] + atras + [Capa("25_alumna_a", 960, 1140, 990, 1.2, rim=SOL, resp=.004)] + lado, [(0, 960, 560, 1.0), (.4, 960, 540, 1.1), (1, 960, 430, 1.45)], D,
                       textos=[rot("LOS ROMPEOLAS", D)], post=[polvo(30, (170, 215, 255), fuerza=.35)], luz=lambda t: (tr(t, 0, .3),) * 3))]


def F02(D, S):
    s = lambda t: .92 - .42 * ss(t / D * .9)
    k = dict(esc=s, dy=lambda t: -(1 - s(t)) * 470 - 7 * abs(sen(t * 5.5)), dx=lambda t: 5 * sen(t * 5.5), sombra=150, rim=((140, 205, 255), 4, 5))
    im = lambda t: int(t * 5.5 / math.pi) % 2
    return [(0, Escena([fondo("19_pasillo"), Capa("ref_alumna_camina", 950, 1040, 800, 1.0, a=lambda t: 1.0 - im(t), **k), Capa("ref_alumna_camina_b", 950, 1040, 800, 1.0, a=lambda t: float(im(t)), **k)], [(0, 945, 560, 1.0), (1, 945, 560, 1.12)], D,
                       post=[polvo(40, (170, 215, 255), fuerza=.45)]))]


def F03(D, S):
    b = S[2] - .1
    cap = [fondo("26_biblioteca", blur=3.5), Capa("ref_alumna_escucha", 620, 1290, 880, 1.15, rim=SOL, resp=.005), Capa("ref_biblio_habla", 1260, 1330, 1120, 1.15, flip=True, rim=((120, 190, 255), 5, 4), resp=.004, rot=lambda t: .012 * sen(t * 1.5)),
           Capa("26_mesa", 760, 1330, 470, 1.4, blur=6, tinte=(.6, .6, .62))]
    po = [haz((60, 120, 170), 60, -60, .75, 2000, .14, .6), polvo(60, (170, 215, 255), fuerza=.5)]
    return [(0, Escena(cap, [(0, 1010, 560, 1.0), (1, 940, 545, 1.12)], b, post=po)), (b, Escena(cap, [(0, 700, 470, 1.5), (1, 660, 450, 1.7)], D - b, post=po))]


def F04(D, S):
    X = lambda t: 1960 - 960 * (1 - (1 - min(1, t / (D - 1.2))) ** 2.2)

    def luces(out, t, cam):
        fx, fy, z = cam
        cx, sy = (X(t) - fx) * z + W / 2, (880 - fy) * z + H / 2
        for dx_, r, f in ((-318, 34, 1.0), (-190, 40, 1.0), (-255, 260, .33)):
            q = np.exp(-(((xx - cx - dx_ * z) / r) ** 2 + ((yy - sy) / r) ** 2) / 2)
            out += np.float32((130, 205, 255)) * (q * f)[..., None]
        dx, dy = cx - 250 * z - xx, yy - sy
        m = np.exp(-((dy - dx * .10) / (18 + np.abs(dx) * .17)) ** 2) * np.clip(dx / 60, 0, 1) * np.clip(1 - dx / 1250, 0, 1) ** 1.2
        out += np.float32((70, 125, 165)) * (m * .62)[..., None]
    return [(0, Escena([fondo("27_estacionamiento"), Capa("27_auto", 0, 1010, 400, 1.0, dx=X, dy=lambda t: 1.6 * sen(t * 27) * (1 - tr(t, D - 1.8, D - 1.2)), tinte=(.72, .58, .52), sombra=330), luces], [(0, 1060, 580, 1.10), (1, 930, 560, 1.0)], D,
                       post=[neblina((120, 98, 84), .52, .55)], suave=False))]


@lru_cache(None)
def cartel():
    """El cartel entero, sacado del plano en que lo arrancan (la esquina que tapa la mano se completa con papel de la otra)."""
    q = arte("29_arranca_a")
    hh, ww = q.shape[:2]
    x0, x1, y0, y1 = int(ww * .3285), int(ww * .7195), int(hh * .122), int(hh * .717)
    q = q[y0:y1, x0:x1].astype(np.float32)
    h, w = q.shape[:2]
    v, u = np.mgrid[0:1:h * 1j, 0:1:w * 1j]
    m = np.clip((u - .80) / .05, 0, 1) * np.clip((.36 - v) / .05, 0, 1)
    q = q * (1 - m[..., None]) + q[:, ::-1] * m[..., None]
    q[..., 3] = 255
    return q.clip(0, 255).astype(np.uint8)


@lru_cache(None)
def papa_con_cartel():
    q = arte("ref_papa_escalera").astype(np.float32)
    h, w = q.shape[:2]
    z = q[: int(h * .13), int(w * .52):]
    sat = z[..., :3].max(2) - z[..., :3].min(2)
    m = (np.clip((z[..., :3].mean(2) - 120) / 25, 0, 1) * np.clip((95 - sat) / 20, 0, 1))[..., None]
    z[..., :3] = z[..., :3] * (1 - m) + z[..., :3] * np.float32((.28, .74, .92)) * m
    return q.clip(0, 255).astype(np.uint8)


def F05(D, S):
    c = S[2] - .1
    noche = (1.05, .82, .72)
    cap = [fondo("23_muro", tinte=(1.15, .80, .66))]
    for i, (x, y, r) in enumerate(((250, 300, -.05), (640, 245, .03), (1020, 290, -.02), (1720, 270, .05))):
        t0 = .15 + i * .62
        cap += [Capa(cartel(), x + 10, y + 14, 255, 1, "c", a=lambda t, t0=t0: .5 * tr(t, t0, t0 + .1), tinte=(0, 0, 0), blur=9, rot=lambda t, r=r: r),
                Capa(cartel(), x, y, 255, 1.0, "c", a=lambda t, t0=t0: tr(t, t0, t0 + .08), esc=lambda t, t0=t0: 1.35 - .35 * rebote((t - t0) / .28), rot=lambda t, r=r: r + .008 * sen(t * 1.4 + r * 90), tinte=(.95, .88, .88))]
    cap += [Capa(papa_con_cartel(), 1330, 1065, 800, 1.1, tinte=noche, rim=((150, 205, 255), 4, 3), rot=lambda t: .006 * sen(t * 2.3), sombra=190), Capa("ref_alumna_cartel", 960, 1065, 600, 1.12, tinte=noche, rim=((150, 205, 255), 4, 3), rot=lambda t: .015 * sen(t * 1.9), sombra=130)]

    def linterna(x, t):
        lx, ly = 960 + 420 * sen(t * .8 - .8), 330 + 50 * sen(t * 1.3)
        m = np.exp(-(((xx - lx) / 560) ** 2 + ((yy - ly) / 400) ** 2))
        return x * (np.float32((.62, .60, .62)) + np.float32((.30, .50, .60)) * m[..., None])
    e1 = Escena(cap, [(0, 780, 480, 1.14), (.6, 990, 500, 1.1), (1, 990, 545, 1.0)], c, post=[linterna])
    d = D - c
    fir, _ = tiza("Los Rompeolas", 560, 830, 200, S[3] - c - .1, .065, col=(70, 190, 236), p=1.05)
    e2 = Escena([fondo("23_muro", blur=2, tinte=(1.0, .72, .60)), Capa(cartel(), 974, 412, 560, 1, "c", a=.55, tinte=(0, 0, 0), blur=18, rot=lambda t: -.02), Capa(cartel(), 960, 390, 560, 1.05, "c", rot=lambda t: -.02 + .006 * sen(t * 1.7), zmax=1.3)] + fir, [(0, 960, 540, 1.0), (1, 960, 550, 1.1)], d,
                post=[lambda x, t: x * (.72 + .55 * np.exp(-(((xx - 960) / 620) ** 2 + ((yy - 480) / 480) ** 2)))[..., None]])
    return [(0, e1), (c, e2)]


def pedazo(i):
    """Un trozo de cartel con borde irregular."""
    q, r = cartel(), np.random.default_rng(i + 3)
    h, w = q.shape[:2]
    n = 330
    y, x = int((h - n) * (.1 + .4 * (i // 2))), int((w - n) * (.45 + .5 * (i % 2)))
    q = q[y:y + n, x:x + n].copy()
    an = (np.arange(4) + r.uniform(-.28, .28, 4)) * math.pi / 2
    ve = np.stack([np.cos(an), np.sin(an)], 1) * r.uniform(.6, 1, (4, 1)) * n * .48 + n / 2
    pts = np.concatenate([ve[k] + (ve[(k + 1) % 4] - ve[k]) * np.linspace(0, 1, 9)[:-1, None] for k in range(4)]) + r.uniform(-7, 7, (32, 2))
    m = np.zeros((n, n), np.uint8)
    cv2.fillPoly(m, [np.int32(pts)], 255, cv2.LINE_AA)
    q[..., 3] = m
    return q


def F06(D, S):
    b, c = S[0] + .15, S[1] - .05
    e1 = Escena([fondo("29_arranca_a")], [(0, 960, 520, 1.0), (1, 990, 500, 1.05)], b)
    e2 = Escena([fondo("29_arranca_b", dx=lambda t: 5 * sen(t * 40) * math.exp(-t * 5))], [(0, 990, 500, 1.06), (1, 1000, 510, 1.11)], c - b, vibra=lambda t: 14 * math.exp(-t * 7))
    ped = []
    for i in range(6):
        q = pedazo(i)
        vx, vr, t0 = (-1) ** i * (60 + 34 * i), (-1) ** i * (1.2 + .3 * i), .1 * i
        ped.append(Capa(q, 980 + 60 * i, 330 + 40 * (i % 3), 210, 1.2, "c", dx=lambda t, vx=vx: vx * t, dy=lambda t, i=i, t0=t0: 330 * max(0, t - t0) ** 1.5 + 0 * i, rot=lambda t, vr=vr: vr * t, zmax=1))
    e3 = Escena([fondo("29_arranca_c")] + ped, [(0, 960, 520, 1.12), (1, 960, 540, 1.0)], D - c, vibra=lambda t: 16 * math.exp(-t * 6), color=.9, luz=lambda t: (1 - .85 * tr(t, D - c - .7, D - c),) * 3)
    return [(0, e1), (b, e2), (c, e3)]


# ------------------------------------------------------------------ G · la reunión

def G01(D, S):
    b = S[1] - .1
    base = [fondo("13_pizarra", tinte=(.86, .8, .8)), Capa("20_bandera_a", 800, 95, 450, 1.0, "techo", rot=lambda t: .01 * sen(t * 1.2)),
            Capa("ref_profe_firme", 1190, 1010, 800, 1.1, sombra=120, rim=SOL, resp=.004), Capa("ref_guardia_firme", 1470, 1000, 790, 1.08, sombra=110, rim=SOL, resp=.004, fase=2)]
    fil = fila(curso("espaldas_ola", (4, 7, 2, 8, 6, 7, 4)), 1440, 640, 310, 1.42, sem=12, desv=2, tinte=(.72, .72, .78), rim=((140, 205, 255), 4, 5))
    c = S[2] - .1
    t2 = Escena([fondo("13_pizarra", blur=8, tinte=(.5, .48, .5)), Capa("12_profe_c", 1290, 1130, 990, 1.15, rim=SOL, resp=.004)], [(0, 960, 550, 1.0), (1, 1040, 500, 1.15)], c - b, textos=[golpe_texto("MOVIMIENTO", 120, 520, 170, HUESO, .15), golpe_texto("NACIONAL", 120, 680, 170, ORO, .4)])
    t3 = tele_cerca(.8, .92, D - c)
    t3.libre = True
    return [(0, Escena(base + fil, [(0, 980, 560, 1.0), (1, 1080, 520, 1.13)], b, textos=[rot("LA REUNIÓN", b + .5)], luz=lambda t: (tr(t, 0, .3),) * 3)), (b, t2), (c, t3)]


def G02(D, S):
    return [(0, Escena([fondo("01_reunion_fondo", tinte=SALA), pantalla(*TV, fuerza=1.9)] + filas_ola(), [(0, 960, 540, 1.0), (1, 942, 500, 1.55)], D, luz=lambda t: temblor(t, .6), post=[polvo(40, (255, 220, 190), fuerza=.3)]))]


def G03(D, S):
    b, c = S[1] - .1, S[2] - .1
    e1 = caras(b, -230, -200, 1.0, 1.04, 960, 1250)
    e1.textos = [golpe_texto("1 MINUTO", 960, 205, 170, HUESO, .1, ancla="m")]
    e2 = caras(c - b, 230, 180, 1.0, 1.06, 960, 1250)
    e2.textos = [golpe_texto("2 MINUTOS", 960, 205, 170, ORO, .1, ancla="m")]
    return [(0, e1), (b, e2), (c, tele_cerca(1.05, 1.5, D - c))]


def G04(D, S):
    b = S[2] - .05
    cap = lambda up: [fondo("01_reunion_fondo", blur=4, tinte=(1.1, 1.0, .97)), pantalla(*TV, fuerza=1.9)] + [Capa("36_grita_b", 960, 1130, 900, 1.15, a=(lambda t: float(t > S[1] - .1)) if up else None, dy=(lambda t: 560 * (1 - rebote((t - S[1] + .1) / .55))) if up else None, rim=TELE, rot=lambda t: .014 * sen(t * 6), tinte=(.95, .84, .78), zmax=1.9)] \
        + fila(curso("espaldas_ola", (4, 7, 2, 8, 6, 5, 7)), 1330, 520, 300, 1.35, sem=13, tinte=(.62, .48, .40), rim=TELE)
    return [(0, Escena(cap(True), [(0, 960, 560, 1.0), (1, 960, 520, 1.1)], b, luz=lambda t: temblor(t, .8))), (b, Escena(cap(False), [(0, 975, 360, 1.7), (1, 985, 340, 1.85)], D - b, luz=lambda t: temblor(t, .8), vibra=lambda t: 9 * math.exp(-t * 4)))]


def G05(D, S):
    x = S[0] + .15
    on = lambda t: 1 - tr(t, x, x + .35) if t < x + .35 else 0.0
    luz = lambda t: tuple(v * (1 - .62 * tr(t, x, x + .5)) for v in temblor(t, 1 - tr(t, x, x + .2)))
    return [(0, Escena([fondo("01_reunion_fondo", blur=9, tinte=(1.05, .95, .9)), Capa("02_televisor", 800, 1075, 1000, 1.05, tinte=(1.0, .88, .8), sombra=250), pantalla(800 - 43, 1075 - 1000 + 352, 338, 258, on, p=1.05, fuerza=1.5),
                        Capa("ref_profe_apaga", 1290, 1075, 880, 1.1, flip=True, rim=((255, 214, 170), 6, 2), tinte=(.72, .62, .56), sombra=200, dx=lambda t: 60 * (1 - tr(t, 0, x)))], [(0, 960, 560, 1.0), (1, 900, 500, 1.2)], D, luz=luz))]


def G06(D, S):
    b, c = S[2] - .1, S[3] - .15
    par = lambda t: .86 + .10 * sen(t * 47) * sen(t * 19) + .04 * sen(t * 88)
    ini = S[0] + .5
    q = arte("30_multitud")
    q = q[: int(q.shape[0] * .92), 300:-300]
    e1 = Escena([Capa(sala_apagada(), W / 2, H / 2, H, 1, "c", tinte=(.8, .74, .74), zmax=1.5), Capa(q, 955, 268, 262, 1.0, "c", a=lambda t: tr(t, ini, ini + .3) * par(t), sumar=False, zmax=2.2)] + filas_ola(tinte=(.62, .56, .53)),
                [(0, 960, 560, 1.0), (1, 956, 380, 1.6)], b, post=[haz((190, 200, 205), 957, 1900, -math.pi / 2, 1900, .13, .16, lambda t: tr(t, ini, ini + .3) * par(t)), polvo(50, (215, 220, 225), (.3, .1, .7, .9), fuerza=.5)],
                luz=lambda t: (.45 + .55 * tr(t, ini, ini + .4),) * 3)
    d = D - b
    g = filas_ola()
    k = c - b
    for f in g:
        f.a = lambda t: tr(t, k, k + .7)
    e2 = Escena([Capa("30_multitud", W / 2, H / 2 + 88, 1262, 1.0, "c", zmax=1.35, a=lambda t: par(t)), Capa(sala_apagada(), W / 2, H / 2, H, 1, "c", a=lambda t: tr(t, k, k + .7), tinte=(1.15, 1.08, 1.05), zmax=1.5)] + g, [(0, 960, 500, 1.0), (1, 960, 540, 1.13)], d, vin=.7)
    return [(0, e1), (b, e2)]


def G07(D, S):
    par = lambda t: .90 + .08 * sen(t * 47) * sen(t * 19)
    return [(0, Escena([fondo("32_sala_vacia", blur=5, tinte=(.95, .88, .88)), Capa("ref_guardia_llora", 960, 1090, 940, 1.15, rim=((225, 215, 205), 6, 3), tinte=(.82, .76, .74), sombra=260, rot=lambda t: .006 * sen(t * 3.1), resp=.006)], [(0, 960, 560, 1.0), (1, 975, 440, 1.42)], D,
                       post=[haz((150, 155, 160), -100, 200, .12, 2300, .15, .4, par)], luz=lambda t: (1 - tr(t, D - .5, D),) * 3))]


# ------------------------------------------------------------------ H · el negativo

def _papel(ww, hh):
    q = np.zeros((hh, ww, 4), np.uint8)
    q[..., :3] = (214, 224, 236)
    q[..., 3] = 255
    return q


@lru_cache(None)
def copia(n, velada=False):
    """Una foto revelada: papel, borde y la imagen adentro, virada al rojo del cuarto."""
    w, h = 960, 640
    im = cv2.resize(arte({1: "10_sala_orden", 2: "19_pasillo", 3: "24_patio", 4: "13_pizarra"}[n])[..., :3], (w, int(w * .5625)))
    im = cv2.resize(im, (int(w * h / im.shape[0]), h))[:, :w].astype(np.float32)

    def pega(nom, x, y, alto, flip=False):
        q = arte(nom)
        q = q[:, ::-1] if flip else q
        q = cv2.resize(q, (int(q.shape[1] * alto / q.shape[0]), alto), interpolation=cv2.INTER_AREA).astype(np.float32)
        x0, y0 = int(x - q.shape[1] / 2), int(y - alto)
        a0, b0, a1, b1 = max(0, x0), max(0, y0), min(w, x0 + q.shape[1]), min(h, y0 + alto)
        z, s = im[b0:b1, a0:a1], q[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
        z[:] = z * (1 - s[..., 3:] / 255) + s[..., :3] * s[..., 3:] / 255
    if n == 1:
        pega("14_postura_c", 480, 640, 410)
    elif n == 2:
        pega("17_saludo_c", 480, 660, 560)
    elif n == 3:
        r = random.Random(2)
        for j in range(5):
            for i in range(10):
                pega(f"24_figura_ola_{r.randint(1, 8)}", 90 + i * 88, 130 + j * 110, 62)
    else:
        pega("ref_profe_firme", 420, 640, 520)
        pega("ref_guardia_firme", 640, 640, 510)
    g = im.mean(2)
    g = np.clip((g - 20) * 1.25, 0, 255)
    if velada:
        g = 150 + (cv2.GaussianBlur(g, (0, 0), 16) - 110) * .35
    out = np.zeros((h + 90, w + 90, 4), np.float32)
    out[..., :3], out[..., 3] = (196, 210, 226), 255
    out[45:-45, 45:-45, :3] = g[..., None] * np.float32((.80, .88, .96)) + 14
    return out.clip(0, 255).astype(np.uint8)


def H01(D, S):
    k = S[1] - .1
    cap = [fondo("04_cuarto_fondo", blur=9, tinte=(.8, .8, .8)), Capa("07_cuerda", 960, 105, 95, 1.1, "c", esc=lambda t: 1.75)]
    for i, (n, x, y, h) in enumerate(((3, 235, 185, 385), (2, 835, 205, 400), (1, 1435, 195, 385), (4, 2020, 165, 385))):
        ro = lambda t, i=i: .022 * sen(t * 1.25 + i * 1.7) + (-.02, .015, -.01, .02)[i]
        t0 = k + .35 * i
        c = dict(p=1.1, ancla="techo", rot=ro, tinte=(.34, .37, .92))
        cap += [Capa(copia(n), x, y, h, zmax=1.5, **c), Capa(copia(n, True), x, y, h, zmax=1.5, a=lambda t, t0=t0: .97 * tr(t, t0, t0 + .9), **c)]
        pin = arte("07_foto_1")
        hh, ww = pin.shape[:2]
        cap.append(Capa(pin[: int(hh * .235), int(ww * .46):int(ww * .57)], x, y - 58, 108, 1.1, "techo", rot=ro, tinte=(.6, .62, 1.0)))
    return [(0, Escena(cap, [(0, 780, 480, 1.18), (1, 1130, 500, 1.18)], D, textos=[rot("EL NEGATIVO", D)], luz=lambda t: tuple(v * tr(t, 0, .4) for v in temblor(t, .3)), post=[polvo(26, (90, 100, 255), fuerza=.35)]))]


def H02(D, S):
    b = S[1] - .1
    pos = lambda t: rebote(t / .42)
    cap = [fondo("23_muro", blur=7, tinte=(.62, .60, .64)), Capa("33_diario", 985, 590, 800, 1, "c", a=.6, tinte=(0, 0, 0), blur=22, esc=lambda t: 1.4 - .4 * pos(t), rot=lambda t: -.05),
           Capa("33_diario", 960, 560, 800, 1.08, "c", esc=lambda t: 1.9 - .9 * pos(t), rot=lambda t: -.05 - .35 * (1 - pos(t)), tinte=(1.5, 1.28, .98), a=lambda t: tr(t, 0, .12))]
    osc = lambda x, t: x * (1 - .68 * tr(t, b - .1, b + .15))
    return [(0, Escena(cap, [(0, 960, 540, 1.0), (1, 960, 540, 1.16)], D, post=[osc], vibra=lambda t: 12 * max(0, 1 - abs(t - .4) / .22),
                       textos=[Texto("THE CUBBERLEY CATAMOUNT · ABRIL DE 1967", 96, 118, fu("mono", 28), HUESO, 5, a=.7, z=b + .1, caja=(12, 13, 17, 190)), golpe_texto("PASÓ.", 960, 660, 400, HUESO, b, ancla="m")]))]


def H03(D, S):
    b = S[2] - .1
    cap = [fondo("32_sala_vacia", tinte=(1.25, 1.22, 1.2)), Capa("ref_profe_agotado", 1010, 985, 520, 1.08, sombra=170, tinte=(.95, .87, .85), rim=((235, 215, 195), -4, 3), resp=.007)]
    po = [polvo(50, (225, 215, 205), (.4, .2, 1, 1), fuerza=.45)]
    return [(0, Escena(cap, [(0, 960, 540, 1.0), (1, 985, 600, 1.22)], b, post=po, color=.85)), (b, Escena(cap, [(0, 1010, 640, 1.75), (1, 1005, 620, 1.95)], D - b, post=po, color=.8, luz=lambda t: (1 - tr(t, D - b - .5, D - b),) * 3))]


PX, PY, PW, PH = 960, 478, 1000, 600


def bandeja(rev, color, cam, D, cae=False, luz=None):
    """La bandeja con el papel; rev(t) revela la última foto y color(t) la pasa a color."""
    pap = Capa(_papel(PW, PH), PX, PY, PH, 1.0, "c", esc=(lambda t: 1.5 - .5 * ss(t / .7)) if cae else None, a=(lambda t: tr(t, 0, .15)) if cae else None,
               rot=(lambda t: -.10 * (1 - ss(t / .8)) + .006 * sen(t * 1.3)) if cae else (lambda t: .006 * sen(t * 1.3)), tinte=(.30, .33, .84), zmax=1.2)
    f = arte("34_ultima_foto")
    f = f[: int(f.shape[0] * .84), :]
    f = f[:, int(f.shape[1] * .10):int(f.shape[1] * .93), :3].astype(np.float32)
    iw, ih = PW - 56, PH - 56
    esc = f.shape[1] / iw
    f = f[: int(ih * esc)] if f.shape[0] >= ih * esc else f
    g = np.clip((f @ np.float32((.114, .587, .299)) - 14) * 1.2, 0, 255)
    bn = np.dstack([np.dstack([g * .42, g * .46, g * 1.0]), np.full(g.shape, 255)]).clip(0, 255).astype(np.uint8)
    co = np.dstack([f * 1.12, np.full(g.shape, 255)]).clip(0, 255).astype(np.uint8)
    h_ = f.shape[0] / esc
    kw = dict(x=PX, y=PY, h=h_, p=1.0, ancla="c", rot=lambda t: .006 * sen(t * 1.3), zmax=3.2)
    capas = [fondo("05_bandeja_fondo"), pap]
    if rev:
        capas += [Capa(bn, a=rev, **kw), Capa(co, a=color, **kw)]
    my, mx = yy, xx

    def agua(x, t):
        k = 1 - (color(t) if color else 0)
        if k < .02:
            return x
        a = 2.4 * k
        q = cv2.remap(x, mx + a * np.sin(my / 46 + t * 1.6), my + a * np.sin(mx / 58 + t * 1.3), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        b = np.clip(np.sin(mx / 150 + my / 95 + t * .8) * np.sin(mx / 90 - my / 170 - t * .6) - .72, 0, 1) * 45 * k
        return q + b[..., None] * np.float32((.3, .32, 1))
    return Escena(capas, cam, D, post=[agua], luz=luz or (lambda t: temblor(t, .3)))


def H04(D, S):
    return [(0, bandeja(None, None, [(0, 960, 520, 1.0), (1, 960, 500, 1.12)], D, cae=True, luz=lambda t: tuple(v * tr(t, 0, .3) for v in temblor(t, .3))))]


def H05(D, S):
    return [(0, bandeja(lambda t: tr(t, .3, 3.0), lambda t: tr(t, 4.0, 5.3), [(0, 960, 500, 1.12), (.38, 960, 485, 1.28), (.80, 966, 410, 2.75), (1, 966, 405, 2.9)], D))]


def H06(D, S):
    return [(0, Escena([fondo("04_cuarto_fondo", blur=8), Capa("06_nora_camara", 960, 1130, 1010, 1.15, resp=.004, zmax=1.9)], [(0, 960, 470, 1.35), (1, 960, 420, 1.62)], D,
                       luz=lambda t: tuple(v * (1 - tr(t, D - .9, D - .1)) for v in temblor(t, .3)), post=[polvo(26, (90, 100, 255), fuerza=.35)]))]


# ------------------------------------------------------------------ I · hoy

def I01(D, S):
    b, c = S[1] - .1, S[2] - .1
    e1 = Escena([fondo("10_sala_orden"), fondo("35_sala_hoy", a=lambda t: tr(t, .25, 1.1), tinte=(.92, .92, .92))], [(0, 960, 560, 1.0), (1, 960, 565, 1.10)], b, textos=[rot("HOY", 5)], luz=lambda t: (tr(t, 0, .3),) * 3)
    e2 = Escena([fondo("35_sala_hoy", blur=6, tinte=(.82, .82, .84))] + fila(curso("saludo_ola", (3, 4, 1, 8, 5)), 1500, 1130, 400, 1.15, sem=14, desv=6, tinte=(.95, .94, .94)), [(0, 1010, 560, 1.03), (1, 910, 540, 1.09)], c - b)
    e3 = Escena([fondo("35_sala_hoy", blur=7, tinte=(.82, .82, .84))] + fila(curso("saludo_ola", (5, 1, 8, 3)), 1330, 860, 450, 1.02, sem=15, blur=5, tinte=(.78, .76, .76)) + [Capa("ref_alumna_sentada", 960, 1370, 1130, 1.2, resp=.005, rot=lambda t: .012 * sen(t * 1.8))],
                [(0, 960, 560, 1.0), (1, 940, 480, 1.22)], D - c)
    return [(0, e1), (b, e2), (c, e3)]


def I02(D, S):
    a = S[1] - .2
    f1, f2 = fu("bold", 230), fu("semi", 62)
    logo = [golpe_texto("GAMIAULA", 960, 590, 230, HUESO, a + .1, ancla="m"), Texto("la educación, contada sin filtro", 960, 690, f2, ORO, ancla="m", a=S[2] - .1, fi=.5)]
    ap = lambda t: tr(t, a - .15, a)
    return [(0, Escena([fondo("04_cuarto_fondo"), Capa("ref_nora_espaldas", 1500, 960, 620, 1.05, tinte=(.20, .21, .66), rim=((60, 70, 235), -4, 3), resp=.004, sombra=120, a=lambda t: 1 - ap(t)),
                        fondo("04_cuarto_apagado", a=ap)], [(0, 900, 540, 1.08), (1, 960, 540, 1.0)], D, textos=logo, luz=lambda t: (1 - tr(t, D - .5, D),) * 3))]


FUENTES = [("LOS HECHOS", ["Palo Alto Online, 17 de marzo de 2017", "thewavehome.com, preguntas frecuentes de los exalumnos", "The Cubberley Catamount, 7 y 21 de abril de 1967", "Ron Jones, «The Third Wave»"]),
           ("LA FICCIÓN", ["Nora es un personaje inventado.", "Los rostros no corresponden a personas reales. Imágenes creadas con IA."])]


def I03(D, S):
    tx, y = [], 230
    for i, (t, ls) in enumerate(FUENTES):
        tx.append(Texto(t, 960, y, fu("mono", 28), OLA, 7, "m", a=.2 + i * .2, z=D - .1, fo=.5, sombra=False))
        y += 74
        for l in ls:
            tx.append(Texto(l, 960, y, fu("semi", 48), HUESO, ancla="m", a=.3 + i * .2, z=D - .1, fo=.5, sombra=False))
            y += 66
        y += 60
    tx.append(Texto("GAMIAULA", 960, 965, fu("bold", 84), ORO, ancla="m", a=.6, z=D - .1, fo=.5, sombra=False))
    return [(0, Escena([Capa(plano("#0F1116"), W / 2, H / 2, H, 1, "c", ex=lambda t: 2, zmax=1)], [(0, 960, 540, 1.0), (1, 960, 540, 1.0)], D, textos=tx, vin=.3))]
