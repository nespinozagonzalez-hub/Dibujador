"""neon — the glowing gold line-art look for vertical shorts.

Any still (a photo, an AI-generated drawing, or a picture painted with lib/)
becomes thin line art that is drawn on stroke by stroke, then glows gold on
black with drifting embers, a slow camera push and burned-in subtitles.

numpy + OpenCV + Pillow (+ scikit-image for the stroke order).
"""
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from skimage.graph import MCP_Geometric

W, H, FPS = 1080, 1920, 30

# colour ramp sampled from the reference frames: deep ember -> amber -> gold -> white-hot core
RAMP = [(0.00, (0, 0, 0)), (0.06, (22, 8, 0)), (0.20, (95, 45, 4)), (0.42, (180, 98, 10)),
        (0.66, (236, 168, 34)), (0.88, (250, 220, 105)), (1.15, (255, 248, 215))]


def _lut(n=2048, vmax=1.4):
    xs = np.array([p for p, _ in RAMP]) / RAMP[-1][0] * vmax
    cs = np.array([c for _, c in RAMP], np.float32)
    v = np.linspace(0, vmax, n)
    return np.stack([np.interp(v, xs, cs[:, i]) for i in range(3)], 1).astype(np.uint8), vmax


LUT, VMAX = _lut()


def tonemap(E):
    idx = np.clip(E * ((len(LUT) - 1) / VMAX), 0, len(LUT) - 1).astype(np.int32)
    return LUT[idx]


