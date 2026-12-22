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
    return dict(capas=capas, focal=foco(30), color=.96, balance=(1.22, 1.04, .95),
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


@plano("pasillo", 6.0)
def _(R):
    """Cámara lateral que acompaña a la alumna. Proyección ortográfica: el paralaje lo dan las velocidades de cada capa."""
    pasillo(False, 16)
    for o in bpy.data.objects:
        if o.type == "MESH" and (o.location.x < -.6 or o.name.startswith(("techo", "dintel", "jamba", "hoja", "lamina"))):
            o.hide_render = True
    luz("AREA", (-3.4, 1, 2.9), (.6, 0, .9), "#FFE9C8", 210, 9, 1.4)
    luz("AREA", (-2.0, -7.5, 2.2), (.6, 0, 1.0), "#FFD08C", 330, 1.4, 2)
    AN = 13.6
    o = camara((-8, 0, 2.02), (1.0, 0, 1.08), 40)
    o.data.type = "ORTHO"; o.data.ortho_scale = AN
    ppm = W / 4.5
    capas = []
    lado = [("c2_ola", 4.6, 1.2), ("c5_ola", 3.5, 3.0), ("c0_ola", 1.5, 2.2), ("c7_ola", .7, 2.6), ("c4_ola", -1.0, 3.9), ("c1_ola", -2.0, 4.4), ("c6_ola", -3.9, 5.2)]
    for k, (n, y, t0) in enumerate(lado):
        P = pose(x=1.02, y=y, giro=-PI / 2 + (.25 if k % 2 else -.2), boca="seria", cejas=(-.1, .6), torso=(-.02, 0, 0), cabeza=(.55, 0, 0), ojos=(.5, 0))
        Q = dict(P, cabeza=(-.60, 0, 0), ojos=(-.5, 0))
        a = Muneco(R[n], P)
        capas.append(Capa(f"mira{k}", [], .86, a, anima([(0, P, 0), (t0, Q, .9)], (t0 - .7,)), muestras=8, blur=.6, respira=.002))
    a = Muneco(R["alumna"], pose())
    l1, l2 = libro("#7A3E2E", .22, .28, .045), libro("#33506E", .22, .28, .04)

    def pon(P):
        a.pon(P)
        for k, o in enumerate((l1, l2)):
            r_ = .225 + .045 * k
            o.location = (P["x"] + r_ * math.sin(P["giro"]), P["y"] - r_ * math.cos(P["giro"]), 1.00 + (P["cadera"][2] - .775) * .8); o.rotation_euler = (PI / 2, 0, P["giro"] + .05 * k)

    def anda(t):
        n = int(round(t * FPS)) % 24
        P = camina(pose(x=-.25, y=0, giro=-.62, boca="seria", cabeza=(.0, .12, 0), cejas=(-.05, -.35), mano_i=(-.07, -.25, .98), mano_d=(.07, -.25, .92), dir_i=(.8, -.5, .0), dir_d=(-.8, -.5, .0), codo_i=(-1, .3, -.6), codo_d=(1, .3, -.6)), n / 24, .125)
        return red(pestaneo(P, t, 2.0, 4.5)) if False else red(P)
    vel, y0 = .50, 2.6
    capas.append(Capa("alumna", [l1, l2, ], 0.0, a, anda, pon, muestras=12, sombra=(105, 13)))
    fuera = set(c.actor.o.name for c in capas) | {l1.name, l2.name}
    capas.insert(0, Capa("fondo", [o for o in bpy.data.objects if o.type == "MESH" and o.name not in fuera and not o.hide_render and o.location.z > -5], .86, muestras=16, blur=1.3, sin=[a.o, l1, l2]))
    return dict(tam=(int(AN * ppm), int(H * 1.04)), capas=capas, focal=ppm, orto=True, color=.96, balance=(1.24, 1.05, .95),
                camara=lambda t: (0, -y0 + .15 + vel * t / .86, 0))
