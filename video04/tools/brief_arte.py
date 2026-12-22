"""Genera el brief de arte del Video 4 («La Tercera Ola»): docs/GamiAula_YT04_Brief_Arte.html y .pdf

Uso: python3 tools/brief_arte.py
Los bocetos son SVG hechos por código: muestran encuadre y color, no el acabado final (que es plastilina).
"""
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
NOMBRE = "GamiAula_YT04_Brief_Arte"

OLA, OLA_OSC, AMARILLO, ROJO = "#2A8C94", "#17525A", "#F2B632", "#C22F2A"
MEZCLA = ["#D9912F", "#C8553D", "#5E8C4A", "#4F78A8", "#8A5A3C", "#D8C48A", "#A8557A"]
PIEL = ["#E8B892", "#B97A50", "#8A5535", "#F0C9A6", "#D29A6C"]
PELO = ["#3A2418", "#6B3D1E", "#1E1614", "#A8622C", "#C99A4A"]

# ------------------------------------------------------------------ dibujos de apoyo


def svg(cuerpo, fondo="#1a1c22", ancho=320, alto=180, clase="cuadro"):
    return (f'<svg class="{clase}" viewBox="0 0 {ancho} {alto}" xmlns="http://www.w3.org/2000/svg">'
            f'<rect width="{ancho}" height="{alto}" fill="{fondo}"/>{cuerpo}</svg>')


def r(x, y, w, h, c, rx=0, o=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}" opacity="{o}"/>'


def c(x, y, rad, col, o=1):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{col}" opacity="{o}"/>'


def p(d, col="none", trazo="none", g=1, o=1):
    return f'<path d="{d}" fill="{col}" stroke="{trazo}" stroke-width="{g}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'


def persona(x, y, h, ropa, i=0, espalda=False, saludo=False, incl=0, silueta=None):
    """Figura de busto a pies; y es el piso, h la altura total."""
    u = h / 10
    piel, pelo = silueta or PIEL[i % 5], silueta or PELO[(i * 2) % 5]
    ropa = silueta or ropa
    s = r(x - 1.5 * u, y - 3.6 * u, 1.3 * u, 3.6 * u, silueta or "#3b3a40", .4 * u) + r(x + .2 * u, y - 3.6 * u, 1.3 * u, 3.6 * u, silueta or "#3b3a40", .4 * u)
    s += r(x - 1.8 * u, y - 6.9 * u, 3.6 * u, 3.8 * u, ropa, 1.1 * u)
    s += p(f"M{x-1.6*u} {y-6*u} L{x-2.3*u} {y-3.8*u}", trazo=ropa, g=1.0 * u)
    if saludo:
        s += p(f"M{x+1.6*u} {y-6*u} L{x+3*u} {y-5.6*u} L{x+2.8*u} {y-7.7*u}", trazo=ropa, g=.95 * u)
        s += p(f"M{x+2.8*u} {y-7.9*u} q{.1*u} {-1*u} {-.9*u} {-1.1*u}", trazo=piel, g=.7 * u)
    else:
        s += p(f"M{x+1.6*u} {y-6*u} L{x+2.3*u} {y-3.8*u}", trazo=ropa, g=1.0 * u)
    s += c(x, y - 8.3 * u, 1.65 * u, piel)
    if espalda:
        s += c(x, y - 8.45 * u, 1.75 * u, pelo)
    else:
        s += p(f"M{x-1.7*u} {y-8.3*u} a{1.7*u} {1.75*u} 0 0 1 {3.4*u} 0 q{-1.6*u} {-1.1*u} {-3.4*u} 0z", pelo)
        if not silueta:
            s += c(x - .55 * u, y - 8.05 * u, .2 * u, "#15110f") + c(x + .55 * u, y - 8.05 * u, .2 * u, "#15110f")
    return f'<g transform="rotate({incl} {x} {y})">{s}</g>'


def onda(x, y, e, col, g=5):
    """Emblema de la Ola: tres crestas; la tercera es la más alta."""
    s = ""
    for k, (dx, a) in enumerate([(0, 9), (17, 14), (38, 22)]):
        s += p(f"M{x+dx*e} {y} q{2*e} {-a*e} {a*.75*e} {-a*e} q{a*.55*e} {0} {a*.45*e} {a*.42*e} q{-a*.3*e} {-a*.22*e} {-a*.45*e} {a*.08*e}",
               trazo=col, g=g * e)
    return s


def aula(fase):
    """Mismo encuadre, cinco días: de desorden y colores mezclados a formación en un solo color."""
    par = ["#E9CF97", "#E2CFA5", "#CFCBB2", "#AFC0BA", "#7FA3A4"][fase]
    piso = ["#B9814A", "#AD7D50", "#947660", "#6F6E6A", "#4C6165"][fase]
    s = r(0, 0, 320, 118, par) + r(0, 118, 320, 62, piso) + r(98, 22, 124, 50, "#3F5A4A" if fase < 3 else "#2c4348", 2)
    s += r(14, 24, 52, 60, ["#FFF0C0", "#FBEFCB", "#EEF0DD", "#D4E4E2", "#A9CDD0"][fase], 2) + r(39, 24, 2, 60, par)
    if fase:
        s += "".join(r(112, 32 + 9 * k, [70, 84, 62, 78][k], 3.4, "#E8E3D2", 1) for k in range(fase))
    cuantos = [5, 6, 7, 9, 11][fase]
    unidos = [0, 1, 3, 7, 11][fase]
    orden = [3, 6, 1, 4, 0, 7, 2, 5, 8, 9, 10]
    incl = [[-9, 5, -4, 8, -6], [-4, 2, -2, 3, -3, 2], [0] * 7, [0] * 9, [0] * 11][fase]
    dy = [[4, -6, 7, -3, 5], [2, -3, 3, -1, 2, 0], [0] * 7, [0] * 9, [0] * 11][fase]
    for i in range(cuantos):
        x = 30 + i * (260 / (cuantos - 1))
        col = OLA if orden.index(i) < unidos else MEZCLA[(i * 3) % 7]
        s += persona(x, 172 + dy[i], 78 if fase < 3 else 74, col, i, saludo=fase >= 2 and col == OLA, incl=incl[i])
    return svg(s)


def cuadro_pantalla():
    s = r(0, 0, 320, 180, "#0d1216") + "".join(f'<ellipse cx="160" cy="64" rx="{q}" ry="{q*.6}" fill="#9FC6CC" opacity=".07"/>' for q in (50, 80, 115, 150))
    s += r(128, 36, 64, 46, "#39302a", 4) + r(134, 41, 45, 35, "#C9DCDD", 5) + r(140, 82, 40, 34, "#221d1a")
    import random
    rd = random.Random(4)
    s += "".join(r(134 + rd.random() * 43, 41 + rd.random() * 33, 1.8, 1.1, rd.choice(["#4f6063", "#fff", "#8aa3a6"])) for _ in range(170))
    for f, (y, h, n) in enumerate([(134, 46, 13), (158, 58, 10), (194, 78, 8)]):
        s += "".join(persona(8 + f * 6 + k * (306 / (n - 1)), y, h, None, k, True, silueta=["#1b2a30", "#131d22", "#080c0f"][f]) for k in range(n))
    return svg(s)


