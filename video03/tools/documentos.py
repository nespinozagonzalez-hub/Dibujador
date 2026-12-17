"""Genera los PDF del Video 2 desde guion.py:
  docs/GamiAula_YT03_Guion_Locucion.pdf     (para grabar la voz)
  docs/GamiAula_YT03_Direccion_Edicion.pdf  (estructura, ganchos y toma por toma, con fotogramas)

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
.voz.MARTINA { background: #4F6E96; } .voz.CITA { background: #8A5A24; }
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
        "NARRADOR": "El archivero. Grave, calmado, algo de ironía seca. Abre carpetas viejas de noche y cuenta lo que encuentra: "
                    "sin sermón ni misterio impostado. Ritmo pausado; los datos se dicen claros.",
        "MARTINA": "Martina, 15 años, liceo de Santiago, 2026. Cercana, chilena, natural, nada de voz de comercial. "
                   "Mira el reloj de la sala; su curiosidad es genuina, no enojada. Ideal: una adolescente real.",
        "CITA": "Las citas de época (Fichte, el reglamento de 1763). Voz seca, sin emoción, como quien lee un decreto. "
                "Puede ser el mismo narrador con un filtro, un poco más lento y más plano.",
    }
    h = [f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="portada">
  <div class="kick mono">{CANAL} / YouTube 03 · Guion de locución</div>
  <div><h1>{esc(TITULO)}</h1>
  <p>Texto completo para grabar la voz. {len([b for b in BLOQUES if b.get('voz')])} bloques · narrador, Martina y citas de época ·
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
<div class="nota">Lo ideal son dos voces: el narrador y una voz joven para Martina. Martina es un personaje ficticio (el video
lo dice en pantalla). Su frase abre el video («Son las siete cincuenta y nueve…») y también lo cierra: es el gancho y el espejo final,
así que conviene grabarla al final, cuando ya se tiene el tono de todo el resto. Las CITA van en voz seca, de documento.</div>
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

NOMBRES_SFX = dict(zumbido="zumbido de tubo fluorescente", papel="papel / carpeta", maquina="máquina de escribir",
                   golpe="golpe grave", golpe_suave="golpe sordo", tic="tic", tictac="tic-tac de reloj",
                   timbre="timbre de liceo", viento="viento", campana_bronce="campana de bronce",
                   tambor="redoble de tambor militar", sirena="sirena de fábrica", sello="golpe de timbre de goma",
                   canon="cañonazo lejano", fuego="fuego crepitando (ambiente)", multitud="multitud lejana (ambiente)",
                   pluma="pluma raspando papel")
ANIMO = dict(oscuro="Drone grave (La menor)", tension="Drone disonante (tensión)", esperanza="Pad cálido (Do mayor)",
             archivo="Drone de archivo (Sol menor), grave y quieto", marcial="Drone marcial (La con 9ª menor), Prusia")
ERA = {"2026": "2026 · aula de hoy: fría, fluorescente", "archivo": "Archivo · ámbar de lámpara, papel",
       "1763": "1763 · sepia de vela, grano fuerte", "1806": "1806 · guerra: rojo de fuego, oscuro",
       "1890": "1890 · Santiago: sepia frío", "fabrica": "Fábrica · humo gris, hollín",
       None: "neutra (negro)"}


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
            if c.get("efecto") == "vibrar" or c.get("vibrar"):
                ef.append("vibra (timbre que suena)")
            if c.get("pendulo"):
                ef.append("se balancea como péndulo")
            if c.get("aparece") or c.get("entra"):
                ef.append("aparece de golpe (stop-motion)")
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
            imgs.append(f"pantalla dividida: <b>{c['a']}</b> / <b>{c['b']}</b> (código){cuando}")
        elif t == "cuenta":
            imgs.append("cuenta regresiva de película 5-4-3-2 (código)")
        elif t == "reloj":
            seg = " + segundero rojo que avanza cada segundo" if c.get("segundero") else ""
            imgs.append(f"<b>03_reloj_esfera</b> con manecillas por código: {c['hora']}:{c['minutos'][0]:02d} → "
                        f"{c['hora']}:{c['minutos'][1]:02d}{seg}{cuando}")
        elif t == "hoja":
            imgs.append(f"hoja de expediente (código: papel con borde rasgado y sombra, sube desde abajo){cuando}")
        elif t == "foto":
            imgs.append(f"<b>{c['img']}</b> como foto antigua sepia con borde y cinta (cae sobre la mesa){cuando}")
        elif t == "sello":
            imgs.append(f"<b>{c['img']}</b> estampado: golpe 1,7→1,0 en 0,12 s, tinta irregular y temblor de cámara")
        elif t == "ruta":
            imgs.append(f"ruta de tinta punteada que se dibuja entre puntos (código){cuando}")
        elif t == "fila":
            imgs.append(f"filas de soldaditos de juguete: <b>{', '.join(c['imgs'])}</b> teñidos de azul, marchando a saltos{cuando}")
        elif t == "temblor":
            imgs.append(f"temblor de cámara (impacto){cuando}")
        elif t == "velo":
            imgs.append("velo oscuro detrás del texto (legibilidad)")
        elif t == "negro":
            imgs.append("negro")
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
  <div class="kick mono">{CANAL} / YouTube 03 · Dirección de edición</div>
  <div><h1>{esc(TITULO)}</h1>
  <p>Estructura, ganchos y toma por toma: qué imagen va, qué texto aparece, cómo se mueve la cámara, qué suena y cómo se corta.
  Video horizontal de {tc(total)} (tiempo estimado; se ajusta solo a la locución real).</p></div>
  <div class="meta mono">{len(plan)} tomas · 16:9 1920×1080 · 24 cps (animado a 12) · solo video principal, sin shorts</div>
</div>

<div><h2>Estructura narrativa y ganchos</h2>
<div class="grid2"><div>
<h3>Los primeros 40 segundos (ganchos)</h3>
<div class="arco">
<div class="t">{t_('A01')}</div><div><b>Gancho sonoro.</b> Negro, y solo un tic-tac. Aparece el reloj de la sala: 7:59. El segundero rojo avanza. El espectador no sabe qué espera, pero espera.</div>
<div class="t">{t_('A02')}</div><div><b>Gancho en primera persona.</b> La primera voz no es el narrador: es Martina, de 15 años. «Faltan sesenta segundos.» Es una cuenta regresiva, así que hay tensión desde el primer segundo.</div>
<div class="t">{t_('A03')}</div><div><b>Golpe visual.</b> El timbre vibra y los cinco alumnos se paran a la vez, a saltos de stop-motion. «Ni siquiera lo piensas.» Interpela al espectador.</div>
<div class="t">{t_('A04')}</div><div><b>El espejo.</b> Corte seco a los mismos cinco puestos en 1763, con niños de época haciendo el mismo gesto, y aparece el «1763». Es la imagen ancla del video.</div>
<div class="t">{t_('A05')}</div><div><b>Ráfaga.</b> FILAS / CAMPANA / SILENCIO / OBEDIENCIA, una por golpe de tambor, y soldaditos de juguete que marchan sobre la mesa.</div>
<div class="t">{t_('A06')}</div><div><b>La promesa.</b> La torre de la fábrica y «8 HORAS AL DÍA». El título del video, hecho imagen.</div>
<div class="t">{t_('A07')}</div><div><b>Lazo abierto.</b> El sello «¿MITO?» cae sobre negro. «Y al final te voy a mostrar de dónde salen de verdad tus ocho horas.» Esto obliga a quedarse hasta G.</div>
<div class="t">{t_('A08')}</div><div><b>Título</b> escrito a máquina sobre la carpeta del expediente.</div>
</div>
<h3>Lazos abiertos y dónde se cierran</h3>
<ul>
<li>«¿De dónde salen mis 8 horas?» → se cierra en el documento cinco ({t_('G05')}): la Jornada Escolar Completa de 1997, con el sello MITO ({t_('G07')}).</li>
<li>«¿Fábrica de obediencia?» → se responde con el sello A MEDIAS ({t_('D06')}).</li>
<li>«¿Qué tiene que ver con nosotros?» (Martina, {t_('F04')}) → la ruta a Santiago y el Instituto Pedagógico de 1889 ({t_('F05')}).</li>
<li>El reloj de 7:59 → llega a las 8:00 en {t_('G01')}, y Martina cierra el espejo en {t_('H05')}: «Hoy me voy a quedar sentada un segundo más.»</li>
</ul>
</div><div>
<h3>Recurso central: el expediente</h3>
<ul>
<li>El narrador es un archivero que abre cinco «documentos» sobre una mesa con lámpara. Cada capítulo es un documento: una hoja que sube, fotos antiguas que caen y texto que se escribe a máquina.</li>
<li><b>Cada documento termina con un sello de goma</b> que golpea la pantalla: VERDAD, A MEDIAS o MITO. Esos sellos son los re-enganches: cada 60 a 90 s hay un veredicto con golpe y temblor de cámara, y el espectador quiere ver el siguiente.</li>
<li>Marcador de los sellos: C06 VERDAD · D06 A MEDIAS · E04 VERDAD · F06 VERDAD · G07 MITO. La respuesta no es «todo es mito» ni «todo es verdad», y ese es el valor del video.</li>
</ul>
<h3>Épocas y cómo se distinguen</h3>
<ul>
<li><b>2026</b> (sala de Martina): fría, fluorescente, colores limpios.</li>
<li><b>Archivo</b> (la mesa del narrador): ámbar de lámpara, papel, tinta.</li>
<li><b>1763 / 1806 / 1890</b>: sepia de vela, rojo de fuego en la guerra, sepia frío en Santiago, con grano fuerte.</li>
<li><b>Fábrica</b>: gris de humo y hollín.</li>
</ul>
<h3>Diferencias con los videos 1 y 2</h3>
<ul>
<li>Estructura de investigación (cinco documentos con veredicto), no crónica ni relato enmarcado.</li>
<li>Recursos propios: hojas de expediente, fotos sepia con cinta, sellos de goma, rutas de tinta sobre el mapa, soldaditos de juguete en fila, reloj con segundero, campana-péndulo y temblor de cámara.</li>
<li>Nuevos personajes y espacios: Martina y su curso en 2026, los niños de 1763, el aula prusiana, la fábrica.</li>
</ul>
</div></div></div>

<div class="seccion"><h2>Reglas generales del montaje</h2>
<div class="grid2"><div>
<h3>Imagen</h3>
<ul>
<li><b>Cadencia stop-motion:</b> animar a 12 cuadros por segundo («a dos») y exportar a 24.</li>
<li><b>Vibración:</b> cada cuadro, los recortes se mueven ±0,6 px y ±0,1° al azar.</li>
<li><b>Gradación por época:</b> ver la columna «Época» en cada toma.</li>
<li><b>Sellos:</b> entran a 1,7× y caen a 1,0× en 0,12 s, con un temblor de cámara de unos 0,3 s, golpe de goma y un leve bajón de la música.</li>
<li><b>Hojas y fotos:</b> la hoja sube desde abajo con sombra suave; la foto cae con un pequeño giro y queda pegada con cinta.</li>
<li><b>Cortes:</b> secos por defecto. Fundido a negro al cerrar un documento. Entrar o salir del archivo es un fundido a la luz del papel.</li>
</ul>
<h3>Texto en pantalla</h3>
<ul>
<li><b>Documentos:</b> DM Mono en tinta café, escrito a máquina letra a letra (con sonido de teclas).</li>
<li><b>Notas a mano:</b> Caveat en tinta roja, para subrayar lo que importa.</li>
<li><b>Palabras grandes:</b> Barlow Condensed Bold, una por golpe.</li>
<li><b>Citas:</b> Barlow Condensed SemiBold entre comillas latinas, sobre negro, con la fuente debajo en DM Mono.</li>
<li><b>Zona segura:</b> ningún rótulo bajo el 84 % de la altura (subtítulos).</li>
<li><b>Rótulo obligatorio</b> la primera vez que aparece Martina: «PERSONAJE FICTICIO · RECREACIÓN».</li>
</ul>
</div><div>
<h3>Sonido</h3>
<ul>
<li><b>Locución</b> al centro. La música baja unos 7 dB cuando hay voz.</li>
<li><b>Sin música en el arranque:</b> solo tic-tac, timbre y tambor. El drone marcial entra en la ráfaga (A05).</li>
<li><b>Música:</b> drones por ánimo: archivo (Sol menor) en la mesa, marcial en Prusia, tensión en la guerra, esperanza en Humboldt y en el cierre.</li>
<li><b>Efectos clave:</b> tic-tac, timbre de liceo, campana de bronce, redoble de tambor, máquina de escribir, papel, pluma, golpe de sello, cañonazo, fuego, sirena de fábrica. Están sintetizados en la previa; para reemplazar uno, dejar un WAV con el mismo nombre en <span class="mono">sfx/</span>.</li>
<li><b>Volumen final:</b> −14 LUFS integrados, pico −1,5 dBTP.</li>
</ul>
<h3>Paleta</h3>
<p style="font-size:12.5px;line-height:2">
<span class="sw" style="background:#121417"></span>#121417 fondo &nbsp;
<span class="sw" style="background:#D8C8A0"></span>#D8C8A0 papel &nbsp;
<span class="sw" style="background:#2E221A"></span>#2E221A tinta<br>
<span class="sw" style="background:#8A241E"></span>#8A241E tinta roja / sello &nbsp;
<span class="sw" style="background:#D6B470"></span>#D6B470 oro / lámpara &nbsp;
<span class="sw" style="background:#8AA6CE"></span>#8AA6CE 2026 / Martina</p>
<h3>Exportación</h3>
<table>
<tr><td>Formato</td><td>1920×1080, 16:9, H.264, 24 cps</td></tr>
<tr><td>Audio</td><td>AAC 192 kbps, 48 kHz, −14 LUFS</td></tr>
<tr><td>Subtítulos</td><td>Archivo .srt aparte (no quemados en la versión final)</td></tr>
</table>
</div></div></div>

<div class="seccion"><h2>Piezas de arte: qué llegó y qué se resolvió con código</h2>
<div class="grid2"><div>
<h3>Llegó completo y se usa tal cual</h3>
<ul>
<li>Fondos: aula con reloj, aula vacía y llena (2026), aulas de 1763 (de pie, sentados), niños de 1763, maestro, fábrica (marcha y torre), mesa del archivo cerrada y con mano, expediente, mano con sello, cierre de Martina.</li>
<li>Recortes: Martina (4 poses), los 4 compañeros (de pie y sentados), los 3 niños de 1763, el timbre con badajo, la campana con cuerda, el reloj con sus 3 manecillas y los 4 sellos.</li>
</ul>
<h3>Llegó solo como miniatura (se usa pequeño, como foto antigua)</h3>
<ul>
<li>El rey, el reglamento, la ciudad en llamas, el jinete, la escuela del pueblo, el liceo, el niño del pueblo, Humboldt, el mapa, el barco y el maestro. En el video aparecen como fotos sepia pequeñas sobre la mesa, así que la baja resolución no se nota.</li>
</ul>
</div><div>
<h3>No llegó: resuelto con código</h3>
<ul>
<li><b>Soldaditos de juguete:</b> filas de niños de 1763 teñidos de azul, marchando a saltos.</li>
<li><b>Napoleón y el campo de batalla de Jena:</b> hoja de expediente con fecha, cañonazos, fuego y temblor, más la foto del jinete.</li>
<li><b>Fichte y el auditorio de Berlín:</b> hoja escrita a máquina y la cita sobre negro.</li>
<li><b>Mapa de rutas Prusia → Massachusetts → Santiago:</b> ruta de tinta punteada dibujada por código.</li>
<li><b>Santiago 1890 / Instituto Pedagógico:</b> hoja de expediente con foto del liceo.</li>
<li><b>Escuelas Volksschule y Gymnasium:</b> dos hojas enfrentadas con fotos pequeñas.</li>
</ul>
<div class="nota">Si diseño entrega después estas piezas en alta (2560 px o más), se dejan en <span class="mono">assets/arte/</span>
con el mismo nombre y el video se vuelve a renderizar sin tocar nada más.</div>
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
            trans.append(f"entra desde la luz del papel ({b['de_blanco']:.1f} s)")
        if fo:
            trans.append(f"sale a negro ({fo:.1f} s)")
        if b.get("a_blanco"):
            trans.append(f"sale a la luz del papel ({b['a_blanco']:.1f} s)")
        voz = (f"<b>{b['voz']}:</b> " + esc(tiempos.texto_limpio(b["texto"]))) if b.get("voz") else "<i>Sin voz</i>"
        musica = "sin música" if b.get("sin_musica") else ANIMO.get(b.get("animo", "oscuro"), b.get("animo"))
        h.append(f"""<div class="toma"><div>{img}<div class="tc">{tc(p['inicio'])} → {tc(p['inicio'] + p['dur'])} · {p['dur']:.1f} s</div></div>
