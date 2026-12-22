"""Render del video 4.

python render.py hoja [IDs]     dos cuadros por corte en una lámina (para revisar)
python render.py todo [IDs]     un MP4 mudo y limpio por bloque, en paralelo → SALIDA04
"""
import os
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

import escenas
import motor2d as m
import tiempos

SALIDA = Path(os.environ.get("SALIDA04", "/tmp/render04b"))


def cortes(p):
    return getattr(escenas, p["b"]["id"])(p["dur"], [a for a, _, _ in p["subs"]])


def cuadro(cs, t, n):
    t0, e = [c for c in cs if t >= c[0] - 1e-6][-1]
    x = m.acabado(e.cuadro(t - t0), n, e.vin, e.brillo)
    for c in e.textos:
        c.pinta(x, t - t0)
    return cv2.convertScaleAbs(np.clip(x, 0, 255))


def hoja(p):
    cs = cortes(p)
    fin = [c[0] for c in cs[1:]] + [p["dur"]]
    out = []
    for (a, _), z in zip(cs, fin):
        for f in (.25, .8):
            t = a + (z - a) * f
            q = cv2.resize(cuadro(cs, t, int(t * 24)), (640, 360), interpolation=cv2.INTER_AREA)
            cv2.putText(q, f"{p['b']['id']} {t:.1f}", (8, 350), 0, .6, (255, 255, 255), 2)
            out.append(q)
    return out


def bloque(p):
    t0 = time.time()
    ruta = SALIDA / f"{p['b']['id']}.mp4"
    n = int(round(p["dur"] * m.FPS))
    cs = cortes(p)
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{m.W}x{m.H}", "-r", str(m.FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-threads", "1", "-crf", "14",
                           "-pix_fmt", "yuv420p", str(ruta.with_suffix(".tmp.mp4"))], stdin=subprocess.PIPE)
    for k in range(n):
        pr.stdin.write(cuadro(cs, k / m.FPS, k).tobytes())
    pr.stdin.close()
    if pr.wait():
        raise RuntimeError(p["b"]["id"])
    ruta.with_suffix(".tmp.mp4").rename(ruta)
    return p["b"]["id"], n, time.time() - t0


if __name__ == "__main__":
    modo, ids = sys.argv[1], sys.argv[2:]
    ps = [p for p in tiempos.plan() if not ids or p["b"]["id"] in ids or p["b"]["id"][0] in ids]
    SALIDA.mkdir(parents=True, exist_ok=True)
    with Pool(4) as pool:
        if modo == "hoja":
            qs = [q for r in pool.imap(hoja, ps, 1) for q in r]
            for k in range(0, len(qs), 21):
                s = qs[k:k + 21]
                s += [np.zeros_like(s[0])] * (-len(s) % 3)
                cv2.imwrite(str(SALIDA / f"hoja_{''.join(ids) or 'todo'}_{k // 21}.jpg"), np.vstack([np.hstack(s[i:i + 3]) for i in range(0, len(s), 3)]))
            print(len(qs))
        else:
            for r in pool.imap_unordered(bloque, sorted(ps, key=lambda p: -p["dur"]), 1):
                print("%s %d cuadros %.0f s" % r, flush=True)