def cuadro_cuarto():
    s = r(0, 0, 320, 180, "#2a0705") + "".join(c(70, 26, q, "#E2382C", .10) for q in (30, 60, 100, 150)) + c(70, 26, 11, "#FF6A50")
    s += p("M150 24 q80 16 168 2", trazo="#7a1d16", g=1.5)
    for k in range(4):
        s += f'<g transform="rotate({[-3,2,-2,3][k]} {174+k*38} 32)">' + r(160 + k * 38, 32, 28, 36, "#b0544a") + r(163 + k * 38, 35, 22, 26, ["#5c1a15", "#6b241d", "#7d3a31", "#c98b80"][k]) + "</g>"
    s += r(0, 132, 320, 48, "#160302") + p("M96 122 h148 l14 34 h-176z", "#5b130e") + p("M106 126 h128 l9 24 h-146z", "#8e241b")
    s += p("M140 129 h62 l5 17 h-72z", "#e0a093") + "".join(c(150 + 10 * k, 137, 2.4, "#7a2a22") + r(148 + 10 * k, 139, 4.6, 5, "#7a2a22") for k in range(5))
    s += persona(62, 196, 122, "#5a1712", 1, silueta=None).replace("#B97A50", "#c5513f").replace("#1E1614", "#1b0403").replace("#C99A4A", "#1b0403")
    s += p("M76 118 L122 132 L150 134", trazo="#7a1f18", g=9)
    return svg(s)


def cuadro_pie():
    s = r(0, 0, 320, 180, "#7FA3A4") + r(0, 122, 320, 58, "#4C6165")
    for f, (y, h, n) in enumerate([(132, 54, 9), (168, 72, 7)]):
        for k in range(n):
            if f == 1 and k == 3:
                continue
            s += persona(18 + f * 6 + k * (284 / (n - 1)), y, h * .82, OLA if f else "#24757c", k, True)
    return svg(s + persona(166, 174, 100, AMARILLO, 3))


def cuadro_pasillo():
    s = r(0, 0, 320, 180, "#2b3440") + p("M0 180 L130 104 H190 L320 180z", "#6b5a49") + p("M0 0 L130 60 H190 L320 0z", "#1c232c")
    s += p("M130 60 H190 V104 H130z", "#F6C779") + "".join(c(160, 84, q, "#F9B65A", .10) for q in (30, 55, 90))
    for k in range(5):
        x = 12 + k * 24
        s += p(f"M{x} {22+k*8} l19 5 v{102-k*13} l-19 9z", "#3f6a72") + p(f"M{320-x} {22+k*8} l-19 5 v{102-k*13} l19 9z", "#3f6a72")
    s += "".join(f'<g transform="rotate({a} {x} {y})">' + r(x, y, w, w * 1.25, AMARILLO) + p(f"M{x+w*.2} {y+w*.75} q{w*.3} {-w*.5} {w*.6} 0", trazo="#7a4f08", g=2) + "</g>"
                 for x, y, w, a in [(34, 16, 20, -4), (62, 28, 17, 3), (258, 20, 20, 5), (236, 34, 14, -3)])
    s += p("M96 174 L108 86 M122 174 L112 86 M100 150 h20 M103 128 h15 M106 108 h9", trazo="#c9a26a", g=3)
    s += persona(110, 132, 76, "#5a6470", 0, True) + persona(140, 174, 70, AMARILLO, 3, True)
    return svg(s)


def cuadro_foto():
    s = r(0, 0, 320, 180, "#1c0504") + '<g transform="rotate(-2 160 90)">' + r(62, 12, 196, 154, "#EDE6D6") + r(72, 22, 176, 120, "#8b8b86")
    s += "".join(persona(90 + k * 23, 142, 74, "#5c5c58", k, saludo=True, silueta="#4e4e4b") for k in range(7))
    s += r(150, 40, 42, 102, "#8b8b86") + persona(166, 142, 90, "#c9c9c2", 1, saludo=True).replace("#B97A50", "#dcdcd6").replace("#1E1614", "#2a2a28").replace("#C99A4A", "#2a2a28").replace("#3b3a40", "#6b6b66")
    return svg(s + p("M140 34 h62 v112 h-62z", trazo=ROJO, g=2.4) + "</g>")


def cuadro_haz():
    s = r(0, 0, 320, 180, "#101317") + r(40, 14, 240, 118, "#cfcabb") + "".join(p(f"M{70+k*26} 116 L{62+k*28} 14 h9 L{74+k*26} 116z", "#fff", o=.75) for k in range(8))
    s += r(40, 104, 240, 28, "#4b4a45") + "".join(c(44 + (k * 7.1) % 233, 101 + (k % 4) * 6, 3.4, "#3a3935") for k in range(130))
    s += "".join(r(72 + k * 44, 34, 15, 54, "#8d897c") for k in range(5))
    return svg(s + "".join(persona(6 + k * 44, 206, 74, None, k, True, silueta="#050709") for k in range(8)))


def cuadro_2026():
    s = r(0, 0, 320, 180, "#27323f") + r(0, 124, 320, 56, "#1b232d") + r(98, 22, 124, 50, "#dfe6ea", 2) + r(14, 24, 52, 60, "#48596b", 2)
    for k in range(7):
        x = 30 + k * 43
        s += persona(x, 172, 76, "#1E2A44", k) + "".join(c(x, 126, q, "#9fd4ff", .13) for q in (9, 16)) + r(x - 4, 122, 8, 13, "#dff1ff", 1.5)
    return svg(s)


def saludo(paso):
    """Mano: relajada, curva, al hombro."""
    s = ""
    if paso == 2:
        s += persona(76, 176, 158, OLA, 0, saludo=True)
    else:
        piel = PIEL[0]
        s += r(66, 118, 40, 62, OLA, 10) + p("M68 120 q-6 -36 8 -44 h20 q12 10 8 44z", piel)
        if paso == 0:
            s += "".join(p(f"M{72+k*9.5} 82 v{-34-[4,10,8,0][k]}", trazo=piel, g=8.6) for k in range(4)) + p("M66 104 L46 84", trazo=piel, g=9)
        else:
            s += "".join(p(f"M{74+k*8.5} 82 q-2 {-30-k*3} 18 {-40-k*2} q16 0 20 14", trazo=[piel, "#dba982"][k % 2], g=8.4) for k in range(4)) + p("M66 104 q-14 -14 -2 -26", trazo=piel, g=9)
    return svg(s, "#191d22", 180, 180, "mano")


def portada():
    s = r(0, 0, 560, 794, "#190403") + "".join(c(430, 96, q, "#E2382C", .07) for q in (60, 120, 190, 280, 380, 500)) + c(430, 96, 24, "#FF7258")
    s += p("M0 150 q280 62 560 -6", trazo="#7a1d16", g=2.5)
    marcos = [(48, 176, -4), (178, 194, 2), (310, 192, -2), (440, 172, 4)]
    for k, (x, y, a) in enumerate(marcos):
        n = [2, 4, 6, 9][k]
        q = r(x, y, 96, 122, "#d9988b") + r(x + 7, y + 7, 82, 92, "#6d1f18") + r(x + 42, y - 9, 11, 20, "#a86a3c")
        q += "".join(persona(x + 7 + 82 * (j + .5) / n, y + 99, [62, 54, 46, 36][k], None, j, saludo=k > 1, silueta="#33100c") for j in range(n))
        s += f'<g transform="rotate({a} {x+48} {y})">{q}</g>'
    s += p("M0 640 C70 470 150 372 290 386 C400 398 446 486 404 540 C384 566 338 560 332 526 C300 580 340 640 560 668 V794 H0z", "#8E1E1A")
    s += p("M0 700 C90 560 170 470 270 474 C330 478 352 506 332 526", trazo="#c5453a", g=5) + p("M0 754 C110 640 180 560 262 556 C290 556 308 560 320 566", trazo="#c5453a", g=4)
    s += p("M20 612 C86 468 170 390 290 400 C384 408 424 478 392 524", trazo="#f0a090", g=7)
    import math
    for k in range(15):
        t = k / 14
        x, y = 26 + t * 330, 640 - math.sin(t * 1.75) * 236
        s += persona(x, y, 66, None, k, saludo=True, silueta="#2b0806")
    s += persona(488, 770, 150, AMARILLO, 3, True)
    return f'<svg viewBox="0 0 560 794" style="width:100%;height:100%;display:block" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">{s}</svg>'


