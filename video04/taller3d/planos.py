"""Planos por capas del video 4 (estilo revisado el 22-12-2026)."""
from capas import *
from tomas import en_falda, pone_tv, luz_tv, ambiente_reunion  # noqa: F401


def cerca(objs, x, y, r):
    return [o for o in objs if math.hypot(o.location.x - x, o.location.y - y) < r]


def dist(C, L, p):
    f = np.array(L, float) - np.array(C, float)
    f /= np.linalg.norm(f)
    return float((np.array(p, float) - np.array(C, float)) @ f)


@plano("clase", 7.0)
def _(R):
    S = Sala(0)
    sueltos = [o for o in bpy.data.objects if o.name.startswith(("silla", "libro", "lapiz")) and o.location.z > -5 and o.location.y < 2.2]
    for o in bpy.data.objects:
        if o.name.startswith(("pizarra", "frente", "marco", "repisa", "borrador", "tiza")) or o == S.escritorio:
            o.hide_render = True
    C, L = (1.15, 3.18, 1.44), (-.30, -.6, .98)
    camara(C, L, 30 / SOBRA)
    nom = ["c0", "c7", "c4", "c1", "c5", "c6", "c3", "c0", "c2", "c4", "c1", "c5", "c6", "c7", "c3"]
    capas, usados = [], set()
    gir = dict(boca="sonrisa", boca_v=.3)
    for j, (x, y, g) in enumerate(S.puestos):
        ot = cerca([o for o in sueltos if o.name not in usados and not (o.name.startswith("libro") and o.location.y > 2)], x, y - 0, .30) if False else []
        for o in sueltos:
            q = (o.location.x - x) * -math.sin(g) * 0 + math.hypot(o.location.x - x, o.location.y - (y + (.56 if not o.name.startswith("silla") else 0)))
            if o.name not in usados and q < (.05 if o.name.startswith("silla") else .34):
                ot.append(o); usados.add(o.name)
        b = sentado(g, x, y, boca="sonrisa", boca_v=.25 + .3 * ((j * 3) % 5) / 5, cabeza=(.10 * math.sin(j * 2.3), 0, .04 * math.sin(j * 5)))
        a = Muneco(R[nom[j]], b)
        ve = [(1.1 + j * .77) % 6.4, (4.0 + j * 1.31) % 6.6]
        # hacia dónde queda el que levanta la mano
        hx, hy = S.puestos[2][:2]
        an = max(-.75, min(.75, math.atan2(hx - x, hy - y))) if j > 4 else (-.62 if x < hx else .62)
        if j == 2:
            sube = dict(b, mano_d=(.21, -.10, 1.60), codo_d=(1, -.2, .2), tipo_d="plana", dir_d=(0, -.05, 1), giro_d=0, cabeza=(0, -.10, .03), cejas=(.5, -.1), boca="seria", torso=(-.02, .03, 0))
            habla = [dict(sube, boca="habla", boca_v=v, cabeza=(0, -.10 + .02 * k, .03 - .02 * k)) for k, v in enumerate((.3, .9, .5))]
            seq = [(0, b, 0), (1.3, sube, .75)] + [(3.0 + .17 * k, habla[[0, 1, 2, 1, 0, 2][k % 6]], .12) for k in range(16)] + [(5.8, sube, .15)]
            f = anima(seq, ve)
        elif j in (1, 3, 7, 6, 8):
            m = dict(b, cabeza=(an, .02, b["cabeza"][2]), ojos=(an * .5, 0), cejas=(.2, 0))
            f = anima([(0, b, 0), (2.0 + .22 * (j % 4), m, .5)], ve)
        else:
            f = anima([(0, b, 0)], ve)
        dd = dist(C, L, (x, y - .1, 1))
        capas.append(Capa(f"a{j:02d}", ot, dd, a, f, muestras=8, blur=max(0, (dd - 2.9)) * .35, respira=.0025))
    enc = set(n for n in usados)
    fondo = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in enc and not o.name.startswith("muneco") and not o.hide_render]
    capas.append(Capa("fondo", fondo, 5.6, muestras=24, blur=1.6))
    capas.sort(key=lambda c: -c.dist if c.nombre != "fondo" else -99)
    return dict(capas=capas, focal=foco(30), color=.92, balance=(1.04, 1.0, 1.02), luz=lambda t: 1.14,
                camara=lambda t: (.05 + .30 * suave(t / 7), -.10 + .24 * suave(t / 7), .0))


