"""ink — draw line-art scenes with code, already timed for the draw-on.

    ink = Ink(1080, 1300)
    ink.group(0.2, 2.0)            # strokes added next are drawn between 0.2 s and 2.0 s
    ink.stroke([(100, 900), (300, 700), (500, 880)])
    ink.circle(540, 400, 120)
    ink.group(2.0, 3.0, mode="rand")
    ink.hatch(poly, angle=35, spacing=14)
    ink.text("1983", (540, 300), 220)
    L, T = ink.render()            # L: line strength 0..1, T: second at which each pixel is inked

Strokes are smoothed (Catmull-Rom), wobbled a little and doubled by a fainter
second pass, so they read as drawn by hand rather than by a plotter.
"""
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

FAR = 1e9


def catmull(P, per=8):
    P = np.asarray(P, np.float32)
    if len(P) < 3:
        return P
    P = np.vstack([P[0] * 2 - P[1], P, P[-1] * 2 - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, per, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return np.array(out, np.float32)


def resample(P, step=3.0):
    P = np.asarray(P, np.float32)
    if len(P) < 2:
        return P
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    if d[-1] < 1e-3:
        return P[:1]
    n = max(2, int(d[-1] / step) + 1)
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1).astype(np.float32)


def smooth_noise(n, scale, rng):
    k = max(2, int(n / max(scale, 1)) + 2)
    return np.interp(np.arange(n), np.linspace(0, n - 1, k), rng.normal(0, 1, k)).astype(np.float32)


def normals(P):
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
    return np.stack([-d[:, 1], d[:, 0]], 1)


def ease(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


_FONT_CACHE = {}


def font(path, size, weight=None):
    key = (path, size, weight)
    if key not in _FONT_CACHE:
        f = ImageFont.truetype(path, size)
        if weight:
            try:
                f.set_variation_by_axes([weight])
            except Exception:
                pass
        _FONT_CACHE[key] = f
    return _FONT_CACHE[key]


class Ink:
    def __init__(self, w, h, seed=0, ss=2):
        self.w, self.h, self.ss = w, h, ss
        self.rng = np.random.default_rng(seed)
        self.items, self.groups = [], []
        self.group(0.2, 2.5)

    # ------------------------------------------------------------ timing
    def group(self, start, end, mode="seq"):
        """strokes added next are inked between start and end seconds.
        mode: seq (one after another), par (all at once), rand (scattered starts)"""
        self.groups.append((start, end, mode))
        self.g = len(self.groups) - 1
        return self

    # ------------------------------------------------------------ strokes
    def stroke(self, pts, w=2.6, a=1.0, smooth=True, wobble=1.1, taper=0.4, double=0.35, step=3.0):
        P = np.asarray(pts, np.float32)
        if smooth and len(P) > 2:
            P = catmull(P)
        P = resample(P, step)
        if len(P) < 2:
            return self
        if wobble:
            P = P + normals(P) * smooth_noise(len(P), 25, self.rng)[:, None] * wobble
        it = dict(kind="stroke", pts=P, w=w, a=a, g=self.g, taper=taper)
        self.items.append(it)
        if double:
            Q = P + normals(P) * (1.6 + 1.4 * smooth_noise(len(P), 40, self.rng))[:, None] \
                + self.rng.normal(0, 0.8, 2).astype(np.float32)
            it["echo"] = dict(pts=Q, w=max(1.2, w * 0.6), a=a * double, taper=taper)
        return self

    def line(self, p0, p1, **kw):
        return self.stroke([p0, p1], smooth=False, **kw)

    def poly(self, pts, closed=False, **kw):
        P = list(pts) + ([pts[0]] if closed else [])
        return self.stroke(P, smooth=False, **kw)

    def ellipse(self, cx, cy, rx, ry, rot=0.0, a0=0.0, a1=None, overshoot=0.12, **kw):
        if a1 is None:
            a1 = a0 + 2 * np.pi + overshoot
        n = max(12, int(abs(a1 - a0) * max(rx, ry) / 4))
        t = np.linspace(a0, a1, n)
        x, y = rx * np.cos(t), ry * np.sin(t)
        c, s = np.cos(rot), np.sin(rot)
        P = np.stack([cx + c * x - s * y, cy + s * x + c * y], 1)
        kw.setdefault("smooth", False)
        return self.stroke(P, **kw)

    def circle(self, cx, cy, r, **kw):
        return self.ellipse(cx, cy, r, r, **kw)

    def hatch(self, poly, angle=40, spacing=12, w=1.5, a=0.5, jitter=2.0, min_len=8, **kw):
        """parallel shading strokes clipped to a polygon (or a boolean mask)"""
        if isinstance(poly, np.ndarray) and poly.ndim == 2 and poly.shape == (self.h, self.w):
            m = poly.astype(bool)
        else:
            m = np.zeros((self.h, self.w), np.uint8)
            cv2.fillPoly(m, [np.asarray(poly, np.int32)], 1)
            m = m.astype(bool)
        ys, xs = np.nonzero(m)
        if len(xs) == 0:
            return self
        th = np.deg2rad(angle)
        d = np.array([np.cos(th), np.sin(th)])
        nrm = np.array([-d[1], d[0]])
        pts = np.stack([xs, ys], 1)
        proj_n = pts @ nrm
        proj_d = pts @ d
        for off in np.arange(proj_n.min() + spacing / 2, proj_n.max(), spacing):
            o = off + self.rng.normal(0, spacing * 0.08)
            s = np.arange(proj_d.min() - 2, proj_d.max() + 2, 2.0)
            P = nrm * o + d * s[:, None]
            xi, yi = np.round(P[:, 0]).astype(int), np.round(P[:, 1]).astype(int)
            ok = (xi >= 0) & (xi < self.w) & (yi >= 0) & (yi < self.h)
            inside = np.zeros(len(P), bool)
            inside[ok] = m[yi[ok], xi[ok]]
            # split into runs
            edges = np.flatnonzero(np.diff(np.r_[0, inside.astype(int), 0]))
            for a0, a1 in zip(edges[::2], edges[1::2]):
                if a1 - a0 < min_len / 2:
                    continue
                Q = P[a0:a1]
                sh = self.rng.uniform(-jitter, jitter, 2)
                self.stroke([Q[0] + sh, Q[-1] - sh], w=w, a=a, smooth=False, wobble=0.6, double=0, **kw)
        return self

    def text(self, s, center, size, path, a=1.0, outline=True, weight=None, width=3, sweep=True):
        """glowing lettering: outline (neon tube) or filled, inked left to right"""
        f = font(path, size * self.ss, weight)
        im = Image.new("L", (self.w * self.ss, self.h * self.ss), 0)
        d = ImageDraw.Draw(im)
        d.text((center[0] * self.ss, center[1] * self.ss), s, font=f, fill=255, anchor="mm")
        m = np.asarray(im, np.float32) / 255
        if outline:
            k = np.ones((width * self.ss + 1, width * self.ss + 1), np.uint8)
            m = np.clip(cv2.dilate(m, k) - m, 0, 1)
        m = cv2.resize(m, (self.w, self.h), interpolation=cv2.INTER_AREA)
        self.items.append(dict(kind="mask", m=m * a, g=self.g, sweep=sweep))
        return self

    # ------------------------------------------------------------ render
    def _schedule(self):
        by_g = {}
        for it in self.items:
            by_g.setdefault(it["g"], []).append(it)
        for g, items in by_g.items():
            s, e, mode = self.groups[g]
            lens = []
            for it in items:
                if it["kind"] == "stroke":
                    lens.append(max(6.0, float(np.hypot(*np.diff(it["pts"], axis=0).T).sum())))
                else:
                    lens.append(400.0)
            lens = np.array(lens)
            if mode == "seq":
                dur = lens ** 0.75
                gap = 0.18 * dur.mean()
                tot = dur.sum() + gap * (len(items) - 1)
                k = (e - s) / tot
                t = s
                for it, du in zip(items, dur):
                    it["t0"], it["t1"] = t, t + du * k
                    t += (du + gap) * k
            elif mode == "par":
                for it in items:
                    it["t0"], it["t1"] = s, e
            else:  # rand
                span = e - s
                for it, ln in zip(items, lens):
                    du = min(span, 0.25 + 0.6 * span * (ln / lens.max()) ** 0.6)
                    st = s + self.rng.uniform(0, max(0.0, span - du))
                    it["t0"], it["t1"] = st, st + du

    def render(self):
        self._schedule()
        ss = self.ss
        Lb = np.zeros((self.h * ss, self.w * ss), np.uint8)
        L = np.zeros((self.h, self.w), np.float32)
        segs = []  # (time, x0, y0, x1, y1, w)

        def draw(P, w, a, taper, t0, t1):
            n = len(P)
            u = np.linspace(0, 1, n)
            prof = 1.0 - taper * (np.abs(2 * u - 1) ** 3)  # pen pressure: thin at the ends
            tt = t0 + (t1 - t0) * ease(u)
            Pi = np.round(P * ss * 16).astype(np.int32)
            col = int(round(255 * min(1.0, a)))
            for i in range(n - 1):
                th = max(1, int(round(w * prof[i] * ss)))
                cv2.line(Lb, tuple(Pi[i]), tuple(Pi[i + 1]), col, th, cv2.LINE_AA, shift=4)
                segs.append((tt[i], P[i][0], P[i][1], P[i + 1][0], P[i + 1][1], w))

        strokes = []
        for it in self.items:
            if it["kind"] != "stroke":
                continue
            strokes.append((it["a"], it["pts"], it["w"], it["taper"], it["t0"], it["t1"]))
            if "echo" in it:
                e = it["echo"]
                strokes.append((e["a"], e["pts"], e["w"], e["taper"], it["t0"] + 0.04, it["t1"] + 0.04))
        # faint strokes first so bright ones stay bright where they cross
        for a, P, w, taper, t0, t1 in sorted(strokes, key=lambda s: s[0]):
            draw(P, w, a, taper, t0, t1)
        L = cv2.resize(Lb.astype(np.float32) / 255, (self.w, self.h), interpolation=cv2.INTER_AREA)

        T = np.full((self.h, self.w), FAR, np.float32)
        for t, x0, y0, x1, y1, w in sorted(segs, key=lambda s: -s[0]):
            cv2.line(T, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), float(t),
                     int(w) + 4, cv2.LINE_8)
        for it in self.items:
            if it["kind"] != "mask":
                continue
            m = it["m"]
            on = m > 0.02
            ys, xs = np.nonzero(on)
            if not len(xs):
                continue
            if it["sweep"]:
                u = (xs - xs.min()) / max(1, xs.max() - xs.min())
            else:
                u = self.rng.random(len(xs))
            tm = it["t0"] + (it["t1"] - it["t0"]) * u
            T[ys, xs] = np.minimum(T[ys, xs], tm)
            L = np.maximum(L, m)
        T[L < 0.02] = FAR
        return L, T


# ---------------------------------------------------------------- per-frame drawing helpers

def aa_poly(E, pts, val, w=2, closed=False):
    """antialiased polyline added into a float energy array"""
    tmp = np.zeros(E.shape, np.uint8)
    P = np.round(np.asarray(pts, np.float32) * 16).astype(np.int32)
    cv2.polylines(tmp, [P], closed, 255, max(1, int(round(w))), cv2.LINE_AA, shift=4)
    E += tmp.astype(np.float32) * (val / 255.0)
    return E


def aa_dot(E, x, y, r, val):
    tmp = np.zeros(E.shape, np.uint8)
    cv2.circle(tmp, (int(x * 16), int(y * 16)), max(1, int(r * 16)), 255, -1, cv2.LINE_AA, shift=4)
    E += tmp.astype(np.float32) * (val / 255.0)
    return E
