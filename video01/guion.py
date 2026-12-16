"""Guion y dirección de edición del Video 1 (fuente única de verdad).

Cada bloque es una toma: una frase de locución + su dirección visual y sonora.
De aquí salen el video horizontal, los shorts, los PDF de locución y de edición,
los subtítulos .srt y la descripción de YouTube con capítulos.

Marcas en el texto de locución:
  " / "  pausa corta (~0,35 s)
  " // " pausa larga (~0,8 s)
  *palabra*  énfasis (solo para el PDF de locución)

Coordenadas de las capas: normalizadas al cuadro 16:9 (0..1).
  "df": momento de entrada como fracción de la duración del bloque.
  "d":  momento de entrada en segundos desde el inicio del bloque.
"""

TITULO = "El día que 32 maestros cambiaron las notas"
CANAL = "GamiAula"

# ---------------------------------------------------------------- utilidades


def F(img, zoom=(1.0, 1.06), centro=((0.5, 0.5), (0.5, 0.5)), blur=0, oscuro=0.0, **kw):
    """Fondo a pantalla completa con movimiento de cámara (Ken Burns)."""
    return dict(t="fondo", img=img, zoom=zoom, centro=centro, blur=blur, oscuro=oscuro, **kw)


def S(img, h=0.8, pos=((0.5, 0.5), (0.5, 0.5)), escala=(1.0, 1.0), rot=(0.0, 0.0), **kw):
    """Recorte (PNG con alfa) animado sobre el cuadro."""
    return dict(t="sprite", img=img, h=h, pos=pos, escala=escala, rot=rot, **kw)


def T(txt, estilo="tag", pos=(0.07, 0.165), ancla="ls", **kw):
    """Texto en pantalla."""
    return dict(t="texto", txt=txt, estilo=estilo, pos=pos, ancla=ancla, **kw)


def CAP(txt):
    """Rótulo de capítulo, arriba a la izquierda, primeros segundos."""
    return T(txt, "capitulo", pos=(0.07, 0.1), ancla="ls", d=0.25, hasta=4.2)


def NOTA(txt, hasta=5.0):
    return T(txt, "nota", pos=(0.07, 0.215), ancla="ls", d=0.4, hasta=hasta)


TEXTURA = F("01_textura_negra", zoom=(1.0, 1.03))
NEGRO = dict(t="negro")


def FOCO(cx=0.5, cy=0.55, r=0.55, fuerza=0.75):
    """Oscurece fuera de un óvalo de luz (foco de estudio)."""
    return dict(t="foco", c=(cx, cy), r=r, fuerza=fuerza)


# ---------------------------------------------------------------- bloques