@plano("sala", 6.0)
def _(R):
    sala_reunion(); telon(T(0, 5.25, 2.1)); ambiente_reunion(1.0)
    luz_tv(520)
    antes = set(bpy.data.objects)
    tv = pone_tv(3.2)
    tele = [o for o in set(bpy.data.objects) - antes if o.type == "MESH"]
    for s in (-1, 1):
        luz("AREA", (s * 5.0, -1.0, 2.4), (0, 0, .9), "#6F9CC4", 90, 1.8)
    C, L = (.35, -4.1, 1.62), (.05, 3.7, 1.34)
    camara(C, L, 32 / SOBRA)
    base = silla("#8A5A34", "#50585A", False); base.location.z = -20
    capas = []
    nom = [f"c{k}_ola" for k in (4, 0, 3, 7, 6, 2, 1, 5)]
    for j in range(5):
        y = 1.6 - 1.05 * j
        objs, act = [], None
        for i in range(9):
            x = (i - 4) * .80 + .20 * (j % 2)
            if abs(x - .1) < .12 and j == 4:
                continue
            objs.append(copia(base, x, y, 0, PI))
            P = en_falda(PI, x, y, boca="seria", cabeza=(.07 * math.sin(i * 3 + j), .03 * math.sin(i + j * 2), .05 * math.sin(i * 7 + j)))
            m = Muneco(R[nom[(i * 3 + j * 5) % 8]], P)
            if (j, i) in ((3, 3), (3, 4), (2, 5)):
                g = {(3, 3): -.95, (3, 4): .85, (2, 5): .6}[(j, i)]
                t0 = {(3, 3): 2.0, (3, 4): 3.0, (2, 5): 4.0}[(j, i)]
                Q = dict(P, cabeza=(g, .02, .04), ojos=(g * .5, 0), cejas=(.4, -.4))
                capas.append(Capa(f"g{j}{i}", [objs.pop()], dist(C, L, (x, y, 1)) - .01, m, anima([(0, P, 0), (t0, Q, .7)], (1.0 + i * .4,)), muestras=10, blur=0))
            else:
                objs.append(m.o)
        dd = dist(C, L, (0, y, 1))
        capas.append(Capa(f"fila{j}", objs, dd, muestras=28, blur=[.6, 0, 0, 0, 4.5][j], respira=.0015))

    def pon_tv(k):
        tv(k)
    capas.append(Capa("tv", tele, dist(C, L, (0, 3.7, 1.3)), pose=lambda t: int(t * 12) % 8, aplica=pon_tv, muestras=16))
    puestos = set(o.name for c in capas for o in c.objs + ([c.actor.o] if c.actor else []))
    capas.append(Capa("fondo", [o for o in bpy.data.objects if o.type == "MESH" and o.name not in puestos and o.location.z > -5], 9.3, muestras=28, blur=.8))
    capas.sort(key=lambda c: -c.dist if c.nombre != "fondo" else -99)
    return dict(capas=capas, focal=foco(32), resplandor=1.0, balance=(1.0, 1.0, 1.06), luz=lambda t: 1.28 + .045 * math.sin(t * 23) * math.sin(t * 7.3) + .02 * math.sin(t * 41),
                camara=lambda t: (.85 * suave(t / 6.2), -.30 * suave(t / 6.2), 0))


