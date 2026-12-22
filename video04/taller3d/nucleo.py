"""Base del taller 3D: mallas por código, materiales de plastilina y tela, luces, cámara y render.

Todo se modela con numpy y se pasa a Blender (módulo bpy). Cada vértice guarda su coordenada «en reposo»
(atributo `rest`), así la textura de huellas y de tejido se queda pegada al muñeco cuando se mueve.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

V = lambda *a: np.array(a, dtype=float)


def hexlin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1.0,)


# ------------------------------------------------------------------ escena

def nueva(ancho=1280, alto=720, muestras=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = ancho, alto
    s.render.engine = "CYCLES"
    c = s.cycles
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = muestras, True, .03
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 5, 3, 2, 2, 8
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 3.0, 12.0
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.denoising_input_passes, c.denoising_prefilter = "RGB_ALBEDO_NORMAL", "FAST"
    c.debug_use_spatial_splits = False
    c.use_light_tree = False
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.compression = 10
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    w = bpy.data.worlds.new("mundo")
    s.world = w
    w.use_nodes = True
    return s


def mundo(color, fuerza):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = hexlin(color)
    bg.inputs[1].default_value = fuerza


# ------------------------------------------------------------------ materiales

MATS = {}


def _nodos(nombre):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    return m, nt, b


def _coord(nt, propia):
    if propia:
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "rest"
        return a.outputs["Vector"]
    return nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]


def _ruido(nt, co, escala, detalle=2.0, w=None):
    n = nt.nodes.new("ShaderNodeTexNoise")
    if w is not None:
        n.noise_dimensions = "4D"
        n.inputs["W"].default_value = w
    n.inputs["Scale"].default_value = escala
    n.inputs["Detail"].default_value = detalle
    nt.links.new(co, n.inputs["Vector"])
    return n.outputs[0]


def _mat(nt, op, a, b):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for k, x in enumerate((a, b)):
        if isinstance(x, (int, float)):
            n.inputs[k].default_value = x
        else:
            nt.links.new(x, n.inputs[k])
    return n.outputs[0]


def _color(nt, b, base, fac, contraste):
    """Color base con manchas suaves más claras y más oscuras, como masa amasada a mano."""
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type = "RGBA"
    h = hexlin(base)
    m.inputs[6].default_value = tuple(x * (1 - contraste) for x in h[:3]) + (1,)
    m.inputs[7].default_value = tuple(min(1, x * (1 + contraste)) for x in h[:3]) + (1,)
    nt.links.new(fac, m.inputs[0])
    nt.links.new(m.outputs[2], b.inputs["Base Color"])
    return m


def _relieve(nt, b, altura, fuerza, dist):
    bu = nt.nodes.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = fuerza
    bu.inputs["Distance"].default_value = dist
    nt.links.new(altura, bu.inputs["Height"])
    nt.links.new(bu.outputs[0], b.inputs["Normal"])


def arcilla(color, rug=.55, relieve=.55, propia=True, escala=1.0, contraste=.13, rubor=None):
    """Plastilina: bultos de dedos, huella dactilar tenue y brillo ceroso."""
    k = ("arcilla", color, rug, relieve, propia, escala, rubor)
    if k in MATS:
        return MATS[k]
    m, nt, b = _nodos("arcilla")
    co = _coord(nt, propia)
    grande = _ruido(nt, co, 17 * escala, 3.2)     # una sola textura para color y relieve: rinde el doble
    fino = _ruido(nt, co, 150 * escala, 2.0)
    alt = _mat(nt, "ADD", grande, _mat(nt, "MULTIPLY", fino, .16))
    if rubor:                                      # mejillas y nariz sonrojadas, difuminadas en la piel
        ab = nt.nodes.new("ShaderNodeVectorMath"); ab.operation = "ABSOLUTE"
        nt.links.new(co, ab.inputs[0])
        di = nt.nodes.new("ShaderNodeVectorMath"); di.operation = "DISTANCE"
        nt.links.new(ab.outputs[0], di.inputs[0])
        di.inputs[1].default_value = (.112, .128, .072)
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .018, .072, .75, 0
        nt.links.new(di.outputs["Value"], mr.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        base = _color(nt, b, color, grande, contraste)
        nt.links.new(mr.outputs[0], mx.inputs[0])
        nt.links.new(base.outputs[2], mx.inputs[6])
        mx.inputs[7].default_value = hexlin(rubor)
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    else:
        _color(nt, b, color, grande, contraste)
    _relieve(nt, b, alt, relieve, .012 / escala)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Specular IOR Level"].default_value = .35
    MATS[k] = m
    return m


def tela(color, tipo="lana", propia=True, color2=None):
    """Tela real a escala de maqueta: lana tejida, cotelé, algodón, cuadros o rayas."""
    k = ("tela", color, tipo, propia, color2)
    if k in MATS:
        return MATS[k]
    m, nt, b = _nodos("tela")
    co = _coord(nt, propia)
    fino = _ruido(nt, co, 125 if tipo != "algodon" else 210, 2)
    mix = _color(nt, b, color, fino, .30 if tipo == "lana" else .18)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co, sep.inputs[0])
    alt = fino
    if tipo == "cotele":
        onda = _mat(nt, "SINE", _mat(nt, "MULTIPLY", sep.outputs[0], 420), 0)
        alt = _mat(nt, "ADD", alt, _mat(nt, "MULTIPLY", onda, .55))
    if color2:
        def franja(eje, n, ancho):
            return _mat(nt, "LESS_THAN", _mat(nt, "FRACT", _mat(nt, "ADD", _mat(nt, "MULTIPLY", sep.outputs[eje], n), 50.0), 0), ancho)
        f = franja(2, 13, .42) if tipo == "rayas" else _mat(nt, "MULTIPLY", _mat(nt, "ADD", franja(2, 11, .34), franja(0, 11, .34)), .5)
        mm = nt.nodes.new("ShaderNodeMix")
        mm.data_type = "RGBA"
        nt.links.new(f, mm.inputs[0])
        nt.links.new(mix.outputs[2], mm.inputs[6])
        mm.inputs[7].default_value = hexlin(color2)
        nt.links.new(mm.outputs[2], b.inputs["Base Color"])
    if tipo == "lana":        # punto jersey: columnas de "V" apretadas
        col = _mat(nt, "FRACT", _mat(nt, "ADD", _mat(nt, "MULTIPLY", _mat(nt, "ADD", sep.outputs[0], _mat(nt, "MULTIPLY", sep.outputs[1], .35)), 62), 50.0), 0)
        tri = _mat(nt, "ABSOLUTE", _mat(nt, "SUBTRACT", col, .5), 0)
        hil = _mat(nt, "ABSOLUTE", _mat(nt, "SINE", _mat(nt, "MULTIPLY", _mat(nt, "ADD", sep.outputs[2], _mat(nt, "MULTIPLY", tri, .022)), 190), 0), 0)
        alt = _mat(nt, "ADD", _mat(nt, "MULTIPLY", fino, .5), _mat(nt, "ADD", _mat(nt, "MULTIPLY", hil, .8), _mat(nt, "MULTIPLY", _mat(nt, "SINE", _mat(nt, "MULTIPLY", col, 3.1416), 0), .7)))
    _relieve(nt, b, alt, .8, .006)
    b.inputs["Roughness"].default_value = .92
    b.inputs["Specular IOR Level"].default_value = .12
    MATS[k] = m
    return m


def pelo(color):
    k = ("pelo", color)
    if k in MATS:
        return MATS[k]
    m, nt, b = _nodos("pelo")
    co = _coord(nt, True)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, .10)
    nt.links.new(co, mp.inputs[0])
    veta = _ruido(nt, mp.outputs[0], 60, 2)
    _color(nt, b, color, veta, .30)
    _relieve(nt, b, veta, .8, .012)
    b.inputs["Roughness"].default_value = .48
    b.inputs["Specular IOR Level"].default_value = .4
    MATS[k] = m
    return m


def liso(color, rug=.4, metal=0.0, emision=0.0, capa=0.0):
    k = ("liso", color, rug, metal, emision, capa)
    if k in MATS:
        return MATS[k]
    m, nt, b = _nodos("liso")
    b.inputs["Base Color"].default_value = hexlin(color)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = capa
    b.inputs["Coat Roughness"].default_value = .08
    if emision:
        b.inputs["Emission Color"].default_value = hexlin(color)
        b.inputs["Emission Strength"].default_value = emision
        m.cycles.emission_sampling = "NONE"
    MATS[k] = m
    return m


def madera(color, propia=False, escala=1.0):
    k = ("madera", color, propia, escala)
    if k in MATS:
        return MATS[k]
    m, nt, b = _nodos("madera")
    co = _coord(nt, propia)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.2, 9, 9)
    nt.links.new(co, mp.inputs[0])
    veta = _ruido(nt, mp.outputs[0], 5 * escala, 6)
    vc = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(veta, vc.inputs[0])
    vc.inputs[1].default_value, vc.inputs[2].default_value = .34, .66
    base = _color(nt, b, color, vc.outputs[0], .52)
    ge = nt.nodes.new("ShaderNodeNewGeometry")
    gasto = nt.nodes.new("ShaderNodeMapRange")       # cantos pelados, más claros, a manchas
    nt.links.new(_mat(nt, "ADD", ge.outputs["Pointiness"], _mat(nt, "MULTIPLY", _ruido(nt, co, 14, 4), .16)), gasto.inputs[0])
    gasto.inputs[1].default_value, gasto.inputs[2].default_value, gasto.inputs[4].default_value = .60, .68, .65
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    h = hexlin(color)
    nt.links.new(gasto.outputs[0], mx.inputs[0]); nt.links.new(base.outputs[2], mx.inputs[6])
    mx.inputs[7].default_value = tuple(min(1, v * 1.7 + .07) for v in h[:3]) + (1,)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    _relieve(nt, b, veta, .8, .010)
    b.inputs["Roughness"].default_value = .5
    MATS[k] = m
    return m


def imagen(ruta_o_img, emision=0.0, rug=.6):
    """Material con imagen (fotos, carteles, pantalla). La imagen puede cambiar cuadro a cuadro."""
    img = ruta_o_img if not isinstance(ruta_o_img, str) else bpy.data.images.load(ruta_o_img, check_existing=True)
    k = ("imagen", img.name, emision, rug)
    if k in MATS:
        return MATS[k]
    m, nt, b = _nodos("imagen")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    if emision:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        nt.links.new(t.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emision
        m.cycles.emission_sampling = "NONE"
    else:
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rug
    MATS[k] = m
    return m


# ------------------------------------------------------------------ mallas

class Malla:
    """Acumula piezas (vértices, caras, coordenadas en reposo, material) y las vuelca en un solo objeto."""

    def __init__(self):
        self.v, self.r, self.f, self.mi, self.mats, self.n = [], [], [], [], [], 0

    def pon(self, pieza, mat, M=None):
        v, f = pieza[0], pieza[1]
        rest = pieza[2] if len(pieza) > 2 else v
        if M is not None:
            v = v @ M[:3, :3].T + M[:3, 3]
        if mat not in self.mats:
            self.mats.append(mat)
        self.v.append(v)
        self.r.append(rest)
        self.f.append(f + self.n)
        self.mi.append(np.full(len(f), self.mats.index(mat)))
        self.n += len(v)

    def datos(self, nombre="malla"):
        me = bpy.data.meshes.new(nombre)
        v = np.concatenate(self.v).astype(np.float32)
        f = np.concatenate(self.f).astype(np.int32)
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", v.ravel())
        me.loops.add(f.size)
        me.loops.foreach_set("vertex_index", f.ravel())
        me.polygons.add(len(f))
        me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32))
        me.polygons.foreach_set("material_index", np.concatenate(self.mi).astype(np.int32))
        a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", np.concatenate(self.r).astype(np.float32).ravel())
        for m in self.mats:
            me.materials.append(m)
        me.update(calc_edges=True)
        me.shade_smooth()
        return me

    def objeto(self, nombre="malla", padre=None):
        o = bpy.data.objects.new(nombre, self.datos(nombre))
        bpy.context.scene.collection.objects.link(o)
        return o


def rejilla(nu, nv, cerrado_u=True):
    """Caras de una grilla nv+1 filas × nu columnas."""
    i, j = np.meshgrid(np.arange(nu if cerrado_u else nu - 1), np.arange(nv), indexing="ij")
    i, j = i.ravel(), j.ravel()
    i2 = (i + 1) % nu
    return np.stack([j * nu + i, j * nu + i2, (j + 1) * nu + i2, (j + 1) * nu + i], 1)


def elipsoide(rx, ry, rz, nu=28, nv=18, bulto=0.0, sem=0, sup=1.0):
    """sup<1 = más cuadrado (superelipsoide)."""
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    w = np.linspace(1e-3, np.pi - 1e-3, nv + 1)
    W, U = np.meshgrid(w, u, indexing="ij")
    s = lambda x: np.sign(x) * np.abs(x) ** sup
    x, y, z = s(np.sin(W)) * s(np.cos(U)), s(np.sin(W)) * s(np.sin(U)), s(np.cos(W))
    p = np.stack([x.ravel() * rx, y.ravel() * ry, z.ravel() * rz], 1)
    if bulto:
        p *= (1 + bulto * onda3(p / max(rx, ry, rz) * 2.6, sem))[:, None]
    return p, rejilla(nu, nv)[:, ::-1]


def onda3(p, sem=0):
    """Ruido suave y barato: suma de senos con fases por semilla. Entre -1 y 1 aprox."""
    rs = np.random.RandomState(sem)
    t = np.zeros(len(p))
    for k in range(5):
        d = rs.normal(size=3) * (1 + .5 * k)
        t += np.sin(p @ d + rs.uniform(0, 6.28)) / (1 + .5 * k)
    return t / 2.6


def bezier(ps, n):
    """Curva suave que pasa por los puntos (Catmull-Rom)."""
    ps = np.asarray(ps, float)
    P = np.vstack([2 * ps[0] - ps[1], ps, 2 * ps[-1] - ps[-2]])
    t = np.linspace(0, len(ps) - 1 - 1e-6, n)
    i = t.astype(int)
    u = (t - i)[:, None]
    a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)


def tubo(camino, radios, nu=16, aplasta=1.0, arriba=None, tapas=True, bulto=0.0, sem=0, pliegues=0.0):
    """Tubo sobre un camino. radios: por punto (se interpolan) o pares (ancho, fondo). arriba: vector del eje «fondo»."""
    c = np.asarray(camino, float)
    n = len(c)
    R = np.asarray(radios, float)
    if R.ndim == 1:
        R = np.stack([R, R * aplasta], 1)
    if len(R) != n:
        x = np.linspace(0, 1, len(R))
        R = np.stack([np.interp(np.linspace(0, 1, n), x, R[:, k]) for k in (0, 1)], 1)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
    a = np.array([0, -1., 0]) if arriba is None else np.asarray(arriba, float)
    if abs(t[0] @ a) > .93 * np.linalg.norm(a):
        a = np.array([0, 0, 1.]) if arriba is None else a + np.array([.31, .17, .23])
    N = np.zeros_like(c)
    for i in range(n):
        a = a - t[i] * (a @ t[i])
        a /= np.linalg.norm(a) + 1e-9
        N[i] = a
    B = np.cross(t, N)
    largo = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    if tapas:  # extremos redondeados
        ex = []
        for i0, sg in ((0, -1), (n - 1, 1)):
            ex.append([(c[i0] + sg * t[i0] * R[i0].min() * .75 * math.sin(q), R[i0] * math.cos(q), N[i0], B[i0], largo[i0] + sg * R[i0].min() * .75 * math.sin(q))
                       for q in (.45, .9, 1.25, 1.55)])
        ini, fin = ex[0][::-1], ex[1]
        c = np.vstack([[e[0] for e in ini], c, [e[0] for e in fin]])
        R = np.vstack([[e[1] for e in ini], R, [e[1] for e in fin]])
        N = np.vstack([[e[2] for e in ini], N, [e[2] for e in fin]])
        B = np.vstack([[e[3] for e in ini], B, [e[3] for e in fin]])
        largo = np.concatenate([[e[4] for e in ini], largo, [e[4] for e in fin]])
        n = len(c)
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    cu, su = np.cos(u), np.sin(u)
    p = c[:, None] + B[:, None] * (cu[None, :, None] * R[:, None, 0:1]) + N[:, None] * (su[None, :, None] * R[:, None, 1:2])
    rest = np.stack([np.broadcast_to(cu, (n, nu)) * R[:, 0:1], np.broadcast_to(su, (n, nu)) * R[:, 1:2], np.broadcast_to(largo[:, None], (n, nu))], 2)
    p, rest = p.reshape(-1, 3), rest.reshape(-1, 3) + sem * .37
    if bulto or pliegues:
        eje = np.repeat(c, nu, 0)
        esc = 1 + bulto * onda3(rest * 22, sem)
        if pliegues:
            esc += pliegues * np.sin(rest[:, 2] * 95 + 2.2 * np.sin(np.tile(u, n) + sem))
        p = eje + (p - eje) * esc[:, None]
    return p, rejilla(nu, n - 1)[:, ::-1], rest


def caja(sx, sy, sz, bisel=.012, n=3):
    """Caja de cantos redondeados, centrada."""
    h = np.array([sx, sy, sz]) / 2
    b = min(bisel, h.min() * .95)
    q = np.concatenate([-1 + 0 * np.zeros(1), []])
    a = np.linspace(-np.pi / 4, np.pi / 4, n + 1)
    borde = np.tan(a)  # -1..1 en cada cara del cubo; se separa en dos mitades para dejar el centro plano
    g = np.concatenate([borde[borde <= 0] , borde[borde >= 0]]) if n % 2 == 0 else np.concatenate([borde[:len(borde) // 2], borde[len(borde) // 2:]])
    lado = np.concatenate([-np.ones(len(g) // 2), np.ones(len(g) - len(g) // 2)])
    vs, fs, tot = [], [], 0
    m = len(g)
    for eje in range(3):
        for sg in (-1, 1):
            A, B = np.meshgrid(np.arange(m), np.arange(m), indexing="ij")
            A, B = A.ravel(), B.ravel()
            d = np.zeros((m * m, 3))
            e1, e2 = (eje + 1) % 3, (eje + 2) % 3
            d[:, eje], d[:, e1], d[:, e2] = sg, g[A], g[B]
            d /= np.linalg.norm(d, axis=1)[:, None]
            base = np.zeros((m * m, 3))
            base[:, eje], base[:, e1], base[:, e2] = sg * (h[eje] - b), lado[A] * (h[e1] - b), lado[B] * (h[e2] - b)
            vs.append(base + d * b)
            i, j = np.meshgrid(np.arange(m - 1), np.arange(m - 1), indexing="ij")
            i, j = i.ravel(), j.ravel()
            f = np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], 1) + tot
            fs.append(f if sg > 0 else f[:, ::-1])
            tot += m * m
    return np.concatenate(vs), np.concatenate(fs)


def torno(perfil, nu=40, ondas=0, amp=0.0):
    """Revolución de un perfil [(radio, z)]; ondas/amp marcan tablones de falda o cortina."""
    P = np.asarray(perfil, float)
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    r = P[:, 0:1] * (1 + (amp * np.linspace(0, 1, len(P))[:, None] * np.sin(u * ondas)[None] if ondas else 0))
    p = np.stack([r * np.cos(u), r * np.sin(u), np.broadcast_to(P[:, 1:2], (len(P), nu))], 2).reshape(-1, 3)
    return p, rejilla(nu, len(P) - 1)


def plano(w, h, nx=2, ny=2):
    """Plano XZ que mira hacia -Y (como una lámina en la pared)."""
    x, z = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny))
    p = np.stack([x.ravel(), 0 * x.ravel(), z.ravel()], 1)
    return p, rejilla(nx, ny - 1, False)


# ------------------------------------------------------------------ transformaciones

def T(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1.0):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
    A = np.array(M)
    A[:3, :3] *= s
    return A


def suelto(pieza, mat, nombre="pieza", M=None):
    m = Malla()
    m.pon(pieza, mat, None)
    o = m.objeto(nombre)
    if M is not None:
        o.matrix_world = Matrix(M.tolist())
    return o


def lamina(w, h, mat, M=None, nombre="lamina", nx=2, ny=2, curva=0.0):
    """Lámina con UV (para imágenes)."""
    p, f = plano(w, h, nx, ny)
    if curva:
        p[:, 1] += curva * ((p[:, 0] / w * 2) ** 2)
    m = Malla()
    m.pon((p, f), mat)
    o = m.objeto(nombre)
    uv = o.data.uv_layers.new()
    vi = np.empty(len(o.data.loops), np.int32)
    o.data.loops.foreach_get("vertex_index", vi)
    uv.data.foreach_set("uv", np.stack([p[vi, 0] / w + .5, p[vi, 2] / h + .5], 1).astype(np.float32).ravel())
    if M is not None:
        o.matrix_world = Matrix(M.tolist())
    return o


# ------------------------------------------------------------------ luz y cámara

def luz(tipo, pos, hacia=(0, 0, 0), color="#ffffff", W=100, tam=1.0, tamy=None, cono=None, nombre="luz"):
    d = bpy.data.lights.new(nombre, tipo)
    d.color, d.energy = hexlin(color)[:3], W
    if tipo == "AREA":
        d.size = tam
        if tamy:
            d.shape, d.size_y = "RECTANGLE", tamy
    elif tipo == "SUN":
        d.angle = tam
    else:
        d.shadow_soft_size = tam
        if tipo == "SPOT":
            d.spot_size, d.spot_blend = cono or .8, .5
    o = bpy.data.objects.new(nombre, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(hacia) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def camara(pos, hacia, mm=40, foco=None, f=2.8, giro=0.0):
    s = bpy.context.scene
    if not s.camera:
        d = bpy.data.cameras.new("cam")
        s.camera = bpy.data.objects.new("cam", d)
        s.collection.objects.link(s.camera)
    o = s.camera
    o.location = pos
    q = (Vector(hacia) - Vector(pos)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    o.rotation_euler = (q @ Matrix.Rotation(giro, 4, "Z")).to_euler()
    o.data.lens = mm
    o.data.dof.use_dof = foco is not None
    if foco is not None:
        o.data.dof.focus_distance = foco if isinstance(foco, (int, float)) else (Vector(foco) - Vector(pos)).length
        o.data.dof.aperture_fstop = f
    o.data.clip_start = .01
    return o


def render(ruta):
    bpy.context.scene.render.filepath = str(ruta)
    bpy.ops.render.render(write_still=True)