# ------------------------------------------------------------------ contenido

HISTORIA = """
<div class="g2"><div>
<p><b>Palo Alto, California, 1967.</b> En una clase sobre la Alemania nazi, un estudiante pregunta cómo la gente común pudo decir que no sabía nada.
El profesor, Ron Jones, no tiene respuesta, así que hace un experimento con su propio curso: disciplina, un lema, un saludo, tarjetas de miembro.</p>
<p>Se le va de las manos. Llegan alumnos de otros liceos. Unos vigilan a otros. Un estudiante se nombra guardaespaldas del profesor. Y una alumna
que pregunta «¿por qué no podemos decir lo que pensamos?» termina expulsada a la biblioteca.</p>
<p>Al final, el profesor junta a cerca de 200 estudiantes para presentarles al líder nacional del movimiento. Prende un televisor. <b>Solo hay nieve.
No hay ningún líder.</b> En la pantalla grande aparece, en cambio, la Alemania nazi.</p>
<h3>Una estructura distinta a la de los videos 1, 2 y 3</h3>
<p>El Video 1 era una investigación, el 2 un recuerdo y el 3 un expediente. Este es <b>un rollo de fotos que se revela</b>. Nora, 16 años, fotógrafa del
diario escolar (ficticia), está sola en el cuarto oscuro. <b>Cada foto que aparece en la bandeja es un capítulo.</b> Hay una que no quiere revelar.</p>
<div class="alerta roja"><p><b>El dilema:</b> ¿se puede enseñar qué es el fascismo haciéndoselo vivir a tus alumnos? ¿Y tú, habrías sido de los que saludan o de los que preguntan?</p></div>
</div><div>
<h3 style="margin-top:0">Capítulos (para ubicar cada pieza)</h3>""" + "".join(
    f'<div class="capitulo"><div class="k">{a}</div><div class="x"><b>{b}</b> {d}</div></div>' for a, b, d in [
        ("00", "La pantalla.", "200 estudiantes en silencio frente a un televisor con nieve. Esperan a su líder."),
        ("I", "El cuarto rojo.", "Nora revela el rollo. Primera foto: una clase normal, y la pregunta que lo empezó todo."),
        ("II", "Disciplina.", "Espalda recta, pies juntos, respuestas de tres palabras. Y a los alumnos les gusta."),
        ("III", "Comunidad.", "El nombre, el lema y el saludo: una mano curva, como una ola. Aparece en los pasillos."),
        ("IV", "Acción.", "Tarjetas de miembro. Tres llevan una X roja: son los que delatan. Aparece el guardia."),
        ("V", "Los Rompeolas.", "La alumna expulsada vuelve de madrugada con su papá, y llena los pasillos de carteles."),
        ("VI", "La reunión.", "Volvemos a la pantalla. No hay líder. El proyector muestra a quién se parecían."),
        ("VII", "El negativo.", "Qué está probado y qué no. Nora revela la última foto: es ella, haciendo el saludo.")]) + """
<div class="alerta" style="margin-top:9px"><p><b>Personas reales:</b> Ron Jones y Sherry Tousley, la alumna que se opuso, existen y han contado esta historia en público.
Se muestran <b>de espaldas, a contraluz o con rasgos inventados</b>, sin copiar fotos suyas. Lo mismo vale para su papá y la bibliotecaria. <b>Nora, el guardia y el curso son ficticios</b>, y el video lo dirá en pantalla.</p></div>
</div></div>"""

VERDAD = """
<p class="intro">Casi todo lo que se cuenta de este caso viene del relato que el propio profesor publicó en los años 70. El diario escolar de 1967 y los exalumnos
confirman lo central, pero contradicen varios detalles. <b>El arte tiene que respetar esa diferencia.</b></p>
<div class="g2"><div class="caja"><h3 style="margin-top:0;color:#7FC4C9">Foto nítida · respaldado por más de una fuente</h3><ul>
<li>Ocurrió en el liceo Cubberley, entre fines de marzo y comienzos de abril de 1967. El diario escolar lo publicó ese mismo abril.</li>
<li>Hubo lemas, saludo, tarjetas de miembro y alumnos que informaban sobre otros.</li>
<li>Una alumna fue enviada a la biblioteca y armó una resistencia anónima, The Breakers, con carteles que colgó con su papá.</li>
<li>Terminó en una reunión con un televisor sin señal y películas de la época nazi.</li>
<li>El profesor no obtuvo la titularidad dos años después. El sitio de los exalumnos dice que este caso probablemente no fue la causa principal.</li></ul></div>
<div class="caja"><h3 style="margin-top:0;color:#E58A80">Foto velada · se discute</h3><ul>
<li><b>Cuánto duró.</b> La versión famosa dice cinco días, de lunes a viernes. El diario escolar pone el final un miércoles 5 de abril. Los exalumnos hablan de 5 a 8 días.</li>
<li><b>Cuántos eran.</b> «30 que llegaron a 200» es la versión conocida. Había tres cursos, unos 90 alumnos. Un asistente recuerda la sala a dos tercios.</li>
<li><b>El guardia.</b> El profesor lo llama Robert. El diario nombra a otro alumno.</li>
<li><b>El destrozo de la sala.</b> El profesor culpa a un padre militar. Un exalumno dice que fue una estudiante. <b>No lo ilustramos.</b></li>
<li><b>Que todos obedecieron.</b> Hubo más resistencia de la que cuenta el profesor.</li></ul></div></div>
<div class="g2" style="margin-top:12px"><div class="alerta"><p><b>Cómo se ve en pantalla:</b> cuando el narrador cuenta algo discutido, la foto se revela <b>borrosa, quemada o con una mancha</b>. Lo hacemos
en código sobre el arte nítido, así que no hay que dibujar dos versiones.</p></div>
<div class="alerta"><p><b>Consecuencias para el arte:</b> sin calendarios, sin días de la semana y sin números pintados. La sala de la reunión es una sala grande genérica
(unas fuentes dicen auditorio; los exalumnos, la sala H-1).</p></div></div>
<p class="fuentes"><b>Fuentes:</b> Palo Alto Online, «The Wave that changed history» (17-03-2017) · thewavehome.com, sitio de exalumnos (FAQ) · Ron Jones, «The Third Wave» (libcom.org) ·
Wikipedia, «The Third Wave (experiment)», que cita The Cubberley Catamount (7 y 21 de abril de 1967) · CorteX, dossier sobre La Vague (en francés) · Coffee or Die, sobre Tousley · K. Kerwin, «The Third Wave Wave, pt. 3».
Consultadas a través de resúmenes de cada página; las citas textuales se cotejan con el original antes del guion definitivo.</p>"""