BLOQUES = [
    # ============================ APERTURA ============================
    dict(
        id="B01", escena="Apertura", voz="NARRADOR",
        texto="Una hoja de respuestas no miente. // O eso creíamos.",
        pre=1.6, post=0.5, fundido=(0.0, 0.0), animo="oscuro",
        capas=[TEXTURA, dict(t="parpadeo"), FOCO(0.5, 0.45, 0.45, 0.85)],
        sfx=[("zumbido", 0.0, 1.0), ("tubo", 0.2, 0.8), ("tubo", 1.1, 0.6)],
        edicion="Negro con textura. El tubo fluorescente parpadea dos veces antes de la primera palabra. "
                "Sin música todavía: solo el zumbido.",
    ),
    dict(
        id="B02", escena="Apertura", voz="NARRADOR",
        texto="Cada círculo relleno es la decisión de un niño. / Y cada borrón / deja una *huella*.",
        post=0.4, animo="oscuro",
        capas=[TEXTURA,
               S("02_hoja_lapiz", h=0.92, pos=((0.5, 0.53), (0.5, 0.5)), escala=(1.0, 1.12), rot=(-2.0, -0.5),
                 efecto="caer"),
               FOCO(0.5, 0.5, 0.6, 0.6)],
        sfx=[("papel", 0.0, 0.8), ("lapiz", 0.9, 0.7), ("zumbido", 0.0, 0.6)],
        edicion="La hoja cae sobre la mesa (entrada stop-motion) y la cámara empuja lento. "
                "Sonido de lápiz sobre papel en «decisión».",
    ),
    dict(
        id="B03", escena="Apertura", voz="NARRADOR",
        texto="En Atlanta, alguien empezó a contar esos borrones. // Y lo que encontró / terminó en un *tribunal*.",
        post=0.6, fundido=(0.0, 0.6), animo="tension",
        capas=[TEXTURA,
               S("02_hoja_lapiz", h=0.92, pos=((0.5, 0.5), (0.62, 0.6)), escala=(1.12, 1.9), rot=(-0.5, 0.0)),
               FOCO(0.5, 0.5, 0.45, 0.8)],
        sfx=[("subida", -2.6, 0.9), ("golpe", -0.05, 1.0)],
        edicion="Acercamiento continuo hasta llenar el cuadro con los círculos. Subida de tensión que corta "
                "en seco con un golpe grave al fundido a negro.",
    ),
    dict(
        id="B04", escena="Título", voz=None, texto="", dur=5.2, fundido=(0.0, 0.7), animo="oscuro",
        capas=[TEXTURA,
               T("El día que 32 maestros", "titulo", pos=(0.5, 0.45), ancla="mm", anim="maquina", d=0.4, dur_anim=1.5),
               T("cambiaron las notas", "titulo", pos=(0.5, 0.56), ancla="mm", anim="maquina", d=2.0, dur_anim=1.2)],
        sfx=[("maquina", 0.4, 0.9)],
        edicion="Tarjeta de título: se escribe letra por letra, como máquina de escribir, sobre la textura oscura.",
    ),
    # ============================ I · LA META ============================
    dict(
        id="B05", escena="I · La meta", voz="NARRADOR",
        texto="Atlanta, Georgia. / A comienzos de los dos mil, el distrito escolar de la ciudad "
              "se volvió un ejemplo para todo el país. / Los puntajes subían año tras año, / "
              "incluso en escuelas donde nada más parecía mejorar.",
        fundido=(0.8, 0.0), animo="oscuro",
        capas=[F("04_escuela_noche", zoom=(1.0, 1.16), centro=((0.5, 0.5), (0.7, 0.5))),
               CAP("I  ·  LA META"),
               T("ATLANTA, GEORGIA  ·  AÑOS 2000", "tag", df=0.12, hasta_f=0.85)],
        sfx=[("grillos", 0.0, 0.7)],
        edicion="Plano general de la escuela de noche. Acercamiento lento hacia la única ventana encendida. "
                "Grillos de fondo. Entra la música (drone grave).",
    ),
    dict(
        id="B06", escena="I · La meta", voz="NARRADOR",
        texto="En esos años, una ley federal, / «Que ningún niño se quede atrás», / ataba el futuro de cada escuela "
              "/ a los resultados de sus pruebas estandarizadas. // Las escuelas que no mejoraban / "
              "podían ser intervenidas, / o incluso *cerradas*.",
        animo="oscuro",
        capas=[NEGRO,
               S("ref_director_manos_atras", h=0.78, pos=((0.62, 0.57), (0.6, 0.57)), escala=(1.0, 1.05)),
               FOCO(0.6, 0.45, 0.45, 0.85),
               T("NO CHILD LEFT BEHIND  ·  LEY FEDERAL DE 2002", "tag", df=0.12, hasta_f=0.95)],
        sfx=[("golpe_suave", 0.0, 0.5)],
        edicion="Primera aparición del director: silueta en sombra, manos atrás, bajo una luz cenital. "
                "Rótulo con el nombre de la ley.",
    ),
    dict(
        id="B07", escena="I · La meta", voz="NARRADOR",
        texto="Para la administración, esos números lo eran todo. / Había metas que cumplir. / "
              "Quien las cumplía recibía reconocimiento / y bonos. // Quien no, / recibía visitas, "
              "advertencias / y *miedo*.",
        animo="oscuro",
        capas=[F("07_sala_metas100", zoom=(1.1, 1.14), blur=14, oscuro=0.6),
               S("05_tablero_barras", h=0.6, pos=((0.5, 0.41), (0.5, 0.41)), escala=(1.0, 1.05),
                 efecto="barrido_arriba", dur_anim=1.8),
               T("METAS", "palabra", pos=(0.3, 0.82), ancla="ms", df=0.18),
               T("BONOS", "palabra", pos=(0.5, 0.82), ancla="ms", df=0.42),
               T("MIEDO", "palabra_roja", pos=(0.7, 0.82), ancla="ms", df=0.86)],
        sfx=[("tic", 0.3, 0.5), ("golpe_suave", -1.2, 0.8)],
        edicion="El tablero de barras se revela de abajo hacia arriba. Las palabras METAS, BONOS y MIEDO "
                "aparecen sincronizadas con la voz; MIEDO entra en rojo con un golpe sordo.",
    ),
    dict(
        id="B08", escena="I · La meta", voz="MARTA",
        texto="Nos decían que la escuela dependía de nosotros. / Que si los números no subían, / nos iban a cerrar.",
        animo="oscuro",
        capas=[F("07_sala_metas100", zoom=(1.12, 1.16), blur=10, oscuro=0.55),
               S("06_marta_hablando", h=0.74, pos=((0.5, 0.57), (0.5, 0.56)), escala=(1.0, 1.06)),
               FOCO(0.45, 0.55, 0.6, 0.55),
               NOTA("RECREACIÓN  ·  MARTA ES UN PERSONAJE FICTICIO")],
        sfx=[("zumbido", 0.0, 0.5)],
        edicion="Marta frente al monitor con su nombre en la lista (pose «hablando»). Fondo del aula desenfocado. "
                "Rótulo obligatorio de recreación.",
    ),
    dict(
        id="B09", escena="I · La meta", voz="MARTA",
        texto="Y uno empieza a creer que no es trampa. // Que es solo / *ayudar*.",
        post=1.0, fundido=(0.0, 0.6), animo="oscuro",
        capas=[F("07_sala_metas100", zoom=(1.16, 1.2), blur=10, oscuro=0.6),
               S("06_marta_pensando", h=0.74, pos=((0.5, 0.56), (0.47, 0.56)), escala=(1.06, 1.16)),
               FOCO(0.42, 0.5, 0.5, 0.7)],
        sfx=[("zumbido", 0.0, 0.5)],
        edicion="Corte a la pose «pensando». Empuje lento hacia su rostro. Silencio de un segundo antes del fundido.",
    ),
    # ============================ II · LA GOMA ============================
    dict(
        id="B10", escena="II · La goma", voz="NARRADOR",
        texto="Años después, una investigación del estado lo describiría con una palabra: / *cultura*. // "
              "Una cultura de miedo, / de intimidación / y de represalias. / Donde lo único prohibido / "
              "era no cumplir la meta.",
        fundido=(0.6, 0.0), animo="tension",
        capas=[F("07_sala_metas100", zoom=(1.18, 1.0), centro=((0.5, 0.62), (0.5, 0.5))),
               CAP("II  ·  LA GOMA"),
               T("«Una cultura de miedo, intimidación y represalias»", "cita", pos=(0.5, 0.76), ancla="ms",
                 df=0.42),
               T("INFORME ESTATAL DE GEORGIA, 2011  ·  TRADUCCIÓN", "cita_fuente", pos=(0.5, 0.815), ancla="ms",
                 df=0.45)],
        sfx=[("zumbido", 0.0, 0.8)],
        edicion="La cámara se aleja desde la silla vacía hasta revelar el pizarrón «Metas: 100%». "
                "La cita del informe aparece abajo cuando la voz dice «una cultura de miedo».",
    ),
    dict(
        id="B11", escena="II · La goma", voz="NARRADOR",
        texto="Y entonces aparece la goma de borrar. / Una respuesta incorrecta / se vuelve correcta. / "
              "Y otra. / Y otra. // Primero, en silencio. / Después, / como *costumbre*.",
        animo="tension",
        capas=[TEXTURA,
               S("08_borrador_papel", h=0.95, pos=((0.5, 0.5), (0.4, 0.58)), escala=(1.0, 1.35),
                 efecto="frotar", frotar=[(0.18, 0.3), (0.42, 0.5), (0.53, 0.6), (0.62, 0.7)]),
               FOCO(0.55, 0.45, 0.55, 0.65),
               T("DE INCORRECTA A CORRECTA", "palabra_roja", pos=(0.5, 0.82), ancla="ms", df=0.2, hasta_f=0.72)],
        sfx=[("goma", 0.18, 1.0), ("goma", 0.42, 1.0), ("goma", 0.53, 1.0), ("goma", 0.62, 1.0)],
        sfx_f=True,
        edicion="La goma frota la hoja en cuatro pasadas cortas, sincronizadas con «incorrecta», «y otra», "
                "«y otra». Cada pasada lleva su sonido de goma.",
    ),
    dict(
        id="B12", escena="II · La goma", voz="MARTA",
        texto="Lo peor es que una vez que cruzas la primera línea, / la segunda / ya no pesa tanto.",
        post=0.9, fundido=(0.0, 0.7), animo="tension",
        capas=[NEGRO,
               S("ref_marta_expediente", h=0.86, pos=((0.6, 0.56), (0.58, 0.56)), escala=(1.0, 1.05), brillo=1.25),
               FOCO(0.59, 0.48, 0.62, 0.7)],
        sfx=[],
        edicion="Marta sola en la oscuridad, con un expediente apretado contra el pecho. Luz cenital dura.",
    ),
    # ============================ III · EL SILENCIO ============================
    dict(
        id="B13", escena="III · El silencio", voz="NARRADOR",
        texto="Muchos lo sabían. / Algunos participaron. / Otros miraron hacia otro lado. // "
              "Porque hacer la pregunta en voz alta / tenía un *precio*.",
        fundido=(0.6, 0.0), animo="oscuro",
        capas=[F("09_pasillo", zoom=(1.0, 1.22), centro=((0.5, 0.5), (0.62, 0.62))),
               CAP("III  ·  EL SILENCIO")],
        sfx=[("zumbido", 0.0, 0.7)],
        edicion="Pasillo con los dos docentes junto a la puerta cerrada. Acercamiento lento hacia ellos, "
                "como si espiáramos.",
    ),
    dict(
        id="B14", escena="III · El silencio", voz="JAVIER",
        texto="Yo quería denunciar. / De verdad. // Pero tenía una hipoteca, / dos hijos / "
              "y un director que me miraba / como si el problema fuera yo.",
        animo="tension",
        capas=[NEGRO,
               S("10_javier_luz_baja", h=0.95, pos=((0.44, 0.535), (0.44, 0.53)), escala=(1.0, 1.07)),
               FOCO(0.42, 0.45, 0.5, 0.8),
               S("ref_director_observando", h=0.78, pos=((0.84, 0.58), (0.83, 0.58)), opacidad=0.85,
                 df=0.62, fade=1.2, brillo=1.5),
               NOTA("RECREACIÓN  ·  JAVIER ES UN PERSONAJE FICTICIO")],
        sfx=[("latido", 0.62, 0.6)], sfx_f=True,
        edicion="Primer plano de Javier en luz baja. Cuando dice «un director que me miraba», aparece al fondo, "
                "a la derecha, la silueta del director en sombra.",
    ),
    dict(
        id="B15", escena="III · El silencio", voz="JAVIER",
        texto="Uno se convence / de que el sistema / es más grande que uno.",
        post=1.2, fundido=(0.0, 0.9), animo="oscuro",
        capas=[NEGRO, dict(t="piso"),
               S("11_javier_espaldas", h=0.7, pos=((0.5, 0.62), (0.5, 0.5)), escala=(1.0, 0.42),
                 pasos=True)],
        sfx=[("pasos", 0.0, 0.8)],
        edicion="Javier de espaldas se aleja hacia la oscuridad hasta desaparecer. Pasos que se apagan.",
    ),
    # ============================ IV · EL RASTRO ============================
    dict(
        id="B16", escena="IV · El rastro", voz="NARRADOR",
        texto="Pero los borrones dejan rastro. // A fines de los dos mil, un diario local, "
              "The Atlanta Journal-Constitution, / publicó análisis de saltos de puntaje / "
              "que casi no tenían explicación estadística.",
        fundido=(0.6, 0.0), animo="tension",
        capas=[TEXTURA,
               S("02_hoja_lapiz", h=0.82, pos=((0.33, 0.52), (0.33, 0.52)), rot=(-4, -4), efecto="caer"),
               S("13_periodico", h=0.72, pos=((1.2, 0.52), (0.67, 0.5)), rot=(8, 3), df=0.3, mov_dur=0.9),
               FOCO(0.5, 0.5, 0.65, 0.55),
               CAP("IV  ·  EL RASTRO"),
               T("THE ATLANTA JOURNAL-CONSTITUTION", "tag", df=0.35, hasta_f=0.95)],
        sfx=[("papel", 0.0, 0.7), ("papel", 0.3, 0.9)], sfx_f=True,
        edicion="La hoja ya está sobre la mesa; el diario entra deslizándose desde la derecha cuando se nombra "
                "al Atlanta Journal-Constitution.",
    ),
    dict(
        id="B17", escena="IV · El rastro", voz="NARRADOR",
        texto="Después, el estado revisó las hojas de la prueba de 2009 / buscando algo muy concreto: / "
              "borrones que convertían respuestas incorrectas / en correctas. // Demasiados borrones.",
        animo="tension",
        capas=[TEXTURA,
               S("08_borrador_papel", h=0.95, pos=((0.5, 0.5), (0.58, 0.45)), escala=(1.05, 1.5)),
               FOCO(0.5, 0.5, 0.5, 0.7),
               T("PRUEBA CRCT  ·  2009", "tag", df=0.08, hasta_f=0.5),
               T("DEMASIADOS BORRONES", "palabra_roja", pos=(0.5, 0.82), ancla="ms", df=0.86)],
        sfx=[("tic", 0.5, 0.5), ("golpe_suave", 0.86, 0.9)], sfx_f=True,
        edicion="Acercamiento a la hoja con la goma. «DEMASIADOS BORRONES» entra en rojo al final.",
    ),
    dict(
        id="B18", escena="IV · El rastro", voz="NARRADOR",
        texto="En julio de 2011, el informe encargado por el gobernador fue demoledor. / "
              "Se confirmó trampa en cuarenta y cuatro de las cincuenta y seis escuelas investigadas. / "
              "Ciento setenta y ocho educadores fueron señalados, / entre ellos treinta y ocho directores. // "
              "Más de ochenta *confesaron*.",
        animo="tension",
        capas=[TEXTURA,
               S("12_carpeta", h=0.62, pos=((0.5, 0.5), (0.5, 0.5)), escala=(1.0, 1.05), efecto="caer",
                 apagar=(0.2, 0.75)),
               T("JULIO 2011  ·  INFORME ESTATAL", "tag", df=0.04, hasta_f=0.98),
               T("44/56", "dato_num", pos=(0.18, 0.52), ancla="ms", df=0.24, contar=True),
               T("ESCUELAS CON TRAMPA", "dato_lbl", pos=(0.18, 0.6), ancla="ms", df=0.26),
               T("178", "dato_num", pos=(0.41, 0.52), ancla="ms", df=0.55, contar=True),
               T("EDUCADORES SEÑALADOS", "dato_lbl", pos=(0.41, 0.6), ancla="ms", df=0.57),
               T("38", "dato_num", pos=(0.6, 0.52), ancla="ms", df=0.72, contar=True),
               T("DIRECTORES", "dato_lbl", pos=(0.6, 0.6), ancla="ms", df=0.74),
               T("82", "dato_num_rojo", pos=(0.8, 0.52), ancla="ms", df=0.9, contar=True),
               T("CONFESIONES", "dato_lbl", pos=(0.8, 0.6), ancla="ms", df=0.92)],
        sfx=[("papel", 0.0, 0.8), ("golpe_suave", 0.24, 0.8), ("golpe_suave", 0.55, 0.8),
             ("golpe_suave", 0.72, 0.8), ("golpe", 0.9, 0.9)], sfx_f=True,
        edicion="La carpeta cae y se oscurece; encima aparecen las cuatro cifras del informe, una por una, "
                "contando hacia arriba. «82 confesiones» en rojo.",
    ),
    dict(
        id="B19", escena="IV · El rastro", voz="NARRADOR",
        texto="La noticia recorrió el país. / El distrito que había sido un ejemplo / se convirtió en una *advertencia*.",
        animo="tension",
        capas=[TEXTURA,
               S("13_periodico", h=0.86, pos=((0.5, 0.5), (0.5, 0.5)), escala=(0.15, 1.0), rot=(-340, -3),
                 mov_dur=1.1, escala_dur=1.1),
               FOCO(0.5, 0.5, 0.6, 0.6)],
        sfx=[("barrido", 0.0, 0.9), ("golpe_suave", 1.0, 0.8)],
        edicion="Clásico giro de periódico de los noventa: entra girando desde el centro y se detiene en seco.",
    ),
    dict(
        id="B20", escena="IV · El rastro", voz="NARRADOR",
        texto="En 2013, un gran jurado acusó a treinta y cinco personas. / Entre ellas, la exsuperintendente "
              "Beverly Hall, / a quien la fiscalía señaló como la cabeza de todo. // Ella siempre lo negó. / "
              "Murió de cáncer / antes de ser juzgada.",
        post=0.9, fundido=(0.0, 0.7), animo="tension",
        capas=[TEXTURA,
               S("12_carpeta", h=0.5, pos=((0.27, 0.6), (0.27, 0.6)), rot=(6, 6), opacidad=0.8),
               S("14_foto_fallecida", h=0.8, pos=((0.62, 0.5), (0.62, 0.5)), escala=(1.0, 1.06), rot=(-2, -2),
                 efecto="caer", df=0.22),
               T("2013  ·  35 ACUSADOS", "tag", df=0.03, hasta_f=0.6),
               T("IMAGEN RECREADA. NO ES UNA FOTOGRAFÍA REAL.", "nota", pos=(0.07, 0.215), ancla="ls", df=0.3,
                 hasta_f=0.95)],
        sfx=[("papel", 0.22, 0.8), ("golpe", 0.88, 0.8)], sfx_f=True,
        edicion="La foto de expediente cae junto a la carpeta cuando se nombra a Beverly Hall. No se muestra su "
                "rostro. Rótulo de imagen recreada.",
    ),
    # ============================ V · EL JUICIO ============================
    dict(
        id="B21", escena="V · El juicio", voz="NARRADOR",
        texto="Veintiuno de los acusados se declararon culpables antes del juicio. / Doce llegaron hasta el final. // "
              "El primero de abril de 2015, / el jurado declaró culpables a once de ellos. / "
              "Algunos, por crimen organizado: / una ley pensada para mafias, / aplicada a educadores.",
        fundido=(0.6, 0.0), animo="tension",
        capas=[F("15_tribunal", zoom=(1.0, 1.1), centro=((0.5, 0.5), (0.62, 0.48))),
               CAP("V  ·  EL JUICIO"),
               T("1 DE ABRIL DE 2015  ·  CONDADO DE FULTON", "tag", df=0.36, hasta_f=0.98),
               T("11 DE 12", "dato_num", pos=(0.82, 0.72), ancla="ms", df=0.55),
               T("CULPABLES", "dato_lbl", pos=(0.82, 0.775), ancla="ms", df=0.57)],
        sfx=[("mazo", 0.52, 1.0)], sfx_f=True,
        edicion="Sala del tribunal, plano sobrio y estable con un acercamiento casi imperceptible. "
                "Mazo en «declaró culpables».",
    ),
    dict(
        id="B22", escena="V · El juicio", voz="NARRADOR",
        texto="En total, treinta y dos educadores terminaron condenados. / Ocho fueron sentenciados a prisión. // "
              "El juez dijo que era / lo más enfermo que había pasado en esa ciudad.",
        animo="tension",
        capas=[F("15_tribunal", zoom=(1.12, 1.15), blur=12, oscuro=0.6),
               S("16_monitor_tachados", h=0.66, pos=((0.5, 0.44), (0.5, 0.44)), escala=(1.0, 1.05)),
               T("32", "dato_num_rojo", pos=(0.16, 0.5), ancla="ms", df=0.04, contar=True),
               T("CONDENADOS", "dato_lbl", pos=(0.16, 0.57), ancla="ms", df=0.06),
               T("«Lo más enfermo que ha pasado en esta ciudad»", "cita", pos=(0.5, 0.76), ancla="ms", df=0.58),
               T("JUEZ JERRY BAXTER, 2015  ·  TRADUCCIÓN", "cita_fuente", pos=(0.5, 0.815), ancla="ms", df=0.6)],
        sfx=[("crt", 0.0, 0.6), ("golpe_suave", 0.04, 0.8)], sfx_f=True,
        edicion="Monitor con la lista de nombres tachados (ficticios). Cifra 32 en rojo a la izquierda. "
                "La cita del juez aparece abajo.",
    ),
    dict(
        id="B23", escena="V · El juicio", voz="NARRADOR",
        texto="Las condenas dividieron al país. / Para algunos, fue justicia: / adultos que traicionaron "
              "a los niños que debían proteger. // Para otros, los maestros fueron el eslabón más débil / "
              "de un sistema que exigía resultados imposibles / y que nunca se sentó en el *banquillo*.",
        animo="tension",
        capas=[F("15_tribunal", zoom=(1.15, 1.0), centro=((0.85, 0.45), (0.5, 0.5)), oscuro=0.25),
               T("JUSTICIA", "palabra", pos=(0.3, 0.82), ancla="ms", df=0.12),
               T("¿CHIVOS EXPIATORIOS?", "palabra_roja", pos=(0.68, 0.82), ancla="ms", df=0.5)],
        sfx=[("golpe_suave", 0.12, 0.6), ("golpe_suave", 0.5, 0.7)], sfx_f=True,
        edicion="La cámara se aleja del jurado hasta mostrar la sala vacía. Dos palabras enfrentadas: "
                "JUSTICIA y ¿CHIVOS EXPIATORIOS?, el dilema del video.",
    ),
    dict(
        id="B24", escena="V · El juicio", voz="MARTA",
        texto="Yo también me lo pregunté. / ¿De verdad fueron solo ellos? // ¿O fuimos todos / "
              "un poco parte del *problema*?",
        post=1.0, fundido=(0.0, 0.8), animo="oscuro",
        capas=[NEGRO,
               S("06_marta_pensando", h=1.0, pos=((0.3, 0.56), (0.8, 0.56)), escala=(1.0, 1.06)),
               FOCO(0.5, 0.5, 0.55, 0.8)],
        sfx=[],
        edicion="Paneo lento desde el monitor, donde se lee su nombre en la lista, hasta el rostro de Marta.",
    ),
    # ============================ VI · LOS NIÑOS ============================
    dict(
        id="B25", escena="VI · Los niños", voz="NARRADOR",
        texto="Y en medio de todo, / hay alguien que casi nunca aparece en los titulares. // Los *niños*.",
        post=1.0, fundido=(1.0, 0.0), animo="esperanza",
        capas=[F("17_nino_banca", zoom=(1.0, 1.1), centro=((0.5, 0.5), (0.5, 0.56))),
               CAP("VI  ·  LOS NIÑOS")],
        sfx=[("pajaros", 0.0, 0.6)],
        edicion="Cambio de luz: mañana cálida. El niño solo en la banca, de espaldas. La música cambia a "
                "un tono más cálido pero triste.",
    ),
    dict(
        id="B26", escena="VI · Los niños", voz="NARRADOR",
        texto="Niños que pasaron de curso con notas que decían que sabían leer, / cuando no sabían. // "
              "Niños que se quedaron sin el apoyo que necesitaban, / porque en el papel, / ya no lo necesitaban.",
        animo="esperanza",
        capas=[F("17_nino_banca", zoom=(1.1, 1.14), centro=((0.5, 0.56), (0.5, 0.56)), blur=12, oscuro=0.45),
               S("18_mano_examen", h=0.62, pos=((0.5, 0.52), (0.5, 0.5)), escala=(1.0, 1.08))],
        sfx=[("pajaros", 0.0, 0.4)],
        edicion="La mano del niño sostiene el lápiz sobre una hoja en blanco. No escribe.",
    ),
    dict(
        id="B27", escena="VI · Los niños", voz="NARRADOR",
        texto="Una nota es un número. / Pero detrás de cada número / hay una pregunta que nadie respondió: // "
              "¿qué sabe realmente este niño?",
        post=1.2, fundido=(0.0, 0.9), animo="esperanza",
        capas=[F("17_nino_banca", zoom=(1.1, 1.35), centro=((0.5, 0.56), (0.52, 0.6))),
               T("¿Qué sabe realmente este niño?", "cita", pos=(0.5, 0.78), ancla="ms", df=0.72)],
        sfx=[("pajaros", 0.0, 0.4)],
        edicion="Acercamiento lento a la nuca del niño. La pregunta queda escrita en pantalla al final.",
    ),
    # ============================ VII · LA PREGUNTA ============================
    dict(
        id="B28", escena="VII · La pregunta", voz="NARRADOR",
        texto="La historia de Atlanta no es solo la de unas personas que hicieron trampa. / "
              "Es la de un sistema que premió los números / y castigó la *honestidad*.",
        fundido=(0.6, 0.0), animo="oscuro",
        capas=[F("19_pizarron_meta", zoom=(1.0, 1.08)), CAP("VII  ·  LA PREGUNTA")],
        sfx=[("zumbido", 0.0, 0.5)],
        edicion="Pizarrón «Meta: ?» en la misma sala. Acercamiento lento.",
    ),
    dict(
        id="B29", escena="VII · La pregunta", voz="NARRADOR",
        texto="Y nos deja una pregunta incómoda. // Si tu trabajo, tu escuela y tus colegas / "
              "dependieran de un número… / ¿qué habrías hecho *tú*?",
        post=1.6, animo="oscuro",
        capas=[F("19_pizarron_meta", zoom=(1.08, 1.08)),
               dict(t="borrado", caja=(0.24, 0.34, 0.76, 0.68), desde_f=0.08, hasta_f=0.62,
                    mano="20_mano_borrador"),
               T("¿Qué habrías hecho tú?", "tiza", pos=(0.5, 0.53), ancla="mm", df=0.74, anim="maquina",
                 dur_anim=1.4)],
        sfx=[("tiza", 0.08, 1.0)], sfx_f=True,
        edicion="Una mano borra «Meta: ?» con el borrador (la tiza queda como mancha). Al final aparece, escrita "
                "con tiza, la pregunta al espectador.",
    ),
    dict(
        id="B30", escena="Cierre", voz="NARRADOR",
        texto="Te leo en los comentarios. / Esto es GamiAula: / la educación, contada sin filtro.",
        post=1.2, fundido=(0.5, 0.8), animo="oscuro",
        capas=[TEXTURA,
               T("GAMIAULA", "marca", pos=(0.5, 0.48), ancla="mm", d=0.3),
               T("LA EDUCACIÓN, CONTADA SIN FILTRO", "cita_fuente", pos=(0.5, 0.6), ancla="mm", df=0.55)],
        sfx=[("golpe_suave", 0.3, 0.6)],
        edicion="Marca del canal sobre la textura. Espacio para pantalla final de YouTube (últimos 5–20 s).",
    ),
    dict(
        id="B31", escena="Créditos", voz=None, texto="", dur=8.0, fundido=(0.5, 1.0), animo="oscuro",
        capas=[NEGRO,
               T("FUENTES", "creditos_tit", pos=(0.1, 0.3), ancla="ls", d=0.2),
               T("Georgia Public Broadcasting  ·  Hallazgos de la investigación estatal (5 jul 2011)",
                 "creditos", pos=(0.1, 0.42), ancla="ls", d=0.4),
               T("The Atlanta Journal-Constitution  ·  The story so far (1 abr 2015)",
                 "creditos", pos=(0.1, 0.5), ancla="ls", d=0.6),
               T("Associated Press / GPB  ·  11 Atlanta Educators Convicted In Test Cheating Scandal (1 abr 2015)",
                 "creditos", pos=(0.1, 0.58), ancla="ls", d=0.8),
               T("Marta y Javier son personajes ficticios. Las imágenes son recreaciones.",
                 "nota", pos=(0.1, 0.72), ancla="ls", d=1.0)],
        sfx=[],
        edicion="Fondo negro con los créditos de fuentes. Se puede usar como pantalla final de YouTube.",
    ),
]

