"""tinta — the «¿Y si…?» look: black ink on squared school paper, the alternative in red pen.

What happened is drawn in ink; what could have happened is drawn over it in red,
like a teacher correcting history.
"""
import numpy as np
import cv2

from neon import W, H

PAPER = np.array([238, 229, 208], np.float32)
INK = np.array([28, 24, 22], np.float32)
RED = np.array([192, 34, 28], np.float32)


def paper(seed=0, grid=54):
    r = np.random.default_rng(seed)
    p = np.ones((H, W, 3), np.float32) * PAPER

    def noise(cell, amp):
        g = r.normal(0, 1, (H // cell + 2, W // cell + 2)).astype(np.float32)
        return cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC) * amp

    p += (noise(160, 5.0) + noise(40, 2.2) + noise(8, 1.2))[..., None] * np.array([1.0, 0.95, 0.8], np.float32)
    # squared exercise-book grid, very faint
    g = np.zeros((H, W), np.float32)
    g[:, (np.arange(W) % grid) == grid // 2] = 1
    g[(np.arange(H) % grid) == grid // 2, :] = 1
    g = cv2.GaussianBlur(g, (0, 0), 0.7)
    p = p * (1 - 0.10 * g[..., None]) + 0.10 * g[..., None] * np.array([110, 140, 185], np.float32)
    # a few paper fibres
    f = np.zeros((H, W), np.float32)
    for _ in range(260):
        x, y = r.uniform(0, W), r.uniform(0, H)
        a = r.uniform(0, np.pi)
        L = r.uniform(6, 22)
        cv2.line(f, (int(x), int(y)), (int(x + L * np.cos(a)), int(y + L * np.sin(a))), 1.0, 1, cv2.LINE_AA)
    p -= 10 * f[..., None]
    # aged edges
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((xx - W / 2) / (W * 0.62), (yy - H / 2) / (H * 0.6))
    v = np.clip(1.0 - 0.16 * d ** 2.2, 0.72, 1.0)
    p *= v[..., None] * np.array([1.0, 0.985, 0.95], np.float32) + (1 - v[..., None]) * 0
    return np.clip(p, 0, 255)


def composite(Eb, Er, flash, base, rng):
    """ink (black) and red pen over the paper"""
    K = np.clip(Eb, 0, 1)
    K = np.maximum(K, cv2.GaussianBlur(K, (0, 0), 1.1) * 0.55)       # ink feathering into the paper
    rgb = base * (1 - 0.92 * K[..., None]) + INK * (0.92 * K[..., None])
    if Er.any():
        R = np.clip(Er, 0, 1)
        R = np.maximum(R, cv2.GaussianBlur(R, (0, 0), 1.3) * 0.5)
        rgb = rgb * (1 - 0.95 * R[..., None] * (1 - RED / 255))       # marker: multiplies, stays under black
    if flash > 1e-3:
        f = min(1.0, flash * 2.6)
        rgb = rgb * (1 - 0.55 * f * (1 - RED / 255))                    # a red wash for impacts
    rgb += rng.normal(0, 2.0, (H, W, 1)).astype(np.float32)
    return rgb