<div><div class="tcab">{b['id']} · {esc(b['escena'])}</div>
<div class="lbl">Locución</div><div class="loc">{voz}</div>
<div class="lbl">Dirección</div><div class="v">{esc(b['edicion'])}</div>
<div class="lbl">Época / gradación</div><div class="v">{ERA.get(b.get('era'), b.get('era'))}</div></div>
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
<div class="nota"><b>Lo que el video evita afirmar</b> porque no está confirmado: que los maestros prusianos fueran ex soldados,
que el sistema se diseñara «para crear obreros de fábrica» (es una lectura discutida y el video la presenta como tal, con sello
«A MEDIAS»), y que la jornada de 8 horas venga directamente de Prusia. Martina no es una persona real. Las figuras históricas
(Federico II, Fichte, Humboldt, Mann) aparecen solo en silueta, de espaldas o como foto antigua sin rostro reconocible.</div>
<h3>Flujo de trabajo</h3>
<ul>
<li><b>1.</b> Grabar la locución con el guion de locución y dejar los archivos en <span class="mono">video03/voz/</span> (A02.wav, A03.wav…).</li>
<li><b>2.</b> Correr <span class="mono">python render.py youtube</span>. Los tiempos de cada toma se ajustan solos a la duración real de cada voz;
desaparecen la marca «previa» y los subtítulos quemados, y el audio se normaliza a −14 LUFS.</li>
<li><b>3.</b> Subir <span class="mono">GamiAula_YT03_horizontal.mp4</span> con <span class="mono">GamiAula_YT03_subtitulos.srt</span> y la descripción con capítulos
(<span class="mono">GamiAula_YT03_descripcion_youtube.txt</span>), generadas con los tiempos reales.</li>
<li><b>4.</b> Si diseño entrega las piezas que faltan o los originales en alta (ver «Piezas de arte»), dejarlos en <span class="mono">assets/arte/</span> con el mismo nombre y volver a renderizar.</li>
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
    print(a_pdf(guion_locucion(), "GamiAula_YT03_Guion_Locucion"))
    print(a_pdf(direccion(), "GamiAula_YT03_Direccion_Edicion", horizontal=True))
