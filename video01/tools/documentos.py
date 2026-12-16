"""Genera los PDF del Video 1 desde guion.py:
  docs/GamiAula_YT01_Guion_Locucion.pdf     (para grabar la voz)
  docs/GamiAula_YT01_Direccion_Edicion.pdf  (toma por toma, con fotogramas)

Uso: python tools/documentos.py   (requiere haber corrido antes: python render.py fichas)
"""
import html
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import tiempos  # noqa: E402
from guion import BLOQUES, SHORTS, TITULO, CANAL, PRONUNCIACION, VERIFICACION  # noqa: E402
import render  # noqa: E402

DOCS = RAIZ / "docs"
FICHAS = RAIZ / "salida" / "fichas"
FUENTES = RAIZ / "fonts"

CSS_BASE = f"""
@font-face {{ font-family: Barlow; src: url('file://{FUENTES}/BarlowCondensed-Bold.ttf'); font-weight: 700; }}
@font-face {{ font-family: Barlow; src: url('file://{FUENTES}/BarlowCondensed-SemiBold.ttf'); font-weight: 600; }}
@font-face {{ font-family: DMSans; src: url('file://{FUENTES}/DMSans.ttf'); font-weight: 100 1000; }}
@font-face {{ font-family: DMMono; src: url('file://{FUENTES}/DMMono-Regular.ttf'); font-weight: 400; }}
@font-face {{ font-family: DMMono; src: url('file://{FUENTES}/DMMono-Medium.ttf'); font-weight: 500; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: DMSans, sans-serif; color: #1c1c1f; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
h1, h2, h3 {{ font-family: Barlow; font-weight: 700; margin: 0; letter-spacing: .2px; }}
.mono {{ font-family: DMMono; letter-spacing: 1.5px; text-transform: uppercase; }}
.portada {{ background: #0F1116; color: #E8DFC8; padding: 56px 64px; display: flex; flex-direction: column;
  justify-content: space-between; page-break-after: always; }}
.portada .kick {{ color: #D9B66A; font-size: 13px; }}
.portada h1 {{ font-size: 76px; line-height: .95; max-width: 820px; }}
.portada .meta {{ color: #D9B66A; font-size: 13px; }}
.portada p {{ color: #c9c1ad; font-size: 15px; max-width: 640px; line-height: 1.5; }}
.seccion {{ page-break-before: always; }}
h2 {{ font-size: 34px; color: #0F1116; border-bottom: 3px solid #D9B66A; padding-bottom: 6px; margin-bottom: 14px; }}
h3 {{ font-size: 21px; color: #0F1116; margin: 16px 0 6px; }}
.kick2 {{ color: #9a7b3a; font-size: 11px; }}
table {{ width: 100%; border-collapse: collapse; }}
th {{ background: #0F1116; color: #E8DFC8; font-family: DMMono; font-weight: 500; font-size: 10px; letter-spacing: 1px;
  text-transform: uppercase; text-align: left; padding: 6px 8px; }}
td {{ border-bottom: 1px solid #e4e0d6; padding: 6px 8px; vertical-align: top; font-size: 12px; line-height: 1.4; }}
tr:nth-child(even) td {{ background: #f8f6f0; }}
.nota {{ background: #fbf4e2; border-left: 4px solid #D9B66A; padding: 9px 13px; font-size: 12.5px; line-height: 1.5; margin: 10px 0; }}
.rojo {{ color: #9c2b2b; }}
"""