# ---------------------------------------------------------------- shorts (9:16)
# Cada short reutiliza bloques de la misma locución: se graba una sola vez.

SHORTS = [
    dict(id="S1", titulo="La hoja que no mentía", gancho="¿Una hoja de respuestas puede mentir?",
         bloques=["B01", "B02", "B03"]),
    dict(id="S2", titulo="Metas, bonos y miedo", gancho="La presión que empujó a maestros a hacer trampa",
         bloques=["B07", "B08"]),
    dict(id="S3", titulo="La goma de borrar", gancho="Así empezó el mayor fraude escolar de EE. UU.",
         bloques=["B11", "B12"]),
    dict(id="S4", titulo="El precio del silencio", gancho="¿Denunciarías a tu jefe si arriesgas tu casa?",
         bloques=["B14", "B15"]),
    dict(id="S5", titulo="Los números del informe", gancho="44 escuelas. 178 educadores. 82 confesiones.",
         bloques=["B18"]),
    dict(id="S6", titulo="Una ley contra mafias", gancho="Maestros juzgados como crimen organizado",
         bloques=["B21"]),
    dict(id="S7", titulo="Justicia o chivos expiatorios", gancho="32 condenados. ¿Justicia o chivos expiatorios?",
         bloques=["B23"]),
    dict(id="S8", titulo="Los niños", gancho="Las víctimas que nadie nombró",
         bloques=["B25", "B26"]),
    dict(id="S9", titulo="Qué habrías hecho tú", gancho="Tu trabajo depende de un número. ¿Qué haces?",
         bloques=["B28", "B29"]),
]

