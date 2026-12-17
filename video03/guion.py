"""Guion y dirección de edición del Video 3 (fuente única de verdad).

«El oscuro origen de por qué estudias 8 horas al día» · el mito de la escuela prusiana.

Estructura (distinta de los videos 1 y 2): un EXPEDIENTE.
  · Gancho en frío en una sala chilena de 2026: 7:59, el timbre, todos se paran (Martina, ficticia).
  · Corte espejo a 1763 y promesa explícita: «al final te muestro de dónde salen las 8 horas».
  · Cinco documentos (Prusia 1763, Jena 1806, Dos escuelas 1809, La exportación 1843-1889, Las 8 horas).
    Cada uno cierra con un sello de veredicto (VERDAD, A MEDIAS, MITO) que golpea con temblor y silencio.
  · Giro: las 8 horas de un liceo chileno vienen de una ley chilena de 1997, no de Prusia.
  · Cierre en espejo: 7:59 otra vez; esta vez Martina se queda sentada.

Marcas en el texto de locución:
  " / "  pausa corta (~0,35 s)
  " // " pausa larga (~0,8 s)
  *palabra*  énfasis (solo para el PDF de locución)
Coordenadas normalizadas al cuadro 16:9 (0..1). "df" = entrada como fracción de la toma; "d" = en segundos.
Los tiempos de los efectos de sonido (sfx) son fracciones de la toma (0..1).
"""

TITULO = "El oscuro origen de por qué estudias 8 horas al día"
CANAL = "GamiAula"

# ---------------------------------------------------------------- utilidades


def F(img, zoom=(1.0, 1.06), centro=((0.5, 0.5), (0.5, 0.5)), blur=0, oscuro=0.0, **kw):
    """Fondo a pantalla completa con movimiento de cámara (Ken Burns)."""
    if isinstance(centro[0], (int, float)):
        centro = (centro, centro)
    return dict(t="fondo", img=img, zoom=zoom, centro=centro, blur=blur, oscuro=oscuro, **kw)


def S(img, h=0.8, pos=((0.5, 0.5), (0.5, 0.5)), escala=(1.0, 1.0), rot=(0.0, 0.0), **kw):
    """Recorte (PNG con alfa) animado sobre el cuadro."""
    if isinstance(pos[0], (int, float)):
        pos = (pos, pos)
    return dict(t="sprite", img=img, h=h, pos=pos, escala=escala, rot=rot, **kw)


def T(txt, estilo="tag", pos=(0.07, 0.165), ancla="ls", **kw):
    """Texto en pantalla."""
    return dict(t="texto", txt=txt, estilo=estilo, pos=pos, ancla=ancla, **kw)


def TX(txt, pos, estilo="tinta", ancla="ls", **kw):
    """Texto a máquina sobre la hoja del expediente."""
    kw.setdefault("anim", "maquina")
    kw.setdefault("dur_anim", max(0.5, len(txt) / 22))
    return T(txt, estilo, pos=pos, ancla=ancla, **kw)


def CAP(txt):
    """Rótulo de documento, arriba a la izquierda, primeros segundos."""
    return T(txt, "capitulo", pos=(0.06, 0.09), ancla="ls", d=0.25, hasta=4.0)


def NOTA(txt, hasta=5.5, pos=(0.085, 0.215), **kw):
    return T(txt, "nota", pos=pos, ancla="ls", d=kw.pop("d", 0.5), hasta=hasta, **kw)


def FOCO(cx=0.5, cy=0.55, r=0.55, fuerza=0.75, **kw):
    """Oscurece fuera de un óvalo de luz."""
    return dict(t="foco", c=(cx, cy), r=r, fuerza=fuerza, **kw)


def RESP(cx, cy, rx, ry, color, fuerza, **kw):
    """Resplandor aditivo (lámpara, vela, fuego)."""
    return dict(t="resplandor", c=(cx, cy), r=(rx, ry), color=color, fuerza=fuerza, **kw)


def VELO(c=(0.5, 0.5), r=(0.7, 0.6), fuerza=0.55, **kw):
    return dict(t="velo", c=c, r=r, fuerza=fuerza, **kw)


def HOJA(semilla, pos=(0.5, 0.5), w=0.6, h=0.8, rot=-1.2, entra=True, **kw):
    """Hoja del expediente. entra=False: ya está sobre la mesa (continúa de la toma anterior)."""
    if not entra:
        kw.setdefault("entra", 0.0001)
        kw.setdefault("desde", 0.0)
    return dict(t="hoja", semilla=semilla, pos=pos, w=w, h=h, rot=rot, **kw)


def FOTO(img, pos, w=0.16, h=0.3, rot=2.0, **kw):
    """Fotografía antigua pegada en la hoja (las referencias pequeñas del catálogo)."""
    return dict(t="foto", img=img, pos=pos, w=w, h=h, rot=rot, **kw)


def SELLO(tipo, pos=(0.5, 0.5), w=0.36, rot=-7, **kw):
    """Sello de veredicto: verdad, mito, a_medias, interrogacion."""
    return dict(t="sello", img=f"09_sello_{tipo}", pos=pos, w=w, rot=rot, **kw)


def RUTA(puntos, **kw):
    return dict(t="ruta", puntos=puntos, **kw)


def RELOJ(h=0.78, pos=(0.5, 0.5), hora=7, minutos=(59, 59), **kw):
    return dict(t="reloj", h=h, pos=pos, hora=hora, minutos=minutos, **kw)


def MESA(zoom=(1.0, 1.05), oscuro=0.35, blur=2.5, **kw):
    """La mesa del archivo vista desde arriba, de fondo para las hojas."""
    return F("06_archivo_cerrado", zoom=zoom, centro=(0.52, 0.55), oscuro=oscuro, blur=blur, **kw)


LAMPARA = RESP(0.2, 0.28, 0.42, 0.42, (60, 46, 20), 0.55, parpadea=False)
VELA = RESP(0.5, 0.4, 0.7, 0.6, (46, 26, 8), 0.5)
FUEGO = RESP(0.5, 0.35, 0.8, 0.6, (90, 30, 6), 0.75)
NEGRO = dict(t="negro")
AULA = "01_aula_vacia"

# la fila de 2026 (pieza 04): cinco alumnos, Martina al centro; tres poses que se reemplazan cuadro a cuadro
X5 = (0.17, 0.335, 0.5, 0.665, 0.83)
PISO = 0.985


def _alumno(img, x, h, d0, d1):
    return S(img, h=h, pos=(x, PISO - h / 2), df=d0, hasta_f=d1, fade=0.0)


def FILA_2026(f_sent, f_medio, f_pie, hasta=1.0, h_pie=0.66):
    """Todos se ponen de pie a la vez: sentados → a medio levantarse → de pie (stop-motion)."""
    sent = ["04_rizado_sentado", "04_lentes_sentada", "05_martina_mira_camara", "04_mochila_medio", None]
    medio = ["04_rizado_sentado", "04_lentes_sentada", "04_martina_medio", "04_mochila_medio", None]
    pie = ["04_rizado_pie", "04_lentes_pie", "04_martina_pie", "04_mochila_pie", "04_flequillo_pie"]
    capas = []
    for j, x in enumerate(X5):
        if sent[j]:
            capas.append(_alumno(sent[j], x, 0.56, f_sent, f_medio))
        if medio[j]:
            capas.append(_alumno(medio[j], x, 0.58, f_medio, f_pie))
        capas.append(_alumno(pie[j], x, h_pie, f_pie, hasta))
    # la quinta alumna (flequillo) ya estaba de pie junto a su banca: entra en la última pose
    return capas


def FILA_1763(d0=0.0, hasta=1.0, h=0.7):
    """Los niños de 1763 en las mismas posiciones (pieza 15): el niño del centro ocupa el lugar de Martina."""
    imgs = [("15_nina_cofia", False), ("15_nina_vestido", True), ("15_nino_centro", False),
            ("15_nina_cofia", True), ("15_nina_vestido", False)]
    return [S(im, h=h * (0.95 if j != 2 else 1.0), pos=(x, PISO - h / 2), df=d0, hasta_f=hasta, fade=0.0, espejo=esp)
            for j, ((im, esp), x) in enumerate(zip(imgs, X5))]