def gblur(a, sigma):
    """gaussian blur; large radii are done at reduced resolution (fast, looks the same)"""
    if sigma <= 3:
        return cv2.GaussianBlur(a, (0, 0), sigma)
    f = 4 if sigma >= 12 else 2
    h, w = a.shape
    s = cv2.resize(a, (w // f, h // f), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), sigma / f)
    return cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR)


def bloom(E, strength=1.0):
    g = (0.70 * gblur(E, 1.8) + 0.65 * gblur(E, 5.5) + 0.55 * gblur(E, 15) + 0.40 * gblur(E, 42))
    return 0.8 * E + strength * g


# ---------------------------------------------------------------- line art

def fit(img, size, focus=(0.5, 0.5)):
    """cover-fit an RGB array into size=(w, h), cropping around focus (normalised source coords)"""
    tw, th = size
    h, w = img.shape[:2]
    s = max(tw / w, th / h)
    nw, nh = int(round(w * s)), int(round(h * s))
    big = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    x0 = int(np.clip(focus[0] * nw - tw / 2, 0, nw - tw))
    y0 = int(np.clip(focus[1] * nh - th / 2, 0, nh - th))
    return big[y0:y0 + th, x0:x0 + tw]


def line_art(img, sigma=1.8, k=1.6, tau=0.99, eps=-0.004, phi=50.0, min_area=40, smooth=7, sketch=0.45, seed=1):
    """XDoG ink lines from an RGB uint8 array -> float32 in [0, 1] (1 = line)"""
    if smooth:
        img = cv2.bilateralFilter(img, smooth, 40, 6)
        img = cv2.bilateralFilter(img, smooth, 30, 6)
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    # local contrast so dark and bright regions both give lines
    g = cv2.createCLAHE(2.0, (8, 8)).apply((g * 255).astype(np.uint8)).astype(np.float32) / 255.0
    d = cv2.GaussianBlur(g, (0, 0), sigma) - tau * cv2.GaussianBlur(g, (0, 0), sigma * k)
    e = np.where(d >= eps, 1.0, 1.0 + np.tanh(phi * (d - eps)))
    L = np.clip(1.0 - e, 0, 1).astype(np.float32)
    # drop specks
    n, lab, st, _ = cv2.connectedComponentsWithStats((L > 0.25).astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= min_area
    L = L * keep[lab]
    if sketch:
        # a second, slightly displaced pass of the pen: the hand-drawn double line
        h, w = L.shape
        r = np.random.default_rng(seed)
        fx = cv2.resize(r.normal(0, 1, (h // 60 + 2, w // 60 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        fy = cv2.resize(r.normal(0, 1, (h // 60 + 2, w // 60 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        L2 = cv2.remap(L, xx + 2.2 * fx, yy + 2.2 * fy, cv2.INTER_LINEAR)
        L = np.maximum(L, sketch * L2)
    return L


def stroke_order(L, origin, spread=0.8):
    """per-pixel draw time in [0, 1]: each stroke grows from its end nearest `origin`,
    strokes near the origin start first. Off-line pixels get 2.0 (never drawn)."""
    m = L > 0.08
    n, lab = cv2.connectedComponents(m.astype(np.uint8), connectivity=8)
    ys, xs = np.nonzero(m)
    ox, oy = origin
    d = np.hypot(xs - ox, ys - oy)
    # seed of each stroke = its pixel closest to the origin
    order = np.lexsort((d, lab[ys, xs]))
    lo = lab[ys, xs][order]
    first = np.r_[True, lo[1:] != lo[:-1]]
    seeds = np.stack([ys[order][first], xs[order][first]], 1)
    delay = np.zeros(n, np.float32)
    delay[lo[first]] = d[order][first]
    cost = np.where(m, 1.0, np.inf)
    geo, _ = MCP_Geometric(cost).find_costs(seeds)
    t = np.full(L.shape, 2.0, np.float32)
    raw = geo[ys, xs] + spread * delay[lab[ys, xs]]
    # rank-normalise so ink appears at a steady rate
    t[ys, xs] = np.argsort(np.argsort(raw)).astype(np.float32) / max(1, len(raw) - 1)
    return t


def focus_mask(shape, center, radii, inner=1.0, outer=0.28):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - center[0]) / radii[0], (yy - center[1]) / radii[1])
    s = np.clip((r - 1.0) / 0.9, 0, 1)
    s = s * s * (3 - 2 * s)
    return (inner + (outer - inner) * s).astype(np.float32)


def edge_fade(shape, margin=0.12):
    h, w = shape
    fy = np.clip(np.minimum(np.arange(h), h - 1 - np.arange(h)) / (margin * h), 0, 1)
    fx = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / (margin * w), 0, 1)
    f = np.outer(fy, fx).astype(np.float32)
    return f * f * (3 - 2 * f)


# ---------------------------------------------------------------- embers

class Embers:
    def __init__(self, n=70, seed=3, box=(0, 0, W, H)):
        r = np.random.default_rng(seed)
        self.r, self.box = r, box
        x0, y0, x1, y1 = box
        self.p = np.stack([r.uniform(x0, x1, n), r.uniform(y0, y1, n)], 1)
        self.v = np.stack([r.normal(0, 6, n), -r.uniform(12, 45, n)], 1)
        self.size = r.uniform(1.2, 3.2, n)
        self.base = r.uniform(0.35, 1.1, n)
        self.ph = r.uniform(0, 6.28, n)
        self.fq = r.uniform(1.5, 5.0, n)

    def step(self, t, dt):
        x0, y0, x1, y1 = self.box
        sway = np.sin(t * 0.9 + self.ph) * 10
        self.p[:, 0] += (self.v[:, 0] + sway) * dt
        self.p[:, 1] += self.v[:, 1] * dt
        out = self.p[:, 1] < y0
        self.p[out, 1] = y1
        self.p[out, 0] = self.r.uniform(x0, x1, out.sum())

    def splat(self, E, t, gain=1.0):
        a = self.base * (0.55 + 0.45 * np.sin(t * self.fq + self.ph)) * gain
        for (x, y), s, v in zip(self.p, self.size, a):
            cv2.circle(E, (int(x * 4), int(y * 4)), int(s * 4), float(v), -1, cv2.LINE_AA, shift=2)


# ---------------------------------------------------------------- captions

class Captioner:
    """subtitles; words wrapped in *asterisks* get the accent colour.
    look="neon": gold with an ember glow · look="tinta": ink on paper, accent in red"""

    def __init__(self, font_path, size=64, weight=600, width=W - 160, look="neon"):
        self.font = ImageFont.truetype(font_path, size)
        try:
            self.font.set_variation_by_axes([weight])
        except Exception:
            pass
        self.width, self.cache, self.look = width, {}, look

    @staticmethod
    def _tokens(text):
        out, on = [], False
        for w in text.split():
            opens = w.startswith("*")
            closes = "*" in (w[1:] if opens else w)
            out.append((w.replace("*", ""), on or opens))
            on = (on or opens) and not closes
        return out

    def _wrap(self, toks):
        d = ImageDraw.Draw(Image.new("L", (8, 8)))
        tl = lambda ws: d.textlength(" ".join(w for w, _ in ws), font=self.font)  # noqa: E731
        lines, cur = [], []
        for tk in toks:
            if cur and tl(cur + [tk]) > self.width:
                lines.append(cur); cur = [tk]
            else:
                cur = cur + [tk]
        lines.append(cur)
        if len(lines) == 2:  # balance two-line captions instead of leaving one word alone
            best = min(range(1, len(toks)), key=lambda i: max(tl(toks[:i]), tl(toks[i:])))
            lines = [toks[:best], toks[best:]]
        return lines

    def layer(self, text):
        """RGB float layer + alpha for one caption, full frame width"""
        if text in self.cache:
            return self.cache[text]
        lines = self._wrap(self._tokens(text))
        lh = int(self.font.size * 1.18)
        size = (W, lh * len(lines) + 40)
        im, em, st = (Image.new("L", size, 0) for _ in range(3))
        d, de, ds = ImageDraw.Draw(im), ImageDraw.Draw(em), ImageDraw.Draw(st)
        sp = d.textlength(" ", font=self.font)
        for i, ln in enumerate(lines):
            tw = d.textlength(" ".join(w for w, _ in ln), font=self.font)
            x, y = (W - tw) / 2, 20 + i * lh
            for w, e in ln:
                ds.text((x, y), w, font=self.font, fill=255, stroke_width=6, stroke_fill=255)
                (de if e else d).text((x, y), w, font=self.font, fill=255)
                x += d.textlength(w, font=self.font) + sp
        fill = np.asarray(im, np.float32) / 255
        emph = np.asarray(em, np.float32) / 255
        stroke = np.asarray(st, np.float32) / 255
        both = np.maximum(fill, emph)
        if self.look == "tinta":
            ink = np.array([30, 26, 24], np.float32)
            red = np.array([190, 32, 28], np.float32)
            halo = np.array([241, 233, 214], np.float32)
            rgb = halo * (1 - both[..., None]) + ink * fill[..., None] + red * emph[..., None]
            alpha = np.clip(np.maximum(cv2.GaussianBlur(stroke, (0, 0), 2) * 0.8, both), 0, 1)
        else:
            glow = cv2.GaussianBlur(both, (0, 0), 9)
            gold = np.array([242, 196, 82], np.float32)
            hot = np.array([255, 240, 190], np.float32)
            ember = np.array([200, 95, 10], np.float32)
            rgb = fill[..., None] * gold + emph[..., None] * hot + (1 - both[..., None]) * glow[..., None] * ember * 0.9
            alpha = np.clip(np.maximum(stroke * 0.92, both), 0, 1)
        out = (rgb.astype(np.float32), alpha.astype(np.float32))
        self.cache[text] = out
        return out


# ---------------------------------------------------------------- shot

def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Shot:
    """one shot: line art (from a still, or drawn with ink.Ink) rendered frame by frame.

    spec keys: duration; image | art=(L, T); box=[x, y, w, h]; focus, focus_radius, dim, rack;
    draw_start, draw (image shots); zoom=(z0, z1), drift=(dx, dy); fade_in, fade_out;
    gain=[(t, g), ...] brightness keys; flash=[{t, amount, decay, shake}]; anim=f(t, E) for moving parts
    """

    def __init__(self, spec, base_dir="."):
        import os
        self.spec = spec
        self.dur = float(spec["duration"])
        box = spec.get("box", [0, 210, W, 1350])  # x, y, w, h of the picture inside the 9:16 frame
        self.box = box
        if "art" in spec:
            L, T = spec["art"]
        else:
            src = np.asarray(Image.open(os.path.join(base_dir, spec["image"])).convert("RGB"))
            crop = fit(src, (box[2], box[3]), spec.get("crop_focus", (0.5, 0.5)))
            L = line_art(crop, **spec.get("lines", {}))
            fx, fy = spec.get("focus", (0.5, 0.4))
            u = stroke_order(L, (fx * box[2], fy * box[3]), spread=spec.get("spread", 0.8))
            d0, dd = spec.get("draw_start", 0.15), spec.get("draw", 3.0)
            T = np.where(u > 1.5, 1e9, d0 + dd * u).astype(np.float32)
        self.L, self.T = L.astype(np.float32), T.astype(np.float32)
        self.fade = edge_fade(L.shape, spec.get("edge", 0.08))
        self.L_soft = cv2.GaussianBlur(self.L, (0, 0), 2.2)
        self.lines, self.center = self._focused(spec.get("focus"), spec.get("focus_radius", (0.42, 0.30)))
        rack = spec.get("rack")  # optional focus pull to a second subject
        if rack:
            self.lines_b, self.center_b = self._focused(rack["focus"], rack.get("focus_radius", (0.3, 0.25)))
        self.rng = np.random.default_rng(11)

    def _focused(self, focus, radius):
        x, y, w, h = self.box
        if focus is None:
            return self.L * self.fade, (x + w / 2, y + h / 2)
        cx, cy = focus[0] * w, focus[1] * h
        F = focus_mask(self.L.shape, (cx, cy), (radius[0] * w, radius[1] * h), outer=self.spec.get("dim", 0.28))
        k = (F - F.min()) / (np.ptp(F) + 1e-6)
        return (self.L * k + self.L_soft * (1 - k)) * F * self.fade, (x + cx, y + cy)

    def energy(self, t):
        """line energy in frame space at shot-local time t"""
        s = self.spec
        rel = t - self.T
        drawn = np.clip(rel / 0.07, 0, 1)
        tip = np.exp(-(rel / 0.05) ** 2) * (rel > -0.08)
        lines, (cx, cy) = self.lines, self.center
        rack = s.get("rack")
        if rack:
            r = ease((t - rack["at"]) / rack.get("dur", 0.9))
            lines = self.lines * (1 - r) + self.lines_b * r
            cx = cx + (self.center_b[0] - cx) * r
            cy = cy + (self.center_b[1] - cy) * r
        E_img = lines * drawn + 1.5 * (lines > 0.05) * tip
        R_img = np.zeros_like(E_img)
        for ly in s.get("layers", []):  # separately timed / faded drawings (e.g. things that vanish)
            Lk, Tk = ly["art"]
            ks = np.array(ly.get("weight", [(0, 1)]), np.float32)
            wk = float(np.interp(t, ks[:, 0], ks[:, 1]))
            if wk > 0.003:
                rk = t - Tk
                add = wk * (Lk * np.clip(rk / 0.07, 0, 1) + 1.5 * (Lk > 0.05) * np.exp(-(rk / 0.05) ** 2) * (rk > -0.08)) * self.fade
                if ly.get("color") == "red":
                    R_img = R_img + add
                else:
                    E_img = E_img + add
        if s.get("anim"):
            E_img = s["anim"](t, E_img)
        if s.get("anim_red"):
            R_img = s["anim_red"](t, R_img)
        g = 1.0
        fin, fout = s.get("fade_in", 0.0), s.get("fade_out", 0.35)
        if fin: g *= ease(t / fin)
        if fout: g *= ease((self.dur - t) / fout)
        if s.get("gain"):
            ks = np.array(s["gain"], np.float32)
            g *= float(np.interp(t, ks[:, 0], ks[:, 1]))
        x, y, w, h = self.box
        # camera: slow push towards the focus, plus shake from flashes
        z0, z1 = s.get("zoom", (1.0, 1.07))
        z = z0 + (z1 - z0) * ease(t / self.dur)
        dx = s.get("drift", (0, -18))
        sx = sy = 0.0
        boost, amount = 1.0, 0.0
        for f in s.get("flash", []):
            if t >= f["t"]:
                k = np.exp(-(t - f["t"]) / f.get("decay", 0.5))
                boost += f.get("boost", 1.5) * k
                amount += f.get("amount", 0.35) * k
                sh = f.get("shake", 0) * k
                sx += self.rng.normal(0, sh); sy += self.rng.normal(0, sh)
        M = np.float32([[z, 0, (1 - z) * cx + dx[0] * t / self.dur + sx],
                        [0, z, (1 - z) * cy + dx[1] * t / self.dur + sy]])
        out = []
        for img in (E_img, R_img):
            E = np.zeros((H, W), np.float32)
            if img.any():
                E[y:y + h, x:x + w] = img * g * boost
                E = cv2.warpAffine(E, M, (W, H), flags=cv2.INTER_LINEAR)
            out.append(E)
        return out[0], out[1], amount


def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / (W * 0.75), (yy - H * 0.45) / (H * 0.62))
    return np.clip(1.15 - 0.55 * r * r, 0.25, 1).astype(np.float32)
