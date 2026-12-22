"""Planos por capas: cada personaje es un sprite renderizado aparte y la cámara se mueve entre las capas.

El fondo se renderiza una sola vez en alta calidad. Los personajes, solo cuando cambian de pose.
Después todo se compone a 24 cuadros reales por segundo, con cada capa moviéndose según su distancia.

Uso:  b3d capas.py render PLANO...      sprites y fondos
      b3d capas.py video PLANO...       composición (MP4 mudo)
      b3d capas.py cuadro PLANO seg     un cuadro compuesto
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import cv2

from sets import *
from reparto import reparto

SALIDA = Path(os.environ.get("CAPAS04", "/tmp/capas04"))
W, H, FPS = 1920, 1080, 24
SOBRA = 1.16             # margen alrededor del cuadro para que la cámara pueda acercarse y desplazarse
PLANOS = {}


def plano(id, dur):
    def d(f):
        PLANOS[id] = (f, dur)
        return f
    return d


class Capa:
    """objs: objetos de Blender. pose(t): pose del actor o número de estado; se renderiza una vez por valor distinto."""

    def __init__(self, nombre, objs, dist, actor=None, pose=None, aplica=None, muestras=20, blur=0, mueve=None, respira=0.0, brillo=None, sin=(), sombra=None):
        self.nombre, self.objs, self.dist, self.actor, self.pose = nombre, list(objs), dist, actor, pose
        self.aplica, self.muestras, self.blur, self.mueve, self.respira, self.brillo = aplica, muestras, blur, mueve, respira, brillo
        self.sin, self.sombra = sin, sombra      # objetos que no deben dejar sombra en esta capa; sombra propia (ancho, alto) en píxeles

    def clave(self, t):
        return None if self.pose is None else self.pose(t)

    def pon(self, k):
        if k is not None:
            (self.aplica or self.actor.pon)(k)


def _caja(objs):
    bpy.context.view_layer.update()
    s = bpy.context.scene
    o = s.camera
    M = np.array(o.matrix_world.inverted())
    P = np.array(o.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=s.render.resolution_x, y=s.render.resolution_y))
    a, b = np.array([1., 1]), np.array([0., 0])
    for ob in objs:
        q = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", q)
        q = q.reshape(-1, 3) @ np.array(ob.matrix_world)[:3, :3].T + np.array(ob.matrix_world)[:3, 3]
        q = np.c_[q, np.ones(len(q))] @ (P @ M).T
        q = q[q[:, 3] > .02]
        if len(q):
            v = q[:, :2] / q[:, 3:] / 2 + .5
            a, b = np.minimum(a, v.min(0)), np.maximum(b, v.max(0))
    return np.clip(a - .012, 0, 1), np.clip(b + .012, 0, 1)


def _lista(c, dur):
    """Estados distintos de la capa y cuál toca en cada cuadro."""
    claves, idx = [], []
    for n in range(int(round(dur * FPS))):
        k = c.clave(n / FPS)
        if k not in claves:
            claves.append(k)
        idx.append(claves.index(k))
    return claves, idx


def renderiza(id, solo=None):
    f, dur = PLANOS[id]
    s = nueva(int(W * SOBRA), int(H * SOBRA), 16)
    esc = f(reparto())
    if "tam" in esc:
        s.render.resolution_x, s.render.resolution_y = esc["tam"]
    s.render.film_transparent = True
    s.render.image_settings.color_mode = "RGBA"
    d = SALIDA / id
    todos = [o for o in bpy.data.objects if o.type == "MESH"]
    for c in esc["capas"]:
        if solo and c.nombre not in solo:
            continue
        dc = d / c.nombre
        dc.mkdir(parents=True, exist_ok=True)
        claves, idx = _lista(c, dur)
        (dc / "idx.json").write_text(json.dumps(idx))
        # lo que tapa o se ve cambia por capa; las sombras y la luz rebotada las siguen dando todos
        vis = set(o.name for o in c.objs) | ({c.actor.o.name} if c.actor else set())
        for o in todos:
            o.visible_camera = o.name in vis
        for o in c.sin:
            o.hide_render = True
        t0, n = time.time(), 0
        for k, cl in enumerate(claves):
            ruta = dc / f"{k:03d}.png"
            if ruta.exists():
                continue
            c.pon(cl)
            objs = c.objs + ([c.actor.o] if c.actor else [])
            a, b = _caja(objs)
            RW, RH = s.render.resolution_x, s.render.resolution_y
            x0, x1, y0, y1 = int(a[0] * RW), int(math.ceil(b[0] * RW)), int(a[1] * RH), int(math.ceil(b[1] * RH))
            r_ = s.render
            r_.use_border = r_.use_crop_to_border = True
            r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = x0 / RW, x1 / RW, y0 / RH, y1 / RH
            s.cycles.samples = c.muestras
            tmp = dc / f"_{k:03d}.png"
            render(tmp)
            im = cv2.imread(str(tmp), cv2.IMREAD_UNCHANGED)
            tmp.unlink()
            cv2.imwrite(str(ruta), im)
            (dc / f"{k:03d}.json").write_text(json.dumps([x0, RH - y0 - im.shape[0], RW, RH]))
            n += 1
        for o in c.sin:
            o.hide_render = False
        c.pon(claves[0])
        if n:
            print(f"{id}/{c.nombre}: {n} sprites, {time.time() - t0:.0f} s", flush=True)
    (d / "capas.json").write_text(json.dumps([c.nombre for c in esc["capas"]]))


# ------------------------------------------------------------------ composición

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIN = 1 - .55 * np.clip(((_xx / W - .5) ** 2 + (_yy / H - .5) ** 2) * 2.1 - .22, 0, 1)[..., None]
GRANO = [cv2.GaussianBlur(np.random.default_rng(k).normal(0, 3.4, (H, W)).astype(np.float32), (0, 0), .7)[..., None] * 1.5 for k in range(8)]


class Compositor:
    def __init__(self, id):
        f, self.dur = PLANOS[id]
        nueva(64, 36, 1)
        self.e = f(reparto())
        self.id, self.mem = id, {}
        self.idx = {c.nombre: json.loads((SALIDA / id / c.nombre / "idx.json").read_text()) for c in self.e["capas"]}

    def sprite(self, c, k):
        ll = (c.nombre, k)
        if ll not in self.mem:
            r_ = SALIDA / self.id / c.nombre / f"{k:03d}"
            im = cv2.imread(str(r_) + ".png", cv2.IMREAD_UNCHANGED).astype(np.float32)
            x, y, RW, RH = json.loads(Path(str(r_) + ".json").read_text())
            if im.shape[2] == 3:
                im = np.dstack([im, np.full(im.shape[:2], 255, np.float32)])
            im[..., :3] *= im[..., 3:] / 255
            if c.blur:
                p = int(c.blur * 3) + 1
                bx = [p if v else 0 for v in (y > 0, y + im.shape[0] < RH, x > 0, x + im.shape[1] < RW)]
                im = cv2.copyMakeBorder(im, *bx, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
                im = cv2.GaussianBlur(im, (0, 0), c.blur, borderType=cv2.BORDER_REPLICATE)
                x, y = x - bx[2], y - bx[0]
            self.mem[ll] = im, x, y, RW, RH
        return self.mem[ll]

    def cuadro(self, n):
        t = n / FPS
        cam = self.e["camara"](t)          # avance hacia adelante, desplazamiento a la derecha y hacia arriba (m)
        fo = self.e["focal"]
        out = np.zeros((H, W, 3), np.float32)
        for c in self.e["capas"]:
            im, x, y, RW, RH = self.sprite(c, self.idx[c.nombre][n])
            if self.e.get("orto"):
                s, dx, dy = 1.0, -cam[1] * c.dist * fo, 0
            else:
                s = c.dist / (c.dist - cam[0])
                dx, dy = -fo * cam[1] / (c.dist - cam[0]), fo * cam[2] / (c.dist - cam[0])
            if c.mueve:
                mx, my = c.mueve(t)
                dx, dy = dx + mx * fo, dy - my * fo
            sy = s * (1 + c.respira * math.sin(t * 2.1 + len(c.nombre) + c.dist * 5))
            base_ = y + im.shape[0]
            A = np.float32([[s, 0, W / 2 + (x - RW / 2) * s + dx], [0, sy, H / 2 + (base_ - RH / 2) * s + dy - im.shape[0] * sy]])
            x0, y0 = max(0, int(A[0, 2]) - 1), max(0, int(A[1, 2]) - 1)
            x1, y1 = min(W, int(A[0, 2] + im.shape[1] * s) + 2), min(H, int(A[1, 2] + im.shape[0] * sy) + 2)
            if x1 <= x0 or y1 <= y0:
                continue
            A[0, 2] -= x0
            A[1, 2] -= y0
            lleno = c is self.e["capas"][0]
            q = cv2.warpAffine(im, A, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if lleno else cv2.BORDER_CONSTANT)
            g = c.brillo(t) if c.brillo else 1.0
            if c.sombra:
                sx = A[0, 2] + x0 + im.shape[1] * s / 2
                if callable(c.sombra):           # quien camina en profundidad: ancho, alto y línea del suelo en cada instante
                    an, al, sy_ = c.sombra(t)
                    sy_ = H / 2 + (sy_ - H / 2) * s + dy
                else:
                    an, al = c.sombra
                    sy_ = A[1, 2] + y0 + im.shape[0] * sy - al * .7
                out *= 1 - .55 * np.exp(-(((_xx - sx) / an) ** 2 + ((_yy - sy_) / al) ** 2))[..., None]
            out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - q[..., 3:] / 255) + q[..., :3] * g
        return self.acabado(out, n)

    def acabado(self, x, n):
        t = n / FPS
        if "luz" in self.e:
            x = x * self.e["luz"](t)
        if "encima" in self.e:
            x = self.e["encima"](x, t)
        ch = cv2.resize(np.clip(x - 150, 0, 255), (W // 4, H // 4), interpolation=cv2.INTER_AREA)       # resplandor suave en las luces
        x = x + cv2.resize(cv2.GaussianBlur(ch, (0, 0), 14), (W, H)) * self.e.get("resplandor", .38)
        x = x * np.float32(self.e.get("balance", (1, 1, 1)))
        x = 255 * (np.clip(x, 0, 255) / 255 + .045 * np.sin(2 * np.pi * (np.clip(x, 0, 255) / 255 - .5)))      # un poco más de contraste
        g = x.mean(2, keepdims=True)
        x = g + (x - g) * self.e.get("color", 1.0)
        x = x * VIN + GRANO[n % 8]
        return np.clip(x, 0, 255).astype(np.uint8)


def video(id, ruta=None):
    c = Compositor(id)
    ruta = ruta or SALIDA / f"{id}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(ruta)], stdin=subprocess.PIPE)
    for n in range(int(round(c.dur * FPS))):
        p.stdin.write(c.cuadro(n).tobytes())
    p.stdin.close()
    p.wait()
    print(ruta)


# ------------------------------------------------------------------ actuación fluida

def tramo(t, a, b):
    return suave((t - a) / max(1e-6, b - a))


def red(P, d=3):
    """Redondea la pose: así dos cuadros casi iguales comparten sprite."""
    return {k: (tuple(round(x, d) if isinstance(x, float) else x for x in v) if isinstance(v, tuple) else round(v, d) if isinstance(v, float) else v) for k, v in P.items()}


def pestaneo(P, t, *veces):
    for v in veces:
        k = t - v
        if 0 <= k < .24:
            P["parpado"] = max(P["parpado"], [.55, 1.0, 1.0, .70, .40][min(4, int(k * FPS + 1e-3))])
    return P


def anima(claves_, veces=()):
    """claves_: [(segundo en que llega, pose, duración del gesto)]. Entre gestos la pose queda quieta."""
    def f(t):
        P = claves_[0][1]
        for t0, q, d in claves_[1:]:
            if t >= t0 + d:
                P = q
            elif t > t0:
                P = entre(P, q, suave((t - t0) / d))
                break
        return red(pestaneo(dict(P), t, *veces))
    return f


def foco(mm):
    return mm / 36 * W


if __name__ == "__main__":
    import planos  # noqa: F401
    import capas as K
    modo, ar = sys.argv[1], sys.argv[2:]
    if modo == "render":
        so = ar[ar.index("--capa") + 1:] if "--capa" in ar else None
        for a in ar[:ar.index("--capa")] if so else ar:
            K.renderiza(a, so)
    elif modo == "video":
        for a in ar:
            K.video(a)
    else:
        c = K.Compositor(ar[0])
        for v in ar[1:]:
            cv2.imwrite(f"/tmp/cuadro_{ar[0]}_{v}.jpg", c.cuadro(int(float(v) * FPS)))