def SOLDADOS(vel=0.035, d0=0.0, hasta=1.0, **kw):
    """Filas de «soldados de juguete»: los niños de 1763 repetidos y teñidos de azul prusiano."""
    return dict(t="fila", imgs=["15_nino_centro", "15_nina_cofia", "15_nina_vestido"],
                filas=[(0.56, 0.17, 16, 0.075, -0.20), (0.73, 0.22, 13, 0.095, -0.30), (0.96, 0.29, 10, 0.125, -0.42)],
                tinte=(0.55, 0.72, 1.22), vel=vel, andar=1.7, df=d0, hasta_f=hasta, entra=0.0001, **kw)


CAMPANA = [S("16_campana_cuerda", h=0.2, pos=(0.5, 0.05), pendulo=(7, 0.9), amortigua=0.15),
           S("16_campana_cuerpo", h=0.46, pos=(0.5, 0.17), pendulo=(12, 0.9), amortigua=0.15)]


def REC_MARTINA():
    return [dict(t="velo", c=(0.2, 0.12), r=(0.42, 0.26), fuerza=0.55),
            T("MARTINA  ·  15 AÑOS  ·  SANTIAGO, 2026", "tag_azul", pos=(0.06, 0.15), d=0.3, hasta=5.5),
            NOTA("PERSONAJE FICTICIO  ·  RECREACIÓN", pos=(0.06, 0.2))]


# ---------------------------------------------------------------- bloques

