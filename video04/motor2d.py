"""Motor de capas del video 4: recortes y fondos con cámara 2.5D, luz, sombras, nieve de tele, polvo, neblina y textos."""
import math
import os
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent
ARTE = Path(os.environ.get("ARTE04", "/tmp/arte04"))
W, H, FPS = 1920, 1080, 24
HUESO, ORO, ROJO, OLA, AMARILLO = "#EDE6D3", "#D9B66A", "#D2403A", "#4FA3AC", "#E0AE3A"
cv2.setNumThreads(1)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def ss(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def tr(t, a, b):
    """0 antes de a, 1 después de b, suave entre medio."""
    return ss((t - a) / max(1e-6, b - a))


def rebote(x):
    """Entrada con un pequeño exceso, para golpes."""
    x = min(1.0, max(0.0, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def bgr(h):
    h = h.lstrip("#")
    return tuple(int(h[k:k + 2], 16) for k in (4, 2, 0))


@lru_cache(None)
def arte(n):
    im = cv2.imread(str(ARTE / f"{n}.png"), cv2.IMREAD_UNCHANGED)
    if im is None:
        raise FileNotFoundError(n)
    return im if im.shape[2] == 4 else np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])


class Capa:
    """Recorte o fondo. (x, y) es el ancla en un cuadro de 1920×1080; h, la altura en píxeles; p, la profundidad (1 fondo, más de 1 más cerca)."""

    def __init__(self, im, x=W / 2, y=H, h=None, p=1.0, ancla="pie", a=None, dx=None, dy=None, rot=None, esc=None, ex=None, flip=False, tinte=None, rim=None, blur=0, resp=.0, fase=0.0, sombra=0, zmax=1.35, sumar=False, corte=None):
        q = arte(im) if isinstance(im, str) else im
        if flip:
            q = q[:, ::-1]
        if corte:
            hh, ww = q.shape[:2]
            q = q[int(corte[1] * hh):int(corte[3] * hh), int(corte[0] * ww):int(corte[2] * ww)]
        self.h = h or H
        s = min(1.0, self.h * zmax / q.shape[0])
        q = cv2.resize(q, (max(2, round(q.shape[1] * s)), max(2, round(q.shape[0] * s))), interpolation=cv2.INTER_AREA) if s < 1 else q
        q = q.astype(np.float32)
        q[..., :3] *= q[..., 3:] / 255
        k = q.shape[0] / self.h
        if tinte is not None:
            q[..., :3] *= np.float32(tinte)
        if rim is not None:          # borde de luz: (color BGR, desplazamiento x, y)
            col, rx, ry = rim
            al = q[..., 3]
            mv = cv2.warpAffine(al, np.float32([[1, 0, rx * k], [0, 1, ry * k]]), (al.shape[1], al.shape[0]))
            b = cv2.GaussianBlur(np.clip(al - mv, 0, 255), (0, 0), 2.2 * k + .1) * al / 255
            q[..., :3] = np.minimum(q[..., :3] + b[..., None] / 255 * np.float32(col), q[..., 3:])
        if blur:
            m = int(blur * k * 3) + 2 if im is not None and not self._fondo(q) else 0
            if m:
                q = cv2.copyMakeBorder(q, m, m, m, m, cv2.BORDER_CONSTANT)
            q = cv2.GaussianBlur(q, (0, 0), blur * k, borderType=cv2.BORDER_REPLICATE)
            self.m = m
        else:
            self.m = 0
        self.q, self.k, self.x, self.y, self.p, self.ancla = q, k, x, y, p, ancla
        self.a, self.dx, self.dy, self.rot, self.esc, self.ex, self.resp, self.fase, self.sombra, self.sumar = a, dx, dy, rot, esc, ex, resp, fase, sombra, sumar

    @staticmethod
    def _fondo(q):
        return q[..., 3].min() > 250

    def pinta(self, out, t, cam):
        al = self.a(t) if callable(self.a) else 1.0 if self.a is None else self.a
        if al <= .004:
            return
        fx, fy, z = cam
        zp = 1 + (z - 1) * self.p
        X = self.x + (self.dx(t) if self.dx else 0)
        Y = self.y + (self.dy(t) if self.dy else 0)
        sx = (X - W / 2) * zp - (fx - W / 2) * self.p * z + W / 2
        sy = (Y - H / 2) * zp - (fy - H / 2) * self.p * z + H / 2
        e = zp * (self.esc(t) if self.esc else 1)
        s = e / self.k
        ay = 1 + self.resp * math.sin(t * 2.0 + self.fase)
        ax = (self.ex(t) if self.ex else 1.0)
        r = self.rot(t) if self.rot else 0.0
        hh, ww = self.q.shape[:2]
        cx, cy = ww / 2, (hh - self.m if self.ancla == "pie" else self.m if self.ancla == "techo" else hh / 2)
        c, n = math.cos(r), math.sin(r)
        A = np.float32([[c * s * ax, -n * s * ay, 0], [n * s * ax, c * s * ay, 0]])
        A[:, 2] = (sx - A[0, 0] * cx - A[0, 1] * cy, sy - A[1, 0] * cx - A[1, 1] * cy)
        es = np.array([[0, 0, 1], [ww, 0, 1], [0, hh, 1], [ww, hh, 1]], np.float32) @ A.T
        x0, y0 = max(0, int(es[:, 0].min()) - 1), max(0, int(es[:, 1].min()) - 1)
        x1, y1 = min(W, int(es[:, 0].max()) + 2), min(H, int(es[:, 1].max()) + 2)
        if self.sombra:
            an, alt = self.sombra * e, self.sombra * e * .16
            u0, u1, v0, v1 = max(0, int(sx - 3 * an)), min(W, int(sx + 3 * an)), max(0, int(sy - 3 * alt)), min(H, int(sy + 3 * alt))
            if u1 > u0 and v1 > v0:
                g = np.exp(-((xx[v0:v1, u0:u1] - sx) / an) ** 2 - ((yy[v0:v1, u0:u1] - sy + alt * .3) / alt) ** 2)
                out[v0:v1, u0:u1] *= (1 - .62 * al * g)[..., None]
        if x1 <= x0 or y1 <= y0:
            return
        A[0, 2] -= x0
        A[1, 2] -= y0
        q = cv2.warpAffine(self.q, A, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        z_ = out[y0:y1, x0:x1]
        if self.sumar:
            z_ += q[..., :3] * al
        else:
            z_ *= 1 - q[..., 3:] * (al / 255)
            z_ += q[..., :3] * al


def fondo(n, blur=0, tinte=None, a=None, **k):
    return Capa(n, W / 2, H / 2, H, 1.0, "c", a=a, blur=blur, tinte=tinte, zmax=1.5, **k)


class Escena:
    """capas + cámara. cam: [(fracción 0-1, x, y, zoom), …]; post: funciones (imagen, t) → imagen que van sobre el cuadro."""

    def __init__(self, capas, cam, dur, post=(), textos=(), luz=None, color=1.0, vin=.55, brillo=.30, libre=False, suave=True, vibra=0):
        self.capas, self.cam, self.dur, self.post, self.textos, self.luz, self.color, self.vin, self.brillo, self.libre, self.suave, self.vibra = capas, cam, dur, post, textos, luz, color, vin, brillo, libre, suave, vibra

    def camara(self, t):
        f = min(1.0, t / self.dur)
        ks = self.cam
        for (a, *p), (b, *q) in zip(ks, ks[1:]):
            if f <= b:
                u = (f - a) / max(1e-6, b - a)
                u = .5 * u + .5 * ss(u) if self.suave else u
                c = [m + (n - m) * u for m, n in zip(p, q)]
                break
        else:
            c = list(ks[-1][1:])
        c[0] += 1.6 * math.sin(t * .9) + 1.1 * math.sin(t * 1.7 + 1)
        c[1] += 1.4 * math.sin(t * 1.1 + 2)
        if self.vibra:
            v = self.vibra(t)
            c[0] += v * math.sin(t * 71)
            c[1] += v * math.sin(t * 93 + 1)
        if not self.libre:
            mx, my = W / 2 / c[2], H / 2 / c[2]
            c[0], c[1] = min(W - mx, max(mx, c[0])), min(H - my, max(my, c[1]))
        return c

    def cuadro(self, t):
        out = np.zeros((H, W, 3), np.float32)
        c = self.camara(t)
        for k in self.capas:
            if callable(k):
                k(out, t, c)
            else:
                k.pinta(out, t, c)
        for f in self.post:
            out = f(out, t)
        if self.luz:
            out *= np.float32(self.luz(t))
        if self.color != 1:
            g = out.mean(2, keepdims=True)
            out = g + (out - g) * self.color
        return out


# ------------------------------------------------------------------ acabado

VIN = np.clip(((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2.1 - .20, 0, 1)[..., None]
GRANO = [cv2.resize(np.random.default_rng(k).normal(0, 4.6, (H // 2 + 8, W // 2 + 8)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] + np.random.default_rng(90 + k).normal(0, 2.0, (H, W, 1)).astype(np.float32) for k in range(6)]


def acabado(x, n, vin=.55, brillo=.3):
    if brillo:
        ch = cv2.resize(np.clip(x - 165, 0, 255), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        x = x + cv2.resize(cv2.GaussianBlur(ch, (0, 0), 7), (W, H)) * brillo
    return x * (1 - vin * VIN) + GRANO[(n // 2) % 6]


# ------------------------------------------------------------------ efectos

NIEVE = [np.random.default_rng(k + 5).random((150, 200)).astype(np.float32) for k in range(12)]


def nieve(w, h, t):
    k = int(t * 24)
    r = np.random.default_rng(k)
    q = np.roll(NIEVE[k % 12], int(r.integers(0, 200)), 1)
    q = np.clip((q - .35) * 1.7, 0, 1) * (.78 + .22 * np.sin(np.arange(150) / 150 * 9 + t * 5))[:, None]
    q = cv2.resize(q, (w, h), interpolation=cv2.INTER_NEAREST if w > 500 else cv2.INTER_AREA)
    q = cv2.GaussianBlur(q, (0, 0), max(.6, w / 700))
    return q


def pantalla(cx, cy, w, h, enciende=lambda t: 1.0, p=1.0, col=(255, 236, 214), fuerza=1.0, borde=True):
    """Nieve sobre el vidrio de un televisor, en coordenadas del cuadro, con apagado de tubo."""
    def f(out, t, cam):
        e = enciende(t)
        fx, fy, z = cam
        zp = 1 + (z - 1) * p
        sx, sy = (cx - W / 2) * zp - (fx - W / 2) * p * z + W / 2, (cy - H / 2) * zp - (fy - H / 2) * p * z + H / 2
        ww, hh = int(w * zp), int(h * zp)
        u, v = (xx - sx) / (ww / 2), (yy - sy) / (hh / 2)
        m = np.clip((1 - (np.abs(u) ** 5 + np.abs(v) ** 5)) * 7, 0, 1)
        if e <= 0:
            out *= 1 - .92 * m[..., None]
            return
        if e < 1:       # el tubo se cierra: línea y después punto
            m = m * np.clip((1 - np.abs(v) / max(.012, e ** 3)) * 8, 0, 1) * np.clip((1 - np.abs(u) / max(.02, min(1, e * 1.6))) * 8, 0, 1)
        x0, y0 = int(sx - ww / 2), int(sy - hh / 2)
        q = np.zeros((H, W), np.float32)
        a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0 + ww), min(H, y0 + hh)
        if a1 <= a0 or b1 <= b0:
            return
        q[b0:b1, a0:a1] = nieve(ww, hh, t)[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
        q = q * (1 - .35 * np.clip(u * u + v * v, 0, 1.6)) * fuerza + (1 - e) * 1.2
        out *= 1 - m[..., None]
        out += (np.float32(col) * (q * m)[..., None]) * .95
        g = np.exp(-(u * u + v * v) / 7)
        out += np.float32((70, 48, 34)) * (g * (1 - m) * (.8 + .2 * math.sin(t * 31) * math.sin(t * 13)) * e)[..., None] * .55
    return f


def polvo(n=46, col=(190, 226, 255), zona=(0, 0, 1, 1), sem=1, fuerza=.5):
    r = np.random.default_rng(sem)
    P = r.random((n, 6))

    def f(x, t):
        for a, b, c, d, e, g in P:
            u = zona[0] + (zona[2] - zona[0]) * ((a + t * (.006 + .012 * c)) % 1)
            v = zona[1] + (zona[3] - zona[1]) * ((b - t * (.004 + .012 * d)) % 1)
            rad = 1.2 + 3.2 * e ** 3
            br = fuerza * (.35 + .65 * math.sin(t * (1 + g) + a * 9) ** 2) * (.4 + .6 * (1 - e))
            k = int(rad * 3) + 2
            i, j = int(u * W), int(v * H)
            if k < i < W - k and k < j < H - k:
                gg = np.exp(-(np.mgrid[-k:k + 1, -k:k + 1] ** 2).sum(0) / (rad * rad))
                x[j - k:j + k + 1, i - k:i + k + 1] += (gg[..., None] * np.float32(col) * br).astype(np.float32)
        return x
    return f


@lru_cache(None)
def _nube(sem):
    r = np.random.default_rng(sem)
    q = sum(cv2.resize(r.random((6 * k, 10 * k)).astype(np.float32), (W * 2 // 4, H // 4), interpolation=cv2.INTER_CUBIC) / k for k in (1, 2, 4))
    q = (q - q.min()) / np.ptp(q)
    return np.hstack([q, q[:, ::-1]])


def neblina(col=(150, 128, 112), alto=.55, fuerza=.5, vel=26):
    def f(x, t):
        q = 0
        for k in (1, 2):
            m = _nube(k)
            q = q + np.roll(m, int(t * vel * k / 4), 1)[:, :W // 4]
        q = cv2.resize(q / 2, (W, H)) * np.clip((yy / H - alto) / .22, 0, 1) * np.clip((1.12 - yy / H) / .3, 0, 1)
        a = (np.clip(q * 1.5 - .25, 0, 1) * fuerza)[..., None]
        return x * (1 - a) + np.float32(col) * a
    return f


def haz(col, x0, y0, ang, largo, abre, fuerza, late=None):
    """Haz de luz en abanico."""
    dx, dy = xx - x0, yy - y0
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    m = np.exp(-((a - ang) / abre) ** 2) * np.clip(1 - r / largo, 0, 1) ** 1.3 * np.clip(r / 30, 0, 1)

    def f(x, t):
        return x + np.float32(col) * (m * fuerza * (late(t) if late else 1))[..., None]
    return f


def funde(f_in=.0, f_out=.0, dur=0):
    def f(t):
        k = 1.0
        if f_in:
            k *= tr(t, 0, f_in)
        if f_out:
            k *= 1 - tr(t, dur - f_out, dur)
        return k
    return f


# ------------------------------------------------------------------ textos

@lru_cache(None)
def fu(n, t):
    f = ImageFont.truetype(str(RAIZ / "fonts" / {"mono": "DMMono-Medium.ttf", "monor": "DMMono-Regular.ttf", "bold": "BarlowCondensed-Bold.ttf", "semi": "BarlowCondensed-SemiBold.ttf", "sans": "DMSans.ttf", "tiza": "Caveat.ttf"}[n]), t)
    if n == "tiza":
        f.set_variation_by_axes([700])
    if n == "sans":
        f.set_variation_by_axes([14, 500]) if len(f.get_variation_axes()) > 1 else f.set_variation_by_axes([500])
    return f


def ancho(t, f, sep=0):
    return sum(f.getlength(c) + sep for c in t) - sep if sep else f.getlength(t)


class Texto:
    def __init__(self, t, x, y, f, col=HUESO, sep=0, ancla="l", a=0.0, z=99.0, fi=.3, fo=.3, caja=None, sombra=True, sube=0):
        im = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(im)
        an = ancho(t, f, sep)
        x0 = x - an / 2 if ancla == "m" else x - an if ancla == "r" else x
        if caja:
            asc = f.size
            d.rounded_rectangle([x0 - 22, y - asc * .98, x0 + an + 22, y + asc * .42], 6, fill=caja)
        elif sombra:
            sh = Image.new("RGBA", (W, H))
            self._pon(ImageDraw.Draw(sh), t, x0, y, f, (0, 0, 0, 170), sep)
            im = Image.fromarray(cv2.GaussianBlur(np.asarray(sh), (0, 0), 9))
            d = ImageDraw.Draw(im)
        self._pon(d, t, x0, y, f, col, sep)
        b = im.getbbox()
        q = np.asarray(im.crop(b), np.float32)
        self.c, self.al, self.b = q[..., 2::-1].copy(), q[..., 3:] / 255, b
        self.a, self.z, self.fi, self.fo, self.sube = a, z, fi, fo, sube

    @staticmethod
    def _pon(d, t, x, y, f, col, sep):
        if not sep:
            d.text((x, y), t, font=f, fill=col, anchor="ls")
        else:
            for c in t:
                d.text((x, y), c, font=f, fill=col, anchor="ls")
                x += f.getlength(c) + sep

    def pinta(self, out, t):
        k = tr(t, self.a, self.a + self.fi) * (1 - tr(t, self.z - self.fo, self.z))
        if k <= 0:
            return
        x0, y0, x1, y1 = self.b
        dy = int(self.sube * (1 - tr(t, self.a, self.a + self.fi * 1.6)))
        y0, y1 = y0 + dy, y1 + dy
        if y1 > H:
            return
        z = out[y0:y1, x0:x1]
        z *= 1 - self.al * k
        z += self.c * self.al * k


def rotulo(t, D):
    return Texto(t, 96, 118, fu("mono", 28), HUESO, 5, a=.35, z=min(D - .1, 5.0))


def golpe_texto(t, x, y, tam=150, col=HUESO, a=0, z=99, ancla="l"):
    return Texto(t, x, y, fu("bold", tam), col, a=a, z=z, ancla=ancla, fi=.16, fo=.2, sube=26)


def subtitulo(t, a, z):
    return Texto(t, W / 2, 1000, fu("sans", 38), "#F6F1E6", ancla="m", a=a, z=z, fi=.05, fo=.05, caja=(12, 13, 17, 205))
