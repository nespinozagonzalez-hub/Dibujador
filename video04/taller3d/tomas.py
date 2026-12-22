"""Los planos del video 04, uno por bloque del guion."""
from motor import *

NAD = -30      # donde se guardan los moldes que solo sirven para copiar


# ============================================================ la reunión

TV = (0, 3.75, .16)


def pone_tv(emision=3.4):
    antes = set(bpy.data.objects)
    cuadro = televisor(emision)
    for o in set(bpy.data.objects) - antes:
        o.location = Vector(o.location) + Vector(TV)
    return cuadro


def luz_tv(W=430):
    return luz("AREA", (TV[0] - .08, TV[1] - .36, TV[2] + 1.30), (0, -2, .95), "#BFE4F2", W, .75, .55)


def moldes(R, nombres, P):
    ms = [Muneco(R[n], P) for n in nombres]
    for m in ms:
        m.o.location.z = NAD
    return [m.o for m in ms]


def filas_publico(R, y0=1.5, filas=7, cols=11, hueco=(), paso=1.0):
    P = [en_falda(0, boca="seria"), en_falda(0, boca="seria", cabeza=(.08, .03, .04)), en_falda(0, boca="seria", cabeza=(-.10, -.03, -.03), torso=(.06, 0, 0))]
    ms = []
    for k in range(8):
        ms += moldes(R, [f"c{k}_ola"], P[k % 3])
    s0 = silla("#8A6A4A", "#50585A", paleta=False)
    s0.location.z = NAD
    st = []
    for j in range(filas):
        for i in range(cols):
            if (j, i) in hueco:
                continue
            x, y = (i - (cols - 1) / 2) * .74 + .18 * (j % 2), y0 - j * paso
            st.append((x, y, 0, PI, 1 + .04 * ((i * 7 + j) % 3 - 1)))
            copia(s0, x, y, 0, PI)
    multitud(ms, st)
    return st


def ambiente_reunion(k=1.0):
    mundo("#7FB0C8", .42 * k)
    luz("AREA", (0, -5.8, 3.3), (0, 0, 1), "#7FA8CC", 420 * k, 7, 1.0)          # contorno azul desde atrás


@toma("A00", 6)
def _(R, D):
    sala_reunion(); telon(T(0, 5.25, 2.1)); ambiente_reunion(.5)
    tv = pone_tv(3.0); l = luz_tv(300)
    luz("AREA", (-1.6, 1.6, 2.2), (0, 3.7, 1.4), "#7FB0CC", 38, 1.0)

    def c(i, t, u):
        tv(i)
        l.data.energy = 300 * (1 + .12 * math.sin(i * 2.4))
        camara((.32 - .10 * u, 1.55 + .42 * u, 1.50), (-.02, 3.75, 1.45), 45, foco=(0, 3.5, 1.45), f=2.4)
    return c


@toma("A01", 5)
def _(R, D):
    sala_reunion(); telon(T(0, 5.25, 2.1)); ambiente_reunion()
    tv = pone_tv(4.2); l = luz_tv()
    filas_publico(R)

    def c(i, t, u):
        tv(i)
        l.data.energy = 430 * (1 + .10 * math.sin(i * 2.1))
        k = suave(u * .96 + .02)
        camara(va((.0, .9, 1.52), (.55, -5.9, 2.35), k), va((0, 3.7, 1.42), (0, 1.8, 1.15), k), 32)
    return c


def caras_tv(R, nombres, xs, ys, cam=None):
    """Fila de alumnos vistos de frente, iluminados por el televisor."""
    sala_reunion(); mundo("#4F7F9A", .16)
    l = luz("AREA", (.1, 3.1, 1.15), (0, 0, 1.05), "#BFE4F2", 175, .75, .55)
    luz("AREA", (-2.8, -2.6, 2.7), (0, 0, 1), "#4F86B0", 90, 1.5)
    luz("AREA", (2.8, -2.6, 2.7), (0, 0, 1), "#4F86B0", 60, 1.5)
    s0 = silla("#8A6A4A", "#50585A", paleta=False); s0.location.z = NAD
    A = []
    for n, x, y in zip(nombres, xs, ys):
        copia(s0, x, y, 0, PI)
        A.append(Actor(R[n], en_falda(PI, x, y, boca="seria")))
    ms = moldes(R, [f"c{k}_ola" for k in (1, 3, 5, 6)], en_falda(0, boca="seria"))
    st = [((i - 4.5) * .74 + .2 * (j % 2), -1.15 - j * 1.0, 0, PI, 1) for j in range(3) for i in range(10)]
    multitud(ms, st)
    for x, y, *_ in st:
        copia(s0, x, y, 0, PI)
    return A, l


@toma("A02", 5)
def _(R, D):
    xs = (-1.5, -.76, 0, .76, 1.5)
    A, l = caras_tv(R, ["c4_ola", "c5_ola", "c2_ola", "c7_ola", "c0_ola"], xs, (0,) * 5)

    def c(i, t, u):
        l.data.energy = 175 * (1 + .16 * math.sin(i * 2.4))
        for k, a in enumerate(A):
            P = en_falda(PI, xs[k], 0, boca="seria", ojos=(-xs[k] * .10, .02), cabeza=(-xs[k] * .05, 0, 0))
            if k == 3:
                q = tramo(t, 2.4, 3.2)
                P["cabeza"], P["ojos"] = (.46 * q, 0, -.05 * q), (.45 * tramo(t, 2.0, 2.5), 0)
                P["cejas"] = (.5 * q, -.7 * q)
            a.pon(vivo(P, i, k + 1))
        camara(va((-.5, 2.45, 1.18), (-.05, 2.05, 1.16), suave(u)), va((-.25, 0, 1.08), (.12, 0, 1.10), suave(u)), 38, foco=(.3, .15, 1.1), f=2.6)
    return c


@toma("A03", 5)
def _(R, D):
    """Ráfaga: cuatro mini planos en una misma escena, separados en el espacio."""
    S = Sala(1, True, oculta=("fondo",))
    ti = Actor(R["profe"], pose(x=.05, y=3.05, giro=PI))
    w = suelto(caja(3, .1, 3, .02), arcilla("#3E6A72", .8, .5, False, .25), "f2", T(20, 1.3, 1.5))
    mano = Actor(R["c3_ola"], pose(x=20, y=0))
    e = tarjeta(); e.location = (30, 0, 1.2)
    suelto(caja(3, .1, 3, .02), arcilla("#C98A4A", .8, .5, False, .25), "f3", T(30, 1.4, 1.5))
    a, b = Actor(R["c2_ola"], pose(x=39.75, giro=PI / 2)), Actor(R["c7_ola"], pose(x=40.30, giro=-PI / 2 + .5))
    suelto(caja(4, .1, 4, .02), arcilla("#D8B06A", .8, .5, False, .25), "f4", T(40, 1.3, 1.5))
    for x in (20, 30, 40):
        luz("AREA", (x - 1.3, -1.8, 2.3), (x, 0, 1.1), "#FFE6C4", 95, .7)
        luz("AREA", (x + 1.6, -1.2, 1.4), (x, 0, 1.1), "#9FD0DA", 30, 1)
    c0, c1, c2 = .24, .48, .72

    def c(i, t, u):
        if u < c0:
            k = u / c0
            S.escribe(["Fuerza por la disciplina"], .35 + .65 * k)
            x = -1.35 + .52 + 1.05 * k
            ti.pon(vivo(pose(x=x + .42, y=2.94, giro=PI - .30, mano_d=(.26, -.30, 1.46 + .02 * (i % 2)), tipo_d="pinza", dir_d=(.2, -.6, .8), codo_d=(1, .2, -.8)), i, 3))
            camara((x - .75, 1.60, 1.62), (x - .02, 3.3, 1.72), 34)
        elif u < c1:
            k = (u - c0) / (c1 - c0)
            P0 = pose(x=20, boca="seria", mano_d=(.285, -.12, 1.32), codo_d=(1, -.1, -.9), tipo_d="plana", dir_d=(0, 0, 1))
            P1 = saludo(pose(x=20, boca="seria"))
            P1["mano_d"] = P0["mano_d"]
            mano.pon(dict(P0 if k < .34 else P1))
            camara((20.55 - .06 * k, -1.35, 1.42), (20.20, 0, 1.36), 45, foco=(20.28, -.1, 1.4), f=2.2)
        elif u < c2:
            k = (u - c1) / (c2 - c1)
            e.rotation_euler = (.05, 0, PI * min(1, int(k * 4) / 3))
            camara((30.03, -.72 + .06 * k, 1.23), (30, 0, 1.20), 50, foco=.7, f=4)
        else:
            k = (u - c2) / (1 - c2)
            a.pon(vivo(pose(x=39.78, giro=PI / 2, torso=(.16, 0, 0), boca="habla", boca_v=.3 + .5 * (i % 2), mano_d=(.10, -.30, 1.28), tipo_d="plana", dir_d=(-.2, -.4, .9), codo_d=(.6, .3, -.8)), i, 2, parpadea=False))
            b.pon(vivo(pose(x=40.32, giro=-PI / 2 + .75, boca="seria", ojos=(-.7, 0), cejas=(.4, -.4), cabeza=(-.1, 0, .06)), i, 6, parpadea=False))
            camara((40.02 + .05 * k, -1.55, 1.40), (40.04, 0, 1.36), 42)
    return c


@toma("A04", 5, fija=False)
def _(R, D):
    sala_reunion(); telon(T(0, 5.2, 2.1), img=lienzo("claro", 64, 36, "#DCEBEE", lambda d, im: None), emision=1.15)
    mundo("#5F8FA8", .10)
    luz("AREA", (0, 5.0, 2.1), (0, 0, 1.0), "#D6EEF5", 260, 4.2, 2.3)
    filas_publico(R, .6, 5, 11, hueco=[(j, k) for j in range(5) for k in (4, 5, 6)])
    p = Actor(R["profe"], pose(y=3.7, z=.16))

    def c(i, t, u):
        q = tramo(t, 2.6, 3.8)
        P = pose(y=3.7, z=.16, boca="seria", abre=.15, pie_i=(-.14, 0, 0), pie_d=(.14, 0, 0), mano_i=va((-.12, .16, .88), (-.25, -.04, .75), q), mano_d=va((.12, .16, .88), (.25, -.04, .75), q), cabeza=(0, .22 * q, 0))
        p.pon(vivo(P, i, 1))
        camara(va((-.35, -3.3, 1.35), (-.15, -1.9, 1.32), suave(u)), va((0, 3.7, 1.42), (0, 3.7, 1.36), u), 40)
    return c


# ============================================================ el cuarto rojo

def nora_mesa(**k):
    """Nora trabajando en la mesa: la mesa está entre ella y la cámara."""
    b = dict(y=.10, mano_i=(-.20, -.44, 1.05), mano_d=(.20, -.44, 1.05), tipo_i="pinza", tipo_d="pinza", dir_i=(.1, -.8, -.5), dir_d=(-.1, -.8, -.5), codo_i=(-1, .2, -.6), codo_d=(1, .2, -.6), torso=(.16, 0, 0), cabeza=(0, .42, 0), ojos=(0, -.7), boca="seria", parpado=.34)
    b.update(k)
    return pose(**b)


def cuarto_frontal(R, foto=None):
    """Cuarto oscuro visto desde la mesa: cámara al frente de Nora."""
    pared = arcilla("#6A5A54", .85, .5, False, .25, .1)
    suelto(caja(5, .12, 3.4, .02), pared, "fondo", T(0, 1.5, 1.6))
    suelto(caja(.12, 4, 3.4, .02), pared, "lado", T(-2.1, 0, 1.6)); suelto(caja(.12, 4, 3.4, .02), pared, "lado", T(2.1, 0, 1.6))
    suelto(caja(5, 5, .1, .02), pared, "techo", T(0, 0, 3.2))
    w = madera("#5A3A24", False)
    suelto(caja(2.6, .28, .05, .015), w, "repisa", T(.55, 1.30, 1.62))
    rs = random.Random(4)
    for k in range(8):
        r_, h = rs.uniform(.05, .08), rs.uniform(.16, .28)
        x = -.55 + k * .32
        suelto(torno([(0, 0), (r_, 0), (r_ * 1.02, h * .72), (r_ * .42, h * .86), (r_ * .42, h), (0, h)], 22), liso(rs.choice(["#5A2A16", "#3A2418", "#8A7A6A", "#6A4A30"]), .15, capa=.6), "frasco", T(x, 1.28, 1.645))
    mesa(0, -.62)
    m = bandeja(T(0, -.60, .92))
    # cuerda con fotos detrás
    varilla_ = tubo(bezier([V(-2.0, .75, 2.22), V(-.7, .78, 2.10), V(.7, .78, 2.10), V(2.0, .75, 2.22)], 30), [.006, .006], 6)
    suelto(varilla_, liso("#C9B89A", .8), "cuerda")
    fo = []
    for k, x in enumerate((-1.45, -.95, .85, 1.38)):
        z = 2.10 + .055 * (abs(x) / 1.4) ** 2
        ej = bpy.data.objects.new("eje", None); bpy.context.scene.collection.objects.link(ej); ej.location = (x, .77, z)
        a = lamina(.36, .27, arcilla("#CFC4B4", .7, .1) if not foto else imagen(foto[k % len(foto)]), T(0, -.004, -.16)); b = suelto(caja(.022, .03, .075, .006), madera("#C99A5A", True), "pinza", T(0, 0, -.01))
        a.parent = b.parent = ej
        fo.append(ej)
    # farol a la izquierda, dentro del cuadro
    a0 = set(bpy.data.objects); farol()
    for o in set(bpy.data.objects) - a0:
        o.location = Vector(o.location) + Vector((-.12, -.35, -.02))
    mundo("#8A1A10", .30)
    luz("POINT", (-1.12, .36, 2.14), color="#FF2A14", W=95, tam=.10)
    luz("AREA", (-1.0, -1.9, 2.2), (0, 0, 1.2), "#FF3A20", 62, .8)
    luz("AREA", (1.8, .9, 2.2), (0, 0, 1.3), "#FF5A30", 45, .8)
    luz("AREA", (0, -.62, 1.02), (0, .1, 1.4), "#FF6A48", 7, .5, .4)
    return m, fo