BLOQUES = [
    # ============================ 00 · HOY, 7:59 (ganchos) ============================
    dict(
        id="A01", escena="Apertura", voz=None, texto="", dur=3.5, sin_musica=True, era="2026",
        capas=[F(AULA, blur=14, oscuro=0.72, zoom=(1.0, 1.0)),
               RELOJ(h=0.86, minutos=(59, 59), segundero=True, seg0=0, escala=(1.0, 1.06))],
        sfx=[("tictac", 0.0, 1.0)],
        edicion="Negro casi total. Primerísimo plano del reloj de la sala: 7:59. Solo el tic-tac y el segundero "
                "rojo avanzando a saltos. Nada de música ni de voz.",
    ),
    dict(
        id="A02", escena="Apertura", voz="MARTINA",
        texto="Son las siete cincuenta y nueve. // Faltan sesenta segundos.",
        pre=0.2, post=0.4, sin_musica=True, era="2026",
        capas=[F(AULA, blur=5, zoom=(1.0, 1.08), centro=(0.5, 0.45)),
               S("05_martina_mira_reloj", h=0.8, pos=((0.5, 0.6), (0.5, 0.59)), escala=(1.0, 1.06)),
               *REC_MARTINA()],
        sfx=[("tictac", 0.0, 0.8), ("zumbido", 0.0, 0.3)],
        edicion="Martina sentada, mentón en la mano, mira hacia arriba (al reloj). Aula desenfocada detrás. "
                "Empuje lento. Rótulo de personaje ficticio. El tic-tac sigue debajo de la voz.",
    ),
    dict(
        id="A03", escena="Apertura", voz="NARRADOR",
        texto="Suena el timbre. // Y tú te levantas. / Ni siquiera lo piensas.",
        pre=0.15, post=0.7, sin_musica=True, era="2026",
        capas=[F(AULA, blur=12, oscuro=0.5, zoom=(1.1, 1.14), hasta_f=0.34),
               S("02_timbre_cuerpo", h=0.5, pos=(0.5, 0.47), efecto="vibrar", vibrar=[(0.05, 0.34)], hasta_f=0.34, fade=0),
               S("02_timbre_badajo", h=0.28, pos=(0.63, 0.6), efecto="vibrar", vibrar=[(0.05, 0.34)], hasta_f=0.34, fade=0),
               F(AULA, blur=3.5, zoom=(1.0, 1.03), df=0.34),
               *FILA_2026(0.34, 0.5, 0.58)],
        sfx=[("tictac", 0.0, 0.5), ("timbre", 0.04, 1.3), ("golpe_suave", 0.5, 0.5), ("golpe_suave", 0.58, 0.7)],
        edicion="El timbre rojo vibra a todo cuadro (corte seco, sonido fuerte). En «te levantas», la fila de cinco "
                "alumnos de frente: sentados, a medio levantarse, de pie, en tres poses de stop-motion. "
                "Después del timbre, silencio.",
    ),
    dict(
        id="A04", escena="Apertura", voz="NARRADOR",
        texto="Igual que un niño / de hace más de *doscientos cincuenta años*.",
        pre=0.1, post=0.6, era="1763", animo="marcial",
        capas=[F("13_aula_1763_pie_b", blur=5, oscuro=0.25, zoom=(1.0, 1.04)),
               *FILA_1763(), VELA,
               T("1763", "palabra_grande", pos=(0.94, 0.2), ancla="rt", df=0.35)],
        sfx=[("campana_bronce", 0.0, 1.0), ("fuego", 0.0, 0.3)],
        edicion="Corte espejo: los mismos cinco lugares, ahora con niños de aldea de 1763. El timbre eléctrico "
                "se convierte en la campana de bronce. Gradación sepia de vela. Aparece «1763».",
    ),
    dict(
        id="A05", escena="Apertura", voz="NARRADOR",
        texto="Filas. / Campana. / Silencio. / Obediencia. // Dicen que todo eso se inventó en Prusia / para fabricar *soldados*.",
        era="1763", animo="marcial",
        capas=[F("15_ninos_1763", zoom=(1.05, 1.15), hasta_f=0.11),
               F("13_aula_1763_pie", blur=8, oscuro=0.55, df=0.11, hasta_f=0.22), *[dict(c, df=0.11, hasta_f=0.22) for c in CAMPANA],
               F("13_aula_1763_pie", zoom=(2.0, 2.2), centro=(0.82, 0.38), df=0.22, hasta_f=0.33),
               MESA(oscuro=0.45, blur=1.5, df=0.33), SOLDADOS(d0=0.33),
               T("FILAS", "palabra_grande", pos=(0.5, 0.5), ancla="mm", df=0.0, hasta_f=0.1),
               T("CAMPANA", "palabra_grande", pos=(0.5, 0.8), ancla="mm", df=0.12, hasta_f=0.21),
               T("SILENCIO", "palabra_grande", pos=(0.3, 0.5), ancla="mm", df=0.23, hasta_f=0.32),
               T("OBEDIENCIA", "palabra_grande", pos=(0.5, 0.3), ancla="mm", df=0.34, hasta_f=0.47),
               T("¿UNA FÁBRICA DE SOLDADOS?", "palabra", pos=(0.5, 0.25), ancla="mm", df=0.72)],
        sfx=[("golpe_suave", 0.0, 0.6), ("campana_bronce", 0.11, 0.8), ("golpe", 0.22, 0.5), ("tambor", 0.33, 0.9),
             ("tambor", 0.62, 0.9)],
        edicion="Montaje rápido, una palabra por corte: los niños en fila, la campana que se balancea, el maestro "
                "de la varilla, y la mesa del archivo invadida por filas de soldaditos de juguete azul prusiano "
                "que marchan al ritmo de un tambor.",
    ),
    dict(
        id="A06", escena="Apertura", voz="NARRADOR",
        texto="Y que por eso / estudias *ocho horas* al día.",
        post=0.7, era="fabrica", animo="tension",
        capas=[F("32_fabrica_torre", zoom=(1.0, 1.35), centro=((0.5, 0.5), (0.515, 0.55))),
               T("8", "palabra_grande", pos=(0.14, 0.5), ancla="mm", df=0.35),
               T("HORAS AL DÍA", "dato_lbl", pos=(0.14, 0.62), ancla="mm", df=0.45)],
        sfx=[("sirena", 0.05, 0.9), ("multitud", 0.0, 0.2)],
        edicion="La torre de la fábrica con su gran reloj marcando las 8. Empuje hacia la esfera. Silbato de vapor. "
                "Un «8» enorme a la izquierda.",
    ),
    dict(
        id="A07", escena="Apertura", voz="NARRADOR",
        texto="Hoy abrimos el expediente. // Y al final te voy a mostrar de dónde salen *de verdad* esas ocho horas. / "
              "No es de donde crees.",
        pre=0.9, era="archivo", animo="archivo",
        capas=[NEGRO, SELLO("interrogacion", pos=(0.5, 0.5), w=0.5, rot=-8, d=0.15, hasta=1.25),
               F("06_archivo_cerrado", zoom=(1.0, 1.1), centro=(0.53, 0.6), d=1.25), LAMPARA],
        sfx=[("sello", 0.02, 1.0), ("papel", 0.3, 0.5)],
        edicion="Sobre negro cae el sello «¿MITO?» con un golpe seco y un segundo de silencio total. Después, la "
                "mesa del archivo vista desde arriba: la carpeta sellada con lacre bajo la lámpara verde.",
    ),
    dict(
        id="A08", escena="Título", voz=None, texto="", dur=5.0, era="archivo", animo="archivo",
        capas=[F("06_archivo_cerrado", zoom=(1.1, 1.18), centro=(0.53, 0.6)), LAMPARA,
               VELO((0.5, 0.5), (0.75, 0.55), 0.62),
               T("EXPEDIENTE 03", "capitulo", pos=(0.5, 0.27), ancla="mm", d=0.3),
               T("EL OSCURO ORIGEN", "titulo", pos=(0.5, 0.41), ancla="mm", d=0.5, anim="parpadeo"),
               T("DE POR QUÉ ESTUDIAS", "titulo", pos=(0.5, 0.53), ancla="mm", d=0.8, anim="parpadeo"),
               T("8 HORAS AL DÍA", "titulo", pos=(0.5, 0.65), ancla="mm", d=1.1, anim="parpadeo")],
        sfx=[("campana_bronce", 0.0, 0.7), ("papel", 0.2, 0.5)], fundido=(0.0, 0.5),
        edicion="Título sobre la carpeta sellada, oscurecida al centro. Campana grave lejana. Fundido a la primera hoja.",
    ),

    # ============================ I · EL EXPEDIENTE ============================
    dict(
        id="B01", escena="El expediente", voz="NARRADOR",
        texto="La frase circula por todas partes: / la escuela moderna se diseñó en Prusia / "
              "para fabricar obreros y soldados obedientes.",
        era="archivo", animo="archivo",
        capas=[MESA(), LAMPARA, HOJA(1),
               TX("CASO N.º 03  ·  EL MITO", (0.25, 0.2), "tinta_chica", df=0.08),
               TX("«La escuela moderna", (0.25, 0.36), "tinta_tit", df=0.25),
               TX("se diseñó en Prusia", (0.25, 0.46), "tinta_tit", df=0.42),
               TX("para fabricar obreros", (0.25, 0.56), "tinta_tit", df=0.58),
               TX("y soldados obedientes.»", (0.25, 0.66), "tinta_tit", df=0.74)],
        sfx=[("papel", 0.02, 0.7), ("maquina", 0.25, 0.6), ("maquina", 0.55, 0.6)],
        edicion="Cae la primera hoja sobre la mesa. El mito se escribe a máquina, línea por línea, en tinta sepia.",
    ),
    dict(
        id="B02", escena="El expediente", voz="NARRADOR",
        texto="Millones de visitas. / Pero casi nadie cuenta la historia completa. // Así que vamos documento por documento.",
        era="archivo", animo="archivo",
        capas=[F("06_archivo_mano", zoom=(1.0, 1.12), centro=((0.5, 0.5), (0.55, 0.45))), LAMPARA,
               T("5 DOCUMENTOS  ·  5 VEREDICTOS", "capitulo", pos=(0.06, 0.09), ancla="ls", df=0.55)],
        sfx=[("papel", 0.1, 0.5), ("sello", 0.5, 0.4)],
        edicion="Las manos con guantes blancos del archivero abren el expediente; el sello de goma en la mano. "
                "Empuje lento hacia la carpeta. Rótulo: 5 documentos, 5 veredictos.",
    ),

    # ============================ II · PRUSIA, 1763 ============================
    dict(
        id="C01", escena="Prusia, 1763", voz="NARRADOR",
        texto="Documento uno. / Prusia, 1763. // El reino acaba de salir de siete años de guerra. / "
              "Hay pueblos quemados, / campos vacíos / y un rey que necesita *súbditos*.",
        era="archivo", animo="marcial",
        capas=[MESA(), LAMPARA, HOJA(1, entra=False), HOJA(11, pos=(0.5, 0.51), rot=1.0),
               CAP("DOCUMENTO 01  ·  PRUSIA, 1763"),
               TX("PRUSIA, 1763", (0.26, 0.22), "tinta_tit", df=0.12),
               FOTO("foto_rey", (0.36, 0.52), w=0.15, h=0.32, rot=-3, df=0.2),
               T("Federico II", "tinta_mano", pos=(0.36, 0.79), ancla="mm", df=0.3),
               TX("7 años de guerra", (0.5, 0.42), df=0.36),
               TX("pueblos quemados", (0.5, 0.5), df=0.55),
               TX("campos vacíos", (0.5, 0.58), df=0.66),
               TX("SE NECESITAN SÚBDITOS", (0.5, 0.7), "tinta_roja", df=0.8, dur_anim=0.9)],
        sfx=[("papel", 0.02, 0.6), ("canon", 0.2, 0.25), ("maquina", 0.36, 0.5), ("maquina", 0.6, 0.5)],
        edicion="Una segunda hoja cae encima. Foto antigua de Federico II de espaldas. Los datos se escriben a "
                "máquina; la última línea, en rojo.",
    ),
    dict(
        id="C02", escena="Prusia, 1763", voz="NARRADOR",
        texto="Ese año, Federico Segundo firma un reglamento: / todos los niños del campo deben ir a la escuela, / "
              "desde los *cinco* años / hasta los trece o catorce.",
        era="archivo", animo="marcial",
        capas=[MESA(), LAMPARA, HOJA(1, entra=False), HOJA(11, pos=(0.5, 0.51), rot=1.0, entra=False),
               HOJA(12, pos=(0.52, 0.5), rot=-2.0),
               TX("REGLAMENTO GENERAL", (0.27, 0.2), "tinta_tit", df=0.08),
               TX("DE ESCUELAS RURALES  ·  12 AGO 1763", (0.27, 0.26), "tinta_chica", df=0.16),
               FOTO("foto_reglamento", (0.37, 0.55), w=0.15, h=0.34, rot=2.5, df=0.18),
               TX("OBLIGATORIO", (0.52, 0.42), "tinta_roja", df=0.38, dur_anim=0.7),
               T("5 – 13", "tinta_grande", pos=(0.52, 0.64), ancla="ls", df=0.62),
               TX("AÑOS DE EDAD", (0.53, 0.71), df=0.72)],
        sfx=[("papel", 0.02, 0.6), ("pluma", 0.15, 0.7), ("golpe_suave", 0.4, 0.6), ("maquina", 0.72, 0.4)],
        edicion="Tercera hoja: el reglamento. La foto del documento con lacre. «OBLIGATORIO» en rojo y la edad "
                "en grande: de 5 a 13 años.",
    ),
    dict(
        id="C03", escena="Prusia, 1763", voz="NARRADOR",
        texto="Fue uno de los primeros países del mundo con escuela obligatoria. // Francia e Inglaterra / "
              "lo lograrían recién más de un siglo después.",
        era="1763", animo="marcial",
        capas=[F("13_aula_1763_sentados", zoom=(1.0, 1.1), centro=((0.5, 0.5), (0.5, 0.56))), VELA,
               T("PRUSIA  ·  1763", "dato_lbl", pos=(0.06, 0.12), ancla="ls", df=0.15),
               T("FRANCIA  ·  INGLATERRA  ·  1880s", "tag", pos=(0.06, 0.18), ancla="ls", df=0.55)],
        sfx=[("fuego", 0.0, 0.35), ("tic", 0.55, 0.6), ("campana_bronce", 0.8, 0.5)],
        edicion="El aula de aldea de 1763: niños de todas las edades en bancas largas, el maestro de pie, la estufa "
                "encendida. Empuje lento. Comparación de fechas en los rótulos.",
    ),
    dict(
        id="C04", escena="Prusia, 1763", voz="NARRADOR",
        texto="¿Y para qué? // El reglamento habla de enseñar a los niños el temor de Dios / "
              "y «otras cosas útiles». // Útiles… / ¿para quién?",
        era="1763", animo="tension",
        capas=[F("13_aula_1763_pie", zoom=(1.0, 1.6), centro=((0.5, 0.5), (0.8, 0.42))), VELA,
               T("«EL TEMOR DE DIOS»", "cita", pos=(0.06, 0.2), ancla="ls", df=0.25, hasta_f=0.62),
               T("«Y OTRAS COSAS ÚTILES»", "cita", pos=(0.06, 0.29), ancla="ls", df=0.42, hasta_f=0.62),
               T("¿ÚTILES PARA QUIÉN?", "palabra_roja", pos=(0.06, 0.26), ancla="ls", df=0.72)],
        sfx=[("fuego", 0.0, 0.3), ("golpe", 0.72, 0.4)],
        edicion="Empuje lento hacia el maestro de la varilla. Las dos frases del reglamento como citas; "
                "en «¿para quién?», golpe sordo y la pregunta en rojo.",
    ),
    dict(
        id="C06", escena="Prusia, 1763", voz="NARRADOR",
        texto="Primer veredicto. / ¿La escuela obligatoria nació para formar súbditos obedientes? // *Verdad.* // "
              "Pero todavía no aparece ni una fábrica en esta historia. / Y lo que vino después / fue peor.",
        era="archivo", animo="archivo",
        capas=[MESA(), LAMPARA, HOJA(11, pos=(0.5, 0.51), rot=1.0, entra=False), HOJA(12, pos=(0.52, 0.5), rot=-2.0, entra=False),
               TX("¿ESCUELA OBLIGATORIA", (0.28, 0.24), "tinta_tit", df=0.05),
               TX("PARA FORMAR SÚBDITOS", (0.28, 0.33), "tinta_tit", df=0.13),
               TX("OBEDIENTES?", (0.28, 0.42), "tinta_tit", df=0.21),
               SELLO("verdad", pos=(0.52, 0.64), w=0.34, rot=-6, df=0.36),
               TX("¿Y las fábricas?  Todavía ninguna.", (0.28, 0.84), "tinta_chica", df=0.6)],
        sfx=[("maquina", 0.05, 0.5), ("sello", 0.355, 1.0), ("papel", 0.85, 0.4)],
        edicion="La pregunta del documento a máquina. Tras «¿obedientes?», pausa y golpe del sello VERDAD con temblor "
                "de cámara y un segundo de silencio. Re-enganche: «lo que vino después fue peor».",
    ),

    # ============================ III · LA DERROTA, 1806 ============================
    dict(
        id="D01", escena="La derrota, 1806", voz="NARRADOR",
        texto="Documento dos. / Octubre de 1806. // Napoleón destroza al ejército prusiano en Jena / *en un solo día*.",
        era="1806", animo="tension",
        capas=[MESA(oscuro=0.6), FUEGO, HOJA(21, rot=1.5),
               CAP("DOCUMENTO 02  ·  JENA, 1806"),
               TX("JENA  ·  14 OCT 1806", (0.27, 0.2), "tinta_tit", df=0.12),
               FOTO("foto_ciudad_llamas", (0.47, 0.46), w=0.4, h=0.26, rot=-1.5, df=0.22, sepia=0.45),
               FOTO("foto_jinete", (0.66, 0.67), w=0.2, h=0.17, rot=4, df=0.5, sepia=0.4),
               TX("UN SOLO DÍA", (0.27, 0.78), "tinta_roja", df=0.75, dur_anim=0.6),
               dict(t="temblor", df=0.3, amp=7, dura=0.5), dict(t="temblor", df=0.62, amp=5, dura=0.4)],
        sfx=[("papel", 0.02, 0.5), ("canon", 0.29, 0.9), ("canon", 0.61, 0.7), ("fuego", 0.0, 0.5)],
        edicion="Mesa a oscuras con resplandor de fuego. Fotos antiguas de la ciudad en llamas y del jinete en "
                "silueta. Dos cañonazos con temblor de cámara.",
    ),
    dict(
        id="D02", escena="La derrota, 1806", voz="NARRADOR",
        texto="Prusia pierde casi la mitad de su territorio. // Y alguien se pregunta: / "
              "¿cómo se vuelve a levantar un país derrotado?",
        era="1806", animo="tension",
        capas=[MESA(oscuro=0.6), FUEGO, HOJA(21, rot=1.5, entra=False),
               FOTO("foto_jinete", (0.42, 0.45), w=0.34, h=0.3, rot=-2, df=0.05, sepia=0.4, zoom=(1.0, 1.05)),
               T("−50 %", "tinta_grande", pos=(0.7, 0.52), ancla="mm", df=0.32),
               TX("del territorio", (0.7, 0.62), "tinta_chica", ancla="ms", df=0.4),
               TX("¿Cómo se levanta un país derrotado?", (0.27, 0.8), "tinta", df=0.62)],
        sfx=[("fuego", 0.0, 0.4), ("golpe_suave", 0.32, 0.6)],
        edicion="Cae la foto del mapa. «−50 %» en grande, como anotación de archivo. La pregunta a máquina.",
    ),
    dict(
        id="D03", escena="La derrota, 1806", voz="NARRADOR",
        texto="En el invierno de 1807, en un Berlín ocupado, / el filósofo Johann Gottlieb Fichte da una serie de discursos. // "
              "Su respuesta / es la escuela.",
        era="archivo", animo="oscuro",
        capas=[MESA(oscuro=0.55), VELA, HOJA(22, rot=-1.0),
               TX("DISCURSOS A LA NACIÓN ALEMANA", (0.26, 0.24), "tinta_tit", df=0.15),
               TX("J. G. FICHTE  ·  BERLÍN  ·  1807–1808", (0.26, 0.31), "tinta_chica", df=0.3),
               TX("Su respuesta:", (0.26, 0.55), "tinta", df=0.72),
               T("LA ESCUELA", "tinta_grande", pos=(0.26, 0.72), ancla="ls", df=0.85)],
        sfx=[("papel", 0.02, 0.5), ("pluma", 0.2, 0.6), ("golpe_suave", 0.85, 0.6)],
        edicion="Hoja a la luz de una vela. El título de los discursos a máquina. «LA ESCUELA» cae en grande al final.",
    ),
    dict(
        id="D04", escena="La derrota, 1806", voz="CITA",
        texto="Si quieres influir en él, / no basta con hablarle. / Tienes que *moldearlo*, / y moldearlo de tal manera / "
              "que no pueda querer otra cosa / que lo que tú quieres que quiera.",
        pre=0.6, post=1.0, sin_musica=True, era=None,
        capas=[NEGRO, RESP(0.5, 0.48, 0.6, 0.5, (30, 22, 12), 0.6, parpadea=False),
               T("«Si quieres influir en él,", "cita_grande", pos=(0.5, 0.2), ancla="mm", df=0.06),
               T("no basta con hablarle.", "cita_grande", pos=(0.5, 0.29), ancla="mm", df=0.2),
               T("Tienes que moldearlo,", "cita_grande", pos=(0.5, 0.41), ancla="mm", df=0.33),
               T("y moldearlo de tal manera", "cita_grande", pos=(0.5, 0.5), ancla="mm", df=0.46),
               T("que no pueda querer otra cosa", "cita_grande", pos=(0.5, 0.59), ancla="mm", df=0.6),
               T("que lo que tú quieres que quiera.»", "cita_grande", pos=(0.5, 0.68), ancla="mm", df=0.75),
               T("J. G. FICHTE  ·  SEGUNDO DISCURSO A LA NACIÓN ALEMANA  ·  1807–1808", "cita_fuente",
                 pos=(0.5, 0.8), ancla="mm", df=0.85)],
        sfx=[("pluma", 0.05, 0.4)],
        edicion="Silencio. Sobre negro, la cita aparece línea por línea, leída por una voz seca distinta al narrador. "
                "Sin música. Es el momento más oscuro del video.",
    ),
    dict(
        id="D05", escena="La derrota, 1806", voz="NARRADOR",
        texto="Es la frase que más se cita / cuando se habla de la escuela prusiana. // Y sí: / suena a fábrica de obediencia.",
        era="1806", animo="marcial",
        capas=[MESA(oscuro=0.45, blur=1.5), SOLDADOS(vel=0.03),
               T("¿FÁBRICA DE OBEDIENCIA?", "palabra", pos=(0.5, 0.22), ancla="mm", df=0.6)],
        sfx=[("tambor", 0.0, 0.8), ("tambor", 0.4, 0.8), ("tambor", 0.75, 0.6)],
        edicion="Vuelven los soldaditos de juguete marchando sobre la mesa del archivo, al ritmo del tambor.",
    ),
    dict(
        id="D06", escena="La derrota, 1806", voz="NARRADOR",
        texto="Pero Fichte no hablaba de soldados. / Hablaba de formar una nación entera desde la infancia: / "
              "una Alemania que todavía ni siquiera existía como país. // Segundo veredicto: / *a medias*.",
        era="archivo", animo="archivo",
        capas=[MESA(oscuro=0.5), VELA, HOJA(22, rot=-1.0, entra=False),
               TX("¿Soldados?  No.", (0.26, 0.28), "tinta_tit", df=0.05),
               TX("Una nación entera,", (0.26, 0.4), "tinta", df=0.22),
               TX("formada desde la infancia.", (0.26, 0.46), "tinta", df=0.32),
               TX("(Alemania aún no existía como país)", (0.26, 0.54), "tinta_chica", df=0.5),
               SELLO("a_medias", pos=(0.55, 0.73), w=0.36, rot=-5, df=0.87)],
        sfx=[("maquina", 0.05, 0.5), ("maquina", 0.3, 0.5), ("sello", 0.865, 1.0)],
        edicion="Sobre la hoja de Fichte, la aclaración a máquina. Golpe del sello A MEDIAS con temblor y silencio.",
    ),

    # ============================ IV · DOS ESCUELAS ============================
    dict(
        id="E01", escena="Dos escuelas", voz="NARRADOR",
        texto="Documento tres. // En 1809, quien reforma las escuelas de Prusia es Wilhelm von Humboldt. / "
              "Y su idea es casi la contraria: / educar para *pensar*, / no para obedecer.",
        era="archivo", animo="esperanza",
        capas=[MESA(), LAMPARA, HOJA(31, rot=0.8),
               CAP("DOCUMENTO 03  ·  BERLÍN, 1809"),
               TX("LA REFORMA DE 1809", (0.27, 0.21), "tinta_tit", df=0.1),
               FOTO("foto_humboldt", (0.37, 0.52), w=0.14, h=0.3, rot=-2.5, df=0.2),
               T("W. von Humboldt", "tinta_mano", pos=(0.37, 0.78), ancla="mm", df=0.32),
               TX("BILDUNG:", (0.5, 0.45), "tinta_tit", df=0.55),
               TX("formarse a uno mismo", (0.5, 0.52), df=0.64),
               TX("PENSAR  >  OBEDECER", (0.5, 0.66), "tinta_roja", df=0.8, dur_anim=0.7)],
        sfx=[("papel", 0.02, 0.6), ("maquina", 0.55, 0.5)],
        edicion="Hoja nueva, más luminosa. Foto de Humboldt de perfil. La idea de «Bildung» a máquina.",
    ),
    dict(
        id="E02", escena="Dos escuelas", voz="NARRADOR",
        texto="Pero el sistema que quedó tenía una trampa. // Una escuela para el pueblo: / gratis, / básica, / ocho años. // "
              "Y otra para la élite: / el liceo, / el latín, / la universidad.",
        era="archivo", animo="tension",
        capas=[MESA(), LAMPARA, HOJA(31, rot=0.8, entra=False), HOJA(32, rot=-0.6),
               FOTO("foto_escuela_pueblo", (0.36, 0.37), w=0.2, h=0.22, rot=-2, df=0.15),
               TX("VOLKSSCHULE", (0.36, 0.58), "tinta_tit", ancla="ms", df=0.2),
               TX("gratis · básica · 8 años", (0.36, 0.65), "tinta_chica", ancla="ms", df=0.3),
               RUTA([(0.5, 0.2), (0.5, 0.86)], df=0.5, dur_anim=0.5, curva=0.0),
               FOTO("foto_liceo", (0.64, 0.37), w=0.2, h=0.22, rot=2, df=0.58),
               TX("GYMNASIUM", (0.64, 0.58), "tinta_tit", ancla="ms", df=0.62),
               TX("pagado · latín · universidad", (0.64, 0.65), "tinta_chica", ancla="ms", df=0.72)],
        sfx=[("papel", 0.02, 0.5), ("pluma", 0.5, 0.5)],
        edicion="La hoja se parte en dos con una línea de tinta: a la izquierda la escuela del pueblo, a la derecha "
                "el liceo de columnas (Gymnasium). Cada una con su lista.",
    ),
    dict(
        id="E03", escena="Dos escuelas", voz="NARRADOR",
        texto="¿Y de qué dependía llegar a la segunda? // Sobre todo, / de cuánto podía *pagar* tu familia.",
        era="archivo", animo="tension",
        capas=[MESA(oscuro=0.55), FOTO("foto_nino_pueblo", (0.5, 0.5), w=0.22, h=0.6, rot=-1.5, entra=0.3, zoom=(1.0, 1.08)),
               FOCO(0.5, 0.5, 0.5, 0.6),
               T("EL LICEO", "palabra_roja", pos=(0.06, 0.3), ancla="ls", df=0.6),
               T("SE PAGABA", "palabra_roja", pos=(0.06, 0.39), ancla="ls", df=0.62)],
        sfx=[("golpe_suave", 0.6, 0.6)],
        edicion="La foto de un niño del pueblo, con zuecos y la ropa remendada, sola sobre la mesa. Foco en él.",
    ),
    dict(
        id="E04", escena="Dos escuelas", voz="NARRADOR",
        texto="Ahí está el lado oscuro que casi nadie menciona. // No fue convertir niños en soldados. / "
              "Fue decidir, desde la infancia, / quién iba a *mandar* / y quién iba a obedecer. // Veredicto: / verdad.",
        era="1763", animo="oscuro",
        capas=[F("13_aula_1763_sentados", zoom=(1.0, 1.12), centro=(0.5, 0.56)), FOCO(0.5, 0.58, 0.55, 0.55),
               T("MANDAR", "palabra_grande", pos=(0.27, 0.3), ancla="mm", df=0.6, hasta_f=0.85),
               T("OBEDECER", "palabra_grande", pos=(0.73, 0.72), ancla="mm", df=0.7, hasta_f=0.85),
               SELLO("verdad", pos=(0.5, 0.5), w=0.38, rot=6, df=0.91)],
        sfx=[("golpe_suave", 0.6, 0.5), ("golpe_suave", 0.7, 0.5), ("sello", 0.905, 1.0)],
        edicion="El aula de 1763 con los niños sentados, en penumbra. «MANDAR» y «OBEDECER» a cada lado. "
                "El sello VERDAD golpea sobre la imagen como sobre una foto del expediente.",
    ),

    # ============================ V · LA EXPORTACIÓN ============================
    dict(
        id="F01", escena="La exportación", voz="NARRADOR",
        texto="Y el modelo viajó. // En 1843, el estadounidense Horace Mann cruza el Atlántico / "
              "para ver con sus propios ojos las escuelas de Prusia.",
        era="archivo", animo="esperanza",
        capas=[MESA(), LAMPARA, HOJA(41, w=0.66, rot=-0.8),
               CAP("DOCUMENTO 04  ·  1843 – 1889"),
               TX("LA EXPORTACIÓN", (0.24, 0.2), "tinta_tit", df=0.08),
               RUTA([(0.73, 0.38, "PRUSIA", "ms"), (0.3, 0.52, "MASSACHUSETTS", "mt")], df=0.35, dur_anim=2.2),
               FOTO("foto_barco", (0.64, 0.66), w=0.22, h=0.15, rot=3, df=0.45),
               T("Horace Mann, 1843", "tinta_mano", pos=(0.24, 0.8), ancla="ls", df=0.55)],
        sfx=[("papel", 0.02, 0.6), ("pluma", 0.35, 0.8), ("viento", 0.0, 0.25)],
        edicion="Hoja ancha como mapa: una ruta a tinta roja se dibuja de Prusia a Massachusetts. Foto del barco a vapor.",
    ),
    dict(
        id="F02", escena="La exportación", voz="NARRADOR",
        texto="Vuelve impresionado: / escuelas gratuitas, / profesores formados en escuelas normales, / alumnos ordenados por grados. // "
              "Lo cuenta en un informe que se lee en todo el país.",
        era="archivo", animo="esperanza",
        capas=[MESA(), LAMPARA, HOJA(41, w=0.66, rot=-0.8, entra=False), HOJA(42, pos=(0.52, 0.52), rot=1.6),
               TX("SÉPTIMO INFORME ANUAL", (0.29, 0.22), "tinta_tit", df=0.05),
               TX("HORACE MANN  ·  MASSACHUSETTS  ·  1843", (0.29, 0.28), "tinta_chica", df=0.12),
               TX("—  escuelas gratuitas", (0.3, 0.42), df=0.2),
               TX("—  profesores formados", (0.3, 0.5), df=0.34),
               TX("—  alumnos por grados", (0.3, 0.58), df=0.5),
               T("¡copiar!", "tinta_mano", pos=(0.62, 0.74), ancla="mm", df=0.78)],
        sfx=[("papel", 0.02, 0.5), ("maquina", 0.2, 0.5), ("maquina", 0.45, 0.5), ("pluma", 0.78, 0.4)],
        edicion="Hoja del informe con la lista a máquina y una anotación a mano al margen: «¡copiar!».",
    ),
    dict(
        id="F03", escena="La exportación", voz="NARRADOR",
        texto="Y en 1852, Massachusetts se convierte en el primer estado de su país / que *obliga* a ir a la escuela.",
        era="archivo", animo="esperanza",
        capas=[MESA(), LAMPARA, HOJA(42, pos=(0.52, 0.52), rot=1.6, entra=False),
               T("1852", "tinta_grande", pos=(0.52, 0.5), ancla="mm", df=0.3),
               TX("PRIMERA LEY DE ASISTENCIA OBLIGATORIA DE EE. UU.", (0.52, 0.62), "tinta_chica", ancla="ms", df=0.5)],
        sfx=[("golpe_suave", 0.3, 0.6)],
        edicion="El año en grande sobre la hoja del informe.",
    ),
    dict(
        id="F04", escena="La exportación", voz="MARTINA",
        texto="Ya, / ¿pero qué tiene que ver todo esto / con nosotros?",
        era="2026", animo="esperanza",
        capas=[F(AULA, blur=5, zoom=(1.0, 1.05)),
               S("05_martina_mira_camara", h=0.82, pos=((0.5, 0.6), (0.5, 0.59)), escala=(1.0, 1.05))],
        sfx=[("zumbido", 0.0, 0.3)],
        edicion="Vuelta a 2026: Martina mira a cámara, escéptica. Corte en seco desde el archivo.",
    ),
    dict(
        id="F05", escena="La exportación", voz="NARRADOR",
        texto="Mucho. // En 1889 se abre en Santiago el Instituto Pedagógico, / para formar a los profesores de los liceos. / "
              "Y para enseñarles, / Chile contrata a profesores *alemanes*.",
        era="archivo", animo="esperanza",
        capas=[MESA(), LAMPARA, HOJA(41, w=0.66, rot=-0.8, entra=False),
               RUTA([(0.73, 0.38, "PRUSIA", "ms"), (0.3, 0.52, "MASSACHUSETTS", "mt")], d=0.0, dur_anim=0.01),
               RUTA([(0.73, 0.38), (0.42, 0.8, "SANTIAGO", "rs")], df=0.12, dur_anim=2.0, curva=-0.18),
               TX("INSTITUTO PEDAGÓGICO  ·  1889", (0.45, 0.66), "tinta", df=0.35),
               T("profesores alemanes", "tinta_mano", pos=(0.47, 0.74), ancla="ls", df=0.78)],
        sfx=[("pluma", 0.12, 0.8), ("maquina", 0.35, 0.5), ("pluma", 0.78, 0.4)],
        edicion="Sobre la misma hoja-mapa, una segunda ruta baja de Prusia hasta Santiago. «Instituto Pedagógico · 1889».",
    ),
    dict(
        id="F06", escena="La exportación", voz="NARRADOR",
        texto="Algo de eso sigue en tu sala: / cursos por edad, / timbre, / asignaturas separadas / "
              "y filas de bancos mirando al frente. // Cuarto veredicto: / verdad.",
        era="1890", animo="esperanza",
        capas=[dict(t="dividido", a="01_aula_vacia", b="13_aula_1763_sentados", abrir=0.7, zoom=(1.0, 1.08), cy=0.55),
               T("2026", "dato_lbl", pos=(0.05, 0.08), ancla="ls", df=0.1),
               T("1763", "dato_lbl", pos=(0.05, 0.58), ancla="ls", df=0.1),
               SELLO("verdad", pos=(0.72, 0.5), w=0.32, rot=-8, df=0.9)],
        sfx=[("timbre", 0.3, 0.35), ("sello", 0.895, 1.0)],
        edicion="Pantalla dividida espejo: arriba el aula de 2026, abajo la de 1763, con las mismas filas de bancos. "
                "Se deslizan desde lados opuestos. Sello VERDAD.",
    ),

    # ============================ VI · LAS 8 HORAS (el giro) ============================
    dict(
        id="G01", escena="Las 8 horas", voz="NARRADOR",
        texto="Documento cinco. / Las ocho horas. // Y aquí es donde el mito / *se cae*.",
        post=0.8, era="2026", animo="tension",
        capas=[F(AULA, blur=14, oscuro=0.75, zoom=(1.0, 1.0)), CAP("DOCUMENTO 05  ·  LAS 8 HORAS"),
               RELOJ(h=0.8, hora=7, minutos=(58, 60), mover_f=(0.2, 0.8), segundero=True, seg0=50)],
        sfx=[("tictac", 0.0, 0.8)],
        edicion="El reloj de la sala avanza hasta las 8:00 con el segundero rojo. Solo tic-tac.",
    ),
    dict(
        id="G02", escena="Las 8 horas", voz="NARRADOR",
        texto="El número ocho tiene otro origen. // En 1817, el industrial galés Robert Owen / lanza un lema que va a recorrer el mundo: / "
              "ocho horas de trabajo, / ocho de descanso, / ocho de sueño.",
        era="fabrica", animo="tension",
        capas=[F("32_fabrica_marcha", zoom=(1.0, 1.04), centro=(0.5, 0.45)),
               T("8 HORAS", "tinta_grande", pos=(0.5, 0.455), ancla="mm", df=0.55),
               T("1817  ·  ROBERT OWEN", "capitulo", pos=(0.5, 0.05), ancla="mm", df=0.15),
               VELO((0.5, 0.08), (0.7, 0.2), 0.6),
               T("8 TRABAJO  ·  8 DESCANSO  ·  8 SUEÑO", "dato_lbl", pos=(0.5, 0.1), ancla="mm", df=0.75)],
        sfx=[("sirena", 0.02, 0.6), ("multitud", 0.0, 0.6)],
        edicion="La marcha obrera frente a la fábrica. El lienzo en blanco se llena con «8 HORAS» cuando el "
                "narrador dice el lema. Silbato de vapor al inicio y multitud de fondo.",
    ),
    dict(
        id="G03", escena="Las 8 horas", voz="NARRADOR",
        texto="Fue una lucha obrera de más de un siglo. / Y las ocho horas se volvieron la medida de un día de trabajo… / "
              "para los adultos.",
        era="fabrica", animo="tension",
        capas=[F("32_fabrica_marcha", zoom=(1.15, 1.35), centro=((0.5, 0.6), (0.62, 0.7)))],
        sfx=[("multitud", 0.0, 0.7)],
        edicion="Empuje hacia los obreros que marchan. «Para los adultos» queda en el aire.",
    ),
    dict(
        id="G04", escena="Las 8 horas", voz="MARTINA",
        texto="¿Y mis ocho horas en el liceo?",
        post=0.5, era="2026", animo="tension",
        capas=[F(AULA, blur=5, zoom=(1.05, 1.1)),
               S("05_martina_mira_camara", h=0.86, pos=(0.5, 0.58), escala=(1.0, 1.04))],
        sfx=[("zumbido", 0.0, 0.3)],
        edicion="Martina de nuevo, más cerca. La pregunta del espectador, en su boca.",
    ),
    dict(
        id="G05", escena="Las 8 horas", voz="NARRADOR",
        texto="Esas no vienen ni de Prusia / ni de las fábricas. // Vienen de una ley chilena de 1997: / "
              "la *Jornada Escolar Completa*.",
        era="archivo", animo="oscuro",
        capas=[MESA(), LAMPARA, HOJA(51, tono="blanco", rot=0.6),
               TX("REPÚBLICA DE CHILE", (0.27, 0.22), "tinta_chica", df=0.1),
               TX("JORNADA ESCOLAR", (0.27, 0.36), "tinta_tit", df=0.45),
               TX("COMPLETA", (0.27, 0.45), "tinta_tit", df=0.55),
               T("1997", "tinta_grande", pos=(0.27, 0.7), ancla="ls", df=0.42)],
        sfx=[("papel", 0.02, 0.6), ("golpe_suave", 0.42, 0.7), ("maquina", 0.45, 0.6)],
        edicion="Una hoja moderna, más blanca, cae sobre el expediente antiguo. «1997» en grande. Es el giro del video.",
    ),
    dict(
        id="G06", escena="Las 8 horas", voz="NARRADOR",
        texto="La idea era dar más tiempo para aprender. / Hoy, un estudiante chileno pasa más horas obligatorias en clase / "
              "que el promedio de los países de la OCDE.",
        era="archivo", animo="oscuro",
        capas=[MESA(), LAMPARA, HOJA(51, tono="blanco", rot=0.6, entra=False),
               TX("HORAS OBLIGATORIAS DE CLASE", (0.27, 0.22), "tinta_chica", df=0.05),
               TX("(1.º básico a 2.º medio)", (0.27, 0.27), "tinta_chica", df=0.12),
               T("CHILE   8.297", "tinta_tit", pos=(0.27, 0.46), ancla="ls", df=0.42),
               T("OCDE    7.634", "tinta_tit", pos=(0.27, 0.57), ancla="ls", df=0.6),
               TX("Fuente: OCDE, Education at a Glance 2023", (0.27, 0.78), "tinta_chica", df=0.75)],
        sfx=[("maquina", 0.05, 0.5), ("golpe_suave", 0.42, 0.5), ("golpe_suave", 0.6, 0.5)],
        edicion="Las dos cifras como en un informe: Chile y el promedio OCDE. Sin animación de conteo: el número seco.",
    ),
    dict(
        id="G07", escena="Las 8 horas", voz="NARRADOR",
        texto="Último veredicto: / ¿tus ocho horas vienen de Prusia? // *Mito.*",
        post=1.3, era="archivo", animo="oscuro",
        capas=[MESA(), LAMPARA, HOJA(51, tono="blanco", rot=0.6, entra=False),
               TX("¿TUS 8 HORAS VIENEN DE PRUSIA?", (0.27, 0.3), "tinta_tit", df=0.08),
               SELLO("mito", pos=(0.5, 0.58), w=0.44, rot=-9, df=0.62)],
        sfx=[("maquina", 0.08, 0.5), ("sello", 0.615, 1.1)],
        edicion="La pregunta a máquina. Pausa. El sello MITO, el más grande del video, golpea con temblor. Silencio.",
    ),

    # ============================ VII · VEREDICTO ============================
    dict(
        id="H01", escena="Veredicto", voz="NARRADOR",
        texto="Entonces, / ¿tu escuela se diseñó para fabricar soldados? // No exactamente. / Pero sí heredó algo de esa época:",
        era="archivo", animo="archivo",
        capas=[F("06_archivo_mano", zoom=(1.12, 1.0), centro=(0.5, 0.5)), LAMPARA],
        sfx=[("papel", 0.2, 0.4)],
        edicion="Las manos del archivero sobre el expediente con los sellos ya estampados. La cámara se aleja.",
    ),
    dict(
        id="H02", escena="Veredicto", voz="NARRADOR",
        texto="la campana, / las filas, / los cursos por edad, / la asistencia obligatoria / "
              "y la idea de que la escuela también sirve para formar ciudadanos que *encajen*.",
        era="1763", animo="marcial",
        capas=[F("13_aula_1763_pie", blur=8, oscuro=0.55, hasta_f=0.14), *[dict(c, hasta_f=0.14) for c in CAMPANA],
               F("15_ninos_1763", zoom=(1.0, 1.08), df=0.14, hasta_f=0.27),
               F("01_aula_reloj", zoom=(1.0, 1.06), df=0.27, hasta_f=0.42),
               F("13_aula_1763_sentados", zoom=(1.05, 1.1), df=0.42, hasta_f=0.6),
               MESA(oscuro=0.45, blur=1.5, df=0.6), SOLDADOS(vel=0.0, d0=0.6),
               T("LA CAMPANA", "palabra", pos=(0.5, 0.86), ancla="mm", df=0.0, hasta_f=0.13),
               T("LAS FILAS", "palabra", pos=(0.5, 0.2), ancla="mm", df=0.15, hasta_f=0.26),
               T("LOS CURSOS POR EDAD", "palabra", pos=(0.06, 0.88), ancla="ls", df=0.28, hasta_f=0.41),
               T("LA ASISTENCIA OBLIGATORIA", "palabra", pos=(0.5, 0.2), ancla="mm", df=0.43, hasta_f=0.59),
               T("ENCAJAR", "palabra_grande", pos=(0.5, 0.3), ancla="mm", df=0.78)],
        sfx=[("campana_bronce", 0.0, 0.6), ("golpe_suave", 0.14, 0.4), ("timbre", 0.27, 0.2), ("golpe_suave", 0.42, 0.4),
             ("tambor", 0.6, 0.6)],
        edicion="Montaje de la herencia, una palabra por imagen: campana, filas, aula de 2026, aula de 1763, y los "
                "soldaditos quietos en formación sobre la mesa. «ENCAJAR» al final.",
    ),
    dict(
        id="H03", escena="Veredicto", voz="NARRADOR",
        texto="Y aquí está el dilema. // Esa misma escuela, / nacida para formar súbditos, / "
              "es la que enseñó a leer a millones de niños pobres / que nunca habrían pisado un aula.",
        era="1763", animo="esperanza",
        capas=[F("13_aula_1763_sentados", zoom=(1.12, 1.0), centro=(0.5, 0.55)), VELA,
               RESP(0.45, 0.6, 0.5, 0.4, (40, 30, 12), 0.6, d=2.0, sube=3.0, parpadea=False)],
        sfx=[("fuego", 0.0, 0.3)],
        edicion="El aula de 1763 de nuevo, ahora con luz cálida que sube: la misma imagen, otra mirada. "
                "La cámara se aleja despacio.",
    ),
    dict(
        id="H04", escena="Veredicto", voz="NARRADOR",
        texto="¿Fue una mala idea? // ¿O la mejor mala idea de la historia?",
        post=1.2, era=None, animo="oscuro",
        capas=[NEGRO,
               T("¿UNA MALA IDEA?", "palabra", pos=(0.5, 0.4), ancla="mm", df=0.08),
               T("¿O LA MEJOR MALA IDEA DE LA HISTORIA?", "palabra", pos=(0.5, 0.56), ancla="mm", df=0.45)],
        sfx=[("golpe_suave", 0.45, 0.4)],
        edicion="Sobre negro, la pregunta del video en dos líneas. Silencio al final.",
    ),
    dict(
        id="H05", escena="Cierre", voz="MARTINA",
        texto="Son las ocho. // Hoy me voy a quedar sentada / un segundo más. / Para preguntarme / por qué me paro.",
        pre=1.6, post=1.0, sin_musica=True, era="2026",
        capas=[F(AULA, blur=14, oscuro=0.72, zoom=(1.0, 1.0), hasta=1.6),
               RELOJ(h=0.86, minutos=(59, 59), segundero=True, seg0=57, hasta=1.6),
               F("04_cierre_martina", zoom=(1.0, 1.25), centro=((0.5, 0.5), (0.47, 0.5)), d=1.6)],
        sfx=[("tictac", 0.0, 0.2), ("timbre", 0.15, 1.0)],
        edicion="Cierre en espejo: el mismo reloj del inicio, 7:59:57. Suena el timbre y corte al aula: todos de "
                "pie mirando al frente… y Martina sentada, mirando a cámara. Empuje lento hacia ella. Sin música.",
    ),
    dict(
        id="H06", escena="Cierre", voz="NARRADOR",
        texto="¿Y tú? / ¿Qué cambiarías de tu escuela, si pudieras? // Te leo en los comentarios. / "
              "Esto es GamiAula: / la educación, contada sin filtro.",
        post=1.2, fundido=(0.4, 0.8), era="archivo", animo="oscuro",
        capas=[F("06_archivo_cerrado", zoom=(1.0, 1.06), centro=(0.53, 0.6), oscuro=0.55), LAMPARA,
               VELO((0.5, 0.5), (0.7, 0.5), 0.6),
               T("GAMIAULA", "marca", pos=(0.5, 0.46), ancla="mm", df=0.45, anim="parpadeo"),
               T("LA EDUCACIÓN, CONTADA SIN FILTRO", "cita_fuente", pos=(0.5, 0.6), ancla="mm", df=0.7)],
        sfx=[("papel", 0.3, 0.4)],
        edicion="La carpeta del archivo vuelve a cerrarse bajo la lámpara. Marca del canal. Espacio para la pantalla final.",
    ),
    dict(
        id="H07", escena="Créditos", voz=None, texto="", dur=9.0, fundido=(0.5, 1.0), animo="oscuro",
        capas=[NEGRO,
               T("FUENTES", "creditos_tit", pos=(0.08, 0.17), ancla="ls", d=0.2),
               T("German History in Documents and Images  ·  Reglamento general de escuelas rurales (1763)",
                 "creditos", pos=(0.08, 0.26), ancla="ls", d=0.4),
               T("J. G. Fichte  ·  Discursos a la nación alemana (1807–1808), segundo discurso",
                 "creditos", pos=(0.08, 0.32), ancla="ls", d=0.6),
               T("Horace Mann  ·  Seventh Annual Report (1843)  ·  Ley de asistencia de Massachusetts (1852)",
                 "creditos", pos=(0.08, 0.38), ancla="ls", d=0.8),
               T("Memoria Chilena / Universidad de Chile  ·  Instituto Pedagógico (1889)",
                 "creditos", pos=(0.08, 0.44), ancla="ls", d=1.0),
               T("Mineduc  ·  Jornada Escolar Completa (1997)  ·  OCDE, Education at a Glance 2023",
                 "creditos", pos=(0.08, 0.5), ancla="ls", d=1.2),
               T("Robert Owen  ·  «Eight hours labour, eight hours recreation, eight hours rest» (1817)",
                 "creditos", pos=(0.08, 0.56), ancla="ls", d=1.4),
               T("Martina y el archivero son personajes ficticios. Las figuras históricas se muestran en silueta. "
                 "Todas las imágenes son recreaciones.", "nota", pos=(0.08, 0.7), ancla="ls", d=1.7)],
        sfx=[("campana_bronce", 0.05, 0.35)],
        edicion="Créditos de fuentes sobre negro. Sirve como pantalla final de YouTube.",
    ),
]

