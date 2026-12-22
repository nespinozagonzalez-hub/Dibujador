"""PDF para grabar la voz del video 4: texto por bloque, con el cuadro que se ve en pantalla.

Uso: python tools/locucion.py   (los cuadros salen de los planos ya renderizados)
"""
import base64
import html
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import tiempos  # noqa: E402
from guion import TITULO  # noqa: E402

PLANOS = Path(os.environ.get("SALIDA04", "/tmp/render04b"))
NOMBRE = "GamiAula_YT04_Guion_Locucion"
F = RAIZ / "fonts"

CSS = f"""
@font-face {{ font-family: Barlow; src: url('file://{F}/BarlowCondensed-Bold.ttf'); font-weight: 700; }}
@font-face {{ font-family: Barlow; src: url('file://{F}/BarlowCondensed-SemiBold.ttf'); font-weight: 600; }}
@font-face {{ font-family: DMSans; src: url('file://{F}/DMSans.ttf'); font-weight: 100 1000; }}
@font-face {{ font-family: DMMono; src: url('file://{F}/DMMono-Medium.ttf'); }}
@page {{ size: A4; margin: 15mm 16mm; }} @page :first {{ margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: DMSans; color: #1b2226; font-size: 13px; line-height: 1.5; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
h1, h2, h3 {{ font-family: Barlow; margin: 0; }}
.portada {{ height: 296mm; background: #12333A; color: #F2E8D2; padding: 22mm 20mm; display: flex; flex-direction: column; justify-content: space-between; break-after: page; }}
.portada img {{ width: 100%; border-radius: 6px; }} .portada h1 {{ font-size: 70px; line-height: .95; margin: 14px 0 10px; }} .portada p {{ font-size: 15px; max-width: 520px; margin: 0; }}
.m {{ font-family: DMMono; font-size: 11px; letter-spacing: 1.4px; text-transform: uppercase; }}
h2 {{ font-size: 32px; margin-bottom: 8px; }} h3 {{ font-size: 19px; margin: 16px 0 4px; }}
ul {{ margin: 4px 0 0 18px; padding: 0; }} li {{ margin-bottom: 3px; }}
table {{ width: 100%; border-collapse: collapse; }} td {{ border-bottom: 1px solid #dcd8cc; padding: 6px 8px 6px 0; vertical-align: top; }}
.guion {{ break-before: page; }}
.cap {{ font-family: Barlow; font-weight: 700; font-size: 25px; margin: 18px 0 8px; break-after: avoid; }}
.b {{ display: grid; grid-template-columns: 172px 1fr; gap: 16px; padding: 11px 0; border-top: 1px solid #dcd8cc; break-inside: avoid; }}
.b img {{ width: 172px; border-radius: 4px; display: block; }}
.id {{ font-family: Barlow; font-weight: 700; font-size: 20px; margin-right: 8px; }} .v {{ color: #0f6d6a; }} .v.NORA {{ color: #A3471F; }} .t {{ color: #6d7577; float: right; }}
.x {{ font-size: 17px; line-height: 1.6; margin: 3px 0 4px; }} .x b {{ color: #A3271B; }} .p {{ color: #0f8a84; font-weight: 700; }}
.d {{ color: #60696b; font-size: 11.5px; line-height: 1.4; }}
"""

PRONUNCIACION = [
    ("Palo Alto", "Pálo Álto, tal como se lee"),
    ("Ron Jones", "ron yóuns"),
    ("Los Rompeolas", "en el original, «The Breakers»; en el video va solo en español"),
    ("GamiAula", "gami-áula"),
]


def foto(id, f=.5, ancho=520):
    v = PLANOS / f"{id}.mp4"
    if not v.exists():
        return ""
    D = next(p["dur"] for p in tiempos.plan() if p["b"]["id"] == id)
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{D * f:.2f}", "-i", str(v), "-frames:v", "1", "-vf", f"scale={ancho}:-2", "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", "3", "-"], capture_output=True, check=True)
    return f'<img src="data:image/jpeg;base64,{base64.b64encode(r.stdout).decode()}">'


