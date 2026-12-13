"""sheets — paint sprites with the drawing styles themselves.

Each style class in ../lib paints on an opaque canvas. A *sheet* subclass starts that canvas black and keeps an
alpha channel beside it. For styles whose `fill` is an "over" blend (img += (colour - img) * k) a black start
means the canvas holds premultiplied colour, so alpha can be carried along exactly and the result un-premultiplied
into an RGBA sprite with the style's own shapes, layer shadows and textures.
"""
import numpy as np
from PIL import Image

import engine  # noqa: F401  (puts ../lib on sys.path)
from flatvector import FlatVector


class FVSheet(FlatVector):
    """a transparent flat-vector artboard: every fill() also lays alpha"""
    def __init__(self, w, h, seed=0, light=(-0.7, -0.7)):
        super().__init__(w, h, seed, light)
        self.alpha = np.zeros((h, w), np.float32)

    def backdrop(self, colour):
        raise RuntimeError('a sheet has no backdrop')

    def fill(self, m, colour, alpha=1.0, lift=0, texture=1.0, shadow=0.36):
        if m is None: return m
        super().fill(m, colour, alpha, lift, texture, shadow)
        sl = self._slices(m)
        if sl is not None:
            (cy, cx), (my, mx) = sl
            k = m.a[my, mx] * alpha
            self.alpha[cy, cx] = self.alpha[cy, cx] * (1 - k) + k
        return m

    def rgba(self):
        a = np.clip(self.alpha, 0, 1)
        img = self.img * (1 + 0.011 * self._grain)[..., None]
        rgb = np.clip(img / np.maximum(a, 1e-4)[..., None], 0, 1)
        return Image.fromarray(np.dstack([rgb * 255, a * 255]).astype(np.uint8), 'RGBA')


def cutout(img, mask, grow=0.0):
    """cut an RGBA sprite out of a style canvas: img (PIL RGB or float HxWx3 0..1), mask (HxW 0..1).
    The canvas paper inside the mask comes along, so paint on paper of the same colour as the background."""
    arr = np.asarray(img, np.float32) / 255 if isinstance(img, Image.Image) else np.asarray(img, np.float32)
    m = np.clip(mask, 0, 1).astype(np.float32)
    if grow:
        from core import blur
        m = np.maximum(m, np.clip(blur(m, grow) * 2.0 - 0.6, 0, 1))      # a hair of the paper margin too
    out = np.dstack([np.clip(arr, 0, 1) * 255, m * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')