GANCHOS = [
    ("0:00", "Negro. Ruido blanco. Un televisor con nieve ilumina una sala <b>(02)</b>.", "Solo estática.", "Sin voz. Tres segundos."),
    ("0:04", "La cámara retrocede: hay 200 cabezas quietas mirando la nieve <b>(01)</b>.", "Estática más lejana. Una silla cruje.", "«Doscientos estudiantes esperan a su líder. Nadie se mueve.»"),
    ("0:11", "Caras iluminadas por la pantalla. Una empieza a dudar <b>(03)</b>.", "Respiración. La estática sube.", "«Hace unos días, esto era una clase de historia.»"),
    ("0:18", "Ráfaga: espalda recta <b>(14)</b>, saludo <b>(17)</b>, tarjeta con X <b>(21)</b>, guardia <b>(22)</b>.", "Un obturador de cámara por imagen.", "«Un lema. Un saludo. Un carné. Un delator.»"),
    ("0:26", "El profesor a contraluz, frente a todos <b>(31)</b>.", "Corte a silencio.", "«Lo inventó un profesor. Para responder una pregunta.»"),
    ("0:33", "Todo se vuelve rojo: es una foto en la bandeja del cuarto oscuro <b>(04, 05)</b>.", "Goteo. Zumbido de la luz roja.", "NORA: «Yo saqué estas fotos. Hay una que nunca revelé.»"),
    ("0:42", "La ola de plastilina rompe y deja el título <b>(18)</b>.", "Ola, golpe grave.", "Título."),
]

CASTING = [
    ("Nora", "1967 · 16 años · ficticia", "Fotógrafa del diario escolar. Pelo castaño corto con cintillo, lentes de marco grueso, chaleco mostaza sobre blusa, cámara de 35 mm al cuello. Observa más de lo que habla. Es nuestra testigo, y tiene algo que esconder.",
     "Mirando la bandeja · mirando a cámara · sacando una foto · de espaldas · <b>haciendo el saludo</b> (pieza 34)"),
    ("El profesor", "Ron Jones · rasgos inventados", "Unos 25 años, camisa arremangada, corbata angosta suelta, pantalón de cotelé. Carismático y cercano al comienzo. <b>Solo cambia su postura:</b> la corbata se ajusta y el cuerpo se endurece. No parece un villano.",
     "Sentado sobre el escritorio, relajado · escribiendo de espaldas · de pie, manos atrás · a contraluz · sentado solo, agotado"),
    ("La alumna que pregunta", "Sherry Tousley · rasgos inventados", "Pelo rubio oscuro largo, vestido o chaleco <b>amarillo</b>. Es la única que mantiene su color hasta el final. Firme, sin pose de heroína.",
     "Sentada con la mano arriba · de pie preguntando · saliendo con sus libros · pegando un cartel · de espaldas"),
    ("Su papá", "rasgos inventados", "Unos 45 años, abrigo gris sobre pijama o ropa de casa, sombrero. Sube los carteles donde nadie alcanza.", "Sosteniendo la escalera · arriba de la escalera, de espaldas"),
    ("El guardia", "alumno · ficticio", "Alto, encorvado y solitario al principio. Con la Ola se endereza y encuentra un lugar. Tiene que dar pena, no miedo.", "Encorvado solo · firme junto al profesor · llorando al final"),
    ("El curso", "8 alumnos · ficticios", "Cuatro chicas y cuatro chicos bien distintos: pelo, piel, ropa californiana de 1967 (cotelé, rayas, cuadros, faldas, zapatillas de lona). Sin hippies de disfraz.",
     "Cada uno, <b>en ropa de color y en ropa turquesa</b>: desordenado · rígido sentado · de pie con saludo · de espaldas"),
    ("La bibliotecaria", "real, sin nombre · rasgos inventados", "Unos 50 años, chaleco oscuro, pelo tomado. Según la alumna, creció en la Alemania nazi. Es quien le dice que no puede quedarse callada.", "De perfil, ordenando libros · inclinada, hablando en voz baja"),
]

