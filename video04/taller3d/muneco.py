"""Muñecos de plastilina: cabeza, pelo por mechones, ropa, manos con dedos y poses con cinemática inversa.

Espacio local: x = derecha del cuadro cuando el muñeco mira a cámara, -y = hacia donde mira, z = arriba.
Un muñeco de pie mide cerca de 1,62 unidades.
"""
import copy

from nucleo import *

ALTO_CADERA, ALTO_HOMBRO = .775, 1.19
FEM, TIB, BRA, ANT = .37, .35, .235, .225

POSE = dict(
    x=0, y=0, z=0, giro=0,                     # lugar y orientación en la escena
    cadera=(0, 0, ALTO_CADERA), sentado=False,
    torso=(0, 0, 0),                           # inclinación: adelante, lado, torsión
    cabeza=(0, 0, 0),                          # guiño (izq/der), cabeceo (+ abajo), ladeo
    ojos=(0, 0), parpado=.24, cejas=(0, 0),    # mirada, cierre, (altura, enojo +/pena -)
    boca="sonrisa", boca_v=.5,
    mano_i=(-.245, -.04, .735), mano_d=(.245, -.04, .735), codo_i=(-.5, .8, -.1), codo_d=(.5, .8, -.1),
    tipo_i="relajada", tipo_d="relajada", giro_i=0, giro_d=0, dir_i=None, dir_d=None,
    pie_i=(-.095, 0, 0), pie_d=(.095, 0, 0), punta_i=0, punta_d=0,
)


def pose(base=None, **k):
    p = dict(copy.deepcopy(POSE) if base is None else copy.deepcopy(base))
    p.update(k)
    return p


def _mezcla(a, b, t):
    if isinstance(a, (tuple, list)) and a and not isinstance(a[0], str) and b is not None:
        return tuple(_mezcla(x, y, t) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)):
        return a + (b - a) * t
    return a if t < .5 else b


def entre(a, b, t):
    """Pose intermedia (t de 0 a 1)."""
    return {k: _mezcla(a[k], b[k], t) for k in a}