@toma("A05", 6)
def _(R, D):
    on, fo = cuarto_frontal(R)
    papel = lamina(.52, .38, arcilla("#EADFD0", .6, .1), T(0, -.60, .965, -PI / 2))
    n = Actor(R["nora"], nora_mesa())

    def c(i, t, u):
        on(t)
        papel.location.x = .012 * math.sin(t * 2.2)
        for k, f in enumerate(fo):
            f.rotation_euler = (.03 * math.sin(t * 1.3 + k), 0, .05 * math.sin(t * .9 + k * 2))
        mece = .03 * math.sin(t * 2.6)
        a = nora_mesa(mano_i=(-.20, -.44 + mece, 1.05), mano_d=(.20, -.44 + mece, 1.05))
        b = nora_mesa(torso=(.06, 0, 0), cabeza=(0, .06, .03), ojos=(0, 0), cejas=(.15, -.35), parpado=.24, boca_v=.3)
        n.pon(vivo(claves(t, [(1.7, a), (2.5, b)]), i, 1))
        camara(va((.55, -2.75, 1.62), (.28, -2.05, 1.55), suave(u)), va((0, 0, 1.30), (0, 0, 1.38), suave(u)), 40, foco=(0, -.05, 1.4), f=3.2)
    return c


# ============================================================ la ola

PERFIL = [(-.55, 0), (-.05, .06), (.30, .20), (.62, .50), (.90, .84), (1.24, 1.0), (1.60, .93), (1.83, .70), (1.80, .47)]      # lomo y cresta
VIENTRE = [(1.70, .60), (1.52, .73), (1.30, .70), (1.12, .52), (1.08, .30), (1.22, .11), (1.55, .03), (2.0, 0)]


def _contorno(alto, enr, inc=0.0):
    """Silueta de una ola: enr=0 es una loma, enr=1 está rompiendo."""
    a = np.array(PERFIL + VIENTRE)
    loma = np.array([(-.55, 0), (-.05, .05), (.30, .17), (.60, .38), (.86, .60), (1.06, .74), (1.20, .78), (1.32, .74), (1.40, .66),
                     (1.42, .62), (1.46, .52), (1.50, .42), (1.55, .32), (1.62, .22), (1.72, .12), (1.86, .04), (2.0, 0)])
    p = loma + (a - loma) * enr
    p = bezier(p, 90)
    return np.stack([p[:, 0] * alto * (.92 + .1 * enr), p[:, 1] * alto - .02], 1) + V(inc, 0)