PIEZAS1 = [
    ("01*", "00 · VI", "Sala de la reunión", "Fondo 4K", "Sala grande de liceo vista desde atrás, techo bajo, cortinas cerradas. Al fondo, un televisor en un carrito y una pantalla enrollable. <b>Capas:</b> público de espaldas en 3 filas, cada una en su PNG. Estado vacío aparte. <b>Espejo con 32.</b>"),
    ("02*", "00 · VI", "Televisor", "PNG alfa", "Televisor de los 60, mueble de madera, antenas, sobre un carrito metálico. De frente, para macro. <b>Capa:</b> vidrio de la pantalla aparte y en gris liso (la nieve va en código)."),
    ("03*", "00 · VI", "Caras frente a la pantalla", "Secuencia", "Cinco alumnos de frente, iluminados solo por luz azulada desde abajo. <b>3 poses:</b> fijos y confiados · una mira al lado · confusión y llanto."),
    ("04*", "I", "Cuarto oscuro", "Fondo 4K", "Cuarto angosto con luz roja: ampliadora, tres bandejas, frascos sin etiqueta, cuerda con pinzas. <b>Capas:</b> luz roja, líquido de la bandeja y cuerda aparte."),
    ("05*", "I y todos", "La foto en la bandeja", "Secuencia", "Vista cenital: bandeja con líquido y papel fotográfico <b>en blanco</b>. Manos de Nora con pinzas. <b>3 poses:</b> sumerge · mueve · levanta. La imagen aparece por código. <b>Abre cada capítulo.</b>"),
    ("06", "I y VII", "Nora en el cuarto oscuro", "PNG alfa", "Plano medio con luz roja desde un lado. <b>3 poses:</b> mira la bandeja · mira a cámara · se tapa la boca."),
    ("07", "todos", "Cuerda con fotos", "PNG alfa", "Ocho fotos colgadas con pinzas de madera, <b>en blanco</b>. Cada foto y cada pinza en su PNG (se balancean)."),
    ("08", "I y VII", "Tira de negativos", "PNG alfa", "Tira de película de 35 mm con 6 cuadros transparentes, vacíos. Otra tira con un cuadro perforado."),
    ("09", "I y II", "Cámara de Nora", "PNG alfa", "Cámara réflex de los 60, <b>sin marca</b>, con correa. De frente y desde arriba. <b>Capa:</b> obturador aparte (se cierra en cada corte)."),
    ("10*", "I y II", "Sala de clases, 1967", "Fondo 4K", "Sala californiana soleada: ventanales, pupitres con paleta, pizarra verde, afiches sin texto. Vista frontal. <b>Dos estados:</b> pupitres en desorden y pupitres en filas perfectas. <b>Espejo con 35.</b>"),
    ("11", "I", "La pregunta", "PNG alfa", "Mano de un alumno levantada en primer plano, con la clase desenfocada detrás. <b>Capa:</b> mano aparte."),
    ("12", "I a IV", "El profesor", "PNG alfa", "Las cinco poses de la hoja de reparto. Es la pieza que más se reutiliza."),
]
PIEZAS2 = [
    ("13", "II y III", "La pizarra", "Fondo + PNG", "Macro de pizarra verde con polvo de tiza, <b>vacía</b>. PNG aparte: mano con tiza y borrador. Los lemas se escriben por código."),
    ("14*", "II", "La postura", "Secuencia", "Cinco alumnos sentados, de frente. <b>4 poses:</b> desparramados · enderezándose · rectos con manos atrás · de pie, firmes. Es la animación central del capítulo."),
    ("15", "II", "Pies y manos", "Secuencia", "Macro bajo los pupitres: zapatillas cruzadas y sueltas, luego <b>todas juntas y paralelas</b>. Segundo macro: manos cruzadas detrás de la espalda."),
    ("16", "II", "Cronómetro", "PNG alfa", "Cronómetro metálico en la mano del profesor. <b>Capas:</b> esfera sin números y aguja aparte."),
    ("17*", "III", "La mano que se curva", "Secuencia", "Primer plano. <b>3 poses:</b> abierta · curvándose como ola · a la altura del hombro. Ver la guía del saludo en la página 9."),
    ("18*", "III y título", "La ola", "Fondo + PNG", "Mar de plastilina con una ola grande a punto de romper. <b>Capas:</b> dos olas menores, la ola grande y la espuma. Segunda versión: <b>la cresta está hecha de cabezas de alumnos</b>."),
    ("19", "III", "Pasillo con casilleros", "Fondo + PNG", "Pasillo luminoso, casilleros turquesa apagado, puertas al patio. PNG: tres parejas que se cruzan y se saludan. <b>Espejo con 28.</b>"),
    ("20", "III y IV", "Emblema y bandera", "PNG alfa", "El emblema de la página 9, en tres objetos: insignia, brazalete de tela y bandera que cuelga. <b>Capa:</b> bandera en 3 poses de tela."),
    ("21*", "IV", "La tarjeta", "Secuencia", "Tarjeta de miembro de cartulina, <b>sin texto</b>, con el emblema. <b>3 poses:</b> frente · de canto · reverso con una <b>X roja</b>. Más una mano que la recibe."),
    ("22*", "IV", "El guardia", "PNG alfa", "Las tres poses de la hoja de reparto. En la segunda, un paso detrás del profesor."),
    ("23", "IV", "El delator", "Secuencia", "Un alumno susurra al oído de otro, ambos de perfil. <b>2 poses.</b> La sombra en la pared es más grande que ellos."),
    ("24*", "IV", "El patio desde arriba", "Fondo + PNG", "Vista cenital del patio, césped y senderos. PNG: <b>8 figuras vistas desde arriba</b> en ropa de color y las mismas en turquesa. En código las multiplicamos hasta 200."),
]
PIEZAS3 = [
    ("25*", "V", "La que pregunta", "PNG alfa", "Las cinco poses de la hoja de reparto. En la segunda está de pie, sola, y el resto del curso sentado y de espaldas en turquesa (PNG aparte)."),
    ("26", "V", "La biblioteca", "Fondo + PNG", "Biblioteca escolar vacía, mesas largas, un rayo de sol con polvo. PNG: la bibliotecaria en dos poses."),
    ("27", "V", "El auto de madrugada", "Fondo 4K", "Estacionamiento del liceo antes del amanecer, un auto familiar de los 60 con las luces prendidas. <b>Capas:</b> luces y neblina."),
    ("28*", "V", "Los carteles", "Fondo + PNG", "El pasillo de la pieza 19, mismo encuadre, de madrugada. PNG: papá en la escalera, alumna abajo, y 6 carteles <b>amarillos</b> con una ola rota pintada a mano, <b>sin texto</b>."),
    ("29", "V", "Carteles arrancados", "Secuencia", "Mano en manga turquesa que arranca un cartel. <b>3 poses:</b> toma · rompe · papel cae. Más pedazos sueltos para el suelo."),
    ("30*", "VI", "Lo que mostró el proyector", "Fondo 4K", "Multitud inmensa de noche, vista de espaldas, con columnas de luz hacia el cielo y banderas <b>completamente lisas</b>. Blanco y negro. <b>Sin ningún símbolo nazi ni líder reconocible.</b>"),
    ("31*", "VI", "No hay líder", "PNG alfa", "El profesor a contraluz delante de la pantalla, de frente al público: solo silueta. <b>2 poses:</b> firme · hombros caídos."),
    ("32", "VI", "La sala después", "Fondo 4K", "El encuadre exacto de 01, vacío: sillas caídas, tarjetas en el suelo, luz de día por la puerta. PNG: el guardia, llorando."),
    ("33", "VII", "El diario escolar", "PNG alfa", "Diario tabloide doblado, columnas de <b>manchas grises en vez de texto</b> y un recuadro vacío para foto."),
    ("34*", "VII", "La última foto", "PNG alfa", "Plano medio de una fila de alumnos haciendo el saludo. <b>La del centro es Nora</b>, sin lentes, convencida. En color; el blanco y negro va en código. Es la imagen más importante del video."),
    ("35*", "VII", "La misma sala, hoy", "Fondo + PNG", "El encuadre exacto de 10, en 2026. PNG: cinco alumnos actuales mirando el celular, todos en la misma pose, con la cara iluminada."),
]

PROMPT = ("Escena de maqueta hecha a mano en plastilina, estilo stop-motion cinematográfico. Personajes con cabeza algo grande, ojos redondos expresivos, "
          "huellas de dedos visibles en la arcilla y ropa con textura de tela real. Utilería en miniatura de California, 1967. Luz [LUZ DEL CAPÍTULO], "
          "color dominante [COLOR DEL CAPÍTULO]. Lente de 50 mm, poca profundidad de campo, sombras suaves. Encuadre horizontal 16:9. "
          "Sin texto, sin letras, sin logos, sin marcas de agua, sin símbolos políticos.")


def filas(piezas):
    h = '<table class="pz"><tr><th style="width:5%">#</th><th style="width:8%">Capítulo</th><th style="width:17%">Pieza</th><th style="width:10%">Tipo</th><th>Descripción y capas separadas para animar</th></tr>'
    for n, cap, nom, tipo, d in piezas:
        est = ' <span class="star">★</span>' if n.endswith("*") else ""
        h += f'<tr><td class="n">{n.strip("*")}{est}</td><td>{cap}</td><td><b>{nom}</b></td><td class="t">{tipo}</td><td>{d}</td></tr>'
    return h + "</table>"


FASES = [("I · Una clase normal", "Colores mezclados, cuerpos chuecos, sol de tarde.", "Cámara en mano, a la altura de los ojos."),
         ("II · Disciplina", "Primera prenda turquesa. Se ordenan los pupitres.", "La cámara se apoya. Encuadres más rectos."),
         ("III · Comunidad", "Casi la mitad viste turquesa. La luz se enfría.", "Simetría. Aparecen los saludos."),
         ("IV · Acción", "Quedan dos colores distintos. Sombras largas.", "Contrapicado: el grupo se ve más grande."),
         ("VI · La reunión", "Un solo color y un solo gesto.", "Simetría total. Cámara inmóvil.")]

BOCETOS = [(cuadro_pantalla, "01 · La espera", "Abre el video. La pantalla es la única luz. Cabezas en siluetas, sin caras."),
           (cuadro_cuarto, "04 · El cuarto rojo", "Todo en rojo y negro. La bandeja es el punto más claro."),
           (lambda: aula(0), "10 · La clase, antes", "Desorden y luz cálida. Tiene que dar ganas de estar ahí."),
           (cuadro_pie, "25 · La que pregunta", "Un punto amarillo en una masa turquesa. Es la única cara que vemos."),
           (cuadro_pasillo, "28 · Los carteles", "Pasillo frío, puerta cálida al fondo. Los carteles, más altos que cualquiera."),
           (cuadro_haz, "30 · El proyector", "El público a contraluz repite las filas de la multitud proyectada."),
           (cuadro_foto, "34 · La última foto", "La misma fila de siempre. El recuadro muestra a quién mira la cámara."),
           (cuadro_2026, "35 · Hoy", "Mismo encuadre que la 10. Nadie los obliga, y todos hacen lo mismo.")]


