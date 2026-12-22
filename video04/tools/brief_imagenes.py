"""Genera el brief detallado de imágenes del video 4: PDF para diseño y TXT con los prompts completos para copiar.

Uso: python3 tools/brief_imagenes.py     (los datos están en piezas.py)
"""
import subprocess

import brief_arte as B
from piezas import BASE, CIERRE, COMPLETA, CURSO, FONDO, LUZ, PIEZAS, POSES_CURSO, RECORTE, REPARTO, SALUDO

NOMBRE = "GamiAula_YT04_Brief_Imagenes"
CSS = B.CSS + """
.pza { border: 1px solid #2b3036; border-radius: 6px; background: #161a1e; padding: 11px 14px; margin-bottom: 11px; display: grid; grid-template-columns: 1.32fr 1fr; gap: 4px 20px; }
.pza .cab { grid-column: 1 / 3; display: flex; align-items: baseline; gap: 10px; border-bottom: 1px solid #2b3036; padding-bottom: 6px; margin-bottom: 4px; }
.pza .num { font-family: DMMono; font-size: 15px; color: #F2B632; } .pza .nom { font-family: Barlow; font-weight: 700; font-size: 23px; line-height: 1; } .pza .tip { font-family: DMMono; font-size: 10px; color: #a3aaab; margin-left: auto; }
.eti { font-family: DMMono; font-size: 9.5px; letter-spacing: .8px; text-transform: uppercase; color: #F2B632; margin: 5px 0 2px; }
.pza p { font-size: 11.8px; line-height: 1.43; margin: 0 0 3px; } .pza p.pr { color: #EDE6D6; }
.arch { font-size: 11.2px; line-height: 1.38; color: #cfd0c8; margin: 0 0 3px; padding-left: 10px; text-indent: -10px; } .arch code { font-size: 10.6px; color: #9FD0D3; }
.ojo { color: #F0C36A !important; }
.ref img { height: 150px; object-fit: cover; }
"""


def arch(lista):
    return "".join(f'<p class="arch"><code>{a}</code> · {d}</p>' for a, d in lista)


def tarjeta(p):
    n, est, cap, nom, tipo, _, luz, pr, fs, mov, ojo = p
    return (f'<div class="pza"><div class="cab"><span class="num">{n}{" ★" if est else ""}</span><span class="nom">{nom}</span><span class="tip">{tipo.upper()} · {cap}</span></div>'
            f'<div><div class="eti">Prompt</div><p class="pr">{pr} {LUZ[luz]}</p></div>'
            f'<div><div class="eti">Archivos</div>{arch(fs)}<div class="eti">Cómo se anima</div><p>{mov}</p>{f"<p class=ojo>Ojo: {ojo}</p>" if ojo else ""}</div></div>')


def total(ls):
    n = 0
    for a, _ in ls:
        if " a " in a:
            ini, fin = a.split(" a ")
            n += ord(fin[-1]) - ord(ini[-1]) + 1
        else:
            n += 1
    return n


