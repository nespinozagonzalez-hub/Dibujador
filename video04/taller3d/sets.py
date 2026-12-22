"""Escenarios y utilería del video 04. Unidades: un alumno de pie mide ~1,62."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path

from nucleo import *
from muneco import *

FUENTES = Path(__file__).resolve().parent.parent / "fonts"
TEX = Path("/tmp/tex04")
TEX.mkdir(exist_ok=True)
PI = math.pi


def grupo():
    m = Malla()
    return m, (lambda pieza, mat, M=None: m.pon((pieza[0], pieza[1], pieza[2] if len(pieza) > 2 else pieza[0]), mat, M))


def copia(o, x=0, y=0, z=0, giro=0, s=1.0):
    c = bpy.data.objects.new(o.name, o.data)
    bpy.context.scene.collection.objects.link(c)
    c.location, c.rotation_euler, c.scale = (x, y, z), (0, 0, giro), (s, s, s)
    return c


def varilla(pts, r, mat, pon, nu=10, n=None):
    pon(tubo(bezier(pts, n or max(6, len(pts) * 5)), [r, r], nu), mat)


# ------------------------------------------------------------------ texturas dibujadas

def lienzo(nombre, w, h, fondo, dibujo):
    im = Image.new("RGB", (w, h), fondo)
    dibujo(ImageDraw.Draw(im), im)
    r = TEX / f"{nombre}.png"
    im.save(r)
    if str(r) in [bpy.path.abspath(i.filepath) for i in bpy.data.images]:
        for i in bpy.data.images:
            if bpy.path.abspath(i.filepath) == str(r):
                i.reload()
    return str(r)


def olas(d, x, y, e, col, g):
    """Emblema de tres crestas (página 9 del brief)."""
    def curva(p0, p1, p2):
        return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, 18)]
    for dx, a in ((0, 9), (17, 14), (38, 22)):
        q0 = (x + dx * e, y)
        q1 = (q0[0] + a * .75 * e, y - a * e)
        q2 = (q1[0] + a * .45 * e, q1[1] + a * .42 * e)
        q3 = (q2[0] - a * .45 * e, q2[1] + a * .08 * e)
        pts = curva(q0, (q0[0] + 2 * e, y - a * e), q1) + curva(q1, (q1[0] + a * .55 * e, q1[1]), q2) + curva(q2, (q2[0] - a * .3 * e, q2[1] - a * .22 * e), q3)
        for px, py in pts:
            d.ellipse([px - g, py - g, px + g, py + g], fill=col)


def tex_tarjeta(cruz=False):
    def f(d, im):
        d.rectangle([18, 18, 621, 381], outline="#17525A", width=7)
        if cruz:
            for a, b in (((190, 80), (450, 320)), ((450, 80), (190, 320))):
                rs = random.Random(3)
                for t in np.linspace(0, 1, 130):
                    x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 7 * math.sin(t * 5)
                    q = 17 + rs.uniform(-3, 3)
                    d.ellipse([x - q, y - q, x + q, y + q], fill="#B3241F")
        else:
            olas(d, 175, 262, 4.0, "#1F7F88", 14)
            d.rectangle([90, 312, 550, 320], fill="#8AA6A6")
    return lienzo("tarjeta_x" if cruz else "tarjeta", 640, 400, "#EADFC6", f)


def tex_cartel(k=0):
    def f(d, im):
        rs = random.Random(k)
        olas(d, 62 + rs.uniform(-10, 10), 330, 3.9, "#5A3A06", 13)
        x = 215
        pts = [(x, 40)]
        for y in range(80, 480, 42):
            pts.append((x + rs.uniform(-34, 34), y))
        d.line(pts, fill="#8E2A1E", width=20, joint="curve")
    return lienzo(f"cartel{k}", 430, 520, "#F0AE1E", f)


def tex_pizarra(lineas=(), avance=1.0, nombre="pizarra"):
    """Pizarra verde con polvo de tiza. avance = cuánto se ha escrito (0 a 1)."""
    def f(d, im):
        rs = np.random.RandomState(2)
        b = Image.fromarray((rs.rand(24, 48) * 255).astype(np.uint8)).resize(im.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(20))
        im.paste(Image.new("RGB", im.size, "#6F8B78"), (0, 0), b.point(lambda v: int(max(0, v - 95) * .55)))
        fu = ImageFont.truetype(str(FUENTES / "Caveat.ttf"), 128)
        fu.set_variation_by_axes([700])
        tot = sum(len(l) for l in lineas) or 1
        queda = avance * tot
        capa = Image.new("L", im.size, 0)
        dc = ImageDraw.Draw(capa)
        for i, l in enumerate(lineas):
            n = int(min(len(l), max(0, queda)))
            queda -= len(l)
            dc.text((90, 70 + i * 150), l[:n], font=fu, fill=235)
        grano = Image.fromarray((rs.rand(im.size[1], im.size[0]) * 255).astype(np.uint8)).point(lambda v: 255 if v > 62 else 60)
        capa = Image.composite(capa, Image.new("L", im.size, 0), grano)
        im.paste(Image.new("RGB", im.size, "#F1EEE2"), (0, 0), capa)
    return lienzo(nombre, 1400, 560, "#2F4A3C", f)


def nieve_tv(sem, nombre="nieve"):
    rs = np.random.RandomState(sem)
    g = rs.rand(108, 144)
    g = np.where(g > .5, .55 + g * .45, g * .35)
    ban = .85 + .15 * np.sin(np.linspace(0, 9, 108) + sem * 1.7)
    g = np.clip(g * ban[:, None], 0, 1)
    im = np.stack([g * .86, g * .97, g], 2)
    Image.fromarray((im * 255).astype(np.uint8)).resize((576, 432), Image.NEAREST).save(TEX / f"{nombre}.png")
    return str(TEX / f"{nombre}.png")


def tex_papel_vacio():
    return lienzo("papel", 64, 48, "#E6DED0", lambda d, im: None)


# ------------------------------------------------------------------ piezas sueltas

def silla(color="#C98A4A", metal="#6E7B78", paleta=True):
    """Pupitre con paleta: asiento, respaldo, patas de fierro y mesa."""
    m, pon = grupo()
    ma, me = madera(color, True), liso(metal, .38, .75)
    pon(caja(.42, .40, .035, .015), ma, T(0, -.17, ASIENTO - .012))
    pon(caja(.42, .032, .20, .015), ma, T(0, .055, ASIENTO + .33, -.10))
    for s in (-1, 1):
        varilla([V(s * .185, .13, 0), V(s * .185, .07, ASIENTO - .04), V(s * .185, .045, ASIENTO + .20), V(s * .185, .062, ASIENTO + .38)], .014, me, pon)
        varilla([V(s * .185, -.38, 0), V(s * .185, -.33, ASIENTO - .04), V(s * .185, .06, ASIENTO - .04)], .014, me, pon)
    if paleta:
        pon(caja(.56, .36, .030, .014), ma, T(0, -.52, ASIENTO + .245, .05))
        for s in (-1, 1):
            varilla([V(s * .235, -.60, 0), V(s * .235, -.56, .30), V(s * .235, -.52, ASIENTO + .22)], .014, me, pon)
        varilla([V(-.235, -.58, .14), V(0, -.58, .14), V(.235, -.58, .14)], .010, me, pon)
    return m.objeto("silla")


def libro(col, w=.17, h=.23, g=.032):
    m, pon = grupo()
    pon(caja(w, h, g, .006), arcilla(col, .6, .3), None)
    pon(caja(w * .96, h * .96, g * .72, .003), arcilla("#EADFC6", .8, .2), T(w * .03, 0, 0))
    return m.objeto("libro")


def televisor(emision=3.2):
    """Televisor de los 60 sobre un carrito. Pantalla hacia -y, centro en z=1,28."""
    m, pon = grupo()
    ma, ne, me = madera("#6B3F22", True), liso("#171514", .45), liso("#A9A49A", .3, .85)
    pon(caja(.86, .46, .62, .045), ma, T(0, .05, 1.28))
    pon(caja(.80, .05, .56, .03), ne, T(0, -.175, 1.28))
    for z in (1.42, 1.28):
        c = torno([(.0, .03), (.036, .03), (.040, .0)], 24)
        pon(c, me, T(.325, -.20, z, PI / 2))
    for k in range(5):
        pon(caja(.11, .012, .010, .004), me, T(.325, -.205, 1.16 - k * .022))
    for s in (-1, 1):
        varilla([V(0, .10, 1.60), V(s * .14, .10, 1.80), V(s * .30, .10, 2.02)], .006, me, pon)
    e = elipsoide(.07, .05, .035, 18, 10)
    pon(e, ne, T(0, .10, 1.60))
    for x in (-.40, .40):
        for y in (-.16, .26):
            varilla([V(x, y, .05), V(x, y, .5), V(x, y, .97)], .016, me, pon)
            pon(elipsoide(.035, .035, .035, 12, 8), ne, T(x, y, .035))
    for z in (.955, .36):
        pon(caja(.90, .52, .025, .01), me, T(0, .05, z))
    m.objeto("tv")
    p = elipsoide(.29, .05, .225, 40, 26, sup=.62)
    vidrio = suelto(p, liso("#0c1214", .12, capa=1), "vidrio", T(-.085, -.158, 1.28))
    im = bpy.data.images.load(nieve_tv(0), check_existing=False)
    im.name = "nieve"
    o = lamina(.575, .445, imagen(im, emision), T(-.085, -.236, 1.28), "pantalla", 28, 22)
    q = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", q)
    q = q.reshape(-1, 3)
    # esquinas redondeadas y pantalla abombada
    a, b = q[:, 0] / .2875, q[:, 2] / .2225
    m_ = np.maximum(np.abs(a), np.abs(b))
    k = m_ / np.maximum((np.abs(a) ** 5 + np.abs(b) ** 5) ** .2, 1e-6)      # del rectángulo a una superelipse
    k = 1 + (k - 1) * m_ ** 3
    q[:, 0], q[:, 2] = q[:, 0] * k, q[:, 2] * k
    q[:, 1] = .010 * (a * a + b * b)
    o.data.vertices.foreach_set("co", q.astype(np.float32).ravel())

    def cuadro(n):
        im.filepath = nieve_tv(n, f"nieve{n % 16}")
        im.reload()
    return cuadro


def cortina(ancho, alto, color, M, tablas=16):
    x = np.linspace(-ancho / 2, ancho / 2, tablas * 8 + 1)
    z = np.linspace(-alto / 2, alto / 2, 10)
    X, Z = np.meshgrid(x, z)
    Y = .050 * np.sin(X / ancho * tablas * 2 * PI) + .016 * np.sin(X * 9 + Z * 2)
    return suelto((np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), rejilla(len(x), len(z) - 1, False)), tela(color, "algodon", False), "cortina", M)


def ventana(w, h, M, color_marco="#E9DFC8", cielo="#CFE6F5", brillo=1.6, hojas=3):
    """Ventana en una pared que mira hacia -y local."""
    m, pon = grupo()
    mm = arcilla(color_marco, .6, .3)
    pon(caja(w + .16, .12, .08, .02), mm, T(0, 0, h / 2 + .03))
    pon(caja(w + .24, .20, .07, .02), mm, T(0, -.03, -h / 2 - .03))
    for k in range(hojas + 1):
        pon(caja(.06, .10, h, .015), mm, T(-w / 2 + k * w / hojas, 0, 0))
    pon(caja(w, .06, .045, .012), mm, T(0, 0, h * .12))
    o = m.objeto("ventana")
    o.matrix_world = Matrix(M.tolist())

    def f(d, im):
        W, H = im.size
        for y in range(H):
            t = y / H
            c0, c1 = (np.array(hexlin(cielo)[:3]) ** (1 / 2.2) * 255), np.array([250, 240, 214])
            d.line([(0, y), (W, y)], fill=tuple(int(v) for v in c0 * (1 - t) + c1 * t))
        rs = random.Random(5)
        for k in range(9):
            x = rs.uniform(0, W)
            for j in range(16):
                r_ = rs.uniform(14, 34)
                px, py = x + rs.uniform(-40, 40), H * .80 + rs.uniform(-34, 30)
                d.ellipse([px - r_, py - r_, px + r_, py + r_], fill=rs.choice(["#7F9A52", "#93AB5F", "#6B8747"]))
        d.rectangle([0, H * .9, W, H], fill="#A9B56A")
    lamina(w, h, imagen(lienzo(f"cielo{cielo[1:]}", 480, 320, cielo, f), brillo), M @ T(0, .10, 0), "cielo").visible_shadow = False


def cuadro_pared(w, h, mat, M, marco="#8A5A34"):
    lamina(w, h, mat, M @ T(0, -.022, 0))
    if marco:
        o = suelto(caja(w + .07, .035, h + .07, .012), madera(marco, True), "marco", M)
        return o


def afiche(k):
    """Afiches abstractos, sin texto."""
    def f(d, im):
        rs = random.Random(k)
        pal = ["#D9912F", "#C8553D", "#5E8C4A", "#4F78A8", "#EADFC6", "#6B5340"]
        for _ in range(4):
            x, y, r_ = rs.uniform(40, 260), rs.uniform(60, 340), rs.uniform(40, 110)
            d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=rs.choice(pal))
        for j in range(3):
            d.rectangle([40, 330 + j * 18, 260 - j * 40, 338 + j * 18], fill="#8A7A60")
    return imagen(lienzo(f"afiche{k}", 300, 400, ["#EADFC6", "#D8E0D2", "#F0E2BC"][k % 3], f))


# ------------------------------------------------------------------ salas

class Sala:
    """Sala de clases. La pizarra está en y=+3,4 y los alumnos la miran; la pared del fondo está en y=-3,6."""

    PIZ = V(0, 3.33, 1.62)

    def __init__(self, fase=0, orden=False, hoy=False, filas=3, cols=5, oculta=()):
        par = ["#EAD6A8", "#E4D4B2", "#C9C8B2", "#A9BCB8", "#8FA9AA"][fase] if not hoy else "#C9D0D4"
        zoc = ["#8C9A5E", "#8A9A6C", "#7F9484", "#5F8288", "#4C7078"][fase] if not hoy else "#7C8B98"
        pared, zocalo = arcilla(par, .8, .5, False, .22, .06), arcilla(zoc, .7, .5, False, .22, .06)
        piso = arcilla("#A8784A" if not hoy else "#8D9296", .5, .45, False, .3, .12)
        if hoy:
            suelto(caja(8.6, 7.6, .1, .02), piso, "piso", T(0, -.1, -.05))
        else:                  # tablas una a una, con tonos distintos y juntas a la vista
            suelto(caja(8.6, 7.6, .1, .02), arcilla("#3A2416", .9, .3), "piso", T(0, -.1, -.075))
            rp = random.Random(21)
            for k in range(43):
                y = -3.9 - rp.uniform(0, 1.6)
                while y < 3.7:
                    l_ = rp.uniform(1.5, 2.6)
                    suelto(caja(l_ - .012, .188, .05, .009), madera(["#9A6236", "#8A5429", "#A56C3E", "#7E4B26", "#935B31"][rp.randrange(5)], False), "tabla", T(-4.2 + k * .2, y + l_ / 2, -.025 + rp.uniform(-.002, .002), 0, 0, PI / 2))
                    y += l_
        muros = dict(frente=(8.6, 0, 3.5, 0), fondo=(8.6, 0, -3.7, PI), izq=(7.4, -4.1, -.1, PI / 2), der=(7.4, 4.1, -.1, -PI / 2))
        for n, (w, x, y, g) in muros.items():
            if n in oculta:
                continue
            if n == "izq":      # deja los vanos de las ventanas
                suelto(caja(w, .12, .95, .02), zocalo, n, T(x, y, .475, 0, 0, g))
                suelto(caja(w, .12, .45, .02), pared, n, T(x, y, 2.88, 0, 0, g))
                for yy in (-3.62, -1.25, 1.12, 3.42):
                    suelto(caja(.35, .12, 1.75, .02), pared, n, T(x, yy, 1.8, 0, 0, g))
                for yy in (-2.43, -.06, 2.28):
                    ventana(1.95, 1.65, T(x, yy, 1.80, 0, 0, g), cielo="#CFE6F5" if not hoy else "#C8D4E2", brillo=1.5 if fase < 3 else 1.1)
            else:
                suelto(caja(w, .10, .95, .02), zocalo, n, T(x, y, .475, 0, 0, g))
                if not hoy:    # zócalo de tablas verticales
                    for j in range(int(w / .16)):
                        q_ = (np.array(T(x, y, .47, 0, 0, g)) @ np.array([-w / 2 + .08 + j * .16, -.055, 0, 1]))
                        suelto(caja(.150, .03, .93, .010), madera(zoc, True, .8), n, T(q_[0], q_[1], .47, 0, 0, g))
                suelto(caja(w, .12, 2.20, .02), pared, n, T(x, y, 2.02, 0, 0, g))
                suelto(caja(w, .15, .05, .015), madera("#7A5230", True), n, T(x, y, .96, 0, 0, g))
        suelto(caja(8.6, 7.6, .1, .02), arcilla("#D8CFBA" if not hoy else "#D5D9DB", .9, .3, False, .3), "cielo", T(0, -.1, 3.16))
        for x in (-1.9, 1.9):
            for y in (-1.6, 1.2):
                suelto(caja(1.5, .22, .09, .02), arcilla("#C9C4B4", .5, .2), "tubo", T(x, y, 3.03))
                suelto(caja(1.4, .14, .03, .01), liso("#FFF6E0" if not hoy else "#EAF4FF", .5, emision=2.2), "luz", T(x, y, 2.975))
        # pizarra
        if hoy:
            suelto(caja(3.3, .05, 1.35, .02), liso("#A9AEB2", .4, .5), "marco", T(0, 3.42, 1.62))
            lamina(3.2, 1.25, liso("#F2F5F6", .25), T(0, 3.385, 1.62))
            self.piz = None
        else:
            suelto(caja(3.34, .06, 1.44, .02), madera("#7A4E28", True), "marco", T(0, 3.42, 1.62))
            self.piz = bpy.data.images.load(tex_pizarra(), check_existing=False)
            self.piz.name = "pizarra"
            lamina(3.2, 1.28, imagen(self.piz, 0, .85), T(0, 3.38, 1.62))
            suelto(caja(3.2, .10, .03, .01), madera("#7A4E28", True), "repisa", T(0, 3.35, .93))
            suelto(caja(.16, .06, .05, .015), arcilla("#4A4038", .9, .3), "borrador", T(.9, 3.33, .97))
            for k in range(3):
                suelto(tubo([V(0, 0, 0), V(.08, 0, 0)], [.010, .010], 8), arcilla("#F4EFE2", .9, .2), "tiza", T(-.3 + k * .12, 3.33, .955, 0, 0, .3 * k))
        # escritorio del profesor
        m, pon = grupo()
        w = madera("#8A5A30", True)
        pon(caja(1.35, .62, .05, .02), w, T(0, 0, .78))
        pon(caja(1.25, .04, .55, .01), w, T(0, -.24, .50))
        for s in (-1, 1):
            pon(caja(.05, .56, .75, .01), w, T(s * .61, 0, .38))
        self.escritorio = m.objeto("escritorio")
        self.escritorio.location = (-2.35, 2.45, 0) if not hoy else (-2.6, 2.5, 0)
        for k, c_ in enumerate(("#7A3E2E", "#4F6E58", "#C99A4A")):
            o = libro(c_)
            o.location, o.rotation_euler = (-2.7, 2.5, .825 + k * .034), (0, 0, .2 * k)
        # pared del fondo: afiches, estante, diario mural
        if "fondo" not in oculta:
            for k, x in enumerate((-2.9, -1.95, 2.1, 3.05)):
                lamina(.62, .82, afiche(k + (4 if hoy else 0)), T(x, -3.60, 1.85, 0, .02 * (-1) ** k, PI))
            m, pon = grupo()
            pon(caja(1.9, .30, .05, .015), w, T(0, 0, 1.22))
            pon(caja(1.9, .30, .05, .015), w, T(0, 0, .68))
            pon(caja(1.9, .30, .05, .015), w, T(0, 0, .12))
            for x in (-.94, 0, .94):
                pon(caja(.05, .30, 1.2, .015), w, T(x, 0, .62))
            rs = random.Random(3)
            for z in (.15, .71):
                x = -.88
                while x < .84:
                    g, h = rs.uniform(.035, .06), rs.uniform(.26, .40)
                    if abs(x) > .05:
                        pon(caja(g, .20, h, .008), arcilla(rs.choice(["#7A3E2E", "#4F6E58", "#C99A4A", "#4F6880", "#8A6A42", "#D8C48A"]), .7, .3), T(x + g / 2, -.02, z + h / 2, 0, rs.uniform(-.05, .05)))
                    x += g + .006
            e = elipsoide(.17, .17, .17, 26, 18)
            pon(e, arcilla("#5F8FA8", .4, .3), T(-.55, 0, 1.46))
            varilla([V(-.55, 0, 1.24), V(-.55, 0, 1.30)], .05, liso("#A9814A", .4, .6), pon)
            for j in range(9):
                a = j / 9 * 6.28
                varilla([V(.55, 0, 1.40), V(.55 + .10 * math.cos(a), .10 * math.sin(a), 1.62), V(.55 + .24 * math.cos(a), .2 * math.sin(a), 1.58 + .05 * (j % 3))], .016, arcilla("#5E7A3C", .6, .4), pon)
            pon(torno([(.0, 1.25), (.09, 1.25), (.12, 1.42), (.10, 1.42), (.0, 1.40)], 22), arcilla("#B8603C", .7, .4), T(.55, 0, 0))
            o = m.objeto("estante")
            o.location, o.rotation_euler = (0, -3.42, 0), (0, 0, PI)
        # puerta a la derecha
        if "der" not in oculta:
            suelto(caja(1.0, .08, 2.15, .02), madera("#9A6A3C", True), "puerta", T(4.02, 2.2, 1.07, 0, 0, -PI / 2))
            suelto(elipsoide(.04, .04, .04, 14, 10), liso("#C9A45A", .25, .9), "pomo", T(3.93, 1.80, 1.02))
        # pupitres
        self.puestos = []
        s0 = silla("#9C6030" if not hoy else "#B9A07A", "#6E7B78" if not hoy else "#50585E")
        s0.location = (0, 0, -20)
        rs = random.Random(7)
        for j in range(filas):
            for i in range(cols):
                x, y, g = (i - (cols - 1) / 2) * 1.22, 1.0 - j * 1.42, PI
                if not orden and not hoy:
                    x, y, g = x + rs.uniform(-.13, .13), y + rs.uniform(-.14, .14), g + rs.uniform(-.24, .24)
                copia(s0, x, y, 0, g)
                self.puestos.append((x, y, g))
                if not hoy and not orden and rs.random() < .75:      # cuadernos y lápices sobre la paleta
                    M = np.array(T(x, y, 0, 0, 0, g))
                    q_ = M @ np.array([rs.choice((-.14, .14)), -.56, ASIENTO + .274, 1])
                    o = libro(rs.choice(["#7A3E2E", "#4F6E58", "#33506E", "#B98A3A"]), .15, .20, .016); o.location, o.rotation_euler = q_[:3], (0, 0, g + rs.uniform(-.3, .3))
                    q_ = M @ np.array([.02, -.63, ASIENTO + .272, 1])
                    suelto(tubo([V(0, 0, 0), V(.13, .02, 0)], [.006, .006], 6), arcilla(rs.choice(["#C9962E", "#8A2E22"]), .5, .2), "lapiz", T(*q_[:3], 0, 0, rs.uniform(-.5, .5)))
        self.luces(fase, hoy)

    def luces(self, fase, hoy):
        if hoy:
            mundo("#8FA6C0", .25)
            luz("AREA", (0, 0, 2.9), (0, 0, 0), "#E6F0FF", 85, 5, 4.5)
            luz("AREA", (-3.7, .2, 1.9), (0, 0, .8), "#C9DBF0", 60, 5, 1.6)
            return
        sol = ["#FFC98A", "#FFD7A6", "#FFE9CC", "#DCE9F2", "#C4DCE6"][fase]
        mundo(["#FFF0DA", "#FFF0DC", "#F2F0E6", "#CFDCE2", "#B4CDD4"][fase], .40)
        luz("SUN", (-8, 1.8, 5), (0, -.2, 0), sol, [9.0, 4.2, 3.4, 2.6, 1.6][fase], .03)
        luz("AREA", (-3.8, 0, 1.9), (0, .3, .7), sol, 170, 5.4, 1.6)
        luz("AREA", (.6, .2, 2.92), (.6, .2, 0), ["#FFF3E0", "#FFF4E4", "#F6F5EE", "#DCE8EC", "#C4DBE1"][fase], 38, 5, 4)
        luz("AREA", (1.2, 3.1, 2.7), (0, -.4, .9), "#FFEBD0", 70, 2.6, 1.4)

    def escribe(self, lineas, avance):
        self.piz.filepath = tex_pizarra(lineas, avance, f"pizarra_{int(avance * 1000)}_{len(lineas)}")
        self.piz.reload()


def sala_reunion(caida=False, luz_dia=False, sillas=True):
    """Sala grande y oscura. Televisor en y=+4, público mirando hacia +y."""
    pared, piso = arcilla("#3E5560", .8, .5, False, .2, .08), arcilla("#4A3B30", .45, .5, False, .25, .15)
    suelto(caja(11, 13, .1, .02), piso, "piso", T(0, 0, -.05))
    suelto(caja(11, .12, 3.6, .02), pared, "f", T(0, 5.4, 1.8))
    suelto(caja(11, .12, 3.6, .02), pared, "a", T(0, -6.4, 1.8))
    for s in (-1, 1):
        suelto(caja(13, .12, 3.6, .02), pared, "l", T(s * 5.5, 0, 1.8, 0, 0, PI / 2))
        for y in (-3.6, -.6, 2.4):
            cortina(2.2, 2.7, "#5A2E2A" if False else "#4A4A5E", T(s * 5.34, y, 1.65, 0, 0, s * PI / 2))
    suelto(caja(11, 13, .1, .02), arcilla("#2E3A40", .9, .4, False, .3), "t", T(0, 0, 3.65))
    for y in (-3, 0, 3):
        suelto(caja(11, .22, .22, .03), arcilla("#26323A", .9, .4, False, .3), "viga", T(0, y, 3.5))
    # tarima y telón enrollable
    suelto(caja(6.4, 1.9, .16, .03), madera("#6A4426", False), "tarima", T(0, 4.35, .08))
    return dict(piso=0)


def telon(M, w=4.4, h=2.5, img=None, emision=0.0):
    if img:
        lamina(w, h, imagen(img, emision), M)
    else:
        lamina(w, h, arcilla("#D9D6CB", .9, .1), M)
    suelto(caja(w + .12, .07, .07, .02), liso("#1C1C1E", .5), "riel", M @ T(0, .01, h / 2 + .02))
    suelto(caja(w + .06, .05, .05, .02), liso("#1C1C1E", .5), "riel", M @ T(0, .01, -h / 2 - .01))


def cuarto_oscuro():
    """Cuarto rojo. La mesa va contra y=+1,2; Nora trabaja del lado de -y mirando hacia +y, o de frente según el plano."""
    pared = arcilla("#6A5A54", .85, .5, False, .25, .1)
    suelto(caja(4.6, 4, .1, .02), arcilla("#3A2E2A", .6, .5, False, .3), "piso", T(0, 0, -.05))
    suelto(caja(4.6, .12, 3, .02), pared, "fondo", T(0, 1.75, 1.5))
    for s in (-1, 1):
        suelto(caja(4, .12, 3, .02), pared, "lado", T(s * 2.2, 0, 1.5, 0, 0, PI / 2))
    suelto(caja(4.6, 4, .1, .02), pared, "techo", T(0, 0, 3.0))
    w = madera("#5A3A24", False)
    # repisa con frascos
    suelto(caja(2.9, .30, .05, .015), w, "repisa", T(.35, 1.52, 1.88))
    rs = random.Random(2)
    for k in range(9):
        r_, h = rs.uniform(.05, .08), rs.uniform(.16, .27)
        x = -.95 + k * .31
        suelto(torno([(0, 0), (r_, 0), (r_ * 1.02, h * .72), (r_ * .42, h * .86), (r_ * .42, h), (0, h)], 22), liso(rs.choice(["#5A2A16", "#3A2418", "#8A7A6A", "#6A4A30"]), .15, capa=.6), "frasco", T(x, 1.50, 1.905))
        suelto(caja(r_ * 1.3, .006, h * .32, .003), arcilla("#D8CDB8", .9, .2), "etiqueta", T(x, 1.50 - r_ * 1.03, 1.905 + h * .36))
    # ampliadora
    m, pon = grupo()
    ne, me = liso("#1D1B1C", .4), liso("#9A958C", .3, .8)
    pon(caja(.46, .42, .035, .01), w, T(0, 0, .02))
    varilla([V(0, .16, .03), V(0, .14, .45), V(0, .12, .88)], .022, me, pon)
    pon(caja(.14, .22, .10, .02), ne, T(0, .03, .74))
    pon(torno([(.001, .28), (.05, .28), (.085, .20), (.095, .04), (.06, -.02), (.04, -.12), (.001, -.12)], 26), ne, T(0, -.10, .70))
    o = m.objeto("ampliadora")
    o.location = (-1.42, 1.10, .92)
    mesa(0, .95)
    farol()


def mesa(x=0, y=.95):
    w = madera("#5A3A24", False)
    suelto(caja(4.0, .95, .07, .02), w, "mesa", T(x, y, .885))
    for s in (-1, 1):
        suelto(caja(.09, .8, .85, .02), w, "pata", T(x + s * 1.85, y, .42))


def farol():
    m, pon = grupo()
    pon(torno([(.001, .16), (.05, .15), (.12, .03), (.125, 0), (.115, 0), (.001, .06)], 26), liso("#2A2422", .4, .4), None)
    varilla([V(0, 0, .15), V(0, 0, .55)], .008, liso("#1C1817", .6), pon)
    o = m.objeto("farol")
    o.location = (-1.0, .75, 2.32)
    suelto(elipsoide(.062, .062, .072, 20, 14), liso("#FF3A22", .3, emision=9), "ampolleta", T(-1.0, .75, 2.31))


def luz_roja(k=1.0):
    mundo("#8A1A10", .35 * k)
    return [luz("POINT", (-1.0, .72, 2.18), color="#FF2A14", W=88 * k, tam=.10), luz("AREA", (1.9, -.9, 2.3), (0, .8, 1), "#FF3A20", 24 * k, 1.4),
            luz("AREA", (.2, 1.3, 2.8), (0, .4, 1), "#FF2A14", 18 * k, 1.8)]


def bandeja(M, col="#D8D2C6"):
    """Bandeja de revelado con líquido. Devuelve el objeto del líquido."""
    m, pon = grupo()
    c = arcilla(col, .4, .25)
    pon(caja(.72, .56, .02, .008), c, T(0, 0, .01))
    for s in (-1, 1):
        pon(caja(.74, .028, .085, .012), c, T(0, s * .28, .042, s * -.18))
        pon(caja(.028, .58, .085, .012), c, T(s * .365, 0, .042, 0, s * .18))
    o = m.objeto("bandeja")
    o.matrix_world = Matrix(M.tolist())
    x, y = np.meshgrid(np.linspace(-.352, .352, 40), np.linspace(-.268, .268, 32))
    p = np.stack([x.ravel(), y.ravel(), 0 * x.ravel()], 1)
    f = rejilla(40, 31, False)
    ma = bpy.data.materials.get("liquido")
    if not ma:
        ma = bpy.data.materials.new("liquido")
        ma.use_nodes = True
        nt = ma.node_tree
        nt.nodes.clear()
        out, mix, tr, gl, fr = (nt.nodes.new(n) for n in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel"))
        tr.inputs[0].default_value = (.93, .90, .88, 1)
        gl.inputs["Roughness"].default_value = .04
        fr.inputs[0].default_value = 1.33
        nt.links.new(fr.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    o = suelto((p, f), ma, "liquido", M @ T(0, 0, .058))

    def ondas(t, fuerza=.0035):
        q = p.copy()
        d = np.hypot(p[:, 0] - .1, p[:, 1] + .1)
        q[:, 2] = fuerza * (np.sin(d * 46 - t * 7) * np.exp(-d * 2.5) + .6 * np.sin(p[:, 0] * 19 + t * 3) * np.sin(p[:, 1] * 15 - t * 2.3))
        o.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
        o.data.update()
    ondas(0)
    return ondas


def foto_revelada(ruta, avance, velo=0.0, nombre="revelado", cruda=False):
    """Prepara la foto a medio revelar: papel blanco → imagen en blanco y negro. velo = borrosa y manchada."""
    im = Image.open(ruta).convert("L" if not cruda else "RGB")
    w, h = im.size
    im = im.crop((int(w * .10), 0, int(w * .90), h)).resize((800, 562), Image.LANCZOS)
    a = np.asarray(im).astype(float) / 255
    if a.ndim == 2:
        a = np.clip((a - np.percentile(a, 2)) / (np.percentile(a, 98) - np.percentile(a, 2) + 1e-6), 0, 1)
        a = np.stack([a] * 3, 2) * V(1, .97, .92) * .93 + .03
    if velo:
        b = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(11 * velo))).astype(float) / 255
        rs = np.random.RandomState(int(velo * 100) + 3)
        man = np.asarray(Image.fromarray((rs.rand(6, 8) * 255).astype(np.uint8)).resize((800, 562), Image.BICUBIC)).astype(float) / 255
        man = np.clip((man - .52) * 5, 0, 1)[..., None] * velo
        a = b * (1 - man * .85) + man * .85 * V(.97, .94, .86)
    # los oscuros aparecen antes, con un frente irregular
    rs = np.random.RandomState(4)
    n = np.asarray(Image.fromarray((rs.rand(9, 13) * 255).astype(np.uint8)).resize((800, 562), Image.BICUBIC)).astype(float) / 255
    k = np.clip(avance * 1.9 - n * .55 - a.mean(2) * .35, 0, 1)[..., None]
    k = k * k * (3 - 2 * k)
    papel = V(.93, .90, .84)
    a = papel * (1 - k) + a * k
    out = Image.new("RGB", (864, 626), (238, 231, 216))
    out.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), (32, 32))
    r = TEX / f"{nombre}.png"
    out.save(r)
    return str(r)


def pasillo(noche=False, largo=16):
    """Pasillo con casilleros, a lo largo de y. Ancho 3,4."""
    pared = arcilla("#D9C08E" if not noche else "#8FA0B0", .8, .5, False, .22, .06)
    piso = arcilla("#B08A5C" if not noche else "#6A6E78", .35, .35, False, .25, .1)
    suelto(caja(3.6, largo, .1, .02), piso, "piso", T(0, 0, -.05))
    suelto(caja(3.6, largo, .1, .02), arcilla("#D8CDB2" if not noche else "#77828E", .9, .3, False, .3), "techo", T(0, 0, 3.05))
    for s in (-1, 1):
        suelto(caja(largo, .12, 3.0, .02), pared, "muro", T(s * 1.78, 0, 1.5, 0, 0, PI / 2))
        suelto(caja(largo, .15, .06, .02), madera("#7A5230", False), "guarda", T(s * 1.76, 0, 2.02, 0, 0, PI / 2))
    m, pon = grupo()
    c, me = arcilla("#8A7448", .5, .35), liso("#B9B4A8", .3, .85)
    pon(caja(.44, .30, 1.86, .018), c, T(0, 0, .97))
    pon(caja(.385, .02, 1.74, .012), arcilla("#99825A", .5, .35), T(0, -.155, .97))
    for k in range(4):
        for z in (1.62, .34):
            pon(caja(.22, .012, .016, .005), arcilla("#5A4828", .6, .2), T(0, -.166, z + k * .034))
    pon(caja(.025, .03, .11, .008), me, T(.13, -.175, 1.02))
    o = m.objeto("casillero")
    o.location = (0, 0, -20)
    n = int(largo / .46)
    for s in (-1, 1):
        for k in range(n):
            y = -largo / 2 + .23 + k * .46
            if 10 <= k % 17 <= 12:
                if k % 17 == 11:
                    suelto(caja(1.05, .07, 2.12, .02), madera("#9A6A3C", True), "puerta", T(s * 1.69, y, 1.06, 0, 0, s * -PI / 2))
                    suelto(caja(.34, .02, .5, .02), liso("#CFE0E6" if not noche else "#3A4656", .1, capa=.6), "vidrio", T(s * 1.645, y, 1.55, 0, 0, s * -PI / 2))
                continue
            copia(o, s * 1.55, y, 0, s * -PI / 2)
    # puertas de vidrio al fondo
    suelto(caja(3.6, .12, .75, .02), pared, "dintel", T(0, largo / 2, 2.65))
    for s in (-1, 1):
        suelto(caja(.55, .12, 2.3, .02), pared, "jamba", T(s * 1.45, largo / 2, 1.15))
        m, pon = grupo()
        w = madera("#7A4E28", True)
        for x in (-.52, .52):
            pon(caja(.09, .07, 2.25, .015), w, T(x, 0, 1.13))
        for z in (.10, 1.0, 2.2):
            pon(caja(1.1, .07, .10, .015), w, T(0, 0, z))
        q = m.objeto("hoja")
        q.location = (s * .60, largo / 2, 0)

    def f(d, im):
        W, H = im.size
        a, b = (np.array([255, 226, 160]), np.array([250, 170, 90])) if noche else (np.array([214, 234, 246]), np.array([250, 240, 214]))
        for y in range(H):
            t = y / H
            d.line([(0, y), (W, y)], fill=tuple(int(v) for v in a * (1 - t) + b * t))
        d.ellipse([-60, H * .72, W * .5, H * 1.5], fill="#8A7A4A" if noche else "#93AB5F")
        d.ellipse([W * .4, H * .76, W * 1.3, H * 1.5], fill="#7A6A42" if noche else "#7F9A52")
    lamina(2.9, 2.5, imagen(lienzo(f"fuera{int(noche)}", 400, 400, "#fff", f), 3.0 if noche else 2.2), T(0, largo / 2 + .5, 1.2))
    for k in range(5):
        y = -largo / 2 + 1.6 + k * 3.2
        suelto(caja(.30, 1.3, .08, .02), arcilla("#C9C4B4", .5, .2), "tubo", T(0, y, 2.97))
        suelto(caja(.20, 1.2, .03, .01), liso("#FFF3D6", .5, emision=0.05 if noche else 2.5), "luz", T(0, y, 2.92))
    if noche:
        mundo("#5A7AA8", .30)
        luz("AREA", (0, largo / 2 - .1, 1.3), (0, 0, .7), "#FFB860", 210, 2.0, 2.0)
        for y in (-5, -1, 3):
            luz("AREA", (0, y, 2.85), (0, y, 0), "#7A9CD0", 22, 2.5, 2.5)
    else:
        mundo("#FFEBCB", .30)
        luz("AREA", (0, largo / 2 - .1, 1.3), (0, 0, .7), "#FFF0D2", 150, 2.0, 2.0)
        for y in (-6, -2, 2, 6):
            luz("AREA", (0, y, 2.85), (0, y, 0), "#FFF1DA", 48, 1.6, 2.5)


def tarjeta(cruz_atras=True):
    """Carné de cartulina: frente hacia -y, reverso con X."""
    m = suelto(caja(.32, .008, .20, .004), arcilla("#EADFC6", .8, .2), "carne")
    a = lamina(.31, .19, imagen(tex_tarjeta(False)), T(0, -.0052, 0))
    b = lamina(.31, .19, imagen(tex_tarjeta(True)), T(0, .0052, 0, 0, 0, PI))
    e = bpy.data.objects.new("carne_eje", None)
    bpy.context.scene.collection.objects.link(e)
    for o in (m, a, b):
        o.parent = e
    return e


def multitud(lista, sitios, giro=PI):
    """Reparte copias de unos pocos muñecos ya modelados. sitios: [(x, y, z, giro, escala)]"""
    rs = random.Random(9)
    out = []
    for k, (x, y, z, g, s) in enumerate(sitios):
        o = lista[(k * 5 + k // 7) % len(lista)]
        out.append(copia(o, x, y, z, g, s))
    return out


def biblioteca():
    pared, piso = arcilla("#BFA67E", .8, .5, False, .22, .06), arcilla("#6E4A30", .4, .4, False, .3, .14)
    suelto(caja(9, 9, .1, .02), piso, "piso", T(0, 0, -.05))
    suelto(caja(9, .12, 3.6, .02), pared, "fondo", T(0, 3.6, 1.8))
    suelto(caja(9, 9, .1, .02), arcilla("#C9BA9A", .9, .3, False, .3), "techo", T(0, 0, 3.6))
    for yy in (-3.95, -3.4, -1.0, 1.4, 3.4):
        suelto(caja(.6, .12, 3.6, .02), pared, "izq", T(-4.4, yy, 1.8, 0, 0, PI / 2))
    for yy in (-2.2, .2, 2.4):
        suelto(caja(1.9, .12, .8, .02), pared, "izq", T(-4.4, yy, .4, 0, 0, PI / 2))
        suelto(caja(1.9, .12, .5, .02), pared, "izq", T(-4.4, yy, 3.35, 0, 0, PI / 2))
        ventana(1.75, 2.2, T(-4.4, yy, 1.95, 0, 0, PI / 2), brillo=1.6, hojas=2)
    suelto(caja(9, .12, 3.6, .02), pared, "der", T(4.4, 0, 1.8, 0, 0, PI / 2))
    w = madera("#5E3C22", True)
    m, pon = grupo()
    rs = random.Random(5)
    for z in (.08, .56, 1.04, 1.52, 2.0, 2.48):
        pon(caja(2.0, .34, .045, .012), w, T(0, 0, z))
        if z < 2.4:
            x = -.94
            while x < .90:
                g, h = rs.uniform(.035, .065), rs.uniform(.26, .40)
                if rs.random() > .07:
                    pon(caja(g, .22, h, .008), arcilla(rs.choice(["#7A3E2E", "#4F6E58", "#A9834A", "#4F6880", "#8A6A42", "#C9B07A", "#5A4650"]), .7, .3), T(x + g / 2, -.03, z + .025 + h / 2, 0, rs.uniform(-.06, .06)))
                x += g + .007
    for x in (-1.0, 1.0):
        pon(caja(.05, .36, 2.5, .012), w, T(x, 0, 1.27))
    e = m.objeto("estante"); e.location.z = -20
    for x in (-3.1, -1.03, 1.04, 3.1):
        copia(e, x, 3.32)
    for y in (2.2, .1, -2.0):
        copia(e, 4.12, y, 0, -PI / 2)
    m, pon = grupo()
    pon(caja(2.6, .95, .06, .02), w, T(0, 0, .73))
    for x in (-1.18, 1.18):
        for y in (-.38, .38):
            pon(caja(.08, .08, .72, .015), w, T(x, y, .36))
    pon(torno([(.001, .0), (.10, 0), (.10, .02), (.02, .03), (.018, .26), (.001, .26)], 24), liso("#B08D57", .3, .85), T(.75, 0, .76))
    pon(torno([(.02, .34), (.15, .22), (.155, .21), (.13, .21), (.001, .30)], 28), arcilla("#4E7A5A", .35, .2), T(.75, 0, .76))
    t = m.objeto("mesa"); t.location.z = -20
    copia(t, -.4, .3); copia(t, 1.6, -2.0); copia(t, -2.0, -2.6)
    s0 = silla("#8A5A34", "#4A3A2E", paleta=False); s0.location.z = -20
    for x, y, g in ((-1.1, 1.08, 0), (.3, 1.08, 0), (.35, -.45, PI)):
        copia(s0, x, y, 0, g)
    for k, (x, y, c_) in enumerate(((-1.25, .35, "#7A3E2E"), (-1.23, .36, "#4F6880"), (.0, .42, "#A9834A"))):
        o = libro(c_, .22, .28, .04); o.location, o.rotation_euler = (x, y, .785 + (.042 if k == 1 else 0)), (0, 0, .3 * k)
    mundo("#E8D2AE", .35)
    suelto(caja(9, .12, 3.6, .02), pared, "atras", T(0, -4.3, 1.8))
    for x in (-3.1, -1.03, 1.04, 3.1):
        copia(e, x, -4.03, 0, PI)
    luz("AREA", (2.6, 2.6, 2.9), (0, -.4, 1.1), "#FFE6C4", 170, 1.8)
    luz("SUN", (-8, -.2, 4.0), (0, -.3, .3), "#FFD59A", 6.5, .02)
    luz("AREA", (-4.0, .2, 2.0), (0, .3, .8), "#FFE2B4", 150, 5, 2)
    luz("AREA", (1.5, -3.5, 3.2), (0, .3, 1), "#FFE9CC", 90, 3)


def auto(color="#5E8A92"):
    """Auto familiar de los 60. Frente hacia -y."""
    m, pon = grupo()
    c_, cr, vi, go = arcilla(color, .28, .3), liso("#D8D4CA", .2, .9), liso("#1D2A33", .08, capa=1), arcilla("#1C1B1C", .8, .3)
    cb = arcilla("#EDE4D2", .3, .3)
    def bloque(sx, sy, sz, M, mat, b=.09, n=4):
        pon(caja(sx, sy, sz, b, n), mat, M)
    bloque(1.72, 4.1, .52, T(0, 0, .62), c_, .16)
    bloque(1.60, 1.25, .16, T(0, -1.30, .90), c_, .07)
    bloque(1.60, .85, .16, T(0, 1.55, .90), c_, .07)
    p = caja(1.46, 1.95, .56, .16, 4)
    q = p[0].copy(); k = np.clip(q[:, 2] / .28, -1, 1); q[:, 1] *= 1 - .13 * (k > 0) * k - 0; q[:, 0] *= 1 - .06 * (k + 1) / 2
    pon((q, p[1]), cb, T(0, .28, 1.18))
    for s in (-1, 1):
        pon(caja(.03, .72, .32, .03), vi, T(s * .715, -.12, 1.20, 0, s * -.06)); pon(caja(.03, .66, .32, .03), vi, T(s * .715, .66, 1.20, 0, s * -.06))
        pon(caja(.03, 3.9, .035, .012), cr, T(s * .865, 0, .66))
        pon(caja(.05, .16, .03, .01), cr, T(s * .87, -.05, .78))
        for y in (-1.25, 1.28):
            r_ = torno([(.001, -.10), (.30, -.10), (.335, -.06), (.335, .06), (.30, .10), (.001, .10)], 32)
            pon(r_, go, T(s * .78, y, .335, 0, PI / 2)); r2 = torno([(.001, .125), (.10, .12), (.18, .10), (.18, -.10), (.10, -.12), (.001, -.125)], 24)
            pon(r2, cr, T(s * .78, y, .335, 0, PI / 2))
        pon(torno([(.001, .02), (.145, .02), (.15, 0), (.15, -.06), (.001, -.06)], 28), cr, T(s * .62, -2.02, .70, PI / 2))
    pon(caja(1.32, .03, .36, .04), vi, T(0, -.735, 1.19, -.24)); pon(caja(1.32, .03, .36, .04), vi, T(0, 1.285, 1.19, .24))
    for y in (-2.10, 2.08):
        pon(caja(1.78, .12, .14, .05), cr, T(0, y, .44))
    for k in range(5):
        pon(caja(.80, .02, .022, .008), cr, T(0, -2.06, .60 + k * .045))
    o = m.objeto("auto")
    for s in (-1, 1):
        f = suelto(elipsoide(.115, .05, .115, 20, 14), liso("#FFE9B0", .2, emision=14), "faro", T(s * .62, -2.045, .70)); f.parent = o
    return o


def arbol(k=0, tam=1.0):
    m, pon = grupo()
    pon(tubo(bezier([V(0, 0, -.1), V(.04, 0, .8), V(-.03, .03, 1.7)], 12), [.15, .11, .09], 12, bulto=.12), arcilla("#5E4430", .9, .8), None)
    rs = np.random.RandomState(k)
    for j in range(11):
        a, h = rs.uniform(0, 6.28), rs.uniform(1.6, 2.9)
        r_ = rs.uniform(.38, .60)
        d_ = .62 * math.sin((h - 1.4) / 1.7 * PI)
        pon(elipsoide(r_, r_, r_ * .86, 18, 14, .10, j), arcilla(["#5E7F3E", "#6F9348", "#4F7038"][j % 3], .85, 1.0), T(d_ * math.cos(a), d_ * math.sin(a), h))
    o = m.objeto("arbol"); o.scale = (tam,) * 3
    return o


def estacionamiento():
    suelto(caja(40, 40, .1, .02), arcilla("#4A5058", .7, .7, False, .35, .2), "asfalto", T(0, 0, -.05))
    for k in range(9):
        suelto(caja(.10, 3.4, .02, .008), arcilla("#C9CCC6", .8, .3), "linea", T(-8 + k * 2.4, 3.3, .006))
    suelto(caja(24, 1.4, .16, .05), arcilla("#8A8E90", .8, .5, False, .4), "vereda", T(0, 6.1, .06))
    par = arcilla("#A98E6A", .8, .6, False, .3)
    suelto(caja(24, .3, 3.3, .04), par, "muro", T(0, 8.2, 1.65)); suelto(caja(25, 1.6, .22, .05), arcilla("#5B4B3C", .8, .5), "alero", T(0, 7.7, 3.4))
    for k in range(9):
        x = -9.6 + k * 2.4
        if k == 4:
            suelto(caja(1.9, .1, 2.3, .03), madera("#7A4E28", True), "puerta", T(x, 8.02, 1.2)); lamina(1.5, 1.0, liso("#FFC470", .5, emision=1.5), T(x, 7.955, 1.65))
        else:
            suelto(caja(1.8, .1, 1.25, .03), arcilla("#D8CDB2", .6, .3), "marco", T(x, 8.02, 1.85)); lamina(1.62, 1.08, liso("#22303C", .12, capa=.6), T(x, 7.955, 1.85))
    for k, (x, y, s) in enumerate(((-7.6, 5.9, 1.25), (6.9, 6.0, 1.35), (10.5, 5.8, 1.1))):
        a = arbol(k, s); a.location = (x, y, 0)

    def cielo(d, im):
        W, H = im.size
        for y in range(H):
            k = y / H
            a, b = np.array([34, 52, 86]), np.array([206, 148, 130])
            d.line([(0, y), (W, y)], fill=tuple(int(v) for v in a * (1 - k) + b * k))
        rs = random.Random(3)
        for _ in range(50):
            x, y = rs.uniform(0, W), rs.uniform(0, H * .5); d.ellipse([x, y, x + 2, y + 2], fill="#E8E4D4")
    lamina(120, 26, imagen(lienzo("alba", 1800, 390, "#fff", cielo), .9), T(0, 18, 9)).visible_shadow = False
    mundo("#5E7AA8", .42)
    luz("SUN", (8, 14, 6), (0, 0, 0), "#E8A890", .9, .1); luz("AREA", (0, 7.3, 1.7), (0, 2, 0), "#FFB860", 140, 2)


def ladera_patio():
    """Patio visto desde arriba: pasto, senderos, árboles y bancas."""
    suelto(caja(120, 90, .1, .02), arcilla("#8FAA58", .9, 1.0, False, .30, .16), "pasto", T(0, 0, -.06))
    se = arcilla("#DCC79A", .85, .7, False, .35, .08)
    for x, y, w, h, g in ((0, 9.3, 46, 2.0, 0), (0, -9.3, 46, 2.0, 0), (-14.8, 0, 2.0, 30, 0), (14.8, 0, 2.0, 30, 0)):
        suelto(caja(w, h, .05, .02), se, "sendero", T(x, y, .012 * (w < 5), 0, 0, g))
    p = torno([(.001, .02), (11.6, .02), (11.7, -.05)], 72); p[0][:, 1] *= .62
    suelto(p, se, "plaza", T(0, 0, .0))
    a0 = [arbol(k) for k in range(3)]
    for a in a0: a.location.z = -40
    for k, (x, y) in enumerate(((-12.6, 7.2), (-10.8, -7.6), (12.4, 7.0), (12.9, -7.0), (-17.3, 1.5), (17.4, -1.0), (-17, 8), (17.2, 7.5), (3.4, 11.8), (-5.2, -11.8), (-16.8, -7.4), (9, -11.9))):
        copia(a0[k % 3], x, y, 0, k, 1.2 + .12 * (k % 3))
    mundo("#FFF0D2", .55)
    luz("SUN", (-7, 5, 10), (0, 0, 0), "#FFE6BC", 4.2, .03)