def pagina(n, kick, tit, cuerpo):
    return (f'<div class="pag"><div class="kick">{kick}</div><h2>{tit}</h2><hr class="l"><div class="cont">{cuerpo}</div>'
            f'<div class="pie"><span>GAMIAULA / YOUTUBE 04 · BRIEF DE ARTE</span><span>{n:02d}</span></div></div>')


CSS = """
@font-face { font-family: Barlow; src: url('../fonts/BarlowCondensed-Bold.ttf'); font-weight: 700; }
@font-face { font-family: Barlow; src: url('../fonts/BarlowCondensed-SemiBold.ttf'); font-weight: 600; }
@font-face { font-family: DMSans; src: url('../fonts/DMSans.ttf'); font-weight: 100 1000; }
@font-face { font-family: DMMono; src: url('../fonts/DMMono-Regular.ttf'); font-weight: 400; }
@font-face { font-family: DMMono; src: url('../fonts/DMMono-Medium.ttf'); font-weight: 500; }
@page { size: A4 landscape; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: DMSans, sans-serif; color: #EDE6D6; background: #101316; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.pag { width: 297mm; height: 209.9mm; padding: 11mm 14mm; position: relative; page-break-after: always; overflow: hidden; background: #101316; }
.pag:last-child { page-break-after: auto; }
.pie { position: absolute; left: 14mm; right: 14mm; bottom: 6mm; border-top: 1px solid #2b3036; padding-top: 5px; display: flex; justify-content: space-between; font-family: DMMono; font-size: 9.5px; letter-spacing: 1.2px; color: #8c9396; }
.kick { font-family: DMMono; font-size: 11px; letter-spacing: 1.6px; color: #F2B632; text-transform: uppercase; }
h1 { font-family: Barlow; font-weight: 700; font-size: 82px; line-height: .93; margin: 0; }
h2 { font-family: Barlow; font-weight: 700; font-size: 38px; margin: 2px 0 8px; line-height: 1; }
h3 { font-family: Barlow; font-weight: 600; font-size: 21px; margin: 11px 0 5px; line-height: 1.1; }
hr.l { border: 0; border-top: 1px solid #2b3036; margin: 0 0 11px; }
p, li { font-size: 12.6px; line-height: 1.48; color: #cfd0c8; margin: 0 0 7px; }
p.intro { font-size: 14px; max-width: 880px; margin-bottom: 11px; }
ul { margin: 3px 0 0 16px; padding: 0; } li { margin-bottom: 4px; }
b { color: #F3EDDF; }
.g2 { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; } .g3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; }
.caja { border: 1px solid #2b3036; border-radius: 6px; padding: 11px 14px; background: #161a1e; }
.caja p:last-child, .alerta p { margin: 0; }
.alerta { background: #1d1b14; padding: 10px 14px; border-radius: 6px; border: 1px solid #5c4a1c; } .alerta.roja { background: #221312; border-color: #6d2824; }
table { width: 100%; border-collapse: collapse; }
th { font-family: DMMono; font-weight: 500; font-size: 9.5px; letter-spacing: .8px; text-transform: uppercase; color: #F2B632; text-align: left; padding: 5px 7px; border-bottom: 1px solid #3b4147; }
td { font-size: 11.6px; line-height: 1.4; padding: 6px 7px; border-bottom: 1px solid #23282d; vertical-align: top; color: #d5d5cc; }
.pz td { font-size: 11.5px; padding: 6.4px 7px; }
td.n { font-family: DMMono; color: #F2B632; white-space: nowrap; } td.t { font-family: DMMono; font-size: 10px; color: #a3aaab; }
.star { color: #F2B632; }
.esc { font-family: DMMono; font-size: 9.6px; color: #98a0a2; line-height: 1.3; display: block; margin-top: 2px; }
.capitulo { display: grid; grid-template-columns: 30px 1fr; gap: 6px; margin-bottom: 6px; } .capitulo .k { font-family: DMMono; font-size: 11px; color: #F2B632; padding-top: 2px; } .capitulo .x { font-size: 12.3px; line-height: 1.42; color: #cfd0c8; }
.fuentes { font-size: 10.4px; line-height: 1.45; color: #98a0a2; margin-top: 12px; } .fuentes b { color: #cfd0c8; }
.cuadro { width: 100%; display: block; border-radius: 5px; } .mano { width: 100%; display: block; border-radius: 5px; }
.bt { font-family: Barlow; font-weight: 600; font-size: 17px; margin: 6px 0 1px; } .bd { font-size: 11.2px; line-height: 1.38; color: #b9beba; margin: 0; }
.g4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 13px 14px; } .g5 { display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; }
.ref img { width: 100%; display: block; border-radius: 5px; }
.sw { height: 50px; border-radius: 4px; border: 1px solid #ffffff1c; } .hex { font-family: DMMono; font-size: 11px; margin-top: 4px; } .uso { font-size: 10.8px; line-height: 1.3; color: #a9afad; }
.prompt { font-family: DMMono; font-size: 11px; line-height: 1.5; color: #dfe3dc; margin: 0; }
.check li { list-style: none; margin-left: -16px; } .check li::before { content: "☐  "; color: #F2B632; }
code { font-family: DMMono; font-size: 11px; color: #EDE6D6; }
"""


# Agranda el contenido de cada página hasta llenar el alto disponible (máximo 1,25).
AJUSTE = """document.fonts.ready.then(() => document.querySelectorAll('.pag').forEach(g => {
  const q = g.querySelector('.cont'), pie = g.querySelector('.pie'); if (!q) return;
  let z = 1; const cabe = () => q.getBoundingClientRect().bottom < pie.getBoundingClientRect().top - 14;
  while (z < 1.25) { q.style.zoom = z + .01; if (!cabe()) { q.style.zoom = z; break; } z += .01; }
}));"""