def losa(nombre, color, grosor=.16, bisel=.05):
    cu = bpy.data.curves.new(nombre, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", grosor, bisel, 3
    o = bpy.data.objects.new(nombre, cu)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (PI / 2, 0, 0)
    cu.materials.append(arcilla(color, .42, .9, False, .5, .2))
    return o


def dibuja(o, p):
    cu = o.data
    cu.splines.clear()
    sp = cu.splines.new("POLY")
    sp.points.add(len(p) - 1)
    sp.use_cyclic_u = True
    sp.points.foreach_set("co", np.concatenate([p, np.zeros((len(p), 1)), np.ones((len(p), 1))], 1).astype(np.float32).ravel())


def mar():
    """El emblema hecho maqueta: tres crestas por capas, la tercera más alta, y un mar de lonjas delante."""
    mundo("#FFE0B8", .60)
    luz("SUN", (-5, -7, 7), (0, 0, 0), "#FFE2B4", 3.0, .06)
    luz("AREA", (6, 3.4, 5), (2, 0, 1.5), "#FFC98A", 380, 3)

    def cielo(d, im):
        W, H = im.size
        for y in range(H):
            k = y / H
            a, b = np.array([232, 160, 104]), np.array([252, 226, 170])
            d.line([(0, y), (W, y)], fill=tuple(int(v) for v in a * (1 - k) + b * k))
    lamina(30, 13, imagen(lienzo("atardecer", 900, 400, "#fff", cielo), 1.05), T(0, 7, 4.2)).visible_shadow = False
    sol = suelto(caja(.01, .01, .01), arcilla("#F6D27A", .6, .4), "nada", T(0, 0, NAD))
    s = losa("sol", "#F7DFA0", .08, .05); a = np.linspace(0, 2 * PI, 60, endpoint=False)
    dibuja(s, np.stack([1.25 * np.cos(a), 1.25 * np.sin(a)], 1)); s.location = (3.9, 4.5, 3.1)
    nubes = []
    for k, (x, z, e) in enumerate(((-4.6, 4.4, 1.0), (.4, 5.2, .7), (6.0, 5.0, .9))):
        n = losa("nube", "#FBEBCB", .06, .05)
        p = [(1.1 * math.cos(q) * (1 + .16 * math.cos(3 * q)), .34 * math.sin(q) * (1 + .3 * abs(math.sin(2.5 * q)))) for q in a]
        dibuja(n, np.array(p) * e); n.location = (x, 4.9, z); nubes.append(n)
    olas_ = []      # (x, alto, y de la capa)
    for x, alto, y in ((-5.0, 1.55, .5), (-2.75, 2.35, .3), (.15, 3.9, 0)):
        capas = [losa("ola", c, .17, .06) for c in ("#12506A", "#1A7A96", "#35A0B4")]
        for k, o in enumerate(capas):
            o.location = (x, y + .34 - .36 * k, 0)
        olas_.append((capas, x, alto, y))
    frente = [losa("agua", c, .16, .06) for c in ("#268AA2", "#1A7A96", "#145E78", "#268AA2")]
    for k, o in enumerate(frente):
        o.location = (0, -.55 - .42 * k, -.10 - .20 * k)
    e0 = suelto(elipsoide(.11, .11, .11, 16, 12, .10, 3), arcilla("#F6EFDF", .7, .6), "espuma"); e0.location.z = NAD
    esp = [copia(e0, 0, 0, NAD) for _ in range(3 * 34)]
    X = np.linspace(-9, 10, 120)

    def mueve(t, crece, rompe):
        paso = int(t * 8)
        for k, (capas, x, alto, y) in enumerate(olas_):
            g = [.92 + .08 * math.sin(t * 1.5), .92 + .08 * math.sin(t * 1.5 + 2), crece][k]
            en = [.8, .85, rompe][k]
            for j, o in enumerate(capas):
                c_ = _contorno(alto * g * (1 - .13 * j), en, .12 * j * alto * .5)
                c_ = c_ + .010 * np.sin(c_[:, ::-1] * 6 + paso * 1.7 + j)
                dibuja(o, np.vstack([c_, [(c_[-1, 0], -1.4), (c_[0, 0], -1.4)]]))
            cr = _contorno(alto * g, en)
            rs = np.random.RandomState(k * 50 + paso // 2)
            for j in range(34):
                q = cr[int(np.interp(j / 33, [0, 1], [26, 47]))]
                fin = np.interp(j, [0, 10, 33], [.35, .8, 1.25]) * (.30 + .30 * alto / 3.9)
                b = np.random.RandomState(j + k * 99)
                o = esp[k * 34 + j]
                o.location = (x + q[0] + b.uniform(-.10, .10) * alto / 3 + rs.uniform(-.012, .012), y - .02 + b.uniform(-.50, .42), q[1] + b.uniform(-.05, .13) * alto / 3 + rs.uniform(-.012, .012))
                o.scale = [max(.01, fin * b.uniform(.7, 1.6) * (.35 + .65 * en))] * 3
        for k, o in enumerate(frente):
            z = .20 * np.sin(X * (1.5 - .12 * k) + t * (1.1 + .25 * k) * (-1) ** k + k * 2) + .06 * np.sin(X * 3.7 + t * 2 + k)
            dibuja(o, np.vstack([np.stack([X, z + .05], 1), [(10, -2.6), (-9, -2.6)]]))
        for k, n in enumerate(nubes):
            n.location.x += .006
        return [(_contorno(al * [1, 1, crece][k], [.8, .85, rompe][k]) + V(x, 0), y) for k, (_, x, al, y) in enumerate(olas_)]
    return mueve


@toma("A06", 5)
def _(R, D):
    mv = mar()

    def c(i, t, u):
        k = tramo(t, 0, D * .72)
        mv(t, .38 + .62 * k, tramo(t, .7, D * .74))
        camara((.7 + .4 * u, -16.2 + 1.3 * u, 2.5), (1.15 + .2 * u, 0, 2.55), 37)
    return c


# ============================================================ I · una clase normal

def curso(S, R, hasta=10, sufijo=lambda k: "", salta=(), clase=Muneco, **k):
    A = {}
    for j, (x, y, g) in enumerate(S.puestos[:hasta]):
        if j in salta:
            continue
        n = f"c{j % 8}{sufijo(j)}"
        A[j] = clase(R[n], sentado(g, x, y, cabeza=(.12 * math.sin(j * 2.3), 0, .04 * math.sin(j * 5)), boca_v=.3 + .5 * ((j * 3) % 5) / 5, **k))
    return A


@toma("B01", 5)
def _(R, D):
    S = Sala(0)
    A = curso(S, R, 15, clase=Actor)
    p = Actor(R["profe"], pose())

    def c(i, t, u):
        if i % 2 == 0:
            for j, a in A.items():
                if j in (0, 1, 2, 3, 7, 8):
                    x, y, g = S.puestos[j]
                    h = .5 * math.sin(t * .5 + j * 2.1)
                    a.pon(vivo(sentado(g, x, y, cabeza=(h * .8, 0, .06 * math.sin(j + t)), ojos=(h * .5, 0), boca="habla" if (j + int(t)) % 4 == 0 else "sonrisa", boca_v=.4 + .5 * (i // 2 % 2), torso=(.05, .05 * math.sin(j * 3), 0)), i, j))
            k = math.sin(t * 2.2)
            p.pon(vivo(pose(x=-.55, y=2.72, giro=.25, sentado=True, cadera=(0, 0, .70), pie_i=(-.13, -.26, .06), pie_d=(.12, -.20, .20 + .02 * k), mano_i=(-.27, -.02, .82), mano_d=(.30, -.28, 1.10 + .06 * k), tipo_i="plana", tipo_d="relajada", dir_d=(.3, -.7, .5), codo_d=(1, .1, -.6),
                            boca="habla", boca_v=.2 + .7 * (i // 2 % 2), cabeza=(-.2 + .25 * math.sin(t * .7), .03, .04)), i, 9))
        k = suave(u)
        camara(va((3.1, -3.0, 1.95), (1.05, -.95, 1.62), k), va((-.6, 1.6, 1.05), (-.55, 2.7, 1.20), k), 27 + 9 * k)
    esc = S.escritorio; esc.location = (-.55, 2.95, -.06)
    return c


@toma("B02", 5, fija=False)
def _(R, D):
    S = Sala(0); S.escritorio.location = (-2.4, 2.6, 0)
    curso(S, R, 13, salta=(12, 11), sufijo=lambda k: "")
    n = Actor(R["c0"], pose()); x, y, g = S.puestos[7]
    p = Actor(R["profe"], pose())
    for o in [o for o in bpy.data.objects if o.name.startswith("muneco")]:
        if abs(o.data.vertices[0].co.x - x) < .3 and abs(o.data.vertices[0].co.y - y) < .3:
            o.hide_render = True
    n.o.hide_render = False

    def c(i, t, u):
        q = tramo(t, 3.3, 4.2)
        a = sentado(g, x, y, cabeza=(0, .1, 0))
        b = sentado(g, x, y, mano_d=(.20, -.10, 1.62), codo_d=(1, -.2, .2), tipo_d="plana", dir_d=(0, -.05, 1), giro_d=0)
        n.pon(vivo(entre(a, b, q) if q < 1 else b, i, 1))
        h = tramo(t, 4.0, 4.7)
        p.pon(vivo(pose(x=.55 - .5 * tramo(t, 0, 3), y=2.45, giro=.45 - .55 * h, boca="habla" if t < 3.9 else "seria", boca_v=.3 + .5 * (i % 2), cejas=(.5 * h, 0), mano_d=va((.28, -.24, 1.05 + .05 * math.sin(t * 5)), (.25, -.04, .75), h), dir_d=(.2, -.6, .6) if h < .5 else None), i, 4))
        camara(va((1.30, -2.15, 1.62), (1.05, -1.75, 1.60), suave(u)), (.12, 2.3, 1.28), 33, foco=2.6 + 1.6 * (1 - q), f=3.2)
    return c


@toma("B03", 6)
def _(R, D):
    S = Sala(0, oculta=("frente",)); x, y, g = S.puestos[7]
    curso(S, R, 15, salta=(7,))
    a = Actor(R["c0"], pose())

    def c(i, t, u):
        a.pon(vivo(sentado(g, x, y, boca="habla" if t < D - .9 else "seria", boca_v=[.2, .8, .5, 1, .3][i % 5], cejas=(.35, -.35), cabeza=(.03 * math.sin(t * 2), -.03, .05), mano_d=(.20, -.34, 1.02 - .22 * tramo(t, 1.5, 2.4)), dir_d=(0, -.5, .8) if t < 2 else (-.55, -.8, -.08), torso=(.05, 0, 0)), i, 1))
        camara(va((x + .55, y + 1.75, 1.30), (x + .28, y + 1.18, 1.20), suave(u)), (x - .02, y, 1.13), 42, foco=(x, y + .12, 1.15), f=2.0)
    return c


@toma("B04", 6)
def _(R, D):
    S = Sala(0, oculta=("fondo",)); S.escritorio.location = (-2.4, 2.6, 0)
    p = Actor(R["profe"], pose())

    def c(i, t, u):
        a = pose(y=2.3, boca="seria", ojos=(.1, -.1), cejas=(.3, -.5))
        b = pose(y=2.3, boca="seria", cabeza=(.22, .26, .05), ojos=(.35, -.65), cejas=(-.1, -.1), parpado=.4)
        d = pose(y=2.3, boca="sonrisa", boca_v=.35, cabeza=(0, -.02, -.05), ojos=(0, 0), cejas=(.15, .55), parpado=.32)
        p.pon(vivo(claves(t, [(.7, a), (1.4, b), (3.0, b), (3.7, d)]), i, 2))
        camara(va((-.45, .95, 1.62), (-.22, 1.30, 1.60), suave(u)), (.0, 2.3, 1.56), 45, foco=(0, 2.18, 1.6), f=2.0)
    return c


# ============================================================ II · disciplina

@toma("C01", 5)
def _(R, D):
    Sala(1, True)

    def c(i, t, u):
        camara(va((-3.0, 2.2, .98), (1.5, 2.35, 1.05), suave(u)), va((-1.5, -2.2, .72), (1.0, -2.0, .74), suave(u)), 26)
    return c


@toma("C02", 5)
def _(R, D):
    S = Sala(1, True, oculta=("frente",))
    F = [S.puestos[k] for k in range(5)]
    N = ["c5", "c0", "c3_ola", "c4", "c7"]
    curso(S, R, 15, salta=range(5))
    A = [Actor(R[n], pose()) for n in N]
    ch = [dict(torso=(.34, .16, 0), cabeza=(.3, .25, .2), mano_i=(-.08, -.42, .98), mano_d=(.25, -.36, .80)), dict(torso=(-.16, -.14, 0), cabeza=(-.4, -.08, -.1)), dict(torso=(.22, -.1, 0), cabeza=(.1, .2, -.15)),
          dict(torso=(-.20, .16, 0), cabeza=(.45, 0, .12)), dict(torso=(.3, .05, 0), cabeza=(-.25, .28, .1))]
    pies = [((-.20, -.52, 0), (.14, -.16, 0)), ((-.05, -.50, 0), (.24, -.44, 0)), ((-.18, -.12, 0), (.18, -.40, 0)), ((-.24, -.50, 0), (.05, -.22, 0)), ((-.10, -.20, 0), (.22, -.52, 0))]
    c1, c2 = .36, .70

    def c(i, t, u):
        q = tramo(u, .12, .24)
        for k, a in enumerate(A):
            x, y, g = F[k]
            z = tramo(u, c2 + .06, c2 + .16)
            f = tramo(u, c1 + .06, c1 + .20)
            m1, m2 = (-.10, .16, .74), (.10, .16, .74)
            r0 = sentado(g, x, y, boca="sonrisa" if u < .1 else "seria", pie_i=pies[k][0], pie_d=pies[k][1], **ch[k])
            r1 = sentado(g, x, y, boca="seria", cejas=(.2, .1), torso=(-.03, 0, 0), pie_i=va(pies[k][0], (-.055, -.34, 0), f), pie_d=va(pies[k][1], (.055, -.34, 0), f))
            P = entre(r0, r1, q)
            if z > 0:
                P["mano_i"], P["mano_d"] = va((-.30, -.1, .8), m1, z), va((.30, -.1, .8), m2, z)
                P["codo_i"], P["codo_d"], P["dir_i"], P["dir_d"], P["tipo_i"], P["tipo_d"] = (-1, .5, 0), (1, .5, 0), (.8, .2, -.3), (-.8, .2, -.3), "relajada", "relajada"
            a.pon(vivo(P, i, k, .5))
        if u < c1:
            camara((1.0, 3.22, 1.42), (0, .9, .90), 22)
        elif u < c2:
            camara((.95 - .3 * (u - c1), 2.55, .22), (.35, 1.35, .20), 34)
        else:
            camara((-1.2, 3.35 - .5 * (u - c2), 1.20), (.0, 1.0, .95), 33)
    return c


@toma("C03", 5)
def _(R, D):
    S = Sala(1, True, oculta=("frente",))
    curso(S, R, 15, salta=(7,), sufijo=lambda k: "_ola" if k in (4, 11) else "", )
    x, y, g = S.puestos[7]
    a, p = Actor(R["c1"], pose()), Actor(R["profe"], pose())
    cro = suelto(torno([(.001, .012), (.05, .012), (.055, 0), (.05, -.012), (.001, -.012)], 26), liso("#D8D2C4", .25, .8), "crono")

    def c(i, t, u):
        q = tramo(t, .7, 1.3)
        s = sentado(g, x, y, boca="seria", torso=(-.03, 0, 0))
        d = pose(x=x + .0, y=y + .14, giro=g, boca="habla" if 3.0 < t < 6.6 and i % 3 else "seria", boca_v=.3 + .5 * (i % 2), mano_i=(-.215, -.02, .74), mano_d=(.215, -.02, .74), torso=(-.04, 0, 0), cabeza=(0, -.05, 0), cejas=(.4, -.2))
        a.pon(vivo(entre(s, dict(d, sentado=True) if q < .5 else d, q) if q < 1 else d, i, 1, .6))
        xx = 2.35 - 1.75 * tramo(t, 1.6, 6.0)
        an = 1.6 < t < 6.0
        P = pose(x=xx, y=2.05, giro=-1.35 if an else -2.1, boca="seria", cabeza=(-.55 if an else -.4, .05, 0), mano_d=(.12, -.30, 1.02), tipo_d="pinza", dir_d=(-.2, -.6, .5), codo_d=(1, .1, -.6), mano_i=(-.10, .17, .84), dir_i=(.8, .2, -.3))
        p.pon(vivo(camina(P, t * .8, .15) if an else P, i, 5))
        cro.location = Vector(p.m.mano_d) + Vector((0, -.03, .02)); cro.rotation_euler = (PI / 2, 0, i * .1)
        camara(va((-1.95, 3.22, 1.66), (-1.55, 3.22, 1.60), suave(u)), va((1.0, .75, 1.10), (.75, .65, 1.15), suave(u)), 26)
    return c


@toma("C04", 5)
def _(R, D):
    S = Sala(1, True, oculta=("frente",))
    F = S.puestos[:5]
    curso(S, R, 15, salta=range(5), sufijo=lambda k: "_ola" if k in (6, 13) else "")
    A = [Actor(R[n], pose()) for n in ("c7", "c2", "c5_ola", "c4", "c0")]

    def c(i, t, u):
        cx = 2.9 - 5.3 * suave(u)
        for k, a in enumerate(A):
            x, y, g = F[k]
            q = suave((x + .75 - cx) / .9 * 1.0 + .0) if True else 0
            q = tramo(t, .9 + (4 - k) * .95, 1.7 + (4 - k) * .95)
            P = sentado(g, x, y, boca="sonrisa" if q > .15 else "seria", boca_v=q, cejas=(.1 + .3 * q, -.15), cabeza=(0, -.05 * q, 0), torso=(-.03, 0, 0), mano_i=(-.10, .16, .74), mano_d=(.10, .16, .74), dir_i=(.8, .2, -.3), dir_d=(-.8, .2, -.3), codo_i=(-1, .5, 0), codo_d=(1, .5, 0), tipo_i="relajada", tipo_d="relajada")
            a.pon(vivo(P, i // 1, k, .7))
        camara((cx, 2.75, 1.20), (cx - .55, 1.0, 1.10), 34, foco=(cx - .5, 1.1, 1.1), f=2.8)
    return c


@toma("C05", 6)
def _(R, D):
    Sala(1, True, oculta=("frente",))
    n = Actor(R["nora"], pose())

    def c(i, t, u):
        q = tramo(t, .9, 1.7)
        cz = 1.415 - .47 * q
        P = pose(y=1.9, giro=PI + .12, camara_pos=(0, -.27 + .02 * q, cz), mano_i=(-.115, -.24, cz - .03), mano_d=(.115, -.24, cz - .03), dir_i=(.55, -.5, .55), dir_d=(-.55, -.5, .55), tipo_i="pinza", tipo_d="pinza", codo_i=(-1, .0, -.7), codo_d=(1, .0, -.7),
                 boca="sonrisa" if t > 1.9 else "seria", boca_v=.5 * tramo(t, 1.9, 2.5), ojos=(0, 0), cejas=(.15, -.2), cabeza=(0, .03 * q, .04 * q))
        n.pon(vivo(P, i, 1, parpadea=t > 1.7))
        camara(va((-.12, 3.24, 1.44), (-.08, 3.10, 1.43), u), (0, 1.9, 1.36), 45, foco=(0, 2.08, 1.4), f=2.0)
    return c


# ============================================================ III · comunidad

@toma("D01", 5, fija=True)
def _(R, D):
    S = Sala(2, True)
    curso(S, R, 15, sufijo=lambda k: "_ola" if k in (1, 5, 8, 9, 12) else "", boca="seria")
    p = Actor(R["profe"], pose())
    pz = (np.array([-1.7, 3.3, .95]), np.array([1.7, 3.45, 2.3]))
    L = ["Fuerza por la disciplina", "Fuerza por la comunidad"]
    tot = sum(map(len, L))

    def c(i, t, u):
        q = np.interp(t, [2.9, 5.2, 5.9, 8.3], [0, len(L[0]) / tot, len(L[0]) / tot, 1])
        if S.__dict__.get("q") != q:
            S.escribe(L, q); S.q = q; MOVIDOS["piz"] = pz
        w = .5 * math.sin(t * .6)
        P = pose(x=2.05, y=2.75, giro=-.25, boca="habla", boca_v=.2 + .6 * (i % 2), cabeza=(w * .6, .02, 0), mano_i=(-.10, .17, .84), dir_i=(.8, .2, -.3), mano_d=(.24, -.26, 1.02 + .05 * math.sin(t * 3)), dir_d=(.1, -.7, .5))
        p.pon(vivo(P, i, 4))
        camara((-.95, -2.55, 1.72), (.35, 3.0, 1.42), 32)
    return c


@toma("D02", 5)
def _(R, D):
    mv = mar()
    g = [Actor(R[n], saludo(pose(boca="seria"))) for n in ("c0_ola", "c3_ola", "c4_ola", "c7_ola", "c6_ola", "c1_ola", "c5_ola", "c2_ola")]
    for a in g:
        a.o.location.z = 0

    def c(i, t, u):
        perf = mv(t, 1.0, .92 + .08 * math.sin(t * 2))
        cr, y = perf[2]
        for k, a in enumerate(g):
            q = cr[int(np.interp(k + .10 * math.sin(t * 1.5), [0, 7], [9, 34]))]
            a.o.location = (q[0], y - .02, q[1] - .06 + .02 * math.sin(i * 1.9 + k)); a.o.scale = (.62,) * 3
            a.o.rotation_euler = (0, .03 * math.sin(i * 1.3 + k * 2), .1)
        camara((.7 + 1.6 * suave(u), -15.4 + 4.2 * suave(u), 2.4 + .7 * suave(u)), (1.15 + 1.9 * suave(u), 0, 2.45 + .35 * suave(u)), 37)
    return c


@toma("D03", 6, fija=True)
def _(R, D):
    S = Sala(2, True, oculta=("frente",))
    curso(S, R, 15, salta=(1, 2, 3), sufijo=lambda k: "_ola" if k % 2 else "", boca="seria")
    a = Actor(R["c1_ola"], pose())

    def c(i, t, u):
        ab = pose(x=.05, y=1.75, giro=PI, boca="seria", torso=(-.02, 0, 0))
        P1 = dict(ab, mano_d=(.29, -.12, 1.32), codo_d=(1, -.1, -.9), tipo_d="plana", dir_d=(0, 0, 1))
        P2 = saludo(ab); P2["mano_d"] = P1["mano_d"]
        q = tramo(t, 1.7, 2.6)
        P = entre(ab, P1, q) if q < 1 else P1
        if 0 < q < 1:
            P["dir_d"] = va((0, -.35, -1), (0, 0, 1), q)
        if t > 3.6:
            P = dict(P2, boca="sonrisa", boca_v=.3)
        a.pon(vivo(P, i, 1, .7))
        camara((-.62, 3.35, 1.42), (-.13, 1.75, 1.28), 40, foco=(-.1, 1.9, 1.3), f=2.4)
    return c


def paso_por(R, n, x, y0, v, giro, fase=0.0, sal=None):
    """Alguien que camina por el pasillo y saluda entre los segundos sal=(a, b)."""
    a = Actor(R[n], pose())

    def mueve(t, i, **k):
        P = pose(x=x, y=y0 + v * t, giro=giro, **k)
        if sal and sal[0] < t < sal[1]:
            P = saludo(P)
        a.pon(vivo(camina(P, t * abs(v) * 1.35 + fase, .16), i, int(x * 10) + 7, .6, cada=1))
        return a
    return mueve


@toma("D04", 5)
def _(R, D):
    pasillo()
    v = .95
    ella = paso_por(R, "c7_ola", -.30, -6.6, v, PI, 0, (2.6, 4.2))
    otros = [paso_por(R, "c2_ola", .52, 1.6, -.8, 0, .3, (1.7, 3.8)), paso_por(R, "c5_ola", .95, 3.4, -.8, 0, .7, (2.6, 5.2)), paso_por(R, "c4_ola", .35, 6.2, -.8, .0, .1, (4.0, 7.6)), paso_por(R, "c1_ola", -.95, 6.9, -.8, 0, .5, (4.4, 8))]
    Muneco(R["c6"], pose(x=-1.18, y=1.6, giro=PI / 2 + .5, boca="seria", cejas=(.4, -.5), cabeza=(-.3, 0, 0)))

    def c(i, t, u):
        a = ella(t, i, cabeza=(-.15, 0, 0))
        for k, o in enumerate(otros):
            o(t, i, boca="seria" if k % 2 else "sonrisa", boca_v=.4)
        y = -6.6 + v * t
        camara((-.78 + .1 * math.sin(t), y - 2.15, 1.55), (.05, y + 1.6, 1.22), 30)
    return c


# ============================================================ IV · acción

@toma("E01", 6)
def _(R, D):
    S = Sala(3, True, oculta=("izq",) if False else ())
    curso(S, R, 15, salta=(1, 2, 7, 12), sufijo=lambda k: "_ola" if k not in (0, 9) else "", boca="seria")
    x, y, g = S.puestos[2]
    p, a = Actor(R["profe"], pose()), Actor(R["c6_ola"], pose())
    e = tarjeta()

    def c(i, t, u):
        q = tramo(t, .4, 1.5)
        r_ = tramo(t, 1.7, 2.6)
        pt = V(.02, 1.92, 1.12)                       # punto de entrega en la escena
        ex, ey = -.62, 1.92
        mp = V(.40, -.30, 1.02)
        P = pose(x=-.62, y=2.02, giro=PI / 2 - .35, boca="sonrisa", boca_v=.3, cabeza=(.15, .12, 0), ojos=(.1, -.3), cejas=(.1, .3), mano_i=va((-.10, -.22, .90), (-.06, -.36, 1.00), q), dir_i=(.1, -1, .1), tipo_i="pinza", codo_i=(-1, .2, -.6))
        p.pon(vivo(P, i, 2))
        Q = pose(x=.42, y=1.78, giro=-PI / 2 - .30, boca="seria", cabeza=(0, .16, 0), ojos=(0, -.4), cejas=(.5, -.3), mano_d=va((.24, -.06, .76), (.04, -.32, .93 - .02 * r_), tramo(t, 1.0, 1.9)), dir_d=(-.1, -1, .15), tipo_d="pinza", codo_d=(1, .2, -.6))
        a.pon(vivo(Q, i, 3))
        m0, m1 = np.array(p.m.mano_i), np.array(a.m.mano_d)
        s = 0 if t < 1.95 else 1
        q_ = (m0 + V(.10, 0, .05)) * (1 - s) + (m1 + V(-.04, 0, .09)) * s
        e.location = q_; e.rotation_euler = (-.12, 0, .12 + s * .25)
        camara(va((-.10, -.75, 1.48), (.0, -.35, 1.42), suave(u)), va((-.08, 1.9, 1.24), (-.08, 1.9, 1.20), suave(u)), 38)
    return c


@toma("E02", 6, fija=True)
def _(R, D):
    S = Sala(3, True, oculta=("frente",))
    curso(S, R, 15, salta=(1, 2, 3), sufijo=lambda k: "_ola", boca="seria")
    a = Actor(R["c2_ola"], pose()); e = tarjeta()

    def c(i, t, u):
        q = tramo(t, 1.0, 1.9)
        sus = tramo(t, 1.9, 2.4)
        mira = tramo(t, 4.2, 4.8) * (1 - tramo(t, 5.2, 5.6)); mir2 = tramo(t, 5.7, 6.2)
        P = pose(x=0, y=1.75, giro=PI, boca="seria", cejas=(.2 + .6 * sus, -.6 * sus), parpado=.34 - .20 * sus, cabeza=(.4 * mira - .4 * mir2, .30 - .24 * max(mira, mir2), 0), ojos=(.6 * mira - .6 * mir2, -.6 * (1 - max(mira, mir2))),
                 mano_i=(-.135, -.31, .99), mano_d=(.135, -.31, .99), tipo_i="pinza", tipo_d="pinza", dir_i=(.35, -.5, .75), dir_d=(-.35, -.5, .75), codo_i=(-1, .1, -.7), codo_d=(1, .1, -.7))
        a.pon(vivo(P, i, 1, .7))
        antes = tuple(e.rotation_euler)
        e.location = (0, 2.10, 1.10); e.rotation_euler = (.16, 0, PI * (1 - round(q * 4) / 4) if q < 1 else 0)
        e.rotation_euler[2] = PI + PI * (round(q * 5) / 5)
        if tuple(e.rotation_euler) != antes:
            MOVIDOS["e"] = (np.array([-.22, 1.9, .95]), np.array([.22, 2.3, 1.25]))
        camara((-.30, 3.28, 1.34), (-.02, 1.95, 1.22), 40, foco=(0, 2.05, 1.2), f=4)
    return c


@toma("E03", 6, fija=True)
def _(R, D):
    pared = arcilla("#C9A878", .85, .5, False, .22, .06)
    suelto(caja(9, .12, 4.6, .02), pared, "muro", T(0, 1.9, 2.3)); suelto(caja(9, 6, .1, .02), arcilla("#6A5644", .6, .5, False, .3), "piso", T(0, 0, -.05))
    suelto(caja(9, .15, .9, .02), arcilla("#5F8288", .8, .5, False, .22, .06), "zocalo", T(0, 1.87, .45))
    a, b = Actor(R["c6_ola"], pose()), Actor(R["c3_ola"], pose())
    d = Actor(R["c1"], pose())
    mundo("#7FA0B8", .16)
    luz("SPOT", (.25, -3.3, .42), (.05, 1.6, 1.75), "#FFD9A0", 620, .05, cono=1.25)
    luz("AREA", (-3, -2.4, 3), (0, 0, 1), "#8FB8D0", 70, 1.6)

    def c(i, t, u):
        q = tramo(t, .3, 1.1)
        r_ = tramo(t, 4.4, 5.2)
        a.pon(vivo(pose(x=-.62 + .20 * q, y=0, giro=PI / 2, torso=(.10 + .08 * q, 0, 0), boca="habla" if q > .8 and t < 4.6 else "seria", boca_v=.25 + .55 * (i % 2), mano_d=va((.25, -.04, .74), (.12, -.30, 1.30), q), tipo_d="plana", dir_d=(-.2, -.4, .9), codo_d=(.6, .3, -.8), ojos=(.1, 0)), i, 1))
        b.pon(vivo(pose(x=.18, y=-.02, giro=-PI / 2 + .85, boca="seria", ojos=(-.7 + 1.3 * r_, 0), cejas=(.5, -.5), cabeza=(-.05 + .35 * r_, 0, .05)), i, 2))
        d.pon(vivo(pose(x=1.55, y=.35, giro=-.35, boca="seria", cabeza=(-.55 * r_, .05, 0), ojos=(-.5, -.1), cejas=(.2, -.9), mano_i=(-.08, -.20, .93), mano_d=(.08, -.21, .95), dir_i=(.6, -.6, .2), dir_d=(-.6, -.6, .2)), i, 3))
        camara((.35, -4.3, 1.42), (.32, .5, 1.52), 38)
    return c


@toma("E04", 5)
def _(R, D):
    pasillo()
    v = -1.0
    p = paso_por(R, "profe", -.12, 5.6, v, 0, 0)
    g = Actor(R["guardia_ola"], pose())
    lado = [("c0_ola", -1.12, 3.4), ("c3_ola", 1.12, 2.2), ("c4_ola", -1.12, .6), ("c5_ola", 1.12, -.6), ("c1_ola", 1.12, 3.9), ("c7_ola", -1.12, -2.2), ("c2_ola", 1.12, -3.0)]
    L = [Actor(R[n], pose(x=x, y=y, giro=PI / 2 if x < 0 else -PI / 2, boca="seria")) for n, x, y in lado]

    def c(i, t, u):
        p(t, i, boca="sonrisa", boca_v=.35, cejas=(.1, .35), mano_i=(-.25, -.03, .74))
        y = 5.6 + v * t
        g.pon(vivo(camina(pose(x=.52, y=y + .85, giro=0, boca="seria", cejas=(-.2, .7), cabeza=(.45 * math.sin(t * 1.3), 0, 0), torso=(-.05, 0, 0)), t * 1.35 + .25, .16), i, 8, .6, cada=1))
        for k, a in enumerate(L):
            n, x, yy = lado[k]
            P = pose(x=x, y=yy, giro=(PI / 2 - .25) if x < 0 else (-PI / 2 + .25), boca="seria", torso=(-.03, 0, 0))
            if yy > y - 1.9:
                P = saludo(P, "d" if x < 0 else "i")
            a.pon(vivo(P, i, k + 2, .5, cada=3))
        camara((.30, y - 2.9, 1.30), (.12, y + .3, 1.22), 32)
    return c


@toma("E05", 5)
def _(R, D):
    ladera_patio()
    col = [Muneco(R[f"c{k}"], pose()).o for k in range(8)]
    ola = [Muneco(R[f"c{k}_ola"], saludo(pose())).o for k in range(8)]
    for o in col + ola:
        o.location.z = NAD
    # destino: las tres crestas del emblema, vistas desde arriba
    tr = []
    for x, al, n in ((-9.4, 3.3, 34), (-5.6, 4.9, 58), (.4, 8.0, 118)):
        c_ = _contorno(al, 1.0) * V(.86, 1.25) + V(x - 1.6, -5.2)
        c_ = c_[8:62]
        L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c_, axis=0).T))])
        dob = 2 if n > 40 else 1
        for d_ in range(dob):
            q = np.linspace(0, L[-1], n // dob)
            pt = np.stack([np.interp(q, L, c_[:, 0]), np.interp(q, L, c_[:, 1])], 1)
            tr.append(pt * V(1, 1) + V(.52 * d_, -.42 * d_))
    tr = np.concatenate(tr)
    N = len(tr)
    rs = np.random.RandomState(5)
    orden = rs.permutation(N)
    ini, t0 = np.zeros((N, 2)), np.zeros(N)
    for r_, k in enumerate(orden):
        if r_ < 30:
            ini[k], t0[k] = rs.uniform(-1, 1, 2) * V(3.0, 2.0), 0
        else:
            a = rs.uniform(0, 6.283)
            ini[k], t0[k] = V(24 * math.cos(a), 15 * math.sin(a)), .4 + 2.7 * (r_ - 30) / N
    A = [(copia(col[k % 8], 0, 0, NAD), copia(ola[k % 8], 0, 0, NAD)) for k in range(N)]
    cambia = rs.uniform(.25, .85, N)

    def c(i, t, u):
        for k in range(N):
            q = tramo(t, t0[k], t0[k] + 2.7)
            p = ini[k] + (tr[k] - ini[k]) * q
            d_ = tr[k] - ini[k]
            g = math.atan2(d_[0], -d_[1]) if 0 < q < 1 else PI * .0
            es = q > cambia[k]
            for j, o in enumerate(A[k]):
                v = (j == 1) == es
                o.location = (p[0], p[1], (.05 * abs(math.sin(t * 9 + k)) * (0 < q < 1)) if v else NAD)
                o.rotation_euler = (0, .06 * math.sin(i * 1.7 + k), g)
        h = 13 + 9 * suave(u * 1.15)
        camara((0, -h * 1.02, h * .72), (0, -.4, 0), 33)
    return c


# ============================================================ V · los rompeolas

@toma("F01", 5)
def _(R, D):
    S = Sala(3, True); S.escribe(["Fuerza por la disciplina", "Fuerza por la comunidad"], 1)
    A = curso(S, R, 15, salta=(7,), sufijo=lambda k: "_ola", boca="seria", clase=Actor)
    x, y, g = S.puestos[7]
    a = Actor(R["alumna"], pose()); p = Muneco(R["profe"], pose(x=.3, y=2.7, giro=0, boca="seria", cejas=(-.1, .6), mano_i=(-.10, .17, .84), mano_d=(.10, .17, .84), dir_i=(.8, .2, -.3), dir_d=(-.8, .2, -.3)))

    def c(i, t, u):
        q = tramo(t, .3, 1.1)
        s = sentado(g, x, y, boca="seria")
        d = pose(x=x, y=y + .14, giro=g, boca="habla" if 1.6 < t < 5.4 and i % 4 else "seria", boca_v=[.3, .9, .5][i // 2 % 3], cejas=(.25, .25), torso=(.03, 0, 0), mano_d=(.24, -.27, 1.0 + .05 * math.sin(t * 4)), dir_d=(.1, -.8, .35), tipo_d="relajada", codo_d=(1, .2, -.6))
        a.pon(vivo(entre(s, dict(d, sentado=True) if q < .5 else d, q) if q < 1 else d, i, 1))
        if i % 2 == 0:
            for j, m in A.items():
                xx, yy, gg = S.puestos[j]
                w = tramo(t, 1.7 + .12 * j, 2.3 + .12 * j)
                an = math.atan2(x - xx, y - yy)
                gi = max(-1.1, min(1.1, -an)) if yy < y + .2 or abs(xx - x) > .5 else .9
                m.pon(vivo(sentado(gg, xx, yy, boca="seria", cabeza=(gi * w, 0, 0), ojos=(gi * .4 * w, 0), cejas=(-.1, .5 * w), torso=(-.03, 0, gi * .15 * w)), i, j, .5))
        th = .55 - 3.1 * suave(u)
        r_ = 2.35 - .45 * suave(u)
        camara((x + r_ * math.sin(th) * .92, y + .1 + r_ * -math.cos(th) * -1 * -1, 1.62), (x, y + .12, 1.22), 30)
    return c


@toma("F02", 5)
def _(R, D):
    pasillo()
    v = .85
    a = Actor(R["alumna"], pose()); l1, l2 = libro("#7A3E2E", .22, .28, .045), libro("#4F6880", .22, .28, .04)
    lado = [("c2_ola", 1.12, -1.6), ("c5_ola", -1.12, -.4), ("c0_ola", 1.12, .6), ("c7_ola", -1.12, 1.7), ("c4_ola", 1.12, 2.8), ("c3_ola", -1.12, 3.9)]
    L = [Actor(R[n], pose()) for n, *_ in lado]

    def c(i, t, u):
        y = -3.4 + v * t
        a.pon(vivo(camina(pose(x=0, y=y, giro=PI, boca="seria", cabeza=(0, .10, 0), cejas=(-.1, -.3), mano_i=(-.07, -.23, .98), mano_d=(.07, -.23, .92), dir_i=(.8, -.5, .0), dir_d=(-.8, -.5, .0), codo_i=(-1, .3, -.6), codo_d=(1, .3, -.6)), t * 1.2, .15), i, 1, .6, cada=1))
        for k, o in enumerate((l1, l2)):
            o.location = (0, y + .225 + .045 * k, 1.00); o.rotation_euler = (PI / 2, 0, .06 * k)
        for k, m in enumerate(L):
            n, x, yy = lado[k]
            s = 1 if x < 0 else -1
            an = max(-.9, min(.9, s * math.atan2(yy - y, 1.1) * 1.0))
            m.pon(vivo(pose(x=x, y=yy, giro=s * PI / 2, boca="seria", cejas=(-.1, .6), cabeza=(-an, 0, 0), ojos=(-an * .4, 0), torso=(-.03, 0, 0)), i, k + 3, .5, cada=3))
        camara((.42, y - 2.1 + .3 * u, 1.50), (.0, y + 1.0, 1.15), 32)
    return c


@toma("F03", 5)
def _(R, D):
    biblioteca()
    a, b = Actor(R["alumna"], pose()), Actor(R["biblio"], pose())

    def c(i, t, u):
        q = tramo(t, 1.0, 2.0)
        r_ = tramo(t, 6.6, 7.4)
        a.pon(vivo(sentado(PI - .25, .35, -.42, boca="seria", cabeza=(.12 - .5 * q, .22 - .30 * q, 0), ojos=(-.4 * q, .25 * q), cejas=(.2 * r_ - .1, -.5 + .9 * r_), torso=(.10 - .10 * r_, 0, 0), mano_i=(-.12, -.40, .80), mano_d=(.12, -.40, .80)), i, 1))
        b.pon(vivo(pose(x=-.62, y=-.32, giro=PI * .5 + .32, torso=(.34, 0, 0), cadera=(0, .06, .775), cabeza=(0, -.12, .04), boca="habla" if 1.8 < t < 8.2 and i % 5 else "seria", boca_v=[.2, .6, .35][i % 3], cejas=(.2, -.35), mano_i=(-.10, -.52, .80), dir_i=(.2, -1, 0), tipo_i="plana", mano_d=(.22, -.40, .98 + .03 * math.sin(t * 3)), dir_d=(-.1, -.9, .3)), i, 6))
        camara(va((1.9, 2.9, 1.65), (1.05, 1.75, 1.42), suave(u)), va((-.2, -.3, 1.05), (-.12, -.38, 1.12), suave(u)), 32)
    return c


@toma("F04", 5)
def _(R, D):
    estacionamiento()
    a = auto()
    l = [luz("SPOT", (0, 0, 0), (0, 1, 0), "#FFE2A0", 900, .06, cono=.95) for _ in (0, 1)]
    for o in l: o.parent = None
    hz = []
    for k in range(2):      # haces en la neblina
        p = torno([(.05, 0), (1.35, -5.2)], 28)
        m = bpy.data.materials.new("haz"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out, mx, tr, em = (nt.nodes.new(n) for n in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission"))
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35
        iv = nt.nodes.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; nt.links.new(lw.outputs[1], iv.inputs[1])
        co = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(co.outputs["Object"], sp.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = -5.2, 0, 0, .20; nt.links.new(sp.outputs[2], mr.inputs[0])
        mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(iv.outputs[0], mu.inputs[0]); nt.links.new(mr.outputs[0], mu.inputs[1])
        em.inputs[0].default_value = hexlin("#FFE2A8"); em.inputs[1].default_value = 1.3; m.cycles.emission_sampling = "NONE"
        nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
        o = suelto(p, m, "haz"); o.visible_shadow = False; hz.append(o)
    g = -PI / 2                                   # avanza hacia -x... y dobla hacia la entrada
    papa, a2 = Actor(R["papa"], pose(z=NAD)), Actor(R["alumna"], pose(z=NAD))
    ro = [f"c{k}" for k in range(4)]

    def c(i, t, u):
        q = 1 - (1 - min(1, t / (D * .80))) ** 2
        x, y = 7.5 - 7.4 * q, 1.4
        an = -PI / 2
        reb = .012 * math.sin(i * 2.6) * (1 - q)
        a.location, a.rotation_euler = (x, y, reb), (0, 0, an)
        d_ = V(-1, 0, 0)
        for k, s in enumerate((-1, 1)):
            f = V(x, y, .70) + d_ * 2.06 + V(0, s * .62, reb)
            l[k].location = f + d_ * .1
            l[k].rotation_euler = (Vector((-1, 0, -.10))).to_track_quat("-Z", "Y").to_euler()
            hz[k].location = f; hz[k].rotation_euler = (0, PI / 2 - .04, 0)
        camara((-5.4 + 2.2 * u, -5.4, 1.45), (.0 - .6 * u, 2.4, 1.25), 28)
    return c


def cartel(k, x, y, z, lado, noche=True):
    o = lamina(.52, .63, imagen(tex_cartel(k), 0, .8), T(x, y, z, .03, .05 * (-1) ** k, -lado * PI / 2 * -1 if False else (PI / 2 if lado < 0 else -PI / 2)), "cartel", 6, 6, .02)
    return o


@toma("F05", 5)
def _(R, D):
    pasillo(True)
    for k, (s, y, z) in enumerate(((-1, -3.7, 2.46), (1, -2.9, 2.50), (-1, -1.6, 2.44), (1, -.5, 2.47), (1, 1.7, 2.45), (-1, 3.6, 2.5))):
        cartel(k, s * 1.70, y, z, s)
    nuevo = cartel(7, -1.70, 1.05, 2.42, -1)
    # escalera de tijera
    m, pon = grupo(); w = madera("#C99A5A", True)
    for s in (-1, 1):
        varilla([V(s * .24, -.30, 0), V(s * .17, .0, 1.25)], .024, w, pon); varilla([V(s * .24, .34, 0), V(s * .17, .02, 1.25)], .020, w, pon)
    for k in range(4):
        z = .22 + k * .27
        pon(caja(.46 - .035 * k, .11, .035, .01), w, T(0, -.30 + z / 1.25 * .30, z))
    e = m.objeto("escalera"); e.location, e.rotation_euler = (-.86, 1.05, 0), (0, 0, PI / 2)
    p, a = Actor(R["papa"], pose()), Actor(R["alumna"], pose())
    r_ = [lamina(.42, .52, imagen(tex_cartel(8), 0, .8), None, "rollo", 6, 6, .02)]
    luz("AREA", (.9, -2.6, 2.3), (-.6, 1.0, 1.6), "#A8C4EA", 70, 1.2)

    def c(i, t, u):
        g = .020 * math.sin(t * 5)
        p.pon(vivo(pose(x=-.80, y=1.05, z=.50, giro=-PI / 2, cadera=(0, 0, .775), boca="seria", mano_i=(-.20, -.50, 1.55 + g), mano_d=(.20, -.50, 1.62 - g), tipo_i="plana", tipo_d="plana", dir_i=(0, -.3, 1), dir_d=(0, -.3, 1), giro_i=0, cabeza=(0, -.28, 0), pie_i=(-.09, -.02, 0), pie_d=(.09, -.05, .02)), i, 2))
        k = tramo(t, 5.0, 5.8)
        a.pon(vivo(pose(x=.0, y=.55, giro=PI * .75 + 1.0 * k * 0, boca="sonrisa" if t > 5 else "seria", boca_v=.4, cabeza=(-.25, -.30 + .15 * k, 0), ojos=(-.2, .4), cejas=(.3, -.1), mano_i=(-.18, -.30, .98), mano_d=(.18, -.30, .98), tipo_i="pinza", tipo_d="pinza", dir_i=(.3, -.7, .4), dir_d=(-.3, -.7, .4)), i, 1))
        q = (np.array(a.m.mano_i) + np.array(a.m.mano_d)) / 2
        r_[0].location = q + V(-.05, .05, .02); r_[0].rotation_euler = (-.35, 0, PI * .75 + PI)
        nuevo.rotation_euler[1] = .05 * math.sin(t * 3) * (1 - tramo(t, 3, 5))
        camara(va((.95, -5.6, 1.35), (.72, -2.1, 1.42), suave(u)), va((-.3, 1.0, 1.75), (-.62, 1.2, 1.72), suave(u)), 28)
    return c


@toma("F06", 6)
def _(R, D):
    pasillo(False, 10)
    im = imagen(tex_cartel(1), 0, .8)
    rs = np.random.RandomState(3)
    W, H, nz = .52, .63, 22
    z = np.linspace(-H / 2, H / 2, nz)
    borde = .02 + .06 * np.sin(z * 14) + rs.uniform(-.022, .022, nz)

    def media(lado):
        s = np.linspace(0, 1, 8)
        x = np.array([(-W / 2 + (b + W / 2) * s) if lado < 0 else (b + (W / 2 - b) * s) for b in borde])
        p = np.stack([x.ravel(), 0 * x.ravel(), np.repeat(z, 8)], 1)
        m = Malla(); m.pon((p, rejilla(8, nz - 1, False)), im); o = m.objeto("trozo")
        uv = o.data.uv_layers.new(); vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", vi)
        uv.data.foreach_set("uv", np.stack([p[vi, 0] / W + .5, p[vi, 2] / H + .5], 1).astype(np.float32).ravel())
        return o, p
    (a, pa), (b, pb) = media(-1), media(1)
    base = V(1.70, 0, 2.46)
    s0 = silla("#8A6A4A", "#50585A", False); s0.location, s0.rotation_euler = (1.02, -.16, 0), (0, 0, -PI / 2)
    ot = [lamina(.18, .16, im, T(1.2 - .25 * k, .3 - .3 * k, .015 + .004 * k, -PI / 2, 0, k * 1.3), "resto") for k in range(4)]
    p = Actor(R["inspector"], pose())

    def c(i, t, u):
        ag, ti, ca = tramo(t, .2, .8), tramo(t, 1.0, 1.35), t - 1.55
        a.location, a.rotation_euler = base, (0, 0, -PI / 2)
        lib = tramo(t, 2.3, 2.6)
        a.location = tuple(base + V(-.02 - .25 * lib, 0, -2.36 * min(1, max(0, t - 2.35) * 1.1) ** 2 * (t > 2.35)))
        a.rotation_euler = (.0 + 1.3 * min(1, max(0, t - 2.35)), .15 * tramo(t, 1.0, 1.2) + max(0, t - 2.35) * .8, -PI / 2)
        mano = V(-.10, -.02, .10) * ti
        if ca < 0:
            b.location = tuple(base + V(-.24, -.10, .02) * ti)
            b.rotation_euler = (0, -.5 * ti, -PI / 2 + .9 * ti)
        else:
            q = min(1, ca * 1.0)
            b.location = tuple(base + V(-.24 - .30 * q, -.10 + .10 * math.sin(q * 7), .02 - 2.44 * q ** 1.6))
            b.rotation_euler = (-1.5 * q, -.5 + 1.4 * math.sin(q * 6) * (1 - q), -PI / 2 + .9 + 2 * q)
        P = pose(x=.98, y=-.18, z=.47, giro=PI / 2, boca="seria", mano_d=va((.22, -.12, .95), (.02, -.50, 1.86), ag) if ti == 0 else va((.02, -.50, 1.86), (.10, -.30, 1.80), ti), tipo_d="pinza" if ti == 0 or ca < 0 else "relajada", dir_d=(0, -.8, .5), codo_d=(1, .3, -.4))
        if ca > .1:
            P["mano_d"] = va((.10, -.30, 1.80), (.25, -.04, .78), tramo(ca, .1, .8)); P["dir_d"] = None if ca > .5 else P["dir_d"]
        p.pon(vivo(P, i, 1))
        q = tramo(t, 1.7, 3.0)
        camara(va((-.45, 1.75, 1.95), (-.75, 1.5, 1.05), q), va((1.62, -.08, 2.20), (1.25, -.05, .38), q), 32)
    return c


# ============================================================ VI · la reunión

@toma("G01", 5)
def _(R, D):
    S = Sala(4, True); S.escribe(["Fuerza por la disciplina", "Fuerza por la comunidad", "Fuerza por la acción"], 1)
    A = curso(S, R, 15, sufijo=lambda k: "_ola", boca="seria", clase=Actor)
    p, g = Actor(R["profe"], pose()), Muneco(R["guardia_ola"], pose(x=.95, y=2.85, giro=.0, boca="seria", cejas=(-.2, .7), mano_i=(-.10, .17, .82), mano_d=(.10, .17, .82), dir_i=(.8, .2, -.3), dir_d=(-.8, .2, -.3), torso=(-.04, 0, 0)))

    def c(i, t, u):
        k = math.sin(t * 2.4)
        br = tramo(t, 2.6, 3.2) - tramo(t, 6.2, 6.8)
        p.pon(vivo(pose(x=0, y=2.62, boca="habla", boca_v=[.2, .8, .4, 1, .3][i % 5], cejas=(.2, .5), cabeza=(.2 * math.sin(t * .8), -.02, 0), mano_i=va((-.25, -.04, .75), (-.36, -.24, 1.22 + .03 * k), br), mano_d=va((.25, -.04, .75), (.36, -.24, 1.22 - .03 * k), br), dir_i=None if br < .3 else (-.3, -.4, .8), dir_d=None if br < .3 else (.3, -.4, .8), codo_i=(-1, .2, -.6), codo_d=(1, .2, -.6)), i, 4))
        if t > 8.0 and i % 2 == 0:
            for j, m in A.items():
                if t > 8.0 + .05 * j:
                    m.pon(saludo(sentado(S.puestos[j][2], S.puestos[j][0], S.puestos[j][1], boca="seria", torso=(-.03, 0, 0))))
        camara(va((.66, -3.35, 1.95), (.62, -2.35, 1.72), suave(u)), (.30, 2.6, 1.32), 30)
    return c


@toma("G02", 5)
def _(R, D):
    sala_reunion(); telon(T(0, 5.25, 2.1)); ambiente_reunion()
    tv = pone_tv(4.2); l = luz_tv()
    filas_publico(R, 1.2, 7, 11, hueco=[(j, 5) for j in range(7)])

    def c(i, t, u):
        tv(i); l.data.energy = 430 * (1 + .10 * math.sin(i * 2.1))
        camara(va((.09, -5.4, 1.55), (.02, .1, 1.42), suave(u * .97)), va((0, 3.7, 1.35), (-.03, 3.7, 1.46), u), 30)
    return c


@toma("G03", 5)
def _(R, D):
    xs = (-1.5, -.76, 0, .76, 1.5)
    A, l = caras_tv(R, ["c1_ola", "c0_ola", "nora_ola", "c4_ola", "c6_ola"], xs, (0,) * 5)

    def c(i, t, u):
        l.data.energy = 175 * (1 + .16 * math.sin(i * 2.4))
        for k, a in enumerate(A):
            P = sentado(PI, xs[k], 0, boca="seria", mano_i=(-.085, -.25, .655), mano_d=(.085, -.25, .655), dir_i=(.35, -.9, -.1), dir_d=(-.35, -.9, -.1), tipo_i="relajada", tipo_d="relajada")
            if k == 1:
                q = tramo(t, 1.6, 2.2) - tramo(t, 4.6, 5.0); P["cabeza"], P["ojos"], P["cejas"] = (.5 * q, 0, 0), (.4 * q, 0), (.5 * q, -.6 * q)
            if k == 2:
                q = tramo(t, 2.5, 3.0) - tramo(t, 4.0, 4.4); P["cabeza"], P["ojos"] = (-.5 * q, 0, 0), (-.4 * q, 0)
                P["cejas"] = (.3, -.9 * tramo(t, 4.2, 5))
            if k == 3:
                q = tramo(t, 3.4, 4.2); P["cejas"], P["torso"], P["ojos"] = (.2, .5 * q), (.14 * q, 0, 0), (0, -.1)
            if k == 4:
                q = tramo(t, 4.6, 5.3); P["cabeza"], P["cejas"] = (0, .30 * q, 0), (0, -.8 * q)
            a.pon(vivo(P, i, k + 1))
        camara(va((.95, 2.35, 1.22), (.25, 1.85, 1.18), suave(u)), va((.35, 0, 1.08), (.02, 0, 1.10), suave(u)), 37, foco=(.0, .15, 1.1), f=2.6)
    return c


@toma("G04", 5)
def _(R, D):
    sala_reunion(); telon(T(0, 5.25, 2.1)); ambiente_reunion(.8)
    tv = pone_tv(4.0); l = luz_tv()
    filas_publico(R, .9, 5, 11, hueco=[(1, 5), (2, 5), (1, 6), (0, 5), (3, 5), (2, 6), (3, 6), (3, 4), (4, 4), (4, 5), (2, 4), (4, 6), (3, 3), (4, 3)])
    a = Actor(R["c4_ola"], pose()); s = silla("#8A6A4A", "#50585A", False); s.location, s.rotation_euler = (.35, -.1, 0), (0, 0, PI)

    def c(i, t, u):
        tv(i); l.data.energy = 430 * (1 + .10 * math.sin(i * 2.1))
        q = tramo(t, 1.5, 2.3)
        b = en_falda(PI, .35, -.1, boca="seria")
        d = pose(x=.35, y=.05, giro=PI, boca="habla", mano_i=(-.36, -.12, .98), mano_d=(.36, -.12, .98), dir_i=(-.5, -.6, .3), dir_d=(.5, -.6, .3), tipo_i="plana", tipo_d="plana", codo_i=(-1, .4, -.5), codo_d=(1, .4, -.5), torso=(-.05, 0, 0), cabeza=(.05 * math.sin(t * 7), -.05, 0))
        a.pon(vivo(entre(b, dict(d, sentado=True) if q < .5 else d, q) if q < 1 else d, i, 1))
        camara(va((-.75, -2.75, 1.42), (-.55, -2.05, 1.45), suave(u)), (.12, 3.2, 1.36), 31)
    return c


@toma("G05", 6)
def _(R, D):
    sala_reunion(); telon(T(0, 5.25, 2.1)); mundo("#6F9DB5", .12)
    tv = pone_tv(3.4); l = luz_tv(260)
    r1 = luz("AREA", (2.8, 5.0, 2.6), (.6, 3.6, 1.3), "#8FC0DC", 120, 1.0)
    f = luz("AREA", (-.4, 1.4, 1.5), (.6, 3.4, 1.4), "#A8D0E4", 26, .8); f.visible_glossy = False
    p = Actor(R["profe"], pose())
    pan = [o for o in bpy.data.objects if o.name.startswith("pantalla")][0]

    def c(i, t, u):
        ap = 1.75
        q = tramo(t, .4, 1.3)
        on = t < ap
        if on:
            tv(i)
        pan.hide_render = not on
        if on:
            l.data.energy = 260 * (1 + .12 * math.sin(i * 2.4))
        else:
            l.data.energy = 0; r1.data.energy = 120; f.data.energy = 18
        h = tramo(t, 2.1, 3.0)
        a = pose(x=.86, y=3.42, z=.16, giro=-.35, boca="seria", cabeza=(-.35, .08, 0), ojos=(-.3, -.1), cejas=(-.1, -.2), mano_i=(-.24, -.05, .78))
        b = dict(a, mano_i=(-.44, -.02, 1.22), dir_i=(-1, .1, .1), tipo_i="pinza", codo_i=(-.3, -.6, -.8))
        d = pose(x=.86, y=3.42, z=.16, giro=-.10, boca="seria", cabeza=(0, .10, 0), cejas=(.1, -.8), parpado=.36)
        P = entre(a, b, q) if t < 2.1 else entre(dict(b, dir_i=(-1, .1, .1)), dict(d, dir_i=(-.1, -.2, -1)), h)
        if h >= 1:
            P = d
            P["boca"] = "habla" if 3.0 < t < 4.2 and i % 3 else "seria"; P["boca_v"] = .4
        p.pon(vivo(P, i, 2))
        camara(va((-.25, .95, 1.62), (.35, 1.55, 1.62), suave(u)), va((.25, 3.7, 1.42), (.70, 3.45, 1.56), suave(u)), 36)
    return c


@toma("X1", 24)
def _(R, D):
    """Imagen que muestra el proyector: multitud de espaldas, columnas de luz y banderas lisas. Va en blanco y negro."""
    suelto(caja(160, 160, .1, .02), arcilla("#55585C", .9, .5, False, .1), "p", T(0, 40, -.05))
    ms = moldes(R, [f"c{k}_ola" for k in (0, 2, 4, 6)] + ["guardia_ola"], pose(giro=0))
    st = []
    for j in range(46):
        for i in range(60):
            x = (i - 29.5) * .92
            if abs(x) < 1.9:
                continue
            st.append((x, j * 1.35, 0, PI, 1))
    multitud(ms, st)
    for x in range(-9, 10):
        if x == 0: continue
        h = luz("SPOT", (x * 4.6, 70, .2), (x * 4.6 * 1.1, 70, 40), "#ffffff", 100, .1)
        suelto(torno([(.32, 0), (.9, 40)], 16), liso("#E8ECF0", 1, emision=1.1), "haz", T(x * 4.6, 72, 0))
    ba = tela("#A9A79E", "algodon", False)
    for s in (-1, 1):
        for k in range(6):
            y = 6 + k * 10
            suelto(tubo([V(0, 0, 0), V(0, 0, 9)], [.07, .07], 10), liso("#3A3A3C", .5), "asta", T(s * 3.0, y, 0))
            cortina(1.7, 5.6, "#A9A79E", T(s * 3.95, y, 6.0), 3)
    suelto(caja(26, 6, 3.2, .1), arcilla("#B9B6AC", .8, .4, False, .1), "tribuna", T(0, 66, 1.6)); suelto(caja(8, 3, 3.0, .1), arcilla("#C9C6BC", .8, .4, False, .1), "tribuna", T(0, 64, 4.2))
    mundo("#4A5560", .35); luz("AREA", (0, 58, 14), (0, 20, 0), "#F2F4F6", 26000, 30, 6); luz("AREA", (-20, -12, 14), (0, 10, 1), "#C9D2DA", 3200, 8)

    def c(i, t, u):
        camara((0, -4.6, 3.6), (0, 40, 4.6), 30)
    return c


MULT = "/tmp/render04/multitud.png"


@toma("G06", 5)
def _(R, D):
    sala_reunion(); telon(T(0, 5.2, 2.15), 5.0, 2.82, img=MULT, emision=1.25)
    mundo("#8FA0AA", .16)
    ll = luz("AREA", (0, 5.0, 2.15), (0, 0, 1.0), "#E6ECEE", 240, 4.6, 2.5)
    filas_publico(R, 1.7, 7, 11, hueco=[(j, 5) for j in range(7)])
    haz = luz("SPOT", (0, -6.0, 2.9), (0, 5, 2.1), "#FFFFFF", 160, .05, cono=.55)
    pan = [o for o in bpy.data.objects if o.name.startswith("lamina")][0].data.materials[0].node_tree.nodes["Principled BSDF"]

    def c(i, t, u):
        k = tramo(t, .5, 1.0) * (1 + .05 * math.sin(i * 2.9)) + .02
        ll.data.energy = 240 * k; pan.inputs["Emission Strength"].default_value = 1.25 * k
        camara(va((0, -1.6, 1.62), (0, -5.5, 1.95), suave(u)), va((0, 5.2, 1.95), (0, 5.2, 1.72), suave(u)), 32)
    return c


@toma("G07", 5)
def _(R, D):
    xs = (-1.5, -.76, 0, .80, 1.6)
    A, l = caras_tv(R, ["c5_ola", "c2_ola", "c7_ola", "guardia_ola", "c3_ola"], xs, (0,) * 5)
    l.data.color = hexlin("#E9EDF0")[:3]; l.data.size, l.data.size_y = 2.4, 1.4

    def c(i, t, u):
        l.data.energy = 210 * (1 + .09 * math.sin(i * 2.9) + .06 * math.sin(i * 1.3))
        for k, a in enumerate(A):
            q = tramo(t, 1.0 + .5 * k, 2.2 + .5 * k)
            P = sentado(PI, xs[k], 0, boca="pena" if q > .5 else "seria", boca_v=q, cejas=(.2, -1.0 * q), mano_i=(-.085, -.25, .655), mano_d=(.085, -.25, .655), dir_i=(.35, -.9, -.1), dir_d=(-.35, -.9, -.1), tipo_i="relajada", tipo_d="relajada")
            if k == 0:
                P["cabeza"], P["ojos"] = (0, .32 * q, 0), (0, -.5 * q)
            if k == 1:
                P.update(mano_d=va((.085, -.25, .655), (.06, -.235, 1.03), q), dir_d=(-.5, .1, .8), tipo_d="plana", codo_d=(.6, -.5, -.8))
            if k == 3:
                z = tramo(t, 4.6, 6.0)
                P.update(boca="llanto" if t > 6.4 else "pena", cabeza=(0, .20 * z, .05 * z), torso=(.12 * z, 0, 0), cejas=(.3, -1.3 * q), parpado=.24 + .25 * z)
                if t > 5.2:
                    P["lagrima"] = min(1.0, .15 + (t - 5.2) * .22)
            if k == 4:
                P["cabeza"] = (.45 * tramo(t, 6.0, 6.8), .06, 0)
            a.pon(vivo(P, i, k + 1))
        camara(va((-1.0, 2.35, 1.22), (.62, 1.45, 1.18), suave(u)), va((-.55, 0, 1.08), (.72, 0, 1.12), suave(u)), 38, foco=va((-.4, .1, 1.1), (.8, .12, 1.15), suave(u)), f=2.6)
    return c


# ============================================================ VII · el negativo

def cuadro_de(id, f=.5):
    """Un fotograma ya renderizado, para usarlo como foto dentro de la historia."""
    d = sorted((SALIDA / id).glob("*.jpg"))
    return str(d[int(len(d) * f)]) if d else lienzo("falta", 1280, 720, "#888", lambda d, im: None)


def bandeja_cerca(R, foto, velo, quien="nora"):
    on, fo = cuarto_frontal(R)
    ruta = foto_revelada(foto, 0, velo, "revelado0")
    im = bpy.data.images.load(ruta, check_existing=False); im.name = "revelando"
    h = lamina(.54, .391, imagen(im, 0, .5), T(0, -.60, .968, -PI / 2), "papel", 8, 6)
    n = Actor(R[quien], nora_mesa())
    luz("AREA", (0, -1.5, 1.95), (0, -.6, .95), "#FF6A50", 20, .8)

    def revela(i, a):
        im.filepath = foto_revelada(foto, a, velo, f"revelado{i % 6}"); im.reload()
    return on, h, n, revela


@toma("H01", 6)
def _(R, D):
    on, h, n, rev = bandeja_cerca(R, cuadro_de("G03", .3), .95)

    def c(i, t, u):
        on(t); rev(i, .12 + 1.0 * tramo(t, .1, 2.8))
        m = .02 * math.sin(t * 2.6)
        h.location = (.01 * math.sin(t * 2), -.60 + m * .4, .968)
        n.pon(vivo(nora_mesa(y=.16, mano_i=(-.30, -.52 + m, 1.04), mano_d=(.30, -.52 + m, 1.04), dir_i=(.3, -.8, -.4), dir_d=(-.3, -.8, -.4)), i, 1))
        camara(va((.0, -1.32, 1.92), (.0, -1.06, 1.68), suave(u)), (0, -.56, .95), 42)
    return c


@toma("H02", 6)
def _(R, D):
    pared = arcilla("#6A5A54", .85, .5, False, .25, .1)
    suelto(caja(12, .12, 4, .02), pared, "fondo", T(1, 1.4, 1.6))
    suelto(tubo(bezier([V(-3.4, 0, 2.10), V(-1.2, 0, 1.98), V(1, 0, 1.95), V(3.4, 0, 1.98), V(5.6, 0, 2.10)], 60), [.007, .007], 8), liso("#C9B89A", .8), "cuerda")
    F = [("B01", .6, 0), ("D03", .8, 0), ("C04", .5, .55), ("E04", .4, .95), ("F01", .8, 0), ("G02", .5, .8), ("E05", .85, 0), ("G04", .7, 1.0)]
    ej = []
    for k, (id, f, v) in enumerate(F):
        x = -2.1 + k * .74
        z = float(np.interp(x, [-3.4, -1.2, 1, 3.4, 5.6], [2.10, 1.985, 1.95, 1.985, 2.10]))
        e = bpy.data.objects.new("eje", None); bpy.context.scene.collection.objects.link(e); e.location = (x, 0, z)
        a = lamina(.62, .449, imagen(foto_revelada(cuadro_de(id, f), 1.6, v, f"cuelga{k}"), 0, .45), T(0, -.006, -.245), "foto", 8, 8, .015); a.parent = e
        for s in (-1, 1):
            b = suelto(caja(.022, .035, .085, .006), madera("#C99A5A", True), "pinza", T(s * .24, 0, -.015)); b.parent = e
        ej.append(e)
    mundo("#8A1A10", .32)
    luz("POINT", (-2.6, -1.0, 2.7), color="#FF2A14", W=85, tam=.1); luz("AREA", (1, -2.4, 2.3), (1, 0, 1.7), "#FF5038", 105, 3.4, 1); luz("AREA", (5, -.8, 2.4), (3, 0, 1.7), "#FF2A14", 50, 1)

    def c(i, t, u):
        for k, e in enumerate(ej):
            e.rotation_euler = (.05 * math.sin(t * 1.5 + k * .8), 0, .06 * math.sin(t * 1.1 + k * 1.7))
        x = -1.75 + 4.6 * suave(u) * .5 + 4.6 * u * .5
        camara((x - .30, -1.42, 1.66), (x + .16, 0, 1.73), 36, foco=1.45, f=2.8)
    return c


@toma("H03", 6)
def _(R, D):
    cuarto_oscuro(); 
    foto = cuadro_de("A03", .36)

    def f(d, im):
        d.rectangle([60, 50, 940, 58], fill="#3A322A"); d.rectangle([60, 210, 940, 214], fill="#3A322A")
        rs = random.Random(4)
        olas(d, 770, 178, 2.2, "#3A322A", 7)
        fu = ImageFont.truetype(str(FUENTES / "BarlowCondensed-Bold.ttf"), 128)
        d.text((62, 72), "DIARIO ESCOLAR", font=fu.font_variant(size=112), fill="#2E2720")
        fu2 = ImageFont.truetype(str(FUENTES / "BarlowCondensed-Bold.ttf"), 78)
        d.text((62, 236), "«La Tercera Ola», por dentro", font=fu2, fill="#2E2720")
        ph = Image.open(foto).convert("L").crop((180, 0, 1180, 720)).resize((560, 403)); im.paste(ph.convert("RGB"), (62, 350))
        for cx, y0 in ((660, 350), (62, 790), (360, 790), (660, 790)):
            y = y0
            while y < 1290:
                d.rectangle([cx, y, cx + (270 if rs.random() > .15 else rs.randint(90, 230)), y + 9], fill="#8A7F70"); y += 21
    t_ = lienzo("diario", 1000, 1340, "#DDD2BC", f)
    lamina(.70, .938, imagen(t_, 0, .85), T(.12, .92, .945, -PI / 2, 0, .10), "diario", 14, 14, .0)
    suelto(caja(.70, .938, .018, .006), arcilla("#CFC2A8", .9, .4), "pliego", T(.12, .92, .931, 0, 0, .10))
    cam = Muneco(dict(R["nora"]), pose(z=NAD))
    m, pon = grupo(); cu, mt_ = liso("#1C1B1C", .5), liso("#B9B4A8", .28, .9)
    pon(caja(.22, .08, .13, .018), cu); pon(caja(.224, .084, .032, .01), mt_, T(0, 0, .075)); pon(torno([(0, -.03), (.055, -.03), (.055, .055), (.046, .06), (.040, .042), (.001, .036)], 30), cu, T(0, -.04, 0, PI / 2)); pon(elipsoide(.038, .038, .01, 20, 8), liso("#22384A", .05, capa=1), T(0, -.082, 0, PI / 2))
    o = m.objeto("camara"); o.location, o.rotation_euler = (-.52, 1.02, .99), (0, 0, .5)
    LL = luz_roja(1.15); luz("AREA", (.4, .2, 2.2), (.1, .9, .95), "#FF7A5A", 34, .7)

    def c(i, t, u):
        for k, l in enumerate(LL):
            l.data.energy *= 1
        camara(va((-.55, -.25, 1.75), (-.12, .38, 1.62), suave(u)), va((.02, .92, .95), (.08, 1.02, .95), suave(u)), 36)
    return c


@toma("H04", 5, fija=True)
def _(R, D):
    sala_reunion(); telon(T(0, 5.25, 2.1))
    s0 = silla("#8A6A4A", "#50585A", False); s0.location.z = NAD
    rs = np.random.RandomState(8)
    for j in range(6):
        for i in range(10):
            x, y = (i - 4.5) * .86 + rs.uniform(-.12, .12), 1.2 - j * 1.05 + rs.uniform(-.12, .12)
            if abs(x) < .5: continue
            o = copia(s0, x, y, 0, PI + rs.uniform(-.5, .5))
            if rs.rand() < .24:
                o.rotation_euler = (-PI / 2 + .1, 0, rs.uniform(0, 6)); o.location.z = .20
    for k in range(34):
        e = lamina(.31, .19, imagen(tex_tarjeta(k % 6 == 0)), T(rs.uniform(-3.4, 3.4), rs.uniform(-4, 2.6), .012 + .002 * k / 34, -PI / 2, 0, rs.uniform(0, 6)), "carne")
    p = Actor(R["profe"], pose())
    mundo("#7F9CB0", .26)
    luz("AREA", (-5.2, -2.6, 1.6), (0, 2.6, .7), "#FFE0A8", 620, 1.2, 2.2); luz("AREA", (3, 4, 3.3), (0, 2, .5), "#9FC4DC", 90, 2)

    def c(i, t, u):
        q, r_ = tramo(t, 3.0, 4.4), tramo(t, 7.6, 8.8)
        a = pose(x=.15, y=3.36, giro=0, sentado=True, cadera=(0, 0, .30), pie_i=(-.17, -.52, 0), pie_d=(.17, -.46, 0), torso=(.42, 0, 0), cabeza=(0, .36 - .30 * q + .22 * r_, 0), mano_i=(-.05, -.46, .54), mano_d=(.05, -.46, .54), dir_i=(.5, -.6, -.5), dir_d=(-.5, -.6, -.5), codo_i=(-1, -.2, -.3), codo_d=(1, -.2, -.3), boca="seria", cejas=(.1, -.7), parpado=.40 - .12 * q + .2 * r_, ojos=(0, -.4 + .4 * q))
        p.pon(vivo(a, i, 3))
        camara((-1.25, -.75, 1.05), (.12, 3.2, .92), 30)
    return c


@toma("H05", 6)
def _(R, D):
    on, fo = cuarto_frontal(R)
    h = lamina(.54, .391, arcilla("#EADFD0", .6, .1), T(0, -.60, 1.2, -PI / 2), "papel", 6, 5)
    n = Actor(R["nora"], nora_mesa())

    def c(i, t, u):
        on(t)
        q = tramo(t, .5, 2.0)
        z = 1.24 - .27 * q
        h.location = (0, -.56 - .04 * q, z + .005); h.rotation_euler = (-PI / 2 + .55 * (1 - q), 0, 0)
        n.pon(vivo(nora_mesa(y=.12, mano_i=(-.30, -.50, z + .07), mano_d=(.30, -.50, z + .07), dir_i=(.3, -.8, -.4), dir_d=(-.3, -.8, -.4), cejas=(.2, -.6)), i, 1))
        camara(va((-.42, -2.05, 1.52), (-.25, -1.72, 1.50), suave(u)), (0, -.22, 1.24), 38)
    return c


@toma("X2", 24)
def _(R, D):
    """La última foto: una fila haciendo el saludo, con Nora al centro."""
    S = Sala(3, True, oculta=("frente",))
    bpy.context.view_layer.update()
    for o in bpy.data.objects:          # la cámara va donde estaría la pizarra
        if o.type == "MESH" and (o.matrix_world @ o.data.vertices[0].co).y > 3.1:
            o.hide_render = True
    curso(S, R, 15, salta=(1, 2, 3), sufijo=lambda k: "_ola", boca="seria")
    for k, n in enumerate(("c5_ola", "c4_ola", "nora_ola", "c0_ola", "c1_ola")):
        Muneco(R[n], saludo(pose(x=(k - 2) * -.66, y=1.75 + (.14 if k == 2 else 0), giro=PI, boca="sonrisa" if k == 2 else "seria", boca_v=.55, cejas=(.1, .35), torso=(-.03, 0, 0), cabeza=(0, -.03, 0))))

    def c(i, t, u):
        camara((.0, 4.45, 1.38), (-.06, 1.75, 1.14), 37)
    return c


NORA_FOTO = "/tmp/render04/ultima.png"


@toma("H06", 6)
def _(R, D):
    on, h, n, rev = bandeja_cerca(R, NORA_FOTO, 0)

    def c(i, t, u):
        on(t, .0035 * (1 - .75 * tramo(t, 3.5, 6))); rev(i, 1.15 * tramo(t, .5, 5.2) ** 1.1)
        m = .02 * math.sin(t * 2.6) * (1 - tramo(t, 3.0, 4.0))
        h.location = (.008 * math.sin(t * 2), -.60 + m * .4, .968)
        r_ = tramo(t, 2.6, 3.6) * .22
        n.pon(vivo(nora_mesa(y=.16 + r_ * .6, mano_i=(-.30 - r_, -.52 + m + r_, 1.04 + r_ * .4), mano_d=(.30 + r_, -.52 + m + r_, 1.04 + r_ * .4), dir_i=(.3, -.8, -.4), dir_d=(-.3, -.8, -.4)), i, 1))
        k = suave(u)
        camara(va((.0, -1.16, 1.78), (.0, -.86, 1.42), k), va((0, -.57, .95), (0, -.585, .96), k), 42)
    return c


@toma("H07", 6)
def _(R, D):
    on, fo = cuarto_frontal(R)
    h = lamina(.54, .391, imagen(foto_revelada(NORA_FOTO, 1.6, 0, "ultima_final"), 0, .5), None, "papel", 6, 5)
    n = Actor(R["nora"], nora_mesa())

    def c(i, t, u):
        on(t)
        q = tramo(t, 1.5, 2.3)
        n.pon(vivo(nora_mesa(torso=(.06, 0, 0), mano_i=(-.27, -.36, 1.06), mano_d=(.27, -.36, 1.06), dir_i=(.2, -.6, .5), dir_d=(-.2, -.6, .5), cabeza=(0, .32 - .30 * q, .03), ojos=(0, -.7 * (1 - q)), cejas=(.25, -.9), parpado=.36 - .10 * q, boca="seria", **({"lagrima": min(1, .1 + (t - 2.4) * .3)} if t > 2.4 else {})), i, 1))
        h.location = (0, -.47, 1.10); h.rotation_euler = (-.95 + PI * 0, 0, PI)
        camara(va((.30, -2.05, 1.50), (.14, -1.42, 1.47), suave(u)), va((0, 0, 1.34), (0, 0, 1.41), suave(u)), 42, foco=(0, -.12, 1.42), f=2.6)
    return c


# ============================================================ VIII · hoy

def telefono():
    o = suelto(caja(.085, .012, .17, .010), liso("#15171B", .3, capa=.6), "fono")
    p = lamina(.074, .152, liso("#CFE6FF", .4, emision=3.2), T(0, -.0075, 0), "luzfono"); p.parent = o
    return o


def con_fono(giro, x, y, **k):
    b = dict(boca="seria", cabeza=(0, .42, 0), ojos=(0, -.7), parpado=.40, torso=(.16, 0, 0), mano_i=(-.055, -.36, .885), mano_d=(.055, -.36, .885), tipo_i="pinza", tipo_d="pinza", dir_i=(.35, -.7, .5), dir_d=(-.35, -.7, .5), giro_i=0, giro_d=0, codo_i=(-1, .2, -.6), codo_d=(1, .2, -.6))
    b.update(k)
    return sentado(giro, x, y, **b)


def sala_hoy(R, act):
    S = Sala(3, True, hoy=True, oculta=("frente",))
    A = {}
    for j, (x, y, g) in enumerate(S.puestos):
        n = "hoy" if j == 7 else f"h{(j * 3 + 1) % 8}"
        A[j] = (Actor if j in act else Muneco)(R[n], con_fono(g, x, y))
        f = telefono(); q = (np.array(A[j].m.mano_i) + np.array(A[j].m.mano_d)) / 2
        f.location = q + V(0, .03, .05); f.rotation_euler = (-.45, 0, 0)
        A[j].f = f
        if j < 10:
            A[j].l = luz("AREA", tuple(q + V(0, .0, .07)), (x, y, 1.15), "#BFDCFF", .55, .10)
    return S, A


@toma("I01", 5)
def _(R, D):
    S, A = sala_hoy(R, (0, 1, 2, 3, 4, 6, 7, 8))

    def c(i, t, u):
        if i % 2 == 0:
            for j in (0, 1, 2, 3, 4, 6, 7, 8):
                x, y, g = S.puestos[j]
                A[j].pon(vivo(con_fono(g, x, y), i, j, .8))
        camara(va((2.2, 2.5, 1.22), (-.2, 3.20, 2.05), suave(u)), va((1.1, .4, .98), (0, -.4, .82), suave(u)), 27)
    return c


@toma("I02", 6, fija=False)
def _(R, D):
    S, A = sala_hoy(R, (1, 2, 3, 7))
    x, y, g = S.puestos[7]
    A[2].o.hide_render = True; A[2].l.hide_render = True
    for o in (A[2].f, *A[2].f.children):
        o.hide_render = True

    def c(i, t, u):
        q = tramo(t, 3.4, 4.4)
        for j in (1, 3):
            xx, yy, gg = S.puestos[j]; A[j].pon(vivo(con_fono(gg, xx, yy), i, j, .7))
        P = con_fono(g, x, y, cabeza=(0, .42 - .42 * q, .03 * q), ojos=(0, -.7 * (1 - q)), parpado=.40 - .18 * q, torso=(.16 - .14 * q, 0, 0), cejas=(.3 * q, -.1 * q))
        d = tramo(t, 4.2, 5.0)
        for k in ("mano_i", "mano_d"):
            P[k] = va(P[k], (P[k][0], -.42, .82), d)
        A[7].pon(vivo(P, i, 7, .8))
        m = (np.array(A[7].m.mano_i) + np.array(A[7].m.mano_d)) / 2
        A[7].f.location = m + V(0, .03, .05 - .02 * d); A[7].f.rotation_euler = (-.45 - .85 * d, 0, 0)
        camara(va((x + .35, y + 3.5, 1.42), (x + .05, y + 1.62, 1.24), suave(u)), va((x, y, 1.0), (x, y, 1.13), suave(u)), 38, foco=(x, y + .15, 1.12), f=2.6)
    return c


@toma("I03", 6)
def _(R, D):
    on, fo = cuarto_frontal(R)
    suelto(tubo(bezier([V(-2, -.42, 1.99), V(0, -.42, 1.93), V(2, -.42, 1.99)], 30), [.007, .007], 8), liso("#C9B89A", .8), "cuerda2")
    h = lamina(.54, .391, imagen(foto_revelada(NORA_FOTO, 1.6, 0, "ultima_final"), 0, .5), None, "papel", 6, 5)
    pz = [suelto(caja(.022, .035, .085, .006), madera("#C99A5A", True), "pinza", T(.62 + s * .2, -.42, 1.94)) for s in (-1, 1)]
    n = Actor(R["nora"], nora_mesa())
    cu = suelto(tubo([V(0, 0, 0), V(0, 0, -.55)], [.005, .005], 6), liso("#D8C8A8", .7), "cordel", T(-.62, -.05, 2.28)); bo = suelto(elipsoide(.022, .022, .022, 14, 10), madera("#C99A5A", True), "bolita", T(-.62, -.05, 1.72))
    LU = [(o, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"]
    em = [m for k, m in MATS.items() if k[0] == "liso" and k[4] == 9]

    def c(i, t, u):
        on(t)
        q = tramo(t, .2, 1.5); s = tramo(t, 2.2, 3.0); b = tramo(t, 4.4, 5.3)
        off = t > min(D - 1.2, 6.6)
        tir = tramo(t, min(D - 1.5, 6.3), min(D - 1.2, 6.6))
        fx, fz = .62, 1.94 - .235
        y0 = va((0, -.47, 1.10), (fx, -.43, fz), q)
        h.location = y0; h.rotation_euler = (-.75 * (1 - q) * 0 + .03 * math.sin(t * 3) * s, 0, 0)
        for o in pz: o.hide_render = q < 1
        a = nora_mesa(x=.32 * q, torso=(.0, .10 * q, 0), mano_i=va((-.27, -.40, 1.10), (.08, -.50, 1.62), q), mano_d=va((.27, -.40, 1.10), (.56, -.46, 1.62), q), dir_i=(.1, -.5, .8), dir_d=(-.1, -.5, .8), cabeza=(.25 * q, .15 - .25 * q, 0), ojos=(.2 * q, 0), cejas=(.1, -.5), parpado=.28)
        d = pose(x=.20, y=.10, boca="seria", cabeza=(.30, 0, 0), ojos=(.4, .1), cejas=(.1, -.5), parpado=.28)
        e = pose(x=-.10, y=.10, boca="sonrisa", boca_v=.25, cabeza=(-.05, .02, .03), ojos=(0, 0), cejas=(.15, -.35), mano_i=(-.50, -.16, 1.69 - .06 * tir), tipo_i="pinza", dir_i=(-.1, -.1, 1), codo_i=(-1, .2, -.5), parpado=.26)
        P = a if t < 2.2 else entre(a, d, s) if t < 3.0 else claves(t, [(4.4, d), (5.3, e)])
        if t >= 5.3: P = e
        n.pon(vivo(P, i, 1))
        bo.location.z = 1.72 - .06 * tir; cu.scale[2] = 1 + .11 * tir
        for o, w in LU: o.data.energy = 0 if off else w
        mundo("#8A1A10", .006 if off else .30)
        for m in em: m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0 if off else 9
        camara(va((.15, -2.55, 1.56), (.10, -2.75, 1.56), suave(u)), (.10, 0, 1.44), 36)
    return c