for _b in BLOQUES:
    _b.setdefault("sfx_f", True)   # en este video todos los tiempos de efectos son fracciones de la toma

# Notas de pronunciación para la locución.
PRONUNCIACION = [
    ("Prusia / prusiano", "PRÚ-sia / pru-SIA-no"),
    ("Federico II", "Federico Segundo"),
    ("Jena", "YÉ-na"),
    ("Johann Gottlieb Fichte", "YÓ-jan GOT-lib FÍJ-te"),
    ("Wilhelm von Humboldt", "VÍL-jelm fon JÚM-bolt"),
    ("Volksschule / Gymnasium", "FOLKS-shu-le / güim-NÁ-sium (solo en pantalla)"),
    ("Horace Mann", "JÓ-ras MAN"),
    ("Massachusetts", "ma-sa-CHÚ-sets"),
    ("Robert Owen", "RÓ-bert ÓU-en"),
    ("OCDE", "o-ce-de-É"),
    ("GamiAula", "ga-mi-ÁU-la"),
    ("1763 / 1806 / 1807 / 1809 / 1843 / 1852 / 1889 / 1997", "en palabras, sin abreviar"),
]

# Datos que se afirman en el video y su respaldo.
VERIFICACION = [
    ("Reglamento general de escuelas rurales (Generallandschulreglement) firmado por Federico II en 1763; "
     "escuela desde los 5 años hasta los 13-14", "GHDI (texto del reglamento, §1); Wikipedia «Prussian education system»"),
    ("Prusia entre los primeros países con escuela obligatoria; Francia y Gran Bretaña, recién en los 1880",
     "Wikipedia «Prussian education system»"),
    ("El reglamento habla de formar en el temor de Dios y «otras cosas útiles»",
     "Preámbulo del reglamento (GHDI). VERIFICAR la traducción exacta antes de publicar."),
    ("Batalla de Jena-Auerstedt, 14 oct 1806, en un día; Prusia pierde cerca de la mitad de su territorio (Tilsit, 1807)",
     "Historia general; Wikipedia «Battle of Jena–Auerstedt» y «Treaties of Tilsit»"),
    ("Fichte, Discursos a la nación alemana, Berlín ocupado, invierno 1807-1808; cita del segundo discurso",
     "GHDI; traducción de Jones y Turnbull (1922), p. 21 (Wikiquote). Cita traducida al español."),
    ("Humboldt dirige la sección de culto e instrucción desde 1809; idea de Bildung; sistema en etapas "
     "(Elementarschule/Volksschule, Gymnasium, universidad)", "Wikipedia «Wilhelm von Humboldt»; materiales LMU"),
    ("Volksschule de 8 años gratuita; las cuotas del Gymnasium y la universidad separaban a las clases sociales",
     "Wikipedia «Prussian education system»"),
    ("Horace Mann visita Prusia en 1843; su Séptimo Informe; Massachusetts, primera ley de asistencia obligatoria (1852)",
     "Wikipedia «Horace Mann»; Massachusetts Compulsory Attendance Act 1852"),
    ("Instituto Pedagógico de Santiago abierto en 1889 con profesores alemanes contratados",
     "Memoria Chilena; reseña Universidad de Chile"),
    ("Robert Owen, industrial galés, y el lema de las 8 horas (1817)",
     "Exhibición de la Biblioteca de Cornell; The Conversation. Fecha muy citada, sin escaneo primario."),
    ("Jornada Escolar Completa, ley de 1997 (Chile)", "Leyes 19.494 y 19.532 (BCN); Universidad de Chile"),
    ("Chile: 8.297 horas obligatorias de 1.º básico a 2.º medio; OCDE: 7.634",
     "Currículum Nacional (Mineduc), con datos de OCDE Education at a Glance 2023. VERIFICAR en la tabla OCDE."),
    ("No se afirma: que los maestros fueran soldados; que el reglamento fijara 8 horas; que la escuela se creara "
     "para obreros de fábrica", "Se evitan a propósito: no hay respaldo suficiente."),
]