def suave(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def _ik(a, b, l1, l2, polo):
    d = b - a
    L = np.linalg.norm(d)
    m = min(L, (l1 + l2) * .995)
    u = d / (L + 1e-9)
    b = a + u * m
    x = (l1 * l1 - l2 * l2 + m * m) / (2 * m + 1e-9)
    h = math.sqrt(max(0, l1 * l1 - x * x))
    p = np.asarray(polo, float)
    p = p - u * (p @ u)
    p /= np.linalg.norm(p) + 1e-9
    return a + u * x + p * h, b


# ------------------------------------------------------------------ cabeza

RX, RY, RZ = .178, .168, .200
CABEZA = .73            # proporción de los muñecos de los videos 1 y 2: cerca de cinco cabezas de alto


def _craneo(p):
    """Deforma una esfera unitaria en una cabeza de mejillas llenas y mentón suave."""
    x, y, z = p[:, 0].copy(), p[:, 1].copy(), p[:, 2].copy()
    bajo = np.clip(-z, 0, 1)
    ancho = 1 + .10 * np.exp(-((z + .40) / .36) ** 2) - .16 * np.clip(bajo - .62, 0, 1) * 1.6 - .05 * np.clip(z, 0, 1)
    z = np.where(z < 0, z * .93, z)
    fondo = 1 - .10 * np.clip(bajo - .35, 0, 1)
    cara = np.clip(-y, 0, 1)
    x, y = x * ancho, y * fondo * (1 - .07 * cara)
    y -= .05 * np.exp(-((z + .72) / .22) ** 2) * cara      # mentón
    return np.stack([x * RX, y * RY, z * RZ], 1)


def sobre_craneo(az, el, d=0.0):
    """Punto sobre la cabeza. az=0 es la nariz; el=ángulo de elevación. d = separación de la piel."""
    u = np.array([[math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]])
    q = _craneo(u)[0]
    return q + u[0] * d


def _cabeza(m, a, P):
    piel = arcilla(a["piel"], .5, .42)
    rubor = arcilla(a.get("rubor", a["piel"]), .5, .3)
    e, f = elipsoide(1, 1, 1, 56, 40)
    c = _craneo(e)
    c *= (1 + .010 * onda3(c * 16, a["sem"]))[:, None]
    m((c, f), arcilla(a["piel"], .5, .42, rubor=a.get("rubor")))
    # orejas
    for s in (-1, 1):
        o = elipsoide(.026, .042, .054, 16, 12, .05, 3)
        m((o[0], o[1]), piel, T(s * (RX + .006), .012, -.022, 0, s * -.12, s * .5))
        o = elipsoide(.012, .024, .032, 12, 8)
        m((o[0], o[1]), rubor, T(s * (RX + .024), -.006, -.022, 0, s * -.12, s * .5))
    # nariz
    n = elipsoide(.031, .032, .027, 18, 14, .04, 5)
    m((n[0], n[1]), piel, T(0, -RY * .985 - .012, -.040))
    # ojos
    esc = a.get("ojo", .90) * .80
    blanco, iris, negro, brillo = liso("#F4EFE6", .18, capa=.6), liso(a.get("iris", "#4A2A16"), .2, capa=.8), liso("#0B0706", .12, capa=1), liso("#ffffff", .2, emision=1.4)
    gx, gy = P["ojos"]
    for s in (-1, 1):
        r = .0445 * esc
        cx, cy, cz = s * .066, -RY * .735, .018
        o = elipsoide(r, r * .80, r * 1.06, 24, 18)
        m((o[0], o[1]), blanco, T(cx, cy, cz, 0, 0, s * .16))
        yaw, pit = s * .10 + gx * .55, gy * .45
        dr = np.array([math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit)])
        for rad, mat, av in ((.0290 * esc, iris, .945), (.0165 * esc, negro, 1.0)):
            d = elipsoide(rad, rad * .34, rad, 20, 8)
            ce = np.array([cx, cy, cz]) + dr * np.array([r, r * .80, r * 1.06]) * av
            m((d[0], d[1]), mat, T(*ce, -pit, 0, yaw))
        ce = np.array([cx, cy, cz]) + dr * np.array([r, r * .8, r * 1.06]) * 1.09 + np.array([-.008, 0, .010])
        b = elipsoide(.0042, .003, .0042, 8, 6)
        m((b[0], b[1]), brillo, T(*ce))
        # párpados: casquetes de piel que bajan y suben
        cierre = min(1, max(0, P["parpado"]))
        for sup in (1, -1):
            q, fq = elipsoide(r * 1.10, r * .93, r * 1.15, 24, 20)
            corte = (1 - cierre * 1.02) * 1.06 if sup > 0 else -1.02 + cierre * .16
            z = q[:, 2] / (r * 1.15)
            z2 = np.maximum(z, corte) if sup > 0 else np.minimum(z, corte)
            k = np.sqrt(np.clip(1 - z2 ** 2, 0, 1)) / np.sqrt(np.clip(1 - z ** 2, 1e-6, 1))
            plano_ = np.where(z != z2, .0, 1)
            q = q.copy()
            q[:, 0] *= np.where(plano_ == 0, np.minimum(k, 1), 1)
            q[:, 1] *= np.where(plano_ == 0, np.minimum(k, 1), 1)
            q[:, 2] = z2 * r * 1.15
            m((q, fq), piel, T(cx, cy, cz, 0, s * P["cejas"][1] * .16 * (sup > 0), s * .16))
        # pestañas en ellas, ceja en todos
        alt, eno = P["cejas"]
        pts = [sobre_craneo(s * az, el + alt * .07 + eno * da, .010) for az, el, da in ((.20, .36, -.09), (.40, .44, -.01), (.62, .37, .07))]
        g = a.get("ceja", .0105) * 1.18
        m(tubo(bezier(pts, 10), [g * .75, g, g * .55], 10, .75, bulto=.05, sem=2), pelo(a["pelo"]))
        # línea de pestañas: marca el ojo, como en los muñecos anteriores
        zc = min(.98, (1 - cierre * 1.02) * 1.06) if cierre < .95 else -.02
        w_ = math.sqrt(max(.05, 1 - min(.97, abs(zc)) ** 2))
        lin = [V(cx + r * 1.10 * w_ * math.sin(t) * .98, cy - r * .97 * w_ * math.cos(t) * .98, cz + zc * r * 1.13 - .002) for t in np.linspace(-1.25, 1.25, 11)]
        m(tubo(bezier(lin, 14), [.0016, .0034, .0036, .0034, .0018], 8), liso("#24140E", .6))
    # boca
    tipo, v = P["boca"], P["boca_v"]
    labio = liso(a.get("labio", "#7A3426"), .6)
    if tipo in ("sonrisa", "seria", "pena"):
        cur = {"sonrisa": .10 * v, "seria": 0, "pena": -.10 * max(v, .3)}[tipo]
        an = .27 + .12 * v * (tipo == "sonrisa")
        pts = [sobre_craneo(x * an, -.53 + cur * (x * x) * 1.0, .001) for x in np.linspace(-1, 1, 7)]
        ros = arcilla(a.get("rubor", a["piel"]), .42, .3)
        m(tubo(bezier([q_ + V(0, .003, .0055) for q_ in pts], 14), [.002, .0075, .0062, .0075, .002], 10), ros)
        m(tubo(bezier([q_ + V(0, .002, -.0070) for q_ in pts], 14), [.002, .0075, .0100, .0075, .002], 10), ros)
        m(tubo(bezier([q_ + V(0, -.0045, 0) for q_ in pts], 14), [.0016, .0026, .0028, .0026, .0016], 8), labio)
    else:  # habla / asombro / llanto: boca abierta
        an, al = {"habla": (.042, .012 + .024 * v), "asombro": (.022, .028), "llanto": (.044, .024)}[tipo]
        q = sobre_craneo(0, -.56, -.004)
        o = elipsoide(an, .016, al, 20, 14)
        m((o[0], o[1]), liso("#3A0F0C", .7), T(*q, .35))
        if tipo != "asombro":
            o = elipsoide(an * .74, .010, al * .36, 14, 8, sup=.7)
            m((o[0], o[1]), liso("#F1EADC", .4), T(q[0], q[1] - .010, q[2] + al * .52, .35))
    if a.get("pecas"):
        rs = np.random.RandomState(8)
        for s in (-1, 1):
            for _ in range(7):
                q = sobre_craneo(s * rs.uniform(.24, .72), rs.uniform(-.34, -.16), .0008)
                d = elipsoide(.0042, .0030, .0036, 8, 6)
                m((d[0], d[1]), liso(a["pecas"], .7), T(*q))
    if P["boca"] == "llanto" or P.get("lagrima"):
        for s in (-1, 1):
            q = sobre_craneo(s * .46, -.20 - .22 * P.get("lagrima", .5), .004)
            d = elipsoide(.0075, .006, .013, 12, 10)
            m((d[0], d[1]), liso("#CFE8F2", .05, capa=1), T(*q))
    if a.get("sombrero"):
        fi = tela(a["sombrero"], "algodon")
        ha = torno([(.001, .165), (.085, .160), (.128, .135), (.150, .02), (.158, 0), (.262, -.012), (.268, -.022), (.150, -.022)], 44)
        m((ha[0] * V(1, 1.05, 1), ha[1]), fi, T(0, .014, .125, -.10))
        ci = torno([(.153, .040), (.162, .038), (.166, .008), (.158, .002)], 44)
        m((ci[0] * V(1, 1.05, 1), ci[1]), liso("#2A2522", .8), T(0, .014, .125, -.10))
    if a.get("lentes"):
        mo = liso(a["lentes"], .3, capa=.5)
        for s in (-1, 1):
            ang = np.linspace(0, 2 * np.pi, 25)
            pts = [V(s * .070 + .057 * math.cos(t), -RY * .80 - .050 - .010 * math.cos(t) ** 2 + .016 * abs(math.cos(t)) * (s * math.cos(t) > 0), .018 + .050 * math.sin(t)) for t in ang]
            m(tubo(pts, [.0062] * 2, 8, tapas=False), mo)
            m(tubo(bezier([V(s * .127, -RY * .80 - .040, .030), V(s * .172, -.08, .028), V(s * .186, .015, .012)], 10), [.005, .005], 8), mo)
        m(tubo(bezier([V(-.014, -RY * .80 - .052, .026), V(0, -RY * .80 - .060, .031), V(.014, -RY * .80 - .052, .026)], 6), [.0055, .0055], 8), mo)