def pasillo_ladrillo(largo=18):
    """Pasillo de ladrillo con zócalo verde y focos en el techo, como el del video 1."""
    lad = [arcilla(c, .75, .5, False, .25, .1) for c in ("#8A5530", "#7C4A2A", "#94603A")]
    verde, piso = arcilla("#4F6040", .6, .5, False, .25, .08), arcilla("#6A5442", .42, .3, False, .3, .12)
    suelto(caja(3.6, largo, .1, .02), piso, "piso", T(0, 0, -.05))
    suelto(caja(3.6, largo, .1, .02), arcilla("#6E5E48", .9, .3, False, .3), "techo", T(0, 0, 3.05))
    rs = np.random.RandomState(4)
    for s in (-1, 1):
        suelto(caja(largo, .10, 3.0, .02), arcilla("#4A3020", .9, .3), "muro", T(s * 1.80, 0, 1.5, 0, 0, PI / 2))
        m, pon = grupo()
        ventanas = [y for y in np.arange(-largo / 2 + 1.2, largo / 2 - 1, 2.6)]
        for f in range(18):
            z = 1.17 + f * .105
            for k in range(int(largo / .25)):
                y = -largo / 2 + .125 + k * .25 + (.125 if f % 2 else 0)
                if y > largo / 2 or (1.2 < z < 2.35 and min(abs(y - v) for v in ventanas) < .60) or (z < 2.35 and abs(y - PUERTA) < .62 and s > 0):
                    continue
                pon(caja(.236, .06, .092, .014), lad[rs.randint(3)], T(s * (1.735 + rs.uniform(-.006, .006)), y, z, 0, 0, PI / 2 + rs.uniform(-.012, .012)))
        for k in range(int(largo / .16)):
            y = -largo / 2 + .08 + k * .16
            if s > 0 and abs(y - PUERTA) < .62:
                continue
            pon(caja(.150, .06, 1.08, .014), verde, T(s * 1.72, y, .55, 0, 0, PI / 2 + rs.uniform(-.01, .01)))
        for a, b in ([(-largo / 2, PUERTA - .62), (PUERTA + .62, largo / 2)] if s > 0 else [(-largo / 2, largo / 2)]):
            pon(caja(b - a, .12, .07, .02), verde, T(s * 1.71, (a + b) / 2, 1.12, 0, 0, PI / 2))
            pon(caja(b - a, .10, .12, .02), verde, T(s * 1.70, (a + b) / 2, .06, 0, 0, PI / 2))
        for v in ventanas:
            if s > 0 and abs(v - PUERTA) < 1.2:
                continue
            pon(caja(1.1, .03, 1.1, .01), liso("#12161B", .12, capa=.8), T(s * 1.755, v, 1.78, 0, 0, PI / 2))
            for dy, dz, a, h in ((0, .56, 1.24, .09), (0, -.56, 1.30, .10), (-.57, 0, .09, 1.2), (.57, 0, .09, 1.2), (0, 0, .05, 1.1), (0, 0, 1.1, .05)):
                pon(caja(a, .10, h, .015), verde, T(s * 1.72, v + dy, 1.78 + dz, 0, 0, PI / 2))
        m.objeto("pared")
    m, pon = grupo()
    pon(caja(.98, .07, 2.2, .02), madera("#8A4E26", True), T(1.70, PUERTA, 1.10, 0, 0, PI / 2))
    pon(caja(.50, .09, .60, .02), liso("#15181C", .1, capa=.8), T(1.69, PUERTA, 1.60, 0, 0, PI / 2))
    for dy, dz, a, h in ((-.56, 1.13, .12, 2.3), (.56, 1.13, .12, 2.3), (0, 2.28, 1.24, .12)):
        pon(caja(a, .14, h, .02), verde, T(1.70, PUERTA + dy, dz, 0, 0, PI / 2))
    pon(elipsoide(.035, .035, .035, 16, 12), liso("#B8925A", .3, .9), T(1.62, PUERTA - .36, 1.04))
    m.objeto("puerta")
    suelto(caja(3.6, .12, 3.0, .02), verde, "fondo", T(0, largo / 2, 1.5))
    m, pon = grupo()
    for s in (-1, 1):
        pon(caja(.92, .07, 2.2, .02), madera("#6E4424", True), T(s * .48, largo / 2 - .10, 1.10))
        pon(caja(.50, .09, .75, .02), liso("#20303A", .1, capa=.8, emision=.25), T(s * .48, largo / 2 - .11, 1.55))
        pon(caja(.12, .14, 2.32, .02), verde, T(s * 1.02, largo / 2 - .10, 1.14))
        pon(caja(.05, .05, .30, .01), liso("#B8925A", .3, .9), T(s * .10, largo / 2 - .17, 1.05))
    pon(caja(2.2, .14, .12, .02), verde, T(0, largo / 2 - .10, 2.30))
    m.objeto("salida")
    mundo("#4A4438", .16)
    for k in range(6):
        y = -largo / 2 + 1.7 + k * 2.9
        suelto(caja(1.15, .34, .09, .02), arcilla("#5A4C38", .5, .2), "tubo", T(0, y, 2.97))
        suelto(caja(1.02, .24, .04, .01), liso("#FFE2A8", .5, emision=5.0), "luz", T(0, y, 2.91))
        luz("AREA", (0, y, 2.84), (0, y, 0), "#FFCF92", 62, 1.0, .3)