DESCRIPCION = """El oscuro origen de por qué estudias 8 horas al día | GamiAula

Dicen que la escuela se diseñó en Prusia para fabricar soldados y obreros obedientes. Abrimos el expediente: Federico II y la escuela obligatoria de 1763, la derrota frente a Napoleón, la cita más oscura de Fichte, las dos escuelas de Humboldt, el viaje de Horace Mann, los profesores alemanes que llegaron a Chile… y de dónde salen de verdad tus 8 horas en el liceo. Cinco documentos, cinco veredictos.

Capítulos
{capitulos}

Fuentes
· German History in Documents and Images · Generallandschulreglement (1763) y Discursos de Fichte (1807-1808)
· Wikipedia · Prussian education system; Wilhelm von Humboldt; Horace Mann
· Memoria Chilena y Universidad de Chile · Instituto Pedagógico (1889)
· Biblioteca del Congreso Nacional · Leyes de Jornada Escolar Completa (1997)
· Mineduc / OCDE · Education at a Glance 2023 (horas obligatorias de clase)
· Cornell University Library · Robert Owen y la jornada de 8 horas

Martina y el archivero son personajes ficticios. Las figuras históricas se muestran en silueta. Todas las imágenes son recreaciones animadas.

#educación #historia #Prusia #Chile #documental
"""