# ------------------------------------------------------------------ pelo

def _casco(a, linea=.52, d=.012, nuca=-.62):
    """Base del pelo: cubre cráneo y nuca, deja libre la cara (linea = altura de la frente)."""
    e, f = elipsoide(1, 1, 1, 48, 36)
    q = _craneo(e)
    az = np.arctan2(e[:, 0], -e[:, 1])
    el = np.arcsin(np.clip(e[:, 2], -1, 1))
    lim = np.where(np.abs(az) < 1.15, linea - .10 * (np.abs(az) / 1.15) ** 2, np.interp(np.abs(az), [1.15, 1.45, 1.75, 3.15], [linea - .1, .10, -.25, nuca]))
    dentro = np.clip((el - lim) / .10, -1, 1)
    q = q + e * np.where(dentro > 0, d * np.minimum(1, dentro * 1.6), -.02)[:, None]
    return q, f


def _mechon(az0, el0, az1, el1, d0=.012, d1=.018, cae=0.0, n=9, onda=0.0, sem=0, fuera=0.0):
    """Camino sobre la cabeza desde (az0, el0) hasta (az1, el1) y luego cae libre."""
    pts = []
    for t in np.linspace(0, 1, n):
        q = sobre_craneo(az0 + (az1 - az0) * t, el0 + (el1 - el0) * t, d0 + (d1 - d0) * t + .012 * math.sin(t * math.pi))
        pts.append(q)
    if cae:
        u = pts[-1] - pts[-2]
        u /= np.linalg.norm(u) + 1e-9
        rad = np.array([math.sin(az1), -math.cos(az1), 0])
        for t in np.linspace(.2, 1, 6):
            pts.append(pts[n - 1] + V(0, 0, -cae * t) + rad * (fuera * t + onda * math.sin(t * 5 + sem)) + u * .02 * (1 - t))
    return np.array(pts)