# Notas de pronunciación para la locución.
PRONUNCIACION = [
    ("Atlanta", "a-TLAN-ta (en español)"),
    ("Georgia", "YÓR-ya, como en inglés (el estado de EE. UU.)"),
    ("The Atlanta Journal-Constitution", "di at-LAN-ta YÉR-nal cons-ti-TÚ-shon"),
    ("Beverly Hall", "BÉ-ver-li JOL"),
    ("Jerry Baxter", "YÉ-rri BÁKS-ter (solo aparece en pantalla)"),
    ("Fulton", "FÚL-ton (solo aparece en pantalla)"),
    ("GamiAula", "ga-mi-ÁU-la"),
    ("2009 / 2011 / 2013 / 2015", "dos mil nueve, dos mil once, dos mil trece, dos mil quince"),
]

# Datos que se afirman en el video y su respaldo.
VERIFICACION = [
    ("44 de 56 escuelas con trampa confirmada; 178 educadores, 38 directores; más de 80 confesiones (82)",
     "Informe del gobernador de Georgia, 5 jul 2011 (NPR, GPB, AJC)"),
    ("La investigación describe una «cultura de miedo, intimidación y represalias»",
     "Informe estatal 2011 (AJC: «State: Hall created culture of fear»). Cita traducida."),
    ("La revisión estatal se centró en la prueba CRCT de 2009 y en borrones de incorrecta a correcta",
     "Informe estatal 2011 / análisis de borrones del estado"),
    ("2013: gran jurado acusa a Beverly Hall y otras 34 personas (35 en total)",
     "Education Week / AJC"),
    ("21 se declararon culpables; 12 fueron a juicio; 11 culpables el 1 abr 2015; 32 condenados en total",
     "PBS NewsHour, Education Week, AP/GPB (abr 2015)"),
    ("8 de los 11 sentenciados a prisión (de 1 a 7 años en la sentencia inicial)",
     "Education Week, abr 2015"),
    ("Cita del juez Jerry Baxter: «the sickest thing that's ever happened in this town»",
     "Cobertura del juicio, abr 2015. Traducida."),
    ("Beverly Hall murió de cáncer antes de ser juzgada y siempre negó los cargos",
     "PBS NewsHour / Education Week"),
    ("A fines de los 2000 el AJC publicó análisis de alzas de puntaje improbables",
     "AJC «The story behind the story». VERIFICAR el año exacto si se quiere decir en pantalla."),
    ("Estudiantes promovidos con notas infladas y sin apoyo de refuerzo",
     "Cobertura AJC del caso. VERIFICAR antes de publicar si se quiere citar un caso concreto."),
]