def construir():
    pags = [f"""<div class="pag" style="padding:0;display:grid;grid-template-columns:1fr 1fr"><div style="padding:15mm 12mm 13mm 15mm;display:flex;flex-direction:column;justify-content:space-between">
<div><div class="kick">GamiAula / YouTube 04</div><div style="font-weight:700;font-size:20px;margin-top:16px">Brief de arte para diseño</div></div>
<div><h1>El profesor que convirtió su clase en una dictadura</h1><p style="font-size:17px;margin:20px 0 0;color:#EDE6D6">La Tercera Ola, California, 1967</p></div>
<div><p style="font-size:13.5px">La misma plastilina de los videos 1, 2 y 3 en un mundo nuevo: un liceo californiano lleno de sol que pierde sus colores, uno por uno, dentro de un cuarto oscuro donde una alumna revela las fotos.</p>
<div class="kick" style="margin-top:14px">35 piezas · 16:9 · 8 a 9 min</div></div></div><div style="height:210mm;overflow:hidden">{portada()}</div></div>"""]
    pags.append(pagina(2, "La historia", "Qué contamos y cómo lo contamos", HISTORIA))
    pags.append(pagina(3, "Verificación", "Qué está respaldado y qué se discute", VERDAD))
    tabla = '<table><tr><th style="width:7%">Tiempo</th><th style="width:37%">Visual (pieza)</th><th style="width:21%">Sonido</th><th>Locución (borrador)</th></tr>' + "".join(
        f'<tr><td class="n">{a}</td><td>{b}</td><td>{s}</td><td>{l}</td></tr>' for a, b, s, l in GANCHOS) + "</table>"
    pags.append(pagina(4, "Retención", "Los ganchos: qué se ve, qué se oye, qué se dice",
        '<p>El primer minuto decide si el espectador se queda. Las piezas con <span class="star">★</span> en la lista cargan un gancho o un giro: son las que más se ven y tienen prioridad de calidad.</p>' + tabla +
        """<div class="g3" style="margin-top:14px">
<div class="caja"><h3 style="margin-top:0">Re-enganche en cada capítulo</h3><p>Una foto nueva cae en la bandeja y tarda en aparecer. El espectador adivina qué es antes de verla entera.</p></div>
<div class="caja"><h3 style="margin-top:0">Lazos abiertos</h3><p>1. ¿Quién es el líder que esperan? (cap. VI) 2. ¿Qué pasó con la que preguntó? (cap. V) 3. ¿Qué hay en la foto que Nora no quiere revelar? (final)</p></div>
<div class="caja"><h3 style="margin-top:0">Planos espejo: deben calzar</h3><p>Misma cámara, altura y puntos de fuga, porque se funden uno en otro: <b>10 y 35</b> (sala 1967 y hoy), <b>01 y 32</b> (reunión llena y vacía), <b>19 y 28</b> (pasillo de día y de madrugada), <b>01 y 30</b> (alumnos y multitud).</p></div></div>"""))
    refs = "".join(f'<div><img src="ref/{f}.jpg"><p class="bt">{t}</p><p class="bd">{d}</p></div>' for f, t, d in [
        ("v3_aula_2026", "Se mantiene", "Plastilina, ojos redondos, ropa con textura real."),
        ("v2_aula", "No repetir", "Sala rural de madera ni niños chicos."),
        ("v2_sala_proyeccion", "No repetir", "Butacas de cine ni haz de proyector como marco."),
        ("v3_archivo", "No repetir", "Mesa cenital, lámpara verde, sellos ni guantes.")])
    pags.append(pagina(5, "Línea artística", "Misma plastilina, cuarto mundo", f'<div class="g4 ref" style="margin-bottom:12px">{refs}</div>' + """
<table><tr><th style="width:14%"></th><th>Regla para el video 4</th></tr>
<tr><td><b>Idea central</b></td><td><b>El uniforme no se impone, se contagia.</b> Nadie obliga a usar turquesa. Aparece en una prenda, luego en otra, hasta que la sala entera es de un color. Lo que asusta es que se ve ordenado y bonito.</td></tr>
<tr><td><b>Dos mundos</b></td><td><b>Cuarto oscuro</b> (presente del relato): solo rojos y negros, espacio angosto, planos cerrados. <b>Liceo de 1967</b> (las fotos): sol de California, mostaza, coral, verde y madera clara, que se enfría capítulo a capítulo.</td></tr>
<tr><td><b>Forma</b></td><td><b>La curva de la ola.</b> Está en la mano del saludo, en las filas de cabezas, en la cortina, en el emblema. Al principio nadie la nota. La resistencia usa la forma contraria: <b>papel rasgado y ángulos rectos</b>.</td></tr>
<tr><td><b>Luz</b></td><td>I: sol cálido lateral. II y III: más pareja y blanca. IV: contraluz con sombras largas. V: madrugada azul con una puerta dorada. VI: solo la pantalla. VII: rojo, y al final luz fría de celulares.</td></tr>
<tr><td><b>Época</b></td><td>California, 1967: pupitres con paleta, casilleros, cotelé, cuadros, cintillos, lentes gruesos. Liceo público común, sin estética hippie ni de colegio privado.</td></tr>
<tr><td><b>Tono</b></td><td>Inquietante sin ser terror. Los personajes no son malos: están contentos de pertenecer a algo. Sin violencia ni sangre.</td></tr>
<tr><td><b>Gráfica</b> <span class="esc">en código</span></td><td>Lemas a tiza, títulos, nombres, fechas, nieve de la tele, grano, revelado y manchas de las fotos. <b>El arte va sin texto.</b></td></tr></table>"""))
    fases = "".join(f'<div>{aula(i)}<p class="bt">{t}</p><p class="bd">{d}</p><p class="bd" style="margin-top:4px;color:#7FC4C9">{k}</p></div>' for i, (t, d, k) in enumerate(FASES))
    sw = "".join(f'<div><div class="sw" style="background:{h}"></div><div class="hex">{h}</div><div class="uso">{u}</div></div>' for h, u in [
        ("#2A8C94", "Turquesa Ola: el movimiento"), ("#17525A", "Ola en sombra"), ("#F2B632", "Amarillo: resistencia"), ("#C22F2A", "Rojo: cuarto oscuro y la X"), ("#2A0705", "Rojo negro: sombras"),
        ("#D9912F", "Mostaza 1967"), ("#C8553D", "Coral 1967"), ("#5E8C4A", "Verde 1967"), ("#E9CF97", "Pared con sol"), ("#C9DCDD", "Luz de televisor")])
    pags.append(pagina(6, "Línea artística", "La sala que pierde sus colores",
        '<p class="intro">Es el recurso visual más importante del video. El mismo encuadre de la sala, cinco veces. El espectador tiene que sentir el cambio antes de que el narrador lo diga.</p>'
        f'<div class="g5">{fases}</div><h3 style="margin-top:18px">Paleta</h3><div style="display:grid;grid-template-columns:repeat(10,1fr);gap:9px">{sw}</div>'
        """<div class="g2" style="margin-top:14px"><div class="alerta"><p><b>Amarillo reservado.</b> Desde el capítulo II, el amarillo #F2B632 solo aparece en la alumna que pregunta y en sus carteles. Nora usa un mostaza más apagado (#D9912F): está en el medio.</p></div>
<div class="alerta roja"><p><b>Rojo reservado.</b> Fuera del cuarto oscuro, el único rojo intenso es la X de las tarjetas. No usar rojo en ropa, afiches ni casilleros. Combinado con negro y blanco recordaría a la bandera nazi.</p></div></div>"""))
    pags.append(pagina(7, "Línea artística", "Ocho encuadres clave",
        '<p>Bocetos de composición y color. Muestran dónde va cada cosa y qué domina el cuadro. El acabado final es plastilina, como en los videos anteriores.</p><div class="g4" style="gap:18px 14px;margin-top:12px">' +
        "".join(f'<div>{f()}<p class="bt">{t}</p><p class="bd">{d}</p></div>' for f, t, d in BOCETOS) + "</div>"
        '<div class="alerta" style="margin-top:20px"><p><b>Margen para textos:</b> dejar libre el 16 % inferior de cada fondo (subtítulos) y alguna zona tranquila arriba o a un costado para los rótulos. Nada importante pegado al borde.</p></div>'))
    pags.append(pagina(8, "Reparto", "Personajes y hojas de referencia",
        '<table><tr><th style="width:17%">Personaje</th><th style="width:46%">Descripción</th><th>Hoja de referencia (un PNG con alfa por pose)</th></tr>' +
        "".join(f'<tr><td><b>{a}</b><span class="esc">{b}</span></td><td>{d}</td><td>{e}</td></tr>' for a, b, d, e in CASTING) + "</table>"
        '<div class="g2" style="margin-top:13px"><div class="alerta"><p><b>Partir por aquí.</b> Conviene aprobar primero las hojas de Nora, el profesor y la alumna que pregunta. Con esas tres fijas, el resto de las piezas sale parejo.</p></div>'
        '<div class="alerta"><p><b>Edad:</b> son adolescentes de 15 y 16 años. Más altos y delgados que los niños del video 2, con la proporción de Martina en el video 3.</p></div></div>'))
    emb = svg(onda(45, 122, 2.15, "#EDE6D6", 4.2), OLA, 240, 180) + ""
    emb2 = svg(f'<g transform="rotate(-3 120 90)">{r(50,14,140,152,AMARILLO)}{onda(66,118,1.6,"#5a3a06",4.4)}{p("M122 10 l-12 34 l18 26 l-16 32 l14 28 l-10 40", trazo="#191d22", g=6)}</g>', "#191d22", 240, 180)
    pags.append(pagina(9, "Símbolos", "El emblema, el saludo y lo que no puede aparecer", f"""
<div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr 1fr;gap:12px;align-items:start">
<div>{emb}<p class="bt">Emblema de la Ola</p><p class="bd">Tres crestas, la tercera más grande. Diseño nuestro, no histórico.</p></div>
<div>{emb2}<p class="bt">Marca de los Rompeolas</p><p class="bd">La misma ola partida por un rasgado. Pintada a mano.</p></div>
<div>{saludo(0)}<p class="bt">Saludo, pose a</p><p class="bd">Mano abierta, relajada.</p></div>
<div>{saludo(1)}<p class="bt">Saludo, pose b</p><p class="bd">Los dedos se curvan juntos hacia un lado.</p></div>
<div>{saludo(2)}<p class="bt">Saludo, pose c</p><p class="bd">Codo doblado, mano curva a la altura del hombro o de la cabeza.</p></div></div>
<div class="g2" style="margin-top:18px"><div class="caja"><h3 style="margin-top:0;color:#7FC4C9">Así sí</h3><ul>
<li>El codo siempre <b>doblado</b> y la mano <b>curva</b>, cerca del hombro o de la cabeza. Así lo describen el profesor y los exalumnos.</li>
<li>Emblema en turquesa y crema, con formas redondas.</li>
<li>La Alemania nazi se entiende por la <b>escala</b>: multitud de espaldas, filas, columnas de luz, blanco y negro.</li>
<li>Banderas de una sola tela lisa, sin dibujo.</li></ul></div>
<div class="caja"><h3 style="margin-top:0;color:#E58A80">Así no</h3><ul>
<li><b>Brazo estirado</b> hacia adelante o hacia arriba, ni siquiera a medias.</li>
<li>Esvásticas, águilas, runas, calaveras, uniformes nazis ni retratos de Hitler.</li>
<li>Emblema en círculo blanco sobre rojo, ni brazalete rojo.</li>
<li>Fotogramas o afiches de las películas «The Wave» (1981) y «Die Welle» (2008), ni su logo.</li>
<li>Insignia, mascota o nombre del liceo real.</li></ul></div></div>
<div class="alerta" style="margin-top:14px"><p><b>Por qué importa:</b> el tema es histórico y educativo, pero esos símbolos pueden limitar el alcance o la monetización del video y son ilegales en algunos países. Además, la historia funciona mejor sin ellos: asusta porque se parece a una clase común.</p></div>"""))
    pags.append(pagina(10, "Lista de piezas · 1 de 3", "La pantalla, el cuarto rojo y la clase", filas(PIEZAS1)))
    pags.append(pagina(11, "Lista de piezas · 2 de 3", "Disciplina, comunidad y acción", filas(PIEZAS2)))
    pags.append(pagina(12, "Lista de piezas · 3 de 3", "Los Rompeolas, la reunión y el negativo", filas(PIEZAS3) +
        '<div class="g2" style="margin-top:14px"><div class="alerta"><p><b>Si hay que priorizar,</b> partir por 01, 05, 10, 14, 17, 25, 28 y 34. Con esas ocho y las hojas de reparto ya se puede armar una previa.</p></div>'
        '<div class="alerta"><p><b>Lo hacemos en código:</b> título, lemas a tiza, nieve de la tele, revelado, manchas, grano, multiplicar alumnos, cambios de luz y movimientos de cámara.</p></div></div>'))
    pags.append(pagina(13, "Entrega", "Cómo entregar las imágenes", f"""<div class="g2"><div>
<h3 style="margin-top:0">Formatos</h3><ul>
<li><b>Fondos:</b> PNG de 3840 × 2160 px (16:9), sin texto pegado.</li>
<li><b>Recortes:</b> PNG con transparencia real, sin damero, sin halo y sin fondo gris. Personajes de al menos 2000 px de alto.</li>
<li><b>Capas:</b> cada parte móvil en su propio PNG, con el mismo lienzo que su pieza.</li>
<li><b>Secuencias</b> (03, 05, 14, 15, 17, 21, 23, 29): un PNG por pose, mismo lienzo y personaje en la misma posición. Solo cambia lo que se mueve.</li>
<li><b>Nombres:</b> número y nombre de la lista, con letra para cada pose: <code>14_postura_a.png</code>, <code>02_televisor_vidrio.png</code>, <code>ref_nora_espaldas.png</code>.</li></ul>
<div class="alerta roja" style="margin-top:10px"><p><b>Lo más importante:</b> enviar los <b>archivos sueltos en un .zip</b>, además del PDF catálogo. En los videos anteriores las imágenes del PDF llegaron comprimidas, y en el video 3 varias llegaron solo como miniatura.</p></div>
<h3>Texto base para generar imágenes con IA</h3><div class="caja"><p class="prompt">{PROMPT}</p></div>
<p class="bd" style="margin-top:7px">Agregar después la descripción de la pieza y adjuntar la hoja de referencia del personaje. Para los recortes, pedir fondo transparente o liso y recortar después.</p>
</div><div><h3 style="margin-top:0">Lista de control antes de enviar</h3><ul class="check">
<li>35 piezas numeradas, con todas las capas y poses que pide cada una.</li>
<li>Hojas de referencia de los siete personajes o grupos.</li>
<li>Los 8 alumnos del curso en ropa de color y en ropa turquesa.</li>
<li>Planos espejo calzados: 10/35, 01/32, 19/28, 01/30.</li>
<li>Saludo con el codo doblado en todas las piezas.</li>
<li>Amarillo solo en la alumna y sus carteles, desde el capítulo II.</li>
<li>Rojo intenso solo en el cuarto oscuro y en la X.</li>
<li>Ningún símbolo nazi, ni siquiera de fondo o borroso.</li>
<li>Sin parecido con fotos de las personas reales.</li>
<li>Sin texto legible, marcas, números ni calendarios.</li>
<li>Ningún personaje ni fondo repetido de los videos 1, 2 y 3.</li>
<li>Nora reconocible en la pieza 34, aunque esté sin lentes.</li>
<li>Fondos en 4K, recortes con alfa real y .zip con los archivos sueltos.</li></ul>
<div class="alerta" style="margin-top:14px"><p><b>Qué sigue:</b> mientras se hace el arte, escribimos el guion definitivo y el PDF de locución. Cuando lleguen las imágenes, armamos la dirección de edición y el video.</p></div></div></div>"""))
    html = DOCS / f"{NOMBRE}.html"
    html.write_text(f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>GamiAula YT04 · Brief de arte</title><style>{CSS}</style></head><body>{"".join(pags)}<script>{AJUSTE}</script></body></html>', encoding="utf-8")
    subprocess.run(["node", str(RAIZ / "tools/html_a_pdf.js"), str(html), str(DOCS / f"{NOMBRE}.pdf")], check=True)


if __name__ == "__main__":
    construir()
