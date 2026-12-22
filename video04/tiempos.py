"""Duraciones de cada bloque y reparto de subtítulos.

Si existe voz/<ID>.wav (la locución grabada de ese bloque), la duración del bloque
sale del audio real. Si no, se estima con una velocidad de lectura pausada.
Todas las duraciones se cuantizan a la cadencia de animación (12 cuadros/s, "a dos")
para que video y audio queden exactamente sincronizados.
"""
import re
import wave
from pathlib import Path

from guion import BLOQUES

RAIZ = Path(__file__).resolve().parent
VOZ = RAIZ / "voz"

FPS_ANIM = 8             # las duraciones calzan con 8, 12 y 24 cuadros por segundo
PALABRAS_POR_SEG = {"NARRADOR": 2.35, "NORA": 2.2}
PAUSA_CORTA = 0.35
PAUSA_LARGA = 0.8
PRE_DEF = 0.35
POST_DEF = 0.6


def texto_limpio(t: str) -> str:
    t = t.replace("//", " ").replace(" / ", " ").replace("*", "")
    return re.sub(r"\s+", " ", t).strip()


def frases(t: str):
    """Divide la locución en frases (por pausas) y marca la pausa que sigue a cada una."""
    out = []
    for parte in re.split(r"(\s//\s|\s/\s)", " " + t + " "):
        if parte.strip() == "//":
            if out:
                out[-1][1] = PAUSA_LARGA
        elif parte.strip() == "/":
            if out:
                out[-1][1] = PAUSA_CORTA
        elif parte.strip():
            out.append([parte.replace("*", "").strip(), 0.0])
    return out


def dur_wav(p: Path) -> float:
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def q(x: float) -> float:
    return max(1, round(x * 4)) / 4


def duracion_habla(b, guia=False) -> float:
    if not b.get("voz"):
        return 0.0
    wav = VOZ / f"{b['id']}.wav"
    if wav.exists() and not guia:
        return dur_wav(wav)
    fr = frases(b["texto"])
    palabras = sum(len(f.split()) for f, _ in fr)
    pausas = sum(p for _, p in fr[:-1])
    return palabras / PALABRAS_POR_SEG[b["voz"]] + pausas


def tiene_voz(b) -> bool:
    return bool(b.get("voz")) and (VOZ / f"{b['id']}.wav").exists()


def plan(bloques=None, guia=False):
    """guia=True ignora la voz grabada (son los tiempos con que se animó cada plano). Lista de bloques con inicio, duración, ventana de habla y subtítulos."""
    bloques = bloques or BLOQUES
    t = 0.0
    out = []
    for b in bloques:
        if b.get("voz"):
            pre = b.get("pre", PRE_DEF)
            habla = duracion_habla(b, guia)
            dur = q(pre + habla + b.get("post", POST_DEF))
            base = q(pre + duracion_habla(b, True) + b.get("post", POST_DEF))
        else:
            pre, habla, dur = 0.0, 0.0, q(b["dur"])
            base = dur
        subs = []
        if b.get("voz"):
            fr = frases(b["texto"])
            fijo = sum(p for _, p in fr[:-1])
            peso_total = sum(len(f) + 8 for f, _ in fr) or 1
            hablado = max(0.5, habla - fijo)
            tt = pre
            for i, (f, p) in enumerate(fr):
                d = hablado * (len(f) + 8) / peso_total
                subs.append((tt, tt + d, f))
                tt += d + (p if i < len(fr) - 1 else 0)
        out.append(dict(b=b, inicio=t, dur=dur, guia=base, pre=pre, habla=habla, subs=subs,
                        n=int(round(dur * b["fps"])), voz_real=tiene_voz(b)))
        t += dur
    return out


def tc(s: float) -> str:
    m, s = divmod(s, 60)
    return f"{int(m)}:{s:04.1f}"


if __name__ == "__main__":
    total = 0
    for p in plan():
        print(f"{p['b']['id']}  {tc(p['inicio'])}  {p['dur']:5.1f}s  {p['b']['escena']}")
        total = p["inicio"] + p["dur"]
    print("TOTAL", tc(total))
