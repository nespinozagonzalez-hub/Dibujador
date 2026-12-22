"""Motor de tomas: registra cada plano, lo anima cuadro a cuadro y lo renderiza.

Uso:  b3d motor.py ID [ID...]           render completo (retoma donde quedó)
      b3d motor.py ID --muestra 3       tres cuadros repartidos, para revisar
"""
import os
import sys
import time
from pathlib import Path

from sets import *
from reparto import reparto

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tiempos  # noqa: E402

SALIDA = Path(os.environ.get("SALIDA04", "/tmp/render04"))
TOMAS = {}


def toma(id, muestras=5, fija=False):
    """La función arma la escena y devuelve cuadro(i, t, u): i = índice, t = segundos, u = 0..1.
    fija=True: cámara y luces quietas; desde el segundo cuadro solo se calcula la zona donde algo se mueve."""
    def d(f):
        TOMAS[id] = (f, muestras, fija)
        return f
    return d


MOVIDOS = {}


class Actor(Muneco):
    def pon(self, P):
        antes = self._ult
        super().pon(P)
        if P != antes or antes is None:
            v = np.concatenate(self.m.v)
            MOVIDOS[id(self)] = (v.min(0), v.max(0))
        return self


def zona(cajas, margen=.035):
    """Rectángulo de pantalla (0..1) que cubre las cajas dadas."""
    s = bpy.context.scene
    o = s.camera
    bpy.context.view_layer.update()
    M = np.array(o.matrix_world.inverted())
    P = np.array(o.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=s.render.resolution_x, y=s.render.resolution_y))
    x0, y0, x1, y1 = 1, 1, 0, 0
    for a, b in cajas:
        for k in range(8):
            p = np.array([a[0] if k & 1 else b[0], a[1] if k & 2 else b[1], a[2] if k & 4 else b[2], 1.0])
            q = P @ (M @ p)
            if q[3] <= .02:
                return 0, 0, 1, 1
            x, y = q[0] / q[3] / 2 + .5, q[1] / q[3] / 2 + .5
            x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
    return max(0, x0 - margen), max(0, y0 - margen * 1.6), min(1, x1 + margen), min(1, y1 + margen * 1.6)


def correr(id, muestra=0, escala=1.0):
    f, muestras, fija = TOMAS[id]
    b = next(p for p in tiempos.plan(guia=True) if p["b"]["id"] == id) if not id.startswith("X") else dict(n=1, dur=1.0, b=dict(fps=8, voz=None))
    n, fps = b["n"], b["b"]["fps"]

    d = SALIDA / id
    d.mkdir(parents=True, exist_ok=True)
    if not muestra and all((d / f"{i:04d}.jpg").exists() for i in range(n)):
        return
    s = nueva(int(1280 * escala), int(720 * escala), muestras)
    MOVIDOS.clear()
    cuadro = f(reparto(), b["dur"])
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 96
    idx = range(n) if not muestra else [int(round((k + .5) / muestra * n)) for k in range(muestra)]
    t0, hechos, previa, cajas0 = time.time(), 0, None, None
    for i in idx:
        ruta = d / f"{i:04d}.jpg" if not muestra else SALIDA / f"muestra_{id}_{idx.index(i)}.jpg"
        MOVIDOS.clear()
        cuadro(i, i / fps, i / max(1, n - 1))
        cajas = list(MOVIDOS.values())
        if not muestra and ruta.exists():
            previa, cajas0 = None, None
            continue
        s.cycles.seed = i % 7
        s.render.use_border = False
        if fija and previa is not None and not muestra:
            if not cajas:                                  # nada cambió: se repite el cuadro
                previa.save(ruta, quality=96)
                continue
            z = zona(cajas + cajas0)
            if (z[2] - z[0]) * (z[3] - z[1]) < .8:
                W, H = s.render.resolution_x, s.render.resolution_y
                x0, x1, y0, y1 = int(z[0] * W), int(math.ceil(z[2] * W)), int(z[1] * H), int(math.ceil(z[3] * H))
                r_ = s.render
                r_.use_border, r_.use_crop_to_border = True, False
                r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = x0 / W, x1 / W, y0 / H, y1 / H
                render(ruta)
                im = Image.open(ruta).convert("RGB")
                m = Image.new("L", (W, H), 0)
                g = 14          # bien adentro del recorte: el borde sale negro y se acumularía
                m.paste(255, (x0 + g, H - y1 + g, x1 - g, H - y0 - g))
                m = m.filter(ImageFilter.GaussianBlur(3))
                previa = Image.composite(im, previa, m)
                previa.save(ruta, quality=96)
                cajas0 = cajas
                hechos += 1
                continue
        render(ruta)
        hechos += 1
        previa, cajas0 = Image.open(ruta).convert("RGB"), cajas
    print(f"{id}: {hechos} cuadros en {time.time() - t0:.0f} s ({(time.time() - t0) / max(1, hechos):.1f} s c/u), total {n}", flush=True)


# ------------------------------------------------------------------ actuación

def vivo(P, i, sem=0, fuerza=1.0, cada=2, parpadea=True):
    """Pequeños cambios de mano entre foto y foto, más el parpadeo: lo que hace que el muñeco respire."""
    P = copy.deepcopy(P)
    rs = np.random.RandomState((i // cada) * 131 + sem * 17 + 5)
    a, b, c = P["cabeza"]
    P["cabeza"] = (a + rs.uniform(-.022, .022) * fuerza, b + rs.uniform(-.014, .014) * fuerza, c + rs.uniform(-.014, .014) * fuerza)
    t = P["torso"]
    P["torso"] = (t[0] + rs.uniform(-.006, .006) * fuerza, t[1] + rs.uniform(-.006, .006) * fuerza, t[2])
    for k in ("mano_i", "mano_d"):
        P[k] = tuple(v + rs.uniform(-.004, .004) * fuerza for v in P[k])
    if parpadea:
        f = (i + sem * 13) % (23 + sem % 5 * 4)
        if f < 3:
            P["parpado"] = max(P["parpado"], (.65, 1.0, .55)[f])
    return P


def tramo(t, a, b):
    """0 antes de a, 1 después de b, suave entremedio."""
    return suave((t - a) / max(1e-6, b - a))


def claves(t, lista):
    """Interpola poses por tiempo: [(segundo, pose), ...]"""
    if t <= lista[0][0]:
        return lista[0][1]
    for (t0, p0), (t1, p1) in zip(lista, lista[1:]):
        if t < t1:
            return entre(p0, p1, suave((t - t0) / (t1 - t0)))
    return lista[-1][1]


def va(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


if __name__ == "__main__":
    import tomas  # noqa: F401
    from motor import TOMAS as TT, correr as cc
    ar = sys.argv[1:]
    mu = int(ar[ar.index("--muestra") + 1]) if "--muestra" in ar else 0
    es = float(ar[ar.index("--escala") + 1]) if "--escala" in ar else 1.0
    ids = [a for a in ar if a in TT or a == "todo"]
    for a in (TT if "todo" in ids else ids):
        cc(a, mu, es)
