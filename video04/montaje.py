"""Montaje final: une los bloques que dejó render.py, mezcla el sonido y saca las dos versiones.

python montaje.py            → GamiAula_YT04_La_Tercera_Ola.mp4 (limpio), _con_subtitulos.mp4 y .srt
La versión con subtítulos lleva además el tiempo de cada bloque en el .srt y en el PDF de locución (tools/locucion.py).
"""
import os
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

import audio
import motor2d as m
import tiempos

PLANOS = Path(os.environ.get("SALIDA04", "/tmp/render04b"))
SALIDA = Path(os.environ.get("ENTREGA04", "/mnt/project-files/video04"))
TMP = Path("/tmp/montaje04")
NOMBRE = "GamiAula_YT04_La_Tercera_Ola"


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)


def srt(ps, ruta):
    f = lambda s: f"{int(s // 3600):02d}:{int(s // 60 % 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}"
    out, n = [], 1
    for p in ps:
        for a, z, t in p["subs"]:
            out.append(f"{n}\n{f(p['inicio'] + a)} --> {f(p['inicio'] + z + .1)}\n{t}\n")
            n += 1
    Path(ruta).write_text("\n".join(out), encoding="utf-8")


def pista_subs(ps):
    """Subtítulos en caja negra, como lista de imágenes con duración para superponer de una vez."""
    vacio = TMP / "vacio.png"
    Image.new("RGBA", (m.W, 200)).save(vacio)
    lista, t = [], 0.0
    for p in ps:
        for k, (a, z, txt) in enumerate(p["subs"]):
            a, z = p["inicio"] + a, p["inicio"] + z + .1
            c = m.subtitulo(txt, 0, 9)
            im = np.zeros((200, m.W, 4), np.uint8)
            x0, y0, x1, y1 = c.b
            im[y0 - 880:y1 - 880, x0:x1] = np.dstack([c.c[..., ::-1], c.al * 255])
            r = TMP / f"{p['b']['id']}_{k}.png"
            Image.fromarray(im).save(r)
            lista += [(vacio, a - t), (r, z - a)]
            t = z
    lista.append((vacio, ps[-1]["inicio"] + ps[-1]["dur"] - t))
    r = TMP / "subs.txt"
    r.write_text("".join(f"file '{f}'\nduration {d:.4f}\n" for f, d in lista) + f"file '{vacio}'\n")
    return r


if __name__ == "__main__":
    TMP.mkdir(exist_ok=True)
    SALIDA.mkdir(parents=True, exist_ok=True)
    ps = tiempos.plan()
    x, v = audio.mezclar(ps)
    audio.guardar(x + v, TMP / "mezcla.wav")
    (TMP / "planos.txt").write_text("".join(f"file '{PLANOS / (p['b']['id'] + '.mp4')}'\n" for p in ps))
    video = ["-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    lufs = -14 if v.any() else -21           # sin voz queda más bajo, para grabar encima
    ff("-i", TMP / "mezcla.wav", "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=14", "-ar", 48000, "-c:a", "aac", "-b:a", "192k", TMP / "mezcla.m4a")
    ff("-f", "concat", "-safe", 0, "-i", TMP / "planos.txt", "-f", "concat", "-safe", 0, "-i", pista_subs(ps), "-i", TMP / "mezcla.m4a", "-filter_complex", "[0:v]split[a][b];[b][1:v]overlay=0:880:eof_action=pass[s]",
       "-map", "[a]", "-map", "2:a", "-c:a", "copy", *video, "-crf", 21, "-maxrate", "6M", "-bufsize", "12M", "-r", 24, TMP / f"{NOMBRE}.mp4",
       "-map", "[s]", "-map", "2:a", "-c:a", "copy", *video, "-crf", 23, "-maxrate", "4M", "-bufsize", "8M", "-r", 24, TMP / f"{NOMBRE}_con_subtitulos.mp4")
    srt(ps, SALIDA / f"{NOMBRE}.srt")
    for n in (NOMBRE, NOMBRE + "_con_subtitulos"):
        subprocess.run(["cp", str(TMP / f"{n}.mp4"), str(SALIDA / f"{n}.mp4")], check=True)
        print(n, (SALIDA / f"{n}.mp4").stat().st_size // 2 ** 20, "MB")