PUERTA = 1.6


@plano("pasillo", 6.0)
def _(R):
    """Cámara casi quieta en el pasillo. La alumna se aleja de espaldas y los de turquesa se giran a mirarla."""
    pasillo_ladrillo()
    C, L = (-.55, -7.2, 1.42), (.22, 0, 1.12)
    camara(C, L, 30 / SOBRA)
    capas, D = [], 6.0
    lado = [("c0_ola", -1.30, -3.2, 1.3), ("c5_ola", 1.28, -2.0, 1.9), ("c7_ola", -1.32, -.7, 2.6), ("c4_ola", 1.30, .2, 3.1), ("c3_ola", -1.30, 1.9, 3.6)]
    for k, (n, x, y, t0) in enumerate(lado):
        s = 1 if x < 0 else -1
        P = pose(x=x, y=y, giro=s * 1.0, boca="seria", cejas=(-.1, .5), torso=(-.02, 0, 0), cabeza=(-s * .35, 0, 0), ojos=(-s * .4, 0))
        Q = dict(P, cabeza=(s * .62, 0, 0), ojos=(s * .5, 0))
        capas.append(((y), Capa(f"mira{k}", [], D, Muneco(R[n], P), anima([(0, P, 0), (t0, Q, .9)], (t0 - .7, 5.2)), muestras=10, blur=.9 if k == 0 else 0, respira=.002, brillo=lambda t: np.float32((1.42, 1.05, .92)))))
    a = Muneco(R["alumna"], pose())
    fuera = [c.actor.o for _, c in capas]
    fondo = [o for o in bpy.data.objects if o.type == "MESH" and o not in fuera and o != a.o and o.location.z > -5]
    l1 = libro("#6A3626", .22, .28, .045)

    def pon(P):
        a.pon(P)
        l1.location = (P["x"] + .24 * math.sin(P["giro"]), P["y"] - .24 * math.cos(P["giro"]), 1.0 + (P["cadera"][2] - .775) * .8)
        l1.rotation_euler = (PI / 2, 0, P["giro"])

    def anda(t):
        n = int(t * FPS)
        f = n / 24 * .95
        return red(camina(pose(x=.05, y=-4.3 + VEL * n / 24, giro=PI + .04, boca="seria", cabeza=(0, .10, 0), mano_i=(-.07, -.25, .98), mano_d=(.07, -.25, .92), dir_i=(.8, -.5, 0), dir_d=(-.8, -.5, 0), codo_i=(-1, .3, -.6), codo_d=(1, .3, -.6)), f, .13))
    def suelo(t):
        d = 7.2 - 4.3 + VEL * t
        return 190 / d, 34 / d, H / 2 + foco(30) * (C[2] / d - (C[2] - L[2]) / 7.2) - 14 / d
    al = Capa("alumna", [l1], D, a, anda, pon, muestras=10, sombra=suelo, brillo=lambda t: np.float32((.95, 1.12, 1.18)))
    capas = [c for _, c in sorted(capas, key=lambda q: -q[0])]
    return dict(capas=[Capa("fondo", fondo, D, muestras=36, sin=[a.o, l1])] + capas + [al], focal=foco(30), color=.80, balance=(1.26, 1.0, .98), luz=lambda t: 1.16,
                camara=lambda t: (.45 * suave(t / 6.2), .04 * suave(t / 6.2), 0))


VEL = .13 * 4 * .95