def tc(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


def esc(t):
    return html.escape(t)


# ================================================================ guion de locución

def texto_locucion(t):
    t = esc(t)
    t = re.sub(r"\*(.+?)\*", r"<b>\1</b>", t)
    t = t.replace(" // ", ' <span class="pl">//</span> ').replace(" / ", ' <span class="pc">/</span> ')
    return t


def guion_locucion():
    plan = tiempos.plan()
    css = CSS_BASE + """
@page { size: A4; margin: 16mm 17mm 16mm 17mm; }
@page :first { margin: 0; }
.portada { height: 297mm; }
.bloque { border: 1px solid #e2ddd0; border-radius: 8px; padding: 12px 16px 14px; margin-bottom: 12px; page-break-inside: avoid; }
.cab { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px; }
.id { font-family: Barlow; font-weight: 700; font-size: 22px; color: #0F1116; }
.voz { font-family: DMMono; font-size: 11px; letter-spacing: 1.5px; padding: 3px 8px; border-radius: 4px; background: #0F1116; color: #E8DFC8; }
.voz.MARTA { background: #6B5A3A; } .voz.JAVIER { background: #5E7A62; }
.dur { font-family: DMMono; font-size: 11px; color: #8a7e66; }
.esc { font-family: DMMono; font-size: 10px; color: #9a7b3a; letter-spacing: 1px; text-transform: uppercase; }
.txt { font-size: 17.5px; line-height: 1.75; color: #141416; }
.txt b { color: #7A1F1F; }
.pc { color: #D9B66A; font-weight: 700; } .pl { color: #b8862f; font-weight: 800; }
.dir { font-size: 11.5px; color: #6b6558; margin-top: 6px; font-style: italic; }
.sinvoz { color: #8a8270; font-size: 13px; font-style: italic; }
ul { margin: 6px 0 0 18px; padding: 0; font-size: 13px; line-height: 1.55; }
"""
    tono = {
        "NARRADOR": "Grave, cercano, sin dramatizar. Como quien cuenta algo serio a un amigo de noche. Ritmo pausado.",
        "MARTA": "Docente de unos 40 años. Cansada, honesta, un poco avergonzada. Más baja y lenta que el narrador.",
        "JAVIER": "Docente de unos 50 años. Contenido, con rabia apagada. Frases cortas, sin levantar la voz.",
    }
    h = [f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="portada">
  <div class="kick mono">{CANAL} / YouTube 01 · Guion de locución</div>
  <div><h1>{esc(TITULO)}</h1>
  <p>Texto completo para grabar la voz. {len([b for b in BLOQUES if b.get('voz')])} bloques · narrador y dos personajes ·
  duración total estimada {tc(plan[-1]['inicio'] + plan[-1]['dur'])}.</p></div>
  <div class="meta mono">Grabar cada bloque como un archivo separado: B01.wav, B02.wav…</div>
</div>
<div>
<h2>Cómo grabar</h2>
<h3>Archivos</h3>
<ul>
<li>Un archivo por bloque, con el nombre exacto del bloque: <b>B01.wav</b>, <b>B02.wav</b>… (los bloques sin voz no se graban).</li>
<li>WAV 48 kHz, 24 bits, mono. Sin música ni efectos, sin procesar (sin compresor ni reverberación).</li>
<li>Dejar ~0,3 s de silencio al inicio y al final de cada archivo. El montaje ajusta los tiempos solo.</li>
<li>Grabar además 10 s de silencio de sala (<b>room_tone.wav</b>).</li>
<li>Si una toma sale mejor que otra, entregar solo la buena. Si hay dudas, entregar B05_a.wav y B05_b.wav.</li>
</ul>
<h3>Marcas en el texto</h3>
<ul>
<li><span class="pc">/</span> pausa corta, como una coma larga (~0,3 s).</li>
<li><span class="pl">//</span> pausa larga, para que la idea respire (~0,8 s).</li>
<li><b class="rojo">Palabra en rojo</b>: énfasis. Bajar el tono, no subir el volumen.</li>
</ul>
<h3>Voces y tono</h3>
<table><tr><th>Voz</th><th>Tono</th></tr>
{''.join(f'<tr><td><b>{v}</b></td><td>{tono[v]}</td></tr>' for v in tono)}
</table>
<div class="nota">Una sola persona puede hacer las tres voces cambiando el registro. Si hay voces distintas para Marta y Javier, mejor:
el video aclara en pantalla que son personajes ficticios.</div>
<h3>Pronunciación</h3>
<table><tr><th>Palabra</th><th>Cómo decirla</th></tr>
{''.join(f'<tr><td><b>{esc(a)}</b></td><td>{esc(b)}</td></tr>' for a, b in PRONUNCIACION)}
</table>
<div class="nota">Velocidad de referencia: unas 140 palabras por minuto para el narrador. Es un tema oscuro: mejor lento que apurado.
Los tiempos de cada bloque son orientativos; no hay que calzarlos con cronómetro.</div>
</div>
<div class="seccion"><h2>Guion</h2>"""]
    escena = None
    for p in plan:
        b = p["b"]
        if b["escena"] != escena:
            escena = b["escena"]
            h.append(f'<div class="esc" style="margin:14px 0 6px">{esc(escena)}</div>')
        if not b.get("voz"):
            h.append(f'<div class="bloque"><div class="cab"><span class="id">{b["id"]}</span>'
                     f'<span class="dur">{tc(p["inicio"])}</span></div>'
                     f'<div class="sinvoz">Sin voz · {esc(b["edicion"])}</div></div>')
            continue
        h.append(f"""<div class="bloque"><div class="cab"><span><span class="id">{b['id']}</span>
&nbsp;<span class="voz {b['voz']}">{b['voz']}</span></span>
<span class="dur">{tc(p['inicio'])} · ~{p['habla']:.0f} s</span></div>
<div class="txt">{texto_locucion(b['texto'])}</div>
<div class="dir">En pantalla: {esc(b['edicion'])}</div></div>""")
    h.append("</div></body></html>")
    return "".join(h)


# ================================================================ dirección de edición

NOMBRES_SFX = dict(zumbido="zumbido de tubo fluorescente", tubo="clic de tubo", papel="papel", lapiz="lápiz sobre papel",
                   goma="goma de borrar", tiza="borrador de tiza", golpe="golpe grave", golpe_suave="golpe sordo",
                   mazo="mazo de juez", tic="tic", maquina="máquina de escribir", subida="subida de tensión",
                   barrido="barrido (whoosh)", grillos="grillos", pajaros="pájaros", latido="latido", pasos="pasos",
                   crt="zumbido de monitor CRT")
ANIMO = dict(oscuro="Drone grave (La menor)", tension="Drone disonante (tensión)", esperanza="Pad cálido (Do mayor)")


def describir_capas(b):
    imgs, textos = [], []
    for c in b["capas"]:
        if c["t"] == "fondo":
            z0, z1 = c["zoom"]
            mov = "acercamiento" if z1 > z0 + 0.005 else "alejamiento" if z1 < z0 - 0.005 else "fijo"
            extra = []
            if c.get("blur"):
                extra.append("desenfocado")
            if c.get("oscuro"):
                extra.append(f"oscurecido {int(c['oscuro'] * 100)}%")
            if c["img"] != "01_textura_negra":
                imgs.append(f"<b>{c['img']}</b> (fondo · {mov} {z0:.2f}→{z1:.2f}{', ' + ', '.join(extra) if extra else ''})")
            else:
                imgs.append("textura negra (código)")
        elif c["t"] == "sprite":
            ef = {"caer": "entra cayendo", "barrido_arriba": "se revela de abajo hacia arriba", "frotar": "frota en pasadas",
                  None: ""}.get(c.get("efecto"), "")
            if c.get("pasos"):
                ef = "camina alejándose y se desvanece"
            if c["pos"][0][0] > 1:
                ef = "entra deslizándose desde la derecha"
            if c["rot"][0] < -90:
                ef = "entra girando (giro de periódico)"
            s0, s1 = c["escala"]
            if not ef and s1 > s0 + 0.01:
                ef = "empuje lento"
            if not ef and abs(c["pos"][1][0] - c["pos"][0][0]) > 0.1:
                ef = "paneo lateral"
            cuando = f", entra al {int(c['df'] * 100)}%" if "df" in c else ""
            imgs.append(f"<b>{c['img']}</b> (recorte{' · ' + ef if ef else ''}{cuando})")
        elif c["t"] == "texto":
            cuando = f"{int(c['df'] * 100)}%" if "df" in c else f"{c.get('d', 0):.1f}s"
            textos.append(f"«{esc(c['txt'])}» <span class='kick2 mono'>{c['estilo']} · {cuando}</span>")
        elif c["t"] == "foco":
            imgs.append("foco de luz (código)")
        elif c["t"] == "borrado":
            imgs.append(f"<b>{c['mano']}</b> borra la frase (mancha de tiza por código)")
        elif c["t"] == "parpadeo":
            imgs.append("parpadeo del tubo (código)")
        elif c["t"] == "piso":
            imgs.append("charco de luz en el piso (código)")
    return imgs, textos


def direccion():
    plan = tiempos.plan()
    total = plan[-1]["inicio"] + plan[-1]["dur"]
    css = CSS_BASE + """
@page { size: A4 landscape; margin: 12mm 13mm; }
@page :first { margin: 0; }
.portada { height: 210mm; }
.toma { display: grid; grid-template-columns: 270px 1fr 1fr; gap: 14px; border-bottom: 1px solid #e2ddd0;
  padding: 10px 0; page-break-inside: avoid; }
.toma img { width: 270px; border-radius: 4px; display: block; }
.tcab { font-family: Barlow; font-weight: 700; font-size: 19px; color: #0F1116; }
.tc { font-family: DMMono; font-size: 10.5px; color: #8a7e66; letter-spacing: 1px; }
.lbl { font-family: DMMono; font-size: 9.5px; letter-spacing: 1.2px; color: #9a7b3a; text-transform: uppercase; margin-top: 6px; }
.v { font-size: 11.5px; line-height: 1.4; }
.loc { font-size: 11.5px; line-height: 1.45; color: #333; font-style: italic; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }
.sw { display: inline-block; width: 26px; height: 14px; border-radius: 3px; vertical-align: middle; margin-right: 6px; border: 1px solid #0002; }
ul { margin: 4px 0 0 18px; padding: 0; font-size: 12.5px; line-height: 1.55; }
"""
    h = [f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="portada">
  <div class="kick mono">{CANAL} / YouTube 01 · Dirección de edición</div>
  <div><h1>{esc(TITULO)}</h1>
  <p>Toma por toma: qué imagen va, qué texto aparece, cómo se mueve la cámara, qué suena y cómo se corta.
  Video horizontal de {tc(total)} y {len(SHORTS)} shorts verticales de 20 a 30 s.</p></div>
  <div class="meta mono">{len(plan)} tomas · 16:9 1920×1080 · 9:16 1080×1920 · 24 cps (animado a 12)</div>
</div>

<div><h2>Reglas generales del montaje</h2>
<div class="grid2"><div>
<h3>Imagen</h3>
<ul>
<li><b>Cadencia stop-motion:</b> animar a 12 cuadros por segundo («a dos») y exportar a 24. Todo movimiento se ve ligeramente entrecortado, como plastilina.</li>
<li><b>Vibración:</b> cada cuadro, los recortes se mueven ±0,6 px y ±0,1° al azar. Es lo que da vida a la maqueta.</li>
<li><b>Grano</b> fino en todo el video, viñeta suave en los bordes y un parpadeo de luz de ±1 %.</li>
<li><b>Negros</b> levantados hacia el azul del fondo general (#0F1116); nunca negro puro.</li>
<li><b>Cámara:</b> solo movimientos lentos (acercamiento, alejamiento, paneo) con entrada y salida suaves. Nada de movimientos bruscos salvo el giro del periódico.</li>
<li><b>Cortes:</b> por defecto, corte seco entre tomas. Fundido a negro solo al cerrar cada capítulo.</li>
</ul>
<h3>Texto en pantalla</h3>
<ul>
<li><b>Capítulos</b> (I · LA META…): DM Mono, oro #D9B66A, arriba a la izquierda, 4 s.</li>
<li><b>Rótulos de dato</b> (fechas, fuentes): DM Mono, crema, arriba a la izquierda.</li>
<li><b>Palabras clave y cifras:</b> Barlow Condensed Bold. El rojo #7A1F1F/#C83A34 solo para la idea más dura de la toma.</li>
<li><b>Citas:</b> Barlow Condensed SemiBold entre comillas latinas, con la fuente debajo en DM Mono.</li>
<li><b>Zona segura:</b> ningún rótulo bajo el 84 % de la altura, para no chocar con los subtítulos de YouTube.</li>
<li><b>Rótulo de recreación obligatorio</b> la primera vez que aparece Marta, Javier o la foto de Beverly Hall.</li>
</ul>
</div><div>
<h3>Sonido</h3>
<ul>
<li><b>Locución</b> al centro de la mezcla. La música baja ~7 dB mientras hay voz.</li>
<li><b>Música:</b> drone sostenido que cambia de ánimo por bloque (oscuro, tensión, esperanza) con fundidos de 1,5 s. Sin música en los primeros 14 s: solo el zumbido.</li>
<li><b>Efectos</b> sincronizados con la imagen (goma, papel, mazo, tiza). Los de la previa están sintetizados: se reemplazan dejando un WAV con el mismo nombre en <span class="mono">sfx/</span>.</li>
<li><b>Volumen final:</b> −14 LUFS integrados, pico −1,5 dBTP (estándar de YouTube).</li>
</ul>
<h3>Paleta</h3>
<p style="font-size:12.5px;line-height:2">
<span class="sw" style="background:#0F1116"></span>#0F1116 fondo general &nbsp;
<span class="sw" style="background:#6B5A3A"></span>#6B5A3A sala &nbsp;
<span class="sw" style="background:#5E7A62"></span>#5E7A62 institucional<br>
<span class="sw" style="background:#7A1F1F"></span>#7A1F1F tensión &nbsp;
<span class="sw" style="background:#D9B66A"></span>#D9B66A luz / rótulos &nbsp;
<span class="sw" style="background:#E8DFC8"></span>#E8DFC8 texto</p>
<h3>Exportación</h3>
<table>
<tr><th></th><th>YouTube</th><th>Shorts / Reels / TikTok</th></tr>
<tr><td>Formato</td><td>1920×1080, 16:9</td><td>1080×1920, 9:16</td></tr>
<tr><td>Video</td><td colspan="2">H.264, 24 cps, CRF 18, yuv420p</td></tr>
<tr><td>Audio</td><td colspan="2">AAC 192 kbps, 48 kHz, −14 LUFS</td></tr>
<tr><td>Subtítulos</td><td>Archivo .srt aparte (no quemados)</td><td>Quemados en pantalla</td></tr>
</table>
</div></div></div>

<div class="seccion"><h2>Toma por toma · Video horizontal</h2>"""]
    for p in plan:
        b = p["b"]
        imgs, textos = describir_capas(b)
        ficha = FICHAS / f"{b['id']}.jpg"
        img = f'<img src="file://{ficha}">' if ficha.exists() else ""
        sfx = ", ".join(NOMBRES_SFX.get(n, n) for n, _, _ in b.get("sfx", [])) or "—"
        fi, fo = b.get("fundido", (0, 0))
        trans = []
        if fi:
            trans.append(f"entra desde negro ({fi:.1f} s)")
        if fo:
            trans.append(f"sale a negro ({fo:.1f} s)")
        voz = (f"<b>{b['voz']}:</b> " + esc(tiempos.texto_limpio(b["texto"]))) if b.get("voz") else "<i>Sin voz</i>"
        h.append(f"""<div class="toma"><div>{img}<div class="tc">{tc(p['inicio'])} → {tc(p['inicio'] + p['dur'])} · {p['dur']:.1f} s</div></div>
<div><div class="tcab">{b['id']} · {esc(b['escena'])}</div>
<div class="lbl">Locución</div><div class="loc">{voz}</div>
<div class="lbl">Dirección</div><div class="v">{esc(b['edicion'])}</div></div>
<div><div class="lbl">Imágenes y movimiento</div><div class="v">{'<br>'.join(imgs)}</div>
<div class="lbl">Texto en pantalla</div><div class="v">{'<br>'.join(textos) or '—'}</div>
<div class="lbl">Sonido</div><div class="v">{sfx} · música: {ANIMO[b.get('animo', 'oscuro')]}</div>
<div class="lbl">Transición</div><div class="v">{', '.join(trans) or 'corte seco'}</div></div></div>""")
    h.append("</div>")
    # shorts
    h.append("""<div class="seccion"><h2>Shorts verticales (9:16)</h2>
<div class="grid2"><div>
<h3>Diseño del cuadro</h3>
<ul>
<li><b>Arriba (0–520 px):</b> antetítulo «GAMIAULA · CASO ATLANTA · n/9» en DM Mono oro, y el gancho en Barlow Condensed Bold, mayúsculas, crema.</li>
<li><b>Centro (560–1370 px):</b> la toma del video horizontal recortada a 4:3, con filetes oro arriba y abajo. Detrás, la misma imagen ampliada, desenfocada y oscurecida.</li>
<li><b>Subtítulos (desde 1420 px):</b> DM Sans Bold 56 px, crema con sombra, frase a frase.</li>
<li><b>Cierre (últimos 2 s):</b> tarjeta «Historia completa en el canal» con el título del video largo.</li>
<li><b>Zonas seguras:</b> nada importante en los 150 px de arriba ni bajo 1650 px (botones de la app).</li>
<li>El primer bloque arranca sin la pausa larga del video horizontal: el gancho y la voz entran en el primer segundo.</li>
</ul></div><div>
<h3>Publicación</h3>
<ul>
<li>Publicar uno cada 2–3 días, antes y después del estreno del video largo.</li>
<li>En YouTube, vincular cada short al video completo (opción «Video relacionado»).</li>
<li>Los mismos archivos sirven para Reels y TikTok.</li>
</ul></div></div>
<table style="margin-top:12px"><tr><th>Short</th><th>Título</th><th>Gancho en pantalla</th><th>Bloques</th><th>Duración</th></tr>""")
    for sh in SHORTS:
        pl = render.plan_short(sh)
        d = pl[-1]["inicio"] + pl[-1]["dur"]
        h.append(f"<tr><td><b>{sh['id']}</b></td><td>{esc(sh['titulo'])}</td><td>{esc(sh['gancho'])}</td>"
                 f"<td>{', '.join(sh['bloques'])}</td><td>{d:.0f} s</td></tr>")
    h.append("</table></div>")
    # verificación y flujo
    h.append("""<div class="seccion"><h2>Datos del video y su respaldo</h2>
<table><tr><th>Lo que se afirma</th><th>Fuente</th></tr>""")
    for a, b in VERIFICACION:
        clase = ' class="rojo"' if "VERIFICAR" in b else ""
        h.append(f"<tr><td>{esc(a)}</td><td{clase}>{esc(b)}</td></tr>")
    h.append(f"""</table>
<div class="nota"><b>Título:</b> «{esc(TITULO)}». Los 32 condenados incluyen maestros, directores y personal administrativo,
y no todos cambiaron respuestas con su mano (algunos fueron condenados por conspiración o por mentir). Si se quiere precisión total:
«El día que 32 educadores fueron condenados por cambiar notas». La locución usa «educadores».</div>
<h3>Flujo de trabajo</h3>
<ul>
<li><b>1.</b> Grabar la locución siguiendo el guion de locución y dejar los archivos en <span class="mono">video01/voz/</span> (B01.wav, B02.wav…).</li>
<li><b>2.</b> Correr <span class="mono">python render.py todo</span>. Los tiempos de cada toma se ajustan solos a la duración real de cada archivo de voz;
desaparecen la marca «previa» y los subtítulos quemados del video horizontal, y el audio se normaliza a −14 LUFS.</li>
<li><b>3.</b> Subir <span class="mono">GamiAula_YT01_horizontal.mp4</span> con <span class="mono">GamiAula_YT01_subtitulos.srt</span> y la descripción con capítulos
(<span class="mono">GamiAula_YT01_descripcion_youtube.txt</span>), generadas con los tiempos reales.</li>
<li><b>4.</b> Si diseño entrega los PNG originales en 4K, reemplazar los de <span class="mono">assets/arte/</span> con el mismo nombre y volver a renderizar.</li>
</ul></div></body></html>""")
    return "".join(h)


def a_pdf(html_txt, nombre, horizontal=False):
    import subprocess
    DOCS.mkdir(exist_ok=True)
    ruta_html = DOCS / f"{nombre}.html"
    ruta_html.write_text(html_txt, encoding="utf-8")
    destino = DOCS / f"{nombre}.pdf"
    subprocess.run(["node", str(RAIZ / "tools" / "html_a_pdf.js"), str(ruta_html), str(destino)], check=True,
                   timeout=180)
    return destino


if __name__ == "__main__":
    print(a_pdf(guion_locucion(), "GamiAula_YT01_Guion_Locucion"))
    print(a_pdf(direccion(), "GamiAula_YT01_Direccion_Edicion", horizontal=True))