def construir():
    imgs = sum(total(p[8]) for p in PIEZAS)
    ref = sum(len(r[4]) for r in REPARTO) + len(CURSO) * len(POSES_CURSO)
    est = [p[0] for p in PIEZAS if p[1]]
    pags = [f"""<div class="pag" style="padding:0;display:grid;grid-template-columns:1fr 1fr"><div style="padding:15mm 12mm 13mm 15mm;display:flex;flex-direction:column;justify-content:space-between">
<div><div class="kick">GamiAula / YouTube 04</div><div style="font-weight:700;font-size:20px;margin-top:16px">Brief detallado de imágenes</div></div>
<div><h1>El profesor que convirtió su clase en una dictadura</h1><p style="font-size:17px;margin:20px 0 0;color:#EDE6D6">La Tercera Ola, California, 1967</p></div>
<div><p style="font-size:13.5px">Cada pieza con su prompt, los archivos que necesito y cómo se va a mover en el video. Mismo formato de los videos 1, 2 y 3: fondos 4K y recortes animables.</p>
<div class="kick" style="margin-top:14px">{len(PIEZAS)} piezas · {len(REPARTO)} personajes y un curso de 8 · 16:9</div></div></div><div style="height:210mm;overflow:hidden">{B.portada()}</div></div>"""]
    cuerpo = []
    cuerpo.append(("Antes de empezar", "Cómo usar este brief", f"""<div class="g2"><div>
<h3 style="margin-top:0">En este orden</h3><ul>
<li><b>1. Personajes</b> (páginas 5 a 7). Partir por Nora, el profesor y la alumna. Con sus láminas aprobadas, todo lo demás sale parejo.</li>
<li><b>2. Fondos que se repiten:</b> 01, 10, 19. De ellos salen la 32, la 35 y la 28 con el mismo encuadre.</li>
<li><b>3. Piezas con ★.</b> Cargan los ganchos y los giros.</li><li><b>4. El resto.</b></li></ul>
<h3>Cómo se arma cada prompt</h3><p>Texto base + prompt de la pieza + cierre. En el archivo de texto que acompaña este PDF ya vienen unidos, listos para copiar.</p>
<div class="caja"><div class="eti" style="margin-top:0">Texto base, siempre primero</div><p class="prompt">{BASE}</p></div></div><div>
<div class="caja"><div class="eti" style="margin-top:0">Cierre para fondos</div><p class="prompt">{FONDO}</p><div class="eti" style="margin-top:9px">Cierre para recortes y secuencias</div><p class="prompt">{RECORTE}</p><div class="eti" style="margin-top:9px">Cierre para imágenes completas</div><p class="prompt">{COMPLETA}</p></div>
<h3>Para que salga parejo</h3><ul>
<li>Adjuntar la lámina del personaje en cada pieza donde aparece.</li>
<li>Las poses de una secuencia se piden en la misma conversación, sobre la primera imagen: «mismo personaje, mismo tamaño y posición, solo cambia…».</li>
<li>Los planos espejo se piden adjuntando el fondo original: «mismo encuadre y misma cámara».</li></ul></div></div>"""))
    refs = "".join(f'<div><img src="ref/{f}.jpg"><p class="bt">{t}</p><p class="bd">{d}</p></div>' for f, t, d in [
        ("v1_pasillo", "Luz · video 1", "Focos cálidos, bordes oscuros, ladrillo y zócalo verde."), ("v1_personaje", "Adultos · video 1", "Rasgos marcados, ojos medianos, tela con costuras."),
        ("v2_pelea", "Jóvenes · video 2", "Gesto claro, lana y cotelé reales, manos bien hechas."), ("v2_aula", "Espacios · video 2", "Madera gastada, muros con textura, sol de ventana.")])
    cuerpo.append(("Línea artística", "El acabado: igual a los videos anteriores", f'<div class="g4 ref" style="margin-bottom:12px">{refs}</div>' + """
<table><tr><th style="width:15%"></th><th style="width:43%">Sí</th><th>No</th></tr>
<tr><td><b>Personajes</b></td><td>Adolescentes de 15 y 16 años, cerca de cinco cabezas de alto. Cada uno con cara propia.</td><td>Cabezas gigantes, ojos enormes, caras de niño chico o todas iguales.</td></tr>
<tr><td><b>Material</b></td><td>Huellas de dedos, mechones gruesos, tela real a escala.</td><td>Plástico liso, brillo de juguete, aspecto de render.</td></tr>
<tr><td><b>Época</b></td><td>Liceo público de California, 1967: cotelé, cuadros, lana, zapatillas de lona.</td><td>Estética hippie, uniforme de colegio privado, objetos modernos (salvo la 35).</td></tr>
<tr><td><b>Tono</b></td><td>Inquietante sin ser terror. Están contentos de pertenecer.</td><td>Villanos, violencia, sangre.</td></tr>
<tr><td><b>Texto</b></td><td>Todo se escribe en la edición: títulos, lemas, fechas y titulares.</td><td>Letras o números dentro de la imagen.</td></tr></table>"""))
    fases = "".join(f'<div>{B.aula(i)}<p class="bt">{t}</p><p class="bd">{d}</p></div>' for i, (t, d, k) in enumerate(B.FASES))
    sw = "".join(f'<div><div class="sw" style="background:{h}"></div><div class="hex">{h}</div><div class="uso">{u}</div></div>' for h, u in [
        ("#1F6C7C", "Turquesa: la Ola"), ("#17525A", "Ola en sombra"), ("#D9A02E", "Amarillo: la alumna y sus carteles"), ("#9A6A2A", "Mostaza de Nora"), ("#C22F2A", "Rojo: cuarto oscuro y la X"),
        ("#7E3B2C", "Ladrillo"), ("#5E7A62", "Verde de los muros"), ("#8A7448", "Ocre de casilleros"), ("#E8DFC8", "Crema"), ("#0F1116", "Fondo general")])
    cuerpo.append(("Línea artística", "Color y luz por capítulo",
        '<p>El turquesa se contagia: aparece en una prenda, después en otra, hasta que toda la sala es de un color.</p>'
        f'<div class="g5">{fases}</div><div style="display:grid;grid-template-columns:repeat(10,1fr);gap:9px;margin-top:14px">{sw}</div>'
        """<div class="g2" style="margin-top:13px"><div class="alerta"><p><b>Amarillo reservado.</b> Solo la alumna que pregunta, sus carteles y la alumna de hoy (35).</p></div>
<div class="alerta roja"><p><b>Rojo reservado.</b> El rojo intenso solo va en el cuarto oscuro y en la X de la tarjeta. Nunca en ropa, banderas ni afiches.</p></div></div>
<p style="margin-top:12px"><b>Luz:</b> una clase normal, sol cálido. Disciplina y Comunidad, mañana pareja y más fría. Acción, contraluz con sombras largas. Los Rompeolas, madrugada azul. La reunión, solo el televisor. El negativo, rojo. Hoy, luz fría.</p>"""))
    for k in (0, 1):
        q = REPARTO[:2] if k == 0 else REPARTO[2:]
        cuerpo.append((f"Personajes · {k + 1} de 3", "Nora y el profesor" if k == 0 else "La alumna, su papá, el guardaespaldas y la bibliotecaria",
            ("<p>Una lámina por personaje con todas sus poses, cuerpo entero. Después, cada pose en su propio PNG con alfa.</p>" if k == 0 else "") +
            f'<div class="{"" if k == 0 else "g2"}" style="gap:0 12px">' + "".join(
            f'<div class="pza"{"" if k == 0 else " style=display:block"}><div class="cab"><span class="nom">{n}</span></div><div><p>{f}</p><div class="eti">Prompt</div><p class="pr">Hoja de personaje: {pr}</p></div>'
            f'<div><div class="eti">Poses</div>{arch([(f"ref_{c}_{a}", d) for a, d in ps])}</div></div>' for c, n, f, pr, ps in q) + "</div>"))
    cuerpo.append(("Personajes · 3 de 3", "El curso", '<p>Ocho alumnos ficticios. Son el recurso que más se reutiliza: el curso cambia de color reemplazando a uno por vez, así que cada uno va en las mismas seis poses.</p><div class="g2"><div class="caja">' +
        '<div class="eti" style="margin-top:0">Quiénes son</div>' + arch([(c, d) for c, d in CURSO]) + '</div><div class="caja"><div class="eti" style="margin-top:0">Seis poses para cada uno</div>' +
        arch([(f"curso_c1_{a}", d) for a, d in POSES_CURSO]) + '<p style="margin-top:8px">El nombre cambia según el alumno: <code>curso_c2_…</code>, <code>curso_c3_…</code></p></div></div>'
        '<div class="g2" style="margin-top:12px"><div class="alerta"><p><b>Para que calcen:</b> los ocho a la misma escala. Las versiones de color y turquesa de una pose deben tener la misma silueta.</p></div>'
        '<div class="alerta"><p><b>Si hay que recortar trabajo:</b> partir con c1, c2, c5 y c8. Con cuatro alumnos ya se arma una sala.</p></div></div>'))
    emb = B.svg(B.onda(45, 122, 2.15, "#EDE6D6", 4.2), "#1F6C7C", 240, 180)
    emb2 = B.svg(f'<g transform="rotate(-3 120 90)">{B.r(50, 14, 140, 152, "#D9A02E")}{B.onda(66, 118, 1.6, "#5a3a06", 4.4)}{B.p("M122 10 l-12 34 l18 26 l-16 32 l14 28 l-10 40", trazo="#191d22", g=6)}</g>', "#191d22", 240, 180)
    cuerpo.append(("Símbolos", "El emblema, el saludo y lo que no puede aparecer", f"""<div class="g5" style="align-items:start">
<div>{emb}<p class="bt">Emblema de la Ola</p><p class="bd">Tres crestas, la tercera más grande. Diseño nuestro.</p></div><div>{emb2}<p class="bt">Los Rompeolas</p><p class="bd">La misma ola partida por un rasgado.</p></div>
<div>{B.saludo(0)}<p class="bt">Saludo a</p><p class="bd">Mano abierta, relajada.</p></div><div>{B.saludo(1)}<p class="bt">Saludo b</p><p class="bd">Los dedos se curvan juntos.</p></div><div>{B.saludo(2)}<p class="bt">Saludo c</p><p class="bd">Codo doblado, mano curva.</p></div></div>
<div class="caja" style="margin-top:14px"><div class="eti" style="margin-top:0">Texto del saludo, para copiar</div><p class="prompt">{SALUDO[0].upper() + SALUDO[1:]}.</p></div>
<div class="alerta roja" style="margin-top:12px"><p><b>No puede aparecer:</b> brazo estirado, ni a medias. Esvásticas, águilas, uniformes nazis ni retratos de Hitler. Emblema en círculo blanco sobre rojo. Imágenes o logos de las películas «The Wave» y «Die Welle». Nombre o insignia del liceo real. Parecido con fotos de Ron Jones o Sherry Tousley.</p></div>
<div class="alerta" style="margin-top:12px"><p><b>Por qué importa:</b> esos símbolos pueden limitar el alcance o la monetización del video, y la historia asusta más si parece una clase común.</p></div>"""))
    tit = ["La pantalla", "Caras y cuarto oscuro", "La bandeja y Nora", "Fotos y negativos", "La cámara y la sala", "La pregunta", "Disciplina", "Pies, manos y cronómetro", "La mano y la ola",
           "El pasillo y la bandera", "La tarjeta y el guardaespaldas", "El delator y el patio", "La que pregunta", "Madrugada", "Cartel arrancado y proyector", "No hay líder", "El diario y la última foto", "Hoy, y el que grita"]
    grupos = [(PIEZAS[2 * k:2 * k + 2], t) for k, t in enumerate(tit)]
    for g, t in grupos:
        cuerpo.append((f"Piezas {g[0][0]} y {g[-1][0]}", t, "".join(tarjeta(p) for p in g)))
    cuerpo.append(("Entrega", "Cómo mandarme las imágenes", f"""<div class="g2"><div><h3 style="margin-top:0">Formatos</h3><ul>
<li><b>Fondos e imágenes completas:</b> PNG de 3840 × 2160 px.</li><li><b>Recortes:</b> PNG con transparencia real, sin damero ni halo. Personajes de 2000 px de alto o más.</li>
<li><b>Poses de una secuencia:</b> un PNG por pose, todos con el mismo lienzo.</li><li><b>Nombres:</b> los que aparecen en cada pieza.</li></ul>
<div class="alerta roja" style="margin-top:10px"><p><b>Lo más importante:</b> mandar los <b>archivos sueltos en un .zip</b>. El PDF sirve como catálogo, pero comprime las imágenes.</p></div>
<h3>Lo que hago yo en la edición</h3><p>Título, lemas a tiza, cifras, rótulos, subtítulos, nieve del televisor, revelado, manchas, grano, polvo, neblina, sombras, multiplicar alumnos, cambios de luz y movimientos de cámara.</p>
<h3>Si quieres partir de a poco</h3><p>Con las láminas de Nora, el profesor y la alumna, más las piezas <b>01, 05, 10, 14, 17, 19, 25 y 34</b>, ya puedo armar una previa.</p></div>
<div><h3 style="margin-top:0">Revisar antes de mandar</h3><ul class="check"><li>Mismos rostros y ropa en todas las piezas de cada personaje.</li><li>Encuadres espejo calzados: 01 con 32, 10 con 35, 19 con 28.</li><li>Saludo con el codo doblado en todas.</li>
<li>Turquesa solo en la Ola. Amarillo solo en la alumna, sus carteles y la 35.</li><li>Rojo intenso solo en el cuarto oscuro y en la X.</li><li>Sin letras, números, marcas ni símbolos políticos.</li><li>Manos con cinco dedos y bien formadas.</li>
<li>Papel y fotos en blanco en la 05 y la 07.</li><li>Nora se reconoce en la 34, aunque esté sin lentes.</li><li>Franja inferior despejada en los fondos.</li><li>Recortes con alfa real, sin bordes grises.</li></ul>
<div class="alerta" style="margin-top:14px"><p><b>Total:</b> {imgs} archivos de piezas y {ref} poses de personajes. Las poses se generan por lámina, así que son muchas menos imágenes que pedir.</p></div></div></div>"""))
    pags += [B.pagina(k + 2, a, b, c).replace("BRIEF DE ARTE", "BRIEF DE IMÁGENES") for k, (a, b, c) in enumerate(cuerpo)]
    html = B.DOCS / f"{NOMBRE}.html"
    html.write_text(f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>GamiAula YT04 · Brief de imágenes</title><style>{CSS}</style></head><body>{"".join(pags)}<script>{B.AJUSTE.replace('1.25', '1.45')}</script></body></html>', encoding="utf-8")
    subprocess.run(["node", str(B.RAIZ / "tools/html_a_pdf.js"), str(html), str(B.DOCS / f"{NOMBRE}.pdf")], check=True)

    # prompts completos
    t = ["LA TERCERA OLA · PROMPTS PARA COPIAR", "Cada bloque PROMPT está completo. Las variantes se piden después, en la misma conversación, con la primera imagen adjunta.", ""]
    t += ["=" * 60, "PERSONAJES", "=" * 60, ""]
    for c, n, f, pr, ps in REPARTO:
        t += [f"--- {n.upper()} ---", "", "PROMPT:", f"{BASE} Hoja de personaje: {pr} El mismo personaje repetido en {len(ps)} poses de cuerpo entero, separadas entre sí, a la misma escala: " + "; ".join(f"({k + 1}) {d}" for k, (_, d) in enumerate(ps)) + f". {LUZ['neutra']} {RECORTE}", "", "ARCHIVOS:"]
        t += [f"  {k + 1}. ref_{c}_{a}.png" for k, (a, _) in enumerate(ps)] + [""]
    for c, d in CURSO:
        q = "; ".join(f"({k + 1}) {x}" for k, (_, x) in enumerate(POSES_CURSO)).replace("haciendo el saludo de la Ola", SALUDO)
        t += [f"--- CURSO {c.upper()} ---", "", "PROMPT:", f"{BASE} Hoja de personaje: adolescente de 15 o 16 años, {d}. El mismo personaje repetido en seis poses de cuerpo entero, separadas entre sí, a la misma escala, sentado en una silla escolar de madera cuando corresponde: {q}. {LUZ['neutra']} {RECORTE}", "", "ARCHIVOS:"]
        t += [f"  {k + 1}. curso_{c}_{a}.png" for k, (a, _) in enumerate(POSES_CURSO)] + [""]
    t += ["=" * 60, "PIEZAS", "=" * 60, ""]
    for n, e, cap, nom, tipo, _, luz, pr, fs, mov, ojo in PIEZAS:
        t += [f"--- {n}{' ★' if e else ''} {nom.upper()} ({tipo}) ---", "", "PROMPT:", f"{BASE} {pr} {LUZ[luz]} {CIERRE[tipo]}", "", "ARCHIVOS Y VARIANTES:"] + [f"  {a}: {d}" for a, d in fs] + ([f"OJO: {ojo}"] if ojo else []) + [""]
    (B.DOCS / f"{NOMBRE}_Prompts.txt").write_text("\n".join(t), encoding="utf-8")
    print(len(pags), "páginas,", imgs, "archivos,", ref, "poses,", len(est), "con estrella")


if __name__ == "__main__":
    construir()
