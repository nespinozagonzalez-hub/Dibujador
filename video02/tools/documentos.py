"""Genera los PDF del Video 2 desde guion.py:
  docs/GamiAula_YT02_Guion_Locucion.pdf     (para grabar la voz)
  docs/GamiAula_YT02_Direccion_Edicion.pdf  (estructura, ganchos y toma por toma, con fotogramas)

Uso: python tools/documentos.py   (requiere haber corrido antes: python render.py fichas)
"""
import html
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import tiempos  # noqa: E402
from guion import BLOQUES, TITULO, CANAL, PRONUNCIACION, VERIFICACION  # noqa: E402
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
.voz.ANA { background: #4F7BA6; } .voz.TOMAS { background: #6E4A2C; }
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
        "ANA": "Mujer joven (unos 22 años en 1984), ex alumna de ojos azules. Íntima, como una confesión: "
               "le cuesta decir lo que dice. Nada de llanto actuado.",
        "TOMAS": "Hombre joven (unos 22 años), ex alumno de ojos cafés. Sereno, seco, sin rencor a la vista. "
                 "Frases cortas; la duda pesa más que el enojo.",
    }
    h = [f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="portada">
  <div class="kick mono">{CANAL} / YouTube 02 · Guion de locución</div>
  <div><h1>{esc(TITULO)}</h1>
  <p>Texto completo para grabar la voz. {len([b for b in BLOQUES if b.get('voz')])} bloques · narrador y dos personajes ·
  duración total estimada {tc(plan[-1]['inicio'] + plan[-1]['dur'])}.</p></div>
  <div class="meta mono">Grabar cada bloque como un archivo separado: A02.wav, A03.wav…</div>
</div>
<div>
<h2>Cómo grabar</h2>
<h3>Archivos</h3>
<ul>
<li>Un archivo por bloque, con el nombre exacto del bloque: <b>A02.wav</b>, <b>A03.wav</b>… (los bloques sin voz no se graban).</li>
<li>WAV 48 kHz, 24 bits, mono. Sin música ni efectos, sin procesar (sin compresor ni reverberación).</li>
<li>Dejar ~0,3 s de silencio al inicio y al final de cada archivo. El montaje ajusta los tiempos solo.</li>
<li>Grabar además 10 s de silencio de sala (<b>room_tone.wav</b>).</li>
<li>Si una toma sale mejor que otra, entregar solo la buena. Si hay dudas, entregar C01_a.wav y C01_b.wav.</li>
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
<div class="nota">Lo ideal son tres voces distintas: narrador, una mujer para Ana y un hombre para Tomás. Ana y Tomás son personajes
ficticios que representan a los alumnos de esa clase; el video lo dice en pantalla. Las primeras dos frases del video son de ellos:
son el gancho, así que conviene grabarlas al final, cuando ya se tiene el tono de todo el resto.</div>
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

NOMBRES_SFX = dict(zumbido="zumbido eléctrico", tubo="clic", papel="papel", lapiz="lápiz sobre papel",
                   goma="goma", tiza="tiza en pizarrón", golpe="golpe grave", golpe_suave="golpe sordo",
                   mazo="mazo", tic="tic", maquina="teletipo / máquina", subida="subida de tensión",
                   barrido="barrido (whoosh)", grillos="grillos", pajaros="pájaros", latido="latido", pasos="pasos",
                   crt="zumbido CRT", proyector="traqueteo de proyector 16 mm", arranque="arranque del proyector",
                   rollo_fin="cola del rollo golpeando", bip="bip de película", timbre="timbre de escuela",
                   telefono="teléfono de disco", tela="roce de tela", tv="televisor con noticiero lejano",
                   recreo="patio de recreo", viento="viento", tictac="tic-tac de reloj")
ANIMO = dict(oscuro="Drone grave (La menor)", tension="Drone disonante (tensión)", esperanza="Pad cálido (Do mayor)",
             nostalgia="Pad cálido e incómodo (Do maj7)", frio="Pad frío (La m7), sala de 1984")
ERA = {"1984": "1984 · gradación fría (azul de proyector)", "1968": "1968 · gradación cálida de película vieja",
       None: "neutra"}


def describir_capas(b):
    imgs, textos = [], []
    for c in b["capas"]:
        t = c["t"]
        cuando = ""
        if "df" in c:
            cuando = f", desde el {int(c['df'] * 100)}%"
        if "hasta_f" in c:
            cuando += f", hasta el {int(c['hasta_f'] * 100)}%"
        if t == "fondo":
            z0, z1 = c["zoom"]
            mov = "acercamiento" if z1 > z0 + 0.005 else "alejamiento" if z1 < z0 - 0.005 else "fijo"
            extra = []
            if c.get("blur"):
                extra.append("desenfocado")
            if c.get("oscuro"):
                extra.append(f"oscurecido {int(c['oscuro'] * 100)}%")
            if c.get("pantalla"):
                extra.append(f"con <b>{c['pantalla'][0]}</b> proyectado en la pantalla")
            imgs.append(f"<b>{c['img']}</b> (fondo · {mov} {z0:.2f}→{z1:.2f}{', ' + ', '.join(extra) if extra else ''}{cuando})")
        elif t == "sprite":
            ef = []
            if c.get("efecto") == "caer":
                ef.append("entra cayendo")
            if c.get("efecto") == "vibrar":
                ef.append("vibra (teléfono que suena)")
            if c.get("carretes"):
                ef.append("los carretes giran a saltos")
            if c.get("andar"):
                ef.append("camina / corre cruzando el cuadro")
            if c.get("luz_proyector"):
                ef.append("luz parpadeante")
            s0, s1 = c["escala"]
            if s1 > s0 + 0.01:
                ef.append("empuje lento")
            if abs(c["pos"][1][1] - c["pos"][0][1]) > 0.1:
                ef.append("sube" if c["pos"][1][1] < c["pos"][0][1] else "baja")
            imgs.append(f"<b>{c['img']}</b> (recorte{' · ' + ', '.join(ef) if ef else ''}{cuando})")
        elif t == "texto":
            cu = f"{int(c['df'] * 100)}%" if "df" in c else f"{c.get('d', 0):.1f}s"
            textos.append(f"«{esc(c['txt'])}» <span class='kick2 mono'>{c['estilo']} · {cu}</span>")
        elif t == "foco":
            imgs.append(f"foco de luz (código){cuando}")
        elif t == "resplandor":
            imgs.append("resplandor de luz (código)")
        elif t == "parpadeo":
            imgs.append("parpadeo de la lámpara del proyector (código)")
        elif t == "motas":
            imgs.append("polvo flotando en el haz (código)")
        elif t == "pelicula":
            imgs.append("cuadro de 16 mm con perforaciones, rayas y polvo (código)" if c.get("marco", True)
                        else "rayas y polvo de película vieja (código)")
        elif t == "dividido":
            imgs.append(f"pantalla dividida: <b>{c['a']}</b> arriba / <b>{c['b']}</b> abajo (código){cuando}")
        elif t == "cuenta":
            imgs.append("cuenta regresiva de película 5-4-3-2 (código)")
        elif t == "reloj":
            imgs.append(f"<b>19_reloj_esfera</b> con manecillas por código: {c['hora']}:{c['minutos'][0]:02d} → "
                        f"{c['hora']}:{c['minutos'][1]:02d}, a saltos")
    return imgs, textos


def direccion():
    plan = tiempos.plan()
    total = plan[-1]["inicio"] + plan[-1]["dur"]
    ini = {p["b"]["id"]: p["inicio"] for p in plan}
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
.arco { display: grid; grid-template-columns: 70px 1fr; gap: 4px 12px; font-size: 12.5px; line-height: 1.45; }
.arco .t { font-family: DMMono; color: #9a7b3a; font-size: 11px; padding-top: 2px; }
"""
    def t_(bid):
        return tc(ini[bid])
    h = [f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="portada">
  <div class="kick mono">{CANAL} / YouTube 02 · Dirección de edición</div>
  <div><h1>{esc(TITULO)}</h1>
  <p>Estructura, ganchos y toma por toma: qué imagen va, qué texto aparece, cómo se mueve la cámara, qué suena y cómo se corta.
  Video horizontal de {tc(total)} (tiempo estimado; se ajusta solo a la locución real).</p></div>
  <div class="meta mono">{len(plan)} tomas · 16:9 1920×1080 · 24 cps (animado a 12) · solo video principal, sin shorts</div>
</div>

<div><h2>Estructura narrativa y ganchos</h2>
<div class="grid2"><div>
<h3>Los primeros 55 segundos (ganchos)</h3>
<div class="arco">
<div class="t">{t_('A01')}</div><div><b>Ritual de inicio.</b> El proyector arranca y corre la cuenta regresiva de película. Promete «vas a ver algo filmado» y fija el lenguaje del video en 4 s.</div>
<div class="t">{t_('A02')}</div><div><b>Gancho en primera persona.</b> La primera voz no es el narrador: es Ana, ex alumna. «Mi profesora me dijo que yo era mejor que mis amigos. Y le creí.» Confesión + ojo azul en primerísimo plano.</div>
<div class="t">{t_('A03')}</div><div><b>Contravoz y objeto.</b> Tomás, el otro lado. «A mí me pusieron esto» y corte seco al collar. El espectador ve el símbolo antes de entenderlo: curiosidad.</div>
<div class="t">{t_('A04')}</div><div><b>Lo que está en juego (adelanto).</b> Cuatro cortes con golpe: dos días, un pueblo dividido, un negocio cerrado, cincuenta años de debate. Se abren tres preguntas que el video paga después.</div>
<div class="t">{t_('A05')}</div><div><b>La pregunta del video.</b> Pantalla dividida azul/café: «¿Lección? ¿O daño?». Es la tesis y lo que se le pide al espectador que decida.</div>
<div class="t">{t_('A06')}</div><div><b>Título</b> como intertítulo de película muda.</div>
</div>
<h3>Lazos abiertos y dónde se cierran</h3>
<ul>
<li>«¿Qué le pusieron a Tomás?» → el collar se explica en III · Día uno ({t_('E06')}).</li>
<li>«Le costó a una familia su negocio» → se paga en V · El precio ({t_('G05')}).</li>
<li>«Ana le creyó» → clímax emocional: «Yo me reí ese día» ({t_('E11')}).</li>
<li>«¿Lección o daño?» → el debate entre Ana y Tomás en VI ({t_('H03')}) y la pregunta final ({t_('I03')}).</li>
</ul>
</div><div>
<h3>Relato enmarcado: 1984 → 1968 → 1984</h3>
<ul>
<li><b>Marco:</b> agosto de 1984. Ex alumnos ven la película que se filmó en su clase. Azul, frío, proyector.</li>
<li><b>Recuerdo:</b> 1968–1970. Cálido, de película vieja. Lo que filmó la cámara (la escuela) va dentro del <b>cuadro de 16 mm con perforaciones</b>; lo que pasó fuera (la noche de la noticia, el pueblo, el precio) va sin marco, solo con rayas y polvo.</li>
<li><b>Vueltas a la sala:</b> en el peor momento del día uno (Ana se ríe) y para el debate final. Cada vuelta es un respiro y un nuevo gancho.</li>
</ul>
<h3>Re-enganches cada 60–90 s</h3>
<ul>
<li>Rótulos de capítulo (0 a VII) y los intertítulos de película «DÍA UNO» / «DÍA DOS» con el bip clásico.</li>
<li>Frases cortas solas en pantalla: «Los collares cambiaron de cuello.»</li>
<li>Una cifra grande (20 %) y una cita textual por capítulo, no más.</li>
<li>La pantalla dividida de los ojos vuelve tres veces (pregunta, reglas, debate): es el motivo visual del video.</li>
</ul>
<h3>Diferencias con el Video 1</h3>
<ul>
<li>Otra estructura (marco + flashback, no cronológica), otra paleta (sol y maíz contra azul de proyector), otros personajes.</li>
<li>Recursos propios: cuenta regresiva, cuadro de 16 mm, intertítulos, pantalla dividida, reloj animado, carretes que giran.</li>
<li>Sin máquina de escribir ni borrado con tiza: la tiza aparece solo dos veces, en el pizarrón de la profesora.</li>
</ul>
</div></div></div>

<div class="seccion"><h2>Reglas generales del montaje</h2>
<div class="grid2"><div>
<h3>Imagen</h3>
<ul>
<li><b>Cadencia stop-motion:</b> animar a 12 cuadros por segundo («a dos») y exportar a 24.</li>
<li><b>Vibración:</b> cada cuadro, los recortes se mueven ±0,6 px y ±0,1° al azar.</li>
<li><b>Gradación por época:</b> 1984 frío (azul de proyector, #2C3E57); 1968 cálido y algo desaturado (sol y maíz, #E3C77A), con más grano y parpadeo.</li>
<li><b>Cuadro de 16 mm:</b> banda izquierda con perforaciones iluminadas, esquinas redondeadas, vaivén de ventanilla (±1,5 px), rayas verticales y polvo distintos en cada cuadro.</li>
<li><b>Luz del proyector:</b> en la sala de 1984 todo parpadea ±6 % con la lámpara; polvo visible en el haz.</li>
<li><b>Cortes:</b> secos por defecto. Fundido a negro al cerrar capítulo. El paso de 1984 a 1968 es un fundido a la luz blanca del proyector.</li>
</ul>
<h3>Texto en pantalla</h3>
<ul>
<li><b>Capítulos:</b> DM Mono, oro, arriba a la izquierda, 4 s.</li>
<li><b>Rótulos azul / café:</b> el color del texto dice de qué grupo se habla (azul #4F7BA6, café #6E4A2C, aclarados para leerse).</li>
<li><b>Intertítulos:</b> Barlow Condensed Bold, crema, centrados, se encienden con parpadeo de proyector.</li>
<li><b>Citas:</b> Barlow Condensed SemiBold entre comillas latinas, con la fuente debajo en DM Mono.</li>
<li><b>Zona segura:</b> ningún rótulo bajo el 84 % de la altura (subtítulos). Si la esquina es clara, se oscurece suave detrás del rótulo.</li>
<li><b>Rótulo de recreación obligatorio</b> la primera vez que hablan Ana y Tomás.</li>
</ul>
</div><div>
<h3>Sonido</h3>
<ul>
<li><b>Locución</b> al centro. La música baja ~7 dB con la voz.</li>
<li><b>Sin música en los ganchos</b> (primeros ~25 s): solo el proyector. Entra en el adelanto (A04).</li>
<li><b>Música:</b> pads por ánimo (frío para 1984, nostalgia para el pueblo, tensión para las reglas, oscuro para el precio).</li>
<li><b>Efectos clave:</b> arranque del proyector, bip de película, timbre de escuela, tic-tac, roce de tela del collar, recreo, golpe, teléfono, cola del rollo al final. Están sintetizados en la previa; para reemplazarlos, dejar un WAV con el mismo nombre en <span class="mono">sfx/</span>.</li>
<li><b>Volumen final:</b> −14 LUFS integrados, pico −1,5 dBTP.</li>
</ul>
<h3>Paleta</h3>
<p style="font-size:12.5px;line-height:2">
<span class="sw" style="background:#0F1116"></span>#0F1116 fondo &nbsp;
<span class="sw" style="background:#2C3E57"></span>#2C3E57 proyector 1984 &nbsp;
<span class="sw" style="background:#E3C77A"></span>#E3C77A sol y maíz<br>
<span class="sw" style="background:#4F7BA6"></span>#4F7BA6 ojos azules &nbsp;
<span class="sw" style="background:#6E4A2C"></span>#6E4A2C ojos cafés / collar &nbsp;
<span class="sw" style="background:#7A1F1F"></span>#7A1F1F tensión</p>
<h3>Exportación</h3>
<table>
<tr><td>Formato</td><td>1920×1080, 16:9, H.264, 24 cps</td></tr>
<tr><td>Audio</td><td>AAC 192 kbps, 48 kHz, −14 LUFS</td></tr>
<tr><td>Subtítulos</td><td>Archivo .srt aparte (no quemados en la versión final)</td></tr>
</table>
<div class="nota"><b>Ojo con el arte:</b> la clase real de Riceville era completamente blanca, y eso es parte central de la historia
(la única diferencia entre los niños era el color de ojos). En el arte, algunos niños, Tomás entre ellos, tienen la piel más
morena. La locución no depende de eso, pero si se quiere máxima fidelidad conviene pedir a diseño que unifique los tonos de piel.</div>
</div></div></div>

<div class="seccion"><h2>Toma por toma</h2>"""]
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
        if b.get("de_blanco"):
            trans.append(f"entra desde la luz blanca ({b['de_blanco']:.1f} s)")
        if fo:
            trans.append(f"sale a negro ({fo:.1f} s)")
        if b.get("a_blanco"):
            trans.append(f"sale a la luz blanca del proyector ({b['a_blanco']:.1f} s)")
        voz = (f"<b>{b['voz']}:</b> " + esc(tiempos.texto_limpio(b["texto"]))) if b.get("voz") else "<i>Sin voz</i>"
        musica = "sin música" if b.get("sin_musica") else ANIMO[b.get("animo", "oscuro")]
        h.append(f"""<div class="toma"><div>{img}<div class="tc">{tc(p['inicio'])} → {tc(p['inicio'] + p['dur'])} · {p['dur']:.1f} s</div></div>
<div><div class="tcab">{b['id']} · {esc(b['escena'])}</div>
<div class="lbl">Locución</div><div class="loc">{voz}</div>
<div class="lbl">Dirección</div><div class="v">{esc(b['edicion'])}</div>
<div class="lbl">Época / gradación</div><div class="v">{ERA[b.get('era')]}</div></div>
<div><div class="lbl">Imágenes y movimiento</div><div class="v">{'<br>'.join(imgs)}</div>
<div class="lbl">Texto en pantalla</div><div class="v">{'<br>'.join(textos) or '—'}</div>
<div class="lbl">Sonido</div><div class="v">{sfx} · música: {musica}</div>
<div class="lbl">Transición</div><div class="v">{', '.join(trans) or 'corte seco'}</div></div></div>""")
    h.append("</div>")
    h.append("""<div class="seccion"><h2>Datos del video y su respaldo</h2>
<table><tr><th>Lo que se afirma</th><th>Fuente</th></tr>""")
    for a, b in VERIFICACION:
        clase = ' class="rojo"' if "VERIFICAR" in b else ""
        h.append(f"<tr><td>{esc(a)}</td><td{clase}>{esc(b)}</td></tr>")
    h.append("""</table>
<div class="nota"><b>Lo que el video evita afirmar</b> porque no está confirmado: si los padres dieron permiso, los resultados de las
tarjetas de fonética que a veces se citan y qué pasó exactamente con los collares al final. Ana y Tomás no son personas reales:
sus frases son recreaciones basadas en lo que contaron los ex alumnos en 1984.</div>
<h3>Flujo de trabajo</h3>
<ul>
<li><b>1.</b> Grabar la locución con el guion de locución y dejar los archivos en <span class="mono">video02/voz/</span> (A02.wav, A03.wav…).</li>
<li><b>2.</b> Correr <span class="mono">python render.py youtube</span>. Los tiempos de cada toma se ajustan solos a la duración real de cada voz;
desaparecen la marca «previa» y los subtítulos quemados, y el audio se normaliza a −14 LUFS.</li>
<li><b>3.</b> Subir <span class="mono">GamiAula_YT02_horizontal.mp4</span> con <span class="mono">GamiAula_YT02_subtitulos.srt</span> y la descripción con capítulos
(<span class="mono">GamiAula_YT02_descripcion_youtube.txt</span>), generadas con los tiempos reales.</li>
<li><b>4.</b> Si diseño entrega los PNG originales en 4K, dejarlos en <span class="mono">assets/arte/</span> con el mismo nombre y volver a renderizar.</li>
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
    print(a_pdf(guion_locucion(), "GamiAula_YT02_Guion_Locucion"))
    print(a_pdf(direccion(), "GamiAula_YT02_Direccion_Edicion", horizontal=True))