def _pelo(m, a):
    est, mt, rs = a["peinado"], pelo(a["pelo"]), np.random.RandomState(a["sem"] + 11)
    g = a.get("mechon", .030)

    def T_(cam, r, sem=0, ap=.62):
        m(tubo(bezier(cam, max(12, len(cam) + 4)), r, 10, ap, arriba=cam[len(cam) // 2] * np.array([1, 1, .6]), bulto=.05, sem=int(sem)), mt)

    if est == "rizado":
        m(_casco(a, .56, .020), mt)
        k = 0
        for el in np.arange(-.45, 1.55, .20):
            n = max(1, int(15 * math.cos(el)))
            for j in range(n):
                az = j / n * 2 * math.pi + el * 3 + rs.uniform(-.1, .1)
                azn = (az + math.pi) % (2 * math.pi) - math.pi
                if abs(azn) < 1.25 and el < .50 or abs(azn) < 1.75 and el < -.02:
                    continue
                q = sobre_craneo(azn, el, .026 + rs.uniform(0, .014))
                r = rs.uniform(.030, .040)
                # rizo: espiral corta
                n0 = q / np.linalg.norm(q)
                t1 = np.cross(n0, rs.normal(size=3)); t1 /= np.linalg.norm(t1)
                t2 = np.cross(n0, t1)
                cam = [q + (t1 * math.cos(w) + t2 * math.sin(w)) * r * (.62 - .05 * w) + n0 * .006 * w for w in np.linspace(0, 6.6, 14)]
                m(tubo(cam, [.010, .0145, .015, .009], 8, bulto=.05, sem=k), mt)
                k += 1
        return
    m(_casco(a, a.get("frente", .56), .012, -.62 if est != "cola" else -.45), mt)
    parte = a.get("parte", .35)       # raya del pelo: azimut donde se abre
    if est == "corto":
        for j in range(46):           # corona hacia abajo, por capas
            capa = j % 3
            az = -math.pi + 2 * math.pi * (j / 46) + rs.uniform(-.06, .06)
            fr = abs(az) < 1.1
            el1 = (.50 + rs.uniform(-.04, .06)) if fr else (np.interp(abs(az), [1.1, 1.5, 1.9, 3.2], [.35, -.10, -.35, -.55]) + .12 * capa)
            barre = .55 if fr else .15
            T_(_mechon(az * .35 + parte * .8, 1.25 - .1 * capa, az + barre * (1 if parte > 0 else -1) * (.6 if fr else .3), el1, .020, .018 + .006 * (2 - capa)), [g * .6, g, g * .9, g * .25], j)
        for j in range(5):            # jopo
            T_(_mechon(parte - .1 * j, 1.0, -.62 + .30 * j, .50 + .03 * (j % 2), .030, .040), [g * .6, g * 1.1, g, g * .2], j)
        return
    if est in ("melena", "largo", "cola"):
        cae = {"melena": .11, "largo": .30, "cola": 0}[est]
        for lado in (-1, 1):
            for j in range(15):
                t = j / 14
                az1 = lado * (1.02 + 2.1 * t)
                if est == "cola":
                    T_(_mechon(parte * .5 + lado * .1, 1.35 - .8 * t * .3, lado * (1.05 + 1.7 * t), .28 - .1 * t, .016, .016, n=7)[:7], [g * .7, g, g * .8], j)
                    continue
                el1 = np.interp(t, [0, .25, 1], [-.30, -.42, -.50])
                T_(_mechon((parte + lado * .05) * (1 - t) ** 2 + az1 * (1 - (1 - t) ** 2) * .96, np.interp(t, [0, .35, 1], [1.10, 1.30, 1.50]) + rs.uniform(-.03, .03), az1, el1, .018, .030 + .006 * (j % 2), cae * rs.uniform(.86, 1.08), onda=.007, sem=j, fuera=.012 if est == "melena" else -.004),
                   [g * .7, g * 1.15, g * 1.1, g * .85, g * .22], j)
            # mechones que enmarcan la cara
            for j, (azf, elf, c_) in enumerate(((.98, .12, .10 + cae * .6), (.80, .40, 0), (.50, .56, 0))):
                T_(_mechon(parte + lado * .02, 1.02 - .1 * j, lado * azf, elf, .026, .030, c_, onda=.006, sem=j + 3), [g * .6, g * 1.05, g * .9, g * .2], j + 30)
        if est == "cola":
            for lado in (-1, 1):
                for j in range(4):
                    T_(_mechon(parte, 1.05 - .1 * j, lado * (.95 - .22 * j), .22 + .11 * j, .024, .026, .10 if j == 0 else 0), [g * .6, g, g * .9, g * .2], j + 9)
            for j in range(9):
                an = j / 9 * 2 * math.pi
                b = V(.018 * math.cos(an), RY + .02 + .014 * math.sin(an), .06)
                T_(bezier([b, b + V(.028 * math.cos(an), .07, -.02), b + V(.034 * math.cos(an), .085 + .02 * math.sin(an), -.13), b + V(.010 * math.cos(an), .06, -.25)], 14), [g * .5, g * .9, g * .85, g * .2], j)
            m(tubo([V(.034 * math.cos(t), RY + .028, .058 + .034 * math.sin(t)) for t in np.linspace(0, 6.283, 17)], [.010, .010], 8, tapas=False), liso(a.get("cintillo") or "#C8553D", .6))
        elif a.get("cintillo"):
            pts = [sobre_craneo(s, .0, .044) for s in ()]
            for t in np.linspace(-1.42, 1.42, 23):
                u = np.array([[math.sin(t), -.18 * math.cos(t), math.cos(t)]])
                u /= np.linalg.norm(u)
                pts.append(_craneo(u)[0] + u[0] * .031)
            m(tubo(pts, [.019, .019], 10, .42, arriba=(0, 0, 1)), tela(a["cintillo"], "algodon"))


# ------------------------------------------------------------------ manos y pies

def _mano(m, a, w, d, palma, tipo, s):
    """w = muñeca, d = dirección de los dedos, palma = normal de la palma, s = lado (+1 derecha del cuadro)."""
    piel = arcilla(a["piel"], .5, .42)
    d = d / np.linalg.norm(d)
    palma = palma - d * (palma @ d)
    palma /= np.linalg.norm(palma) + 1e-9
    l = np.cross(d, palma) * s                       # hacia el pulgar
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2] = l, palma, d
    M[:3, 3] = w + d * .040
    if np.linalg.det(M[:3, :3]) < 0:
        pass
    q = elipsoide(.036, .020, .045, 18, 14, .05, 7, .85)
    f = q[1] if np.linalg.det(M[:3, :3]) > 0 else q[1][:, ::-1]
    m((q[0], f), piel, M)
    curl = dict(relajada=(.35, .5), plana=(.02, .04), ola=(.55, .85), puno=(1.5, 1.6), pinza=(.75, .75), apunta=(1.5, 1.6))[tipo]
    for k in range(4):
        b = w + d * .076 + l * (.026 - .0175 * k)
        c1, c2 = curl
        if tipo == "apunta" and k == 0:
            c1, c2 = .02, .03
        L = [.034, .037, .035, .028][k]
        pts, an = [b - d * .014, b], 0
        for c_, seg in ((c1, L), (c2, L * .8), (c2 * .55, L * .5)):
            an += c_
            pts.append(pts[-1] + (d * math.cos(an) + palma * math.sin(an)) * seg)
        m(tubo(bezier(pts, 12), [.0125, .0125, .0115, .0100], 10, bulto=.03, sem=k), piel)
    b = w + d * .030 + l * .030
    if tipo in ("puno", "pinza", "apunta"):
        pts = [b, b + d * .022 + l * .014 + palma * .014, b + d * .040 - l * .004 + palma * .034]
    else:
        pts = [b, b + d * .020 + l * .022 + palma * .004, b + d * .046 + l * .028 + palma * .012]
    m(tubo(bezier(pts, 8), [.0145, .0135, .0110], 10), piel)


def _zapato(m, a, tob, punta, giro):
    """Zapatilla de lona con suela, puntera y cordones."""
    M = T(tob[0], tob[1], tob[2], punta, 0, giro)
    lona, goma = tela(a.get("zapato", "#2E3440"), "algodon"), arcilla(a.get("suela", "#E9E2D2"), .6, .3)
    u = elipsoide(.050, .098, .052, 26, 18, .02, 4, .82)
    p = u[0].copy()
    p[:, 2] *= np.where(p[:, 1] < -.01, .72, 1.0)
    p[:, 2] = np.maximum(p[:, 2], -.028)
    m((p, u[1]), lona, M @ T(0, -.040, .042))
    u = elipsoide(.055, .106, .020, 26, 10, 0, 0, .7)
    m((u[0], u[1]), goma, M @ T(0, -.042, .016))
    u = elipsoide(.043, .036, .028, 18, 12, 0, 0, .85)
    m((u[0], u[1]), goma if a.get("puntera", True) else lona, M @ T(0, -.112, .034))
    for k in range(3):
        y = -.086 + k * .020
        c = [V(-.026, y, .062 + k * .010), V(0, y - .004, .078 + k * .011), V(.026, y, .062 + k * .010)]
        t = tubo(bezier(c, 8), [.0048, .0048], 8)
        m((t[0], t[1], t[2]), goma, M)


# ------------------------------------------------------------------ cuerpo entero

def construir(a, P):
    """Devuelve la Malla del muñeco en coordenadas de la escena."""
    ma = Malla()
    G = T(P["x"], P["y"], P["z"], 0, 0, P["giro"])
    esc = a.get("escala", 1.0)
    G[:3, :3] *= esc
    pon = lambda pieza, mat, M=None: ma.pon(pieza, mat, G if M is None else G @ M)
    an = a.get("ancho", 1.0)
    cad = np.array(P["cadera"], float)
    ade, lad, tor = P["torso"]
    # columna: cadera → pecho → cuello
    dirc = np.array([math.sin(lad), -math.sin(ade), math.cos(ade) * math.cos(lad)])
    dm = np.array([math.sin(lad * .5), -math.sin(ade * .45), math.cos(ade * .45) * math.cos(lad * .5)])
    pecho = cad + dm * .22
    cuello = pecho + dirc * .235
    der = np.array([math.cos(tor) * math.cos(lad), math.sin(tor), -math.sin(lad)])
    der /= np.linalg.norm(der)
    fre = np.cross(dirc, der)                      # hacia atrás
    fre = -fre if fre[1] > 0 else fre
    arriba, manga = a["arriba"], a.get("manga") or a["arriba"]
    falda_ = a.get("falda")
    esp = bezier([cad + dm * (.0 if falda_ else .032), cad + dm * .09, pecho, pecho + dirc * .13, cuello - dirc * .012], 22)
    falda = a.get("falda")
    R = [(.128 * an, .096), (.133 * an, .102), (.136 * an, .104), (.144 * an, .100), (.128 * an, .086), (.062, .056)]
    x = np.linspace(0, 1, 22)
    xs = [0, .22, .48, .74, .90, 1.0]
    R = np.stack([np.interp(x, xs, [r[k] for r in R]) for k in (0, 1)], 1)
    k_ = np.sin(np.linspace(0, 1, 22) * math.pi) * .004
    pon(tubo(esp, R + k_[:, None], 32, arriba=fre, bulto=.018, sem=a["sem"], pliegues=.006), arriba)
    # pretina del chaleco/polerón
    if not a.get("vestido"):
        pon(tubo(esp[0:3] - dm * .012, R[0:3] * 1.035, 32, arriba=fre, tapas=False, pliegues=.0), arriba)
    # cuello de la camisa
    if a.get("cuello"):
        mc = tela(a["cuello"], "algodon")
        for s in (-1, 1):
            c = cuello + dirc * .006
            pts = [c - fre * -.050 * -1 + der * s * .030, c + der * s * .066 + dirc * .004, c + fre * .062 + der * s * .034 - dirc * .012, c + fre * .082 + der * s * .034 - dirc * .062]
            pts[0] = c - fre * .052 + der * s * .012
            pon(tubo(bezier(pts, 16), [.020, .022, .026, .009], 10, .36, arriba=dirc + fre * .4), mc)
        if a.get("corbata"):
            mt_ = tela(a["corbata"], "algodon")
            b = cuello + fre * .088 - dirc * .030
            pon(tubo(bezier([b, b - dirc * .07 + fre * .014, b - dirc * .20 + fre * .020], 12), [.013, .016, .022, .019], 12, .35, arriba=fre), mt_)
            n = elipsoide(.017, .014, .017, 12, 8, sup=.8)
            pon((n[0], n[1]), mt_, T(*(b + dirc * .008)))
    # cuello de piel
    guin, cab, lade = P["cabeza"]
    piel = arcilla(a["piel"], .5, .42)
    base_cab = cuello + dirc * .034
    pon(tubo([cuello - dirc * .05, cuello + dirc * .02, base_cab + dirc * .03], [.056, .053, .056], 18), piel)
    H = np.array(Matrix.Translation(Vector(base_cab)) @ Matrix.Rotation(guin + tor * .6, 4, "Z") @ Matrix.Rotation(cab, 4, "X") @ Matrix.Rotation(lade, 4, "Y"))
    # el pivote queda en la base del cráneo
    H = H @ T(0, -.018, RZ * .84 * CABEZA, 0, 0, 0, CABEZA)
    hp = lambda pieza, mat, M=None: ma.pon(pieza, mat, G @ H if M is None else G @ H @ M)
    if a.get("cache") is None:
        a["cache"] = {}
    ck = "pelo"
    if ck not in a["cache"]:
        t = []
        _pelo(lambda pieza, mat, M=None: t.append((pieza if M is None else (pieza[0] @ M[:3, :3].T + M[:3, 3], pieza[1], pieza[0]), mat)), a)
        a["cache"][ck] = t
    for pieza, mat in a["cache"][ck]:
        hp(pieza, mat)
    _cabeza(hp, a, P)
    # brazos
    for s, mano, codo, tipo, gi, dd in ((-1, P["mano_i"], P["codo_i"], P["tipo_i"], P["giro_i"], P["dir_i"]), (1, P["mano_d"], P["codo_d"], P["tipo_d"], P["giro_d"], P["dir_d"])):
        h = cuello + der * s * .118 * an - dirc * .070
        e, w = _ik(h, np.array(mano, float), BRA, ANT, codo)
        cam = np.vstack([bezier([h - der * s * .03 + dirc * .005, h * .55 + e * .45 + der * s * .004, e * .93 + (h + w) * .035, w * .5 + e * .5, w], 24)])
        corta = a.get("manga_corta")
        if corta:
            pon(tubo(cam, [.050, .046, .038, .035, .029], 16, bulto=.02, sem=3), piel)
            pon(tubo(cam[:12], [.060, .062, .058, .060], 20, bulto=.02, sem=5, pliegues=.012), manga)
        else:
            pon(tubo(cam, [.058, .060, .056, .054, .046, .040], 20, bulto=.022, sem=5 + s, pliegues=.020), manga)
            u = cam[-1] - cam[-4]
            u /= np.linalg.norm(u)
            pon(tubo([w - u * .020, w - u * .004, w + u * .010], [.042, .044, .041], 18, bulto=.01), manga)
        d = np.array(dd, float) if dd is not None else (w - e) / np.linalg.norm(w - e)
        pal = np.cross(d, np.array([0, 1., 0])) if abs(d[1]) < .8 else np.array([0, 0, -1.])
        pal = pal * -s if abs(d[1]) < .8 else pal
        if gi:
            pal = np.array(Matrix.Rotation(gi, 3, Vector(d / np.linalg.norm(d))) @ Vector(pal))
        _mano(pon, a, w, d, pal, tipo, s)
        if s < 0:
            ma.mano_i = (G @ np.append(w + d / np.linalg.norm(d) * .07, 1))[:3]
        else:
            ma.mano_d = (G @ np.append(w + d / np.linalg.norm(d) * .07, 1))[:3]
    # piernas
    ab = a.get("abajo")
    for s, pie, pu in ((-1, P["pie_i"], P["punta_i"]), (1, P["pie_d"], P["punta_d"])):
        h = cad + np.array([s * .068 * an, 0, -.01])
        t_ = np.array(pie, float) + np.array([0, 0, .070])
        k, t_ = _ik(h, t_, FEM, TIB, (s * .10, -1, .12))
        cam = bezier([h, h * .5 + k * .5, k + (k - (h + t_) / 2) * -.05, k * .5 + t_ * .5, t_], 26)
        if falda:
            pon(tubo(cam, [.058, .054, .046, .044, .036, .034], 18, bulto=.02, sem=2), piel)
            if a.get("calcetin"):
                pon(tubo(cam[16:], [.047, .046, .040, .041], 18, bulto=.02, sem=4, pliegues=.012), tela(a["calcetin"], "lana"))
        else:
            pon(tubo(cam, [.083, .079, .068, .064, .060, .064], 20, bulto=.025, sem=7 + s, pliegues=.030), ab)
            pon(tubo(cam[-5:-1], [.066, .072, .072, .067], 20, bulto=.03, sem=9 + s, pliegues=.012), ab)      # basta doblada
        _zapato(pon, a, np.array([t_[0], t_[1], t_[2] - .070]), pu, s * .10 + P.get("abre", 0) * s)
        if s < 0:
            ki = k
        else:
            kd = k
    if falda:
        if P["sentado"]:
            c0 = cad + np.array([0, .02, .0])
            c1 = (ki + kd) / 2
            sep = abs(kd[0] - ki[0]) / 2
            dd = (c1 - c0) / np.linalg.norm(c1 - c0)
            pon(tubo([c0 + V(0, .04, .03), c0 + dd * .06 + V(0, 0, .02), c0 * .5 + c1 * .5 + V(0, 0, .012), c1 - dd * .03, c1 + dd * .012 - V(0, 0, .012)],
                     [(.150 * an, .105), (.158 * an, .100), (.085 + sep, .086), (.080 + sep, .074), (.082 + sep, .066)], 36, arriba=(0, 0, 1), bulto=.03, pliegues=.012, sem=4), falda)
        else:
            largo = a.get("largo_falda", .30)
            pf = torno([(.128 * an, .035), (.138 * an, 0), (.160 * an, -.08), (.186 * an, -.18), (.208 * an, -largo), (.200 * an, -largo - .004), (.150 * an, -largo + .03)], 96, a.get("tablas", 14), .055)
            q = pf[0].copy()
            abre = max(abs(P["pie_i"][1]), abs(P["pie_d"][1]))
            q[:, 1] *= .90 + np.clip(-q[:, 2] / largo, 0, 1) * abre * 2.6
            # la tela envuelve las rodillas: a cada altura, el borde queda siempre por fuera de las piernas
            dz = np.clip(-q[:, 2], 0, None)
            yl = np.zeros(len(q)); yf = np.zeros(len(q))
            for r_, pie in ((ki, P["pie_i"]), (kd, P["pie_d"])):
                zz = np.array([0, max(.05, cad[2] - r_[2]), max(.12, cad[2] - .07 - pie[2])])
                yy = np.interp(dz, zz, [0, r_[1] - cad[1], pie[1] - cad[1]])
                yl, yf = np.maximum(yl, yy), np.minimum(yf, yy)
            rad = np.hypot(pf[0][:, 0], pf[0][:, 1]) * .90
            tr, de = np.maximum(1, (yl + .105) / rad), np.maximum(1, (-yf + .105) / rad)
            q[:, 1] = pf[0][:, 1] * .90 * np.where(pf[0][:, 1] > 0, tr, de)
            q[:, 0] += q[:, 2] * -lad * .3
            pon((q, pf[1]), falda, T(*cad))
    elif not P["sentado"]:
        pass
    if not falda:   # cadera del pantalón
        o = elipsoide(.139 * an, .109, .090, 32, 18, .01, 3, .9)
        pon((o[0], o[1]), ab, T(*(cad + V(0, 0, -.005))))
        if a.get("cinturon"):
            pon(tubo([cad + dm * .030, cad + dm * .044, cad + dm * .058], [(.143 * an, .113)] * 3, 30, arriba=fre, tapas=False), liso(a["cinturon"], .4))
    if a.get("camara"):   # cámara de fotos colgando
        c = pecho + fre * .150 - dirc * .02
        if P.get("camara_pos") is not None:
            c = np.array(P["camara_pos"], float)
        cu, mt_ = liso("#1C1B1C", .5), liso("#B9B4A8", .28, .9)
        M = T(*c, -ade)
        b = caja(.120, .044, .070, .010)
        pon((b[0], b[1]), cu, M)
        b = caja(.122, .046, .018, .006)
        pon((b[0], b[1]), mt_, M @ T(0, 0, .040))
        b = caja(.040, .040, .026, .006)
        pon((b[0], b[1]), mt_, M @ T(0, 0, .056))
        le = torno([(.0, -.02), (.031, -.02), (.031, .030), (.026, .034), (.022, .024), (.001, .020)], 26)
        pon((le[0], le[1]), cu, M @ T(0, -.022, 0, math.pi / 2))
        le = elipsoide(.021, .021, .006, 18, 8)
        pon((le[0], le[1]), liso("#22384A", .05, capa=1), M @ T(0, -.046, 0, math.pi / 2))
        if P.get("camara_pos") is None:
            for s in (-1, 1):
                pon(tubo(bezier([c + V(s * .060, 0, .03), pecho + fre * .118 + dirc * .12 + der * s * .075, cuello + der * s * .062 + fre * .03 + dirc * .012, cuello - fre * .06 + der * s * .02 + dirc * .02], 16), [.0075, .0075], 8, .4), liso("#3A2418", .6))
    ma.cabeza = (G @ H @ np.array([0, 0, 0, 1]))[:3]
    ma.G, ma.H = G, G @ H
    return ma


class Muneco:
    """Objeto de Blender que se vuelve a esculpir en cada pose."""

    def __init__(self, aspecto, P=None, nombre="muneco"):
        self.a, self.o, self.nombre, self._ult = dict(aspecto), None, nombre, None
        self.pon(P or pose())

    def pon(self, P):
        if P == self._ult:
            return self
        self._ult = copy.deepcopy(P)
        self.m = construir(self.a, P)
        me = self.m.datos(self.nombre)
        if self.o is None:
            self.o = bpy.data.objects.new(self.nombre, me)
            bpy.context.scene.collection.objects.link(self.o)
        else:
            viejo = self.o.data
            self.o.data = me
            bpy.data.meshes.remove(viejo)
        return self


# ------------------------------------------------------------------ poses de uso frecuente

ASIENTO = .47
PI2 = 1.45


def sentado(giro=0, x=0, y=0, **k):
    """Sentado en una silla con el asiento a la altura ASIENTO; la espalda queda en y local = 0."""
    b = dict(x=x, y=y, giro=giro, sentado=True, cadera=(0, 0, ASIENTO + .075), pie_i=(-.10, -.36, 0), pie_d=(.10, -.36, 0),
             mano_i=(-.13, -.37, ASIENTO + .325), mano_d=(.13, -.37, ASIENTO + .325), codo_i=(-1, .3, -.5), codo_d=(1, .3, -.5), dir_i=(.55, -.8, -.08), dir_d=(-.55, -.8, -.08), tipo_i="plana", tipo_d="plana", giro_i=PI2, giro_d=-PI2)
    b.update(k)
    return pose(**b)


def en_falda(giro=0, x=0, y=0, **k):
    """Sentado sin mesa: manos sobre las piernas."""
    b = dict(mano_i=(-.085, -.25, ASIENTO + .185), mano_d=(.085, -.25, ASIENTO + .185), dir_i=(.35, -.9, -.1), dir_d=(-.35, -.9, -.1), codo_i=(-1, .6, -.4), codo_d=(1, .6, -.4))
    b.update(k)
    return sentado(giro, x, y, **b)


def saludo(P, mano="d"):
    """El saludo de la Ola: codo doblado y mano curva a la altura del hombro."""
    cz = P["cadera"][2] + .455
    P = copy.deepcopy(P)
    s = 1 if mano == "d" else -1
    P[f"mano_{mano}"] = (s * .285, -.10, cz + .09)
    P[f"codo_{mano}"] = (s * 1.0, -.1, -.9)
    P[f"tipo_{mano}"] = "ola"
    P[f"dir_{mano}"] = (0, 0, 1)
    P[f"giro_{mano}"] = 0
    return P


def camina(P, fase, paso=.17):
    """Ciclo de caminata; fase en vueltas (1 = dos pasos)."""
    t = fase * 2 * math.pi
    P = copy.deepcopy(P)
    c = P["cadera"]
    P["cadera"] = (c[0] + .010 * math.sin(t), c[1], c[2] - .018 + .016 * abs(math.cos(t)))
    P["pie_i"] = (-.085, -paso * math.sin(t), max(0, .075 * math.cos(t)))
    P["pie_d"] = (.085, paso * math.sin(t), max(0, -.075 * math.cos(t)))
    P["punta_i"], P["punta_d"] = -.35 * math.sin(t) * (math.sin(t) < 0) * -1, .35 * math.sin(t) * (math.sin(t) > 0) * -1
    if P["tipo_i"] == "relajada" and P["dir_i"] is None:
        P["mano_i"] = (-.25, -.03 + .13 * math.sin(t), .72)
    if P["tipo_d"] == "relajada" and P["dir_d"] is None:
        P["mano_d"] = (.25, -.03 - .13 * math.sin(t), .72)
    return P