def texto(t):
    t = re.sub(r"\*(.+?)\*", r"<b>\1</b>", html.escape(t))
    return t.replace(" // ", ' <span class="p">//</span> ').replace(" / ", ' <span class="p">/</span> ')


def construir():
    plan = tiempos.plan(guia=True)
    voz = [p for p in plan if p["b"]["voz"]]
    nn = sum(p["b"]["voz"] == "NORA" for p in voz)
    h = [f"""<div class="portada"><div class="m">GamiAula · YouTube 04 · Guion de locución</div>
<div>{foto("A06", .8, 1100)}<h1>La Tercera Ola</h1><p>{html.escape(TITULO)}. {len(voz)} bloques para grabar: {len(voz) - nn} del narrador y {nn} de Nora. Duración estimada, {tiempos.tc(plan[-1]["inicio"] + plan[-1]["dur"])[:4]} minutos.</p></div>
<div class="m">Un archivo por bloque: A01.wav, A02.wav, A03.wav…</div></div>
<h2>Antes de grabar</h2>
<h3>Los archivos</h3><ul><li>Un archivo por bloque, con el nombre exacto del código: <b>A01.wav</b>, <b>A02.wav</b>. También sirven MP3 o M4A del celular.</li>
<li>Sin música ni efectos. Deja un poco de silencio al principio y al final.</li>
<li>Graba mirando la versión con subtítulos si te ayuda, pero no hay que calzar los tiempos: el montaje estira o acorta cada plano según tu voz.</li>
<li>Si prefieres grabar todo de corrido, también sirve: di el código antes de cada bloque.</li></ul>
<h3>Las marcas</h3><ul><li><span class="p" style="color:#0f8a84">/</span> pausa corta. <span class="p" style="color:#0f8a84">//</span> pausa larga, para que la idea quede dando vueltas.</li><li><b style="color:#A3271B">Palabra en rojo</b>: el énfasis. Baja el tono en vez de subir el volumen.</li></ul>
<h3>Las voces</h3><table><tr><td><b>NARRADOR</b></td><td>Cercano y tranquilo, como quien cuenta algo que todavía le incomoda. Sin tono de misterio. Las frases cortas pesan más si vienen después de un silencio.</td></tr>
<tr><td><b>NORA</b></td><td>16 años, personaje ficticio. Habla poco y casi en voz baja. No llora ni se justifica. «Nadie me obligó» (H06) es la frase más importante del video: conviene grabarla al final. Idealmente la graba otra persona.</td></tr></table>
<h3>Pronunciación</h3><table>{"".join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in PRONUNCIACION)}</table>
<h3>Cuidado con estas frases</h3><ul><li><b>«Según Jones»</b> (E04, G04) no se puede sacar: esos datos vienen solo de su relato y los exalumnos los discuten.</li>
<li><b>H01</b> va con calma. Es el momento en que el video dice qué no se sabe.</li></ul>
<div class="guion"><h2>Guion</h2>"""]
    cap = None
    for p in plan:
        b = p["b"]
        if b["escena"] != cap:
            cap = b["escena"]
            h.append(f'<div class="cap">{html.escape(cap)}</div>')
        v = f'<span class="m v {b["voz"]}">{b["voz"]}</span>' if b["voz"] else '<span class="m">Sin voz</span>'
        x = f'<div class="x">{texto(b["texto"])}</div>' if b["voz"] else ""
        h.append(f'<div class="b"><div>{foto(b["id"])}</div><div><span class="m t">{tiempos.tc(p["inicio"])[:-2]} · {p["dur"]:.0f} s</span><span class="id">{b["id"]}</span>{v}{x}<div class="d">{html.escape(b["plano"])}</div></div></div>')
    h.append("</div>")
    tmp = Path("/tmp") / f"{NOMBRE}.html"
    tmp.write_text(f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>La Tercera Ola · Guion de locución</title><style>{CSS}</style></head><body>{"".join(h)}</body></html>', encoding="utf-8")
    subprocess.run(["node", str(RAIZ / "tools/html_a_pdf.js"), str(tmp), str(RAIZ / "docs" / f"{NOMBRE}.pdf")], check=True)


if __name__ == "__main__":
    construir()
