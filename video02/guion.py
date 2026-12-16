"""Guion y dirección de edición del Video 2 (fuente única de verdad).

«La maestra que dividió a su clase por el color de ojos» · Jane Elliott, Riceville (Iowa), 1968.

Estructura (distinta del Video 1): relato enmarcado.
  · Arranca en frío con dos voces de ex alumnos y la pregunta del video (ganchos).
  · Marco: agosto de 1984, una sala de proyección donde los ex alumnos ven la película de su clase.
  · El recuerdo (1968/1970) se ve como película de 16 mm; la sala de 1984 es azul y fría.
  · Se vuelve a la sala dos veces: en el clímax (Ana se ríe) y para el debate final.
Ana y Tomás son personajes ficticios (compuestos) que representan a los alumnos de esa clase.

Cada bloque es una toma: una frase de locución + su dirección visual y sonora.
Marcas en el texto de locución:
  " / "  pausa corta (~0,35 s)
  " // " pausa larga (~0,8 s)
  *palabra*  énfasis (solo para el PDF de locución)
Coordenadas normalizadas al cuadro 16:9 (0..1). "df" = entrada como fracción de la toma; "d" = en segundos.
"""

TITULO = "La maestra que dividió a su clase por el color de ojos"
CANAL = "GamiAula"

# ---------------------------------------------------------------- utilidades


def F(img, zoom=(1.0, 1.06), centro=((0.5, 0.5), (0.5, 0.5)), blur=0, oscuro=0.0, **kw):
    """Fondo a pantalla completa con movimiento de cámara (Ken Burns)."""
    return dict(t="fondo", img=img, zoom=zoom, centro=centro, blur=blur, oscuro=oscuro, **kw)


def S(img, h=0.8, pos=((0.5, 0.5), (0.5, 0.5)), escala=(1.0, 1.0), rot=(0.0, 0.0), **kw):
    """Recorte (PNG con alfa) animado sobre el cuadro."""
    if isinstance(pos[0], (int, float)):
        pos = (pos, pos)
    return dict(t="sprite", img=img, h=h, pos=pos, escala=escala, rot=rot, **kw)


def T(txt, estilo="tag", pos=(0.07, 0.165), ancla="ls", **kw):
    """Texto en pantalla."""
    return dict(t="texto", txt=txt, estilo=estilo, pos=pos, ancla=ancla, **kw)


def CAP(txt):
    """Rótulo de capítulo, arriba a la izquierda, primeros segundos."""
    return T(txt, "capitulo", pos=(0.085, 0.1), ancla="ls", d=0.25, hasta=4.2)


def NOTA(txt, hasta=5.5, pos=(0.085, 0.215), **kw):
    return T(txt, "nota", pos=pos, ancla="ls", d=kw.pop("d", 0.5), hasta=hasta, **kw)


def REC(nombre, estilo):
    """Rótulo de personaje ficticio (obligatorio la primera vez que habla)."""
    return [dict(t="velo"), T(nombre, estilo, pos=(0.085, 0.165), d=0.3, hasta=5.5),
            NOTA("PERSONAJE FICTICIO  ·  RECREACIÓN")]


def FOCO(cx=0.5, cy=0.55, r=0.55, fuerza=0.75, **kw):
    """Oscurece fuera de un óvalo de luz."""
    return dict(t="foco", c=(cx, cy), r=r, fuerza=fuerza, **kw)


def RESP(cx, cy, rx, ry, color, fuerza, **kw):
    """Resplandor aditivo (luz del proyector, del televisor, de los focos)."""
    return dict(t="resplandor", c=(cx, cy), r=(rx, ry), color=color, fuerza=fuerza, **kw)


def PEL(marco=True, borde="16MM   RICEVILLE   1970"):
    """Película vieja: vaivén, rayas y polvo; con marco = cuadro de 16 mm con perforaciones."""
    return dict(t="pelicula", marco=marco, borde=borde)


NEGRO = dict(t="negro")
SALA = "01_sala_proyeccion"
PANTALLA = (0.37, 0.11, 0.90, 0.665)          # pantalla de la sala, en fracciones del fondo 01
HAZ = RESP(0.18, 0.25, 0.24, 0.11, (70, 100, 140), 0.55)
LUZ_PANTALLA = RESP(0.635, 0.39, 0.36, 0.42, (28, 42, 66), 0.45)
MOTAS = dict(t="motas", caja=(0.02, 0.13, 0.38, 0.37), n=70)
TINTE_SALA = (0.80, 0.92, 1.16)
CARRETES = [(0.194, 0.271, 0.19), (0.68, 0.255, 0.188, (0.58, 0.38))]
OJO_A, OJO_C = "12_ojo_azul", "13_ojo_cafe"


def ANA_SALA(**kw):
    return S("03_ana_adulta_perfil", h=0.6, pos=(0.22, 0.71), tinte=TINTE_SALA, luz_proyector=True, **kw)


# ---------------------------------------------------------------- bloques

BLOQUES = [
    # ============================ APERTURA (ganchos) ============================
    dict(
        id="A01", escena="Apertura", voz=None, texto="", dur=4.0, sin_musica=True,
        capas=[dict(t="cuenta", desde=5, hasta_num=2), PEL(marco=False)],
        sfx=[("arranque", 0.0, 1.0), ("proyector", 0.0, 0.8), ("tic", 1.0, 0.6), ("tic", 2.0, 0.6),
             ("bip", 3.0, 1.0)],
        edicion="Negro. El proyector arranca (el traqueteo acelera) y corre la cuenta regresiva de película "
                "5-4-3-2 con el sector que barre. En el «2», el bip clásico. Nada de música.",
    ),
    dict(
        id="A02", escena="Apertura", voz="ANA",
        texto="Tenía ocho años / cuando mi profesora me dijo que yo era *mejor* que mis amigos. // Y le creí.",
        pre=0.3, post=0.5, sin_musica=True, era="1968",
        capas=[F(OJO_A, zoom=(1.0, 1.28)), PEL(), *REC("ANA  ·  8 AÑOS  ·  OJOS AZULES", "tag_azul")],
        sfx=[("proyector", 0.0, 0.5)],
        edicion="Corte directo al ojo azul en primerísimo plano, dentro del cuadro de 16 mm. Empuje lento. "
                "Primera voz del video: Ana, adulta, recordando. Rótulo de personaje ficticio.",
    ),
    dict(
        id="A03", escena="Apertura", voz="TOMAS",
        texto="Yo me sentaba dos pupitres más atrás. / Tengo los ojos cafés. // A mí me pusieron *esto*.",
        post=0.9, sin_musica=True, era="1968", sfx_f=True,
        capas=[F(OJO_C, zoom=(1.0, 1.22), hasta_f=0.74),
               S("14_collar_puesto", h=0.62, pos=(0.5, 0.55), escala=(1.0, 1.05), efecto="caer", df=0.74),
               FOCO(0.5, 0.52, 0.6, 0.7, df=0.74),
               PEL(), *REC("TOMÁS  ·  8 AÑOS  ·  OJOS CAFÉS", "tag_cafe")],
        sfx=[("proyector", 0.0, 0.5), ("tela", 0.72, 0.9), ("golpe_suave", 0.74, 0.9)],
        edicion="El ojo café, mismo encuadre que el azul. En «esto», corte seco a negro y cae el collar de tela "
                "puesto en un cuello. Golpe sordo.",
    ),
    dict(
        id="A04", escena="Apertura", voz="NARRADOR",
        texto="Duró dos días. // Pero dividió a un pueblo entero, / le costó a una familia su negocio / y todavía hoy divide opiniones.",
        era="1968", animo="tension",
        capas=[F("09_aula_cenital_llena", zoom=(1.0, 1.12), hasta_f=0.22),
               F("06_pueblo_arriba", zoom=(1.08, 1.16), df=0.22, hasta_f=0.47),
               F("25_calle_noche", zoom=(1.1, 1.4), centro=((0.5, 0.5), (0.47, 0.58)), df=0.47, hasta_f=0.73),
               F("30_caja_recuerdos", zoom=(1.12, 1.2), centro=((0.48, 0.56), (0.48, 0.56)), df=0.73),
               PEL(),
               T("2 DÍAS", "palabra", pos=(0.92, 0.2), ancla="rs", df=0.04, hasta_f=0.21),
               T("UN PUEBLO DIVIDIDO", "palabra", pos=(0.92, 0.2), ancla="rs", df=0.24, hasta_f=0.46),
               T("UN NEGOCIO CERRADO", "palabra_roja", pos=(0.92, 0.2), ancla="rs", df=0.49, hasta_f=0.72),
               T("+50 AÑOS DE DEBATE", "palabra", pos=(0.92, 0.2), ancla="rs", df=0.75)],
        sfx=[("proyector", 0.0, 0.4), ("golpe_suave", 0.22, 0.5), ("golpe_suave", 0.47, 0.5),
             ("golpe_suave", 0.73, 0.5)], sfx_f=True,
        edicion="Montaje rápido de lo que viene, como un adelanto: el aula desde arriba, el pueblo, la vitrina "
                "«CERRADO», la caja con el collar. Cada corte con un golpe sordo y una palabra clave.",
    ),
    dict(
        id="A05", escena="Apertura", voz="NARRADOR",
        texto="¿Fue la lección más importante de sus vidas? // ¿O un experimento / que nunca debió hacerse con *niños*?",
        post=0.8, fundido=(0.0, 0.4), animo="tension",
        capas=[dict(t="dividido", a=OJO_A, b=OJO_C, abrir=0.6, zoom=(1.0, 1.08)),
               T("¿LECCIÓN?", "palabra_azul", pos=(0.5, 0.29), ancla="mm", df=0.08),
               T("¿O DAÑO?", "palabra_cafe", pos=(0.5, 0.77), ancla="mm", df=0.5)],
        sfx=[("barrido", 0.0, 0.8), ("golpe", -0.3, 0.8)],
        edicion="Pantalla dividida: el ojo azul entra desde la izquierda, el café desde la derecha. La pregunta "
                "del video escrita sobre cada mitad. Golpe grave y negro.",
    ),
    dict(
        id="A06", escena="Título", voz=None, texto="", dur=5.6, fundido=(0.0, 0.6), era="1968", animo="nostalgia",
        capas=[NEGRO, RESP(0.5, 0.48, 0.55, 0.6, (40, 34, 26), 0.8),
               T("LA MAESTRA QUE DIVIDIÓ", "intertitulo", pos=(0.53, 0.36), ancla="mm", anim="parpadeo", d=0.35),
               T("A SU CLASE", "intertitulo", pos=(0.53, 0.5), ancla="mm", anim="parpadeo", d=0.7),
               T("POR EL COLOR DE OJOS", "intertitulo", pos=(0.53, 0.64), ancla="mm", anim="parpadeo", d=1.05),
               T("GAMIAULA  ·  LA EDUCACIÓN, CONTADA SIN FILTRO", "intertitulo_sub", pos=(0.53, 0.79), ancla="mm",
                 anim="parpadeo", d=1.9),
               PEL(borde="GAMIAULA   ROLLO 02")],
        sfx=[("proyector", 0.0, 0.7), ("golpe_suave", 0.35, 0.6)],
        edicion="Intertítulo de película muda: el título se enciende en tres líneas, con parpadeo de proyector, "
                "dentro del cuadro de 16 mm. Traqueteo de fondo.",
    ),
    # ============================ 0 · LA SALA, 1984 ============================
    dict(
        id="B01", escena="0 · La sala, 1984", voz="NARRADOR",
        texto="Agosto de 1984. / Riceville, Iowa. // Un grupo de adultos se sienta en una sala oscura / a ver una película.",
        fundido=(0.8, 0.0), era="1984", animo="frio",
        capas=[F(SALA, zoom=(1.0, 1.06), centro=((0.5, 0.5), (0.45, 0.52))), dict(t="parpadeo"),
               HAZ, LUZ_PANTALLA, MOTAS, ANA_SALA(df=0.45, fade=0.8),
               CAP("0  ·  LA SALA"), T("RICEVILLE, IOWA  ·  AGOSTO DE 1984", "tag", df=0.1, hasta_f=0.9)],
        sfx=[("proyector", 0.0, 0.6)],
        edicion="La sala de proyección de 1984, fría y azul. El haz del proyector parpadea y se ve el polvo "
                "flotando. A mitad de la toma aparece Ana adulta sentada, de perfil, mirando la pantalla.",
    ),
    dict(
        id="B02", escena="0 · La sala, 1984", voz="NARRADOR",
        texto="La filmó la televisión en 1970, / dentro de su sala de clases. // Los protagonistas son ellos. / A los *ocho* años.",
        era="1984", animo="frio",
        capas=[NEGRO,
               S("02_proyector", h=0.62, pos=((0.44, 0.55), (0.47, 0.55)), escala=(1.0, 1.08), carretes=CARRETES),
               RESP(0.71, 0.62, 0.28, 0.26, (60, 92, 135), 0.8), FOCO(0.48, 0.52, 0.62, 0.7),
               T("THE EYE OF THE STORM  ·  ABC NEWS, 1970", "tag", df=0.25, hasta_f=0.95)],
        sfx=[("proyector", 0.0, 1.0)],
        edicion="El proyector de 16 mm en la oscuridad: los dos carretes giran (stop-motion, a saltos) y la lente "
                "brilla. Rótulo con el nombre real del documental de 1970.",
    ),
    dict(
        id="B03", escena="0 · La sala, 1984", voz="ANA",
        texto="Yo no quería venir. // Hay cosas que uno prefiere dejar guardadas en una caja.",
        era="1984", animo="frio",
        capas=[F(SALA, zoom=(1.12, 1.16), centro=((0.4, 0.55), (0.4, 0.55)), blur=10, oscuro=0.35),
               S("03_ana_adulta_boca", h=0.88, pos=((0.36, 0.6), (0.36, 0.6)), escala=(1.0, 1.04),
                 tinte=TINTE_SALA, luz_proyector=True),
               RESP(0.7, 0.4, 0.38, 0.5, (34, 52, 80), 0.6),
               T("ANA  ·  1984", "tag_azul", pos=(0.085, 0.165), d=0.3, hasta=5.5)],
        sfx=[("proyector", 0.0, 0.45)],
        edicion="Primer plano de Ana adulta con la mano en la boca. La luz azul de la pantalla le parpadea en la cara.",
    ),
    dict(
        id="B04", escena="0 · La sala, 1984", voz="NARRADOR",
        texto="Pero esta historia empieza antes. // En 1968.",
        post=0.9, era="1984", animo="frio", a_blanco=0.7,
        capas=[F(SALA, zoom=(1.0, 1.9), centro=((0.5, 0.5), (0.635, 0.39)),
                 pantalla=("04_camino_amanecer", *PANTALLA, 0.82)),
               dict(t="parpadeo"), HAZ, MOTAS],
        sfx=[("proyector", 0.0, 0.7), ("subida", -2.6, 0.5)],
        edicion="En la pantalla ya corre la película (el camino a la escuela). La cámara entra en la pantalla "
                "hasta llenarla y todo se funde a la luz blanca del proyector.",
    ),
    # ============================ I · EL PUEBLO ============================
    dict(
        id="C01", escena="I · El pueblo", voz="NARRADOR",
        texto="Riceville era un pueblo agrícola de menos de mil habitantes. / Maíz, / una iglesia, / una escuela. // Y casi todos, / *blancos*.",
        de_blanco=0.8, era="1968", animo="nostalgia",
        capas=[F("06_pueblo_arriba", zoom=(1.0, 1.15), centro=((0.5, 0.5), (0.45, 0.56))), PEL(marco=False),
               CAP("I  ·  EL PUEBLO"), T("RICEVILLE, IOWA  ·  1968", "tag", df=0.1, hasta_f=0.9)],
        sfx=[("pajaros", 0.0, 0.7), ("proyector", 0.0, 0.25)],
        edicion="Sale de la luz blanca a la maqueta del pueblo vista desde arriba, cálida, de película vieja. "
                "Acercamiento lento hacia la iglesia y la escuela.",
    ),
    dict(
        id="C02", escena="I · El pueblo", voz="NARRADOR",
        texto="Ahí enseñaba Jane Elliott, / profesora de tercero básico. // Para sus alumnos, / el racismo era algo que pasaba en la televisión. / *Lejos*.",
        era="1968", animo="nostalgia",
        capas=[F("04_camino_amanecer", zoom=(1.0, 1.08), centro=((0.5, 0.5), (0.5, 0.45))),
               S("05_ninos_caminando", h=0.34, pos=((1.18, 0.8), (0.66, 0.79)), andar=1.7, fade=0),
               PEL(), T("JANE ELLIOTT  ·  PROFESORA DE TERCERO BÁSICO", "tag", df=0.08, hasta_f=0.6)],
        sfx=[("pajaros", 0.0, 0.6), ("pasos", 0.5, 0.35)],
        edicion="El camino de tierra entre el maíz, al amanecer, hacia la escuela de ladrillo. Ana, Tomás y dos "
                "compañeros entran caminando desde la derecha. La profesora no aparece: solo su nombre.",
    ),
    # ============================ II · LA NOCHE ANTES ============================
    dict(
        id="D01", escena="II · La noche antes", voz="NARRADOR",
        texto="4 de abril de 1968. / En Memphis, / asesinan a Martin Luther King. // Esa noche, / Jane Elliott ve las noticias.",
        fundido=(0.6, 0.0), era="1968", animo="oscuro",
        capas=[F("07_cocina_tv", zoom=(1.0, 1.08), centro=((0.5, 0.5), (0.56, 0.46))),
               RESP(0.565, 0.38, 0.3, 0.36, (40, 80, 140), 0.55),
               S("08_maestra_silla", h=0.6, pos=(0.54, 0.9), tinte=(0.75, 0.88, 1.15), luz_proyector=True,
                 df=0.62, fade=0.6),
               PEL(marco=False), CAP("II  ·  LA NOCHE ANTES"),
               T("MEMPHIS  ·  4 DE ABRIL DE 1968", "tag", df=0.08, hasta_f=0.6)],
        sfx=[("tv", 0.0, 0.8)],
        edicion="La cocina de 1968, de noche, iluminada solo por el televisor encendido (la pantalla parpadea). "
                "Al final, la profesora de espaldas, sentada frente al televisor. Nunca se le ve la cara.",
    ),
    dict(
        id="D02", escena="II · La noche antes", voz="NARRADOR",
        texto="Un periodista blanco le pregunta a un líder negro / quién va a mantener unida, ahora, / a *su* gente.",
        era="1968", animo="oscuro",
        capas=[F("07_cocina_tv", zoom=(1.6, 2.0), centro=((0.565, 0.4), (0.565, 0.39)), oscuro=0.15),
               RESP(0.5, 0.45, 0.5, 0.6, (40, 80, 140), 0.45),
               PEL(marco=False),
               T("«¿Quién va a mantener unida a su gente?»", "cita", pos=(0.5, 0.74), ancla="ms", df=0.55),
               T("PREGUNTA DE UN PERIODISTA EN TV  ·  SEGÚN JANE ELLIOTT", "cita_fuente", pos=(0.5, 0.8),
                 ancla="ms", df=0.62)],
        sfx=[("tv", 0.0, 1.0)],
        edicion="La cámara entra al televisor: solo luz azul que vibra (no se muestra ninguna imagen real de la "
                "noticia). La pregunta aparece escrita como cita.",
    ),
    dict(
        id="D03", escena="II · La noche antes", voz="NARRADOR",
        texto="Ese «su gente» / la indignó. // Ya habían hablado de discriminación en clases. / Pero hablar, / pensó, / no *bastaba*.",
        era="1968", animo="oscuro",
        capas=[F("07_cocina_tv", zoom=(1.15, 1.2), centro=((0.56, 0.5), (0.56, 0.5)), blur=9, oscuro=0.35),
               S("08_maestra_silla", h=0.86, pos=((0.5, 0.64), (0.5, 0.63)), escala=(1.0, 1.05),
                 tinte=(0.72, 0.86, 1.15), luz_proyector=True),
               RESP(0.52, 0.12, 0.45, 0.3, (40, 80, 140), 0.6), PEL(marco=False)],
        sfx=[("tv", 0.0, 0.5)],
        edicion="Plano cercano de la profesora de espaldas, la luz del televisor recortando su pelo y la silla. Quieta.",
    ),
    dict(
        id="D04", escena="II · La noche antes", voz="NARRADOR",
        texto="Al día siguiente, / sus alumnos llegaron confundidos. / No entendían por qué alguien mataría a un *héroe*.",
        era="1968", animo="nostalgia",
        capas=[F("11_pizarron", zoom=(1.0, 1.05)),
               T("viernes 5 de abril", "tiza", pos=(0.53, 0.44), ancla="mm", anim="maquina", df=0.08, dur_anim=2.2),
               S("ref_maestra_tiza", h=0.2, pos=((0.42, 0.47), (0.86, 0.47)), mov_dur=2.3, df=0.06,
                 hasta_f=0.31, fade=0.3),
               PEL(), T("VIERNES 5 DE ABRIL DE 1968", "tag", df=0.4, hasta_f=0.95)],
        sfx=[("tiza", 0.08, 0.8), ("timbre", 0.55, 0.6)], sfx_f=True,
        edicion="El pizarrón. Una mano de mujer escribe la fecha con tiza (solo la mano). Suena el timbre de la escuela.",
    ),
    dict(
        id="D05", escena="II · La noche antes", voz="NARRADOR",
        texto="La profesora les preguntó si querían saber / cómo se siente ser discriminado. // Dijeron que *sí*.",
        post=0.9, era="1968", animo="tension",
        capas=[F("10_aula_pizarron", zoom=(1.0, 1.14), centro=((0.5, 0.5), (0.5, 0.52))), PEL()],
        sfx=[("tictac", 0.0, 0.4)],
        edicion="La clase vista desde el pizarrón: ocho niños sentados que miran a cámara (a la profesora). "
                "Empuje muy lento durante la pregunta. En «sí», silencio de un segundo.",
    ),
    # ============================ III · DÍA UNO ============================
    dict(
        id="E01", escena="III · Día uno", voz=None, texto="", dur=3.0, era="1968", animo="tension",
        capas=[NEGRO, RESP(0.5, 0.48, 0.5, 0.55, (40, 34, 26), 0.7),
               T("DÍA UNO", "intertitulo", pos=(0.53, 0.47), ancla="mm", anim="parpadeo", d=0.25),
               T("VIERNES 5 DE ABRIL DE 1968", "intertitulo_sub", pos=(0.53, 0.6), ancla="mm", anim="parpadeo",
                 d=0.6),
               PEL(borde="16MM   DÍA UNO")],
        sfx=[("bip", 0.2, 0.8), ("proyector", 0.0, 0.6)],
        edicion="Intertítulo de película: «DÍA UNO». El bip de cambio de cuadro de las películas educativas.",
    ),
    dict(
        id="E02", escena="III · Día uno", voz="NARRADOR",
        texto="Los de ojos azules eran superiores. / Más inteligentes. / *Mejores*. // Los de ojos cafés, / no.",
        animo="tension",
        capas=[dict(t="dividido", a=OJO_A, b=OJO_C, abrir=0.5, zoom=(1.04, 1.1)),
               T("OJOS AZULES", "tag_azul", pos=(0.06, 0.09), ancla="ls", df=0.1),
               T("SUPERIORES", "palabra_azul", pos=(0.94, 0.42), ancla="rs", df=0.3),
               dict(t="velo", c=(0.12, 0.58), r=(0.3, 0.12), fuerza=0.6),
               T("OJOS CAFÉS", "tag_cafe", pos=(0.06, 0.59), ancla="ls", df=0.78),
               T("NO", "palabra_cafe", pos=(0.94, 0.92 - 0.1), ancla="rs", df=0.86)],
        sfx=[("barrido", 0.0, 0.6), ("golpe_suave", 0.86, 0.7)], sfx_f=True,
        edicion="Pantalla dividida de los dos ojos. Las reglas se escriben sobre cada mitad: azul arriba, café abajo.",
    ),
    dict(
        id="E03", escena="III · Día uno", voz="NARRADOR",
        texto="Los de ojos azules tendrían / cinco minutos más de recreo.",
        era="1968", animo="tension",
        capas=[F("10_aula_pizarron", zoom=(1.15, 1.15), blur=12, oscuro=0.55),
               dict(t="reloj", h=0.68, pos=(0.38, 0.5), minutos=(30, 35), hora=10, mover_f=(0.15, 0.55)),
               T("+5 MINUTOS", "palabra_azul", pos=(0.62, 0.48), ancla="ls", df=0.5),
               T("DE RECREO", "tag_azul", pos=(0.625, 0.56), ancla="ls", df=0.55), PEL()],
        sfx=[("tictac", 0.0, 0.8)],
        edicion="El reloj de pared: el minutero avanza cinco minutos, a saltos de stop-motion, mientras se escucha "
                "el tic-tac.",
    ),
    dict(
        id="E04", escena="III · Día uno", voz="NARRADOR",
        texto="Repetirían en el almuerzo. / Y se sentarían adelante.",
        era="1968", animo="tension",
        capas=[F("10_aula_pizarron", zoom=(1.1, 1.14), blur=10, oscuro=0.45),
               S("15_ana_mano_alzada", h=0.74, pos=(0.5, 0.6), escala=(1.0, 1.04), efecto="caer"),
               FOCO(0.5, 0.5, 0.6, 0.6), PEL(), T("OJOS AZULES  ·  ADELANTE", "tag_azul", df=0.1, hasta_f=0.95)],
        sfx=[("golpe_suave", 0.0, 0.4)],
        edicion="Ana niña en su pupitre de adelante, con la mano alzada y la sonrisa segura.",
    ),
    dict(
        id="E05", escena="III · Día uno", voz="NARRADOR",
        texto="Los de ojos cafés no podían usar el bebedero, / ni jugar con los de ojos azules.",
        era="1968", animo="tension", sfx_f=True,
        capas=[F("20_patio", zoom=(1.1, 1.14), blur=7, oscuro=0.45),
               S("17_bebedero", h=0.6, pos=(0.44, 0.54)),
               S("17_vasos", h=0.3, pos=(0.67, 0.66), efecto="caer", df=0.35),
               FOCO(0.52, 0.55, 0.62, 0.55), PEL(), T("OJOS CAFÉS", "tag_cafe", df=0.05, hasta_f=0.95)],
        sfx=[("papel", 0.35, 0.6), ("recreo", 0.0, 0.3)],
        edicion="El bebedero metálico, solo. Al lado cae la pila de vasos de papel.",
    ),
    dict(
        id="E06", escena="III · Día uno", voz="NARRADOR",
        texto="Y llevarían *un collar*, / para que todos los reconocieran desde lejos.",
        era="1968", animo="tension", sfx_f=True,
        capas=[NEGRO, S("14_collar_caja", h=0.52, pos=(0.5, 0.56), hasta_f=0.48),
               S("ref_maestra_manos_collar", h=0.4, pos=(0.5, 0.52), escala=(1.0, 1.1), df=0.5, efecto="caer"),
               FOCO(0.5, 0.53, 0.55, 0.7), PEL()],
        sfx=[("tela", 0.5, 1.0)],
        edicion="El collar de tela café en su caja de cartón. Corte: las manos de la profesora lo sostienen, tenso.",
    ),
    dict(
        id="E07", escena="III · Día uno", voz="TOMAS",
        texto="Me acuerdo del olor de esa tela. // Y de que nadie me miró / cuando me lo pusieron.",
        era="1968", animo="oscuro",
        capas=[F("10_aula_pizarron", zoom=(1.12, 1.16), blur=11, oscuro=0.55),
               S("16_tomas_collar", h=0.76, pos=(0.5, 0.6), escala=(1.0, 1.04)),
               FOCO(0.5, 0.5, 0.5, 0.75), PEL(), T("TOMÁS  ·  RECREACIÓN", "tag_cafe", d=0.3, hasta=5)],
        sfx=[("tictac", 0.0, 0.3)],
        edicion="Tomás niño en su pupitre, con el collar puesto, la mirada baja y el cuerpo recogido.",
    ),
    dict(
        id="E08", escena="III · Día uno", voz="NARRADOR",
        texto="Lo que pasó después / sorprendió incluso a la profesora. // Los de ojos azules se volvieron mandones. / Los de ojos cafés, / *callados*.",
        era="1968", animo="tension",
        capas=[F("20_patio", zoom=(1.05, 1.1), blur=5, oscuro=0.35),
               S("18_dos_filas", h=0.62, pos=((0.52, 0.6), (0.48, 0.6))),
               PEL(),
               T("MANDONES", "palabra_azul", pos=(0.1, 0.2), ancla="ls", df=0.38),
               T("CALLADOS", "palabra_cafe", pos=(0.9, 0.2), ancla="rs", df=0.86)],
        sfx=[("recreo", 0.0, 0.25)],
        edicion="Las dos filas en la puerta: los de ojos azules adelante, erguidos; los de collar atrás. Paneo lento.",
    ),
    dict(
        id="E09", escena="III · Día uno", voz="NARRADOR",
        texto="Ella lo resumiría así: // «Vi cómo niños maravillosos / se convertían en pequeños discriminadores, / crueles y desagradables. // En *quince minutos*.»",
        post=1.0, animo="oscuro",
        capas=[NEGRO, S("ref_maestra_contraluz", h=0.84, pos=((0.3, 0.56), (0.31, 0.56)), brillo=0.7),
               FOCO(0.3, 0.5, 0.5, 0.8),
               T("«En el espacio de", "cita", pos=(0.53, 0.46), ancla="ls", df=0.8),
               T("quince minutos.»", "cita", pos=(0.53, 0.54), ancla="ls", df=0.83),
               T("JANE ELLIOTT  ·  A CLASS DIVIDED (FRONTLINE, 1985)", "cita_fuente", pos=(0.53, 0.61), ancla="ls",
                 df=0.86)],
        sfx=[("latido", 0.85, 0.6)], sfx_f=True,
        edicion="La profesora en contraluz, de perfil y sin rostro. La cita textual (traducida) y su fuente aparecen al final.",
    ),
    dict(
        id="E10", escena="III · Día uno", voz="NARRADOR",
        texto="En el recreo, / un niño le gritó a otro «ojos cafés». // La respuesta fue un *golpe*.",
        post=0.9, era="1968", animo="tension", sfx_f=True,
        capas=[F("20_patio", zoom=(1.0, 1.1), centro=((0.5, 0.5), (0.5, 0.56))),
               S("21_fila_cafe_puerta", h=0.2, pos=(0.41, 0.59), hasta_f=0.66, fade=0.2),
               S("21_azules_corren", h=0.36, pos=((0.02, 0.76), (0.78, 0.76)), andar=3.2, fade=0, hasta_f=0.66),
               S("22_pelea", h=0.6, pos=(0.52, 0.64), efecto="caer", df=0.68),
               PEL()],
        sfx=[("recreo", 0.0, 0.8), ("golpe", 0.68, 0.9)],
        edicion="El patio a mediodía. Los de ojos azules cruzan corriendo; los de collar quedan junto a la puerta. "
                "En «golpe», corte seco al forcejeo entre los dos niños, con testigos.",
    ),
    dict(
        id="E11", escena="III · Día uno", voz="ANA",
        texto="Yo me reí ese día. // Me reí de mis amigos. / Y me sentí *bien*.",
        post=1.0, fundido=(0.0, 0.6), era="1984", animo="frio",
        capas=[F(SALA, zoom=(1.12, 1.16), centro=((0.4, 0.55), (0.4, 0.55)), blur=10, oscuro=0.4),
               S("29_ana_adulta_hablando", h=0.8, pos=(0.42, 0.62), escala=(1.0, 1.05), tinte=TINTE_SALA,
                 luz_proyector=True),
               RESP(0.75, 0.4, 0.38, 0.5, (34, 52, 80), 0.55)],
        sfx=[("proyector", 0.0, 0.4)],
        edicion="Vuelta brusca a 1984: Ana adulta, en la sala, de frente. Le cuesta. La luz del proyector parpadea.",
    ),
    # ============================ IV · DÍA DOS ============================
    dict(
        id="F01", escena="IV · Día dos", voz=None, texto="", dur=3.0, era="1968", animo="tension",
        capas=[NEGRO, RESP(0.5, 0.48, 0.5, 0.55, (40, 34, 26), 0.7),
               T("DÍA DOS", "intertitulo", pos=(0.53, 0.47), ancla="mm", anim="parpadeo", d=0.25),
               T("EL SIGUIENTE DÍA DE CLASES", "intertitulo_sub", pos=(0.53, 0.6), ancla="mm", anim="parpadeo",
                 d=0.6),
               PEL(borde="16MM   DÍA DOS")],
        sfx=[("bip", 0.2, 0.8), ("proyector", 0.0, 0.6)],
        edicion="Intertítulo de película: «DÍA DOS», con el bip de cambio de cuadro.",
    ),
    dict(
        id="F02", escena="IV · Día dos", voz="NARRADOR",
        texto="Al día siguiente, / la profesora les dijo que les había mentido. // Los mejores / eran los de ojos *cafés*.",
        era="1968", animo="tension",
        capas=[F("11_pizarron", zoom=(1.0, 1.06)),
               T("Les mentí.", "tiza", pos=(0.53, 0.44), ancla="mm", anim="maquina", df=0.3, dur_anim=1.3),
               PEL()],
        sfx=[("tiza", 0.3, 0.6)], sfx_f=True,
        edicion="El mismo pizarrón del día anterior. Aparece escrito con tiza: «Les mentí.»",
    ),
    dict(
        id="F03", escena="IV · Día dos", voz="NARRADOR",
        texto="Los collares cambiaron de cuello.",
        pre=0.4, post=1.2, era="1968", animo="tension", sfx_f=True,
        capas=[NEGRO, S("23_collar_cambia", h=0.42, pos=((0.5, 0.52), (0.5, 0.52)), escala=(1.0, 1.08)),
               FOCO(0.5, 0.52, 0.55, 0.75), PEL()],
        sfx=[("tela", 0.1, 1.0)],
        edicion="Frase corta, sola. Dos manos de niño se pasan el collar: la del vestido a cuadros lo recibe.",
    ),
    dict(
        id="F04", escena="IV · Día dos", voz="NARRADOR",
        texto="Y todo se repitió, / al revés. // Aunque con menos crueldad: / los de ojos cafés ya sabían / lo que dolía.",
        era="1968", animo="tension",
        capas=[F("10_aula_pizarron", zoom=(1.12, 1.16), blur=11, oscuro=0.5),
               S("24_ana_tapada", h=0.62, pos=(0.32, 0.6)), S("24_tomas_erguido", h=0.62, pos=(0.68, 0.6)),
               FOCO(0.32, 0.55, 0.42, 0.65, hasta_f=0.52), FOCO(0.68, 0.55, 0.42, 0.65, df=0.52), PEL(),
               T("OJOS AZULES  ·  CON COLLAR", "tag_azul", df=0.08, hasta_f=0.5),
               T("OJOS CAFÉS  ·  ADELANTE", "tag_cafe", df=0.55, hasta_f=0.97)],
        sfx=[("tictac", 0.0, 0.3)],
        edicion="Los mismos pupitres del primer día. La luz está sobre Ana, que se tapa la cara con el collar puesto; "
                "a mitad de la toma la luz pasa a Tomás, que se endereza.",
    ),
    dict(
        id="F05", escena="IV · Día dos", voz="TOMAS",
        texto="Por primera vez me senté derecho. // Y me dio miedo: / lo que yo valía / dependía de *una sola persona*.",
        post=0.9, era="1968", animo="oscuro",
        capas=[F("10_aula_pizarron", zoom=(1.14, 1.18), blur=11, oscuro=0.5),
               S("24_tomas_erguido", h=0.8, pos=(0.5, 0.6), escala=(1.0, 1.05)),
               FOCO(0.5, 0.5, 0.5, 0.72), PEL()],
        sfx=[],
        edicion="Tomás niño, erguido y sin collar, en primer plano. Empuje lento.",
    ),
    dict(
        id="F06", escena="IV · Día dos", voz="NARRADOR",
        texto="Al final, / los collares volvieron a su caja. / Y los niños escribieron lo que habían sentido.",
        post=0.9, fundido=(0.0, 0.7), era="1968", animo="nostalgia", sfx_f=True,
        capas=[NEGRO, S("14_collar_manos", h=0.38, pos=(0.5, 0.52), hasta_f=0.45),
               S("14_collar_caja", h=0.52, pos=(0.5, 0.56), efecto="caer", df=0.47),
               FOCO(0.5, 0.53, 0.55, 0.7), PEL()],
        sfx=[("tela", 0.05, 0.8), ("papel", 0.47, 0.6), ("lapiz", 0.7, 0.5)],
        edicion="Las manos sacan el collar; corte al collar de vuelta en su caja. Se oye un lápiz sobre papel. Fundido a negro.",
    ),
    # ============================ V · EL PRECIO ============================
    dict(
        id="G01", escena="V · El precio", voz="NARRADOR",
        texto="El periódico del pueblo publicó esas composiciones. // Y la historia salió de Riceville.",
        fundido=(0.6, 0.0), era="1968", animo="oscuro",
        capas=[F("06_pueblo_arriba", zoom=(1.18, 1.0), centro=((0.45, 0.55), (0.5, 0.5)), oscuro=0.25),
               PEL(marco=False), CAP("V  ·  EL PRECIO"),
               T("EL PERIÓDICO LOCAL PUBLICA LAS COMPOSICIONES", "tag", df=0.12, hasta_f=0.5),
               T("ASSOCIATED PRESS  ·  1968", "tag", df=0.55, hasta_f=0.95)],
        sfx=[("viento", 0.0, 0.5), ("maquina", 0.2, 0.25)], sfx_f=True,
        edicion="El pueblo desde arriba, ahora más apagado, y la cámara se aleja: la historia sale del pueblo.",
    ),
    dict(
        id="G02", escena="V · El precio", voz="NARRADOR",
        texto="Jane Elliott terminó en The Tonight Show, / frente a millones de personas.",
        era="1968", animo="oscuro",
        capas=[F("28_estudio_tv", zoom=(1.0, 1.14), centro=((0.5, 0.5), (0.58, 0.58))),
               RESP(0.5, 0.2, 0.4, 0.3, (60, 46, 24), 0.5), PEL(marco=False),
               T("THE TONIGHT SHOW  ·  1968", "tag", df=0.35, hasta_f=0.95)],
        sfx=[("zumbido", 0.0, 0.35)],
        edicion="El estudio de televisión genérico: cámara de tubo, focos y el sillón vacío. Sin logos reales.",
    ),
    dict(
        id="G03", escena="V · El precio", voz="NARRADOR",
        texto="Llegaron cartas de apoyo. / Y de odio. // «¿Cómo se atreve a probar este experimento cruel con niños blancos?»",
        era="1968", animo="tension", sfx_f=True,
        capas=[NEGRO, S("26_cartas_telefono", h=0.48, pos=(0.5, 0.64), efecto="vibrar", vibrar=[(0.02, 0.2), (0.3, 0.45)]),
               FOCO(0.5, 0.6, 0.55, 0.7),
               T("«¿Cómo se atreve a probar este", "cita", pos=(0.5, 0.15), ancla="ms", df=0.5),
               T("experimento cruel con niños blancos?»", "cita", pos=(0.5, 0.235), ancla="ms", df=0.53),
               T("CARTA ENVIADA A JANE ELLIOTT", "cita_fuente", pos=(0.5, 0.3), ancla="ms", df=0.58), PEL(marco=False)],
        sfx=[("telefono", 0.02, 0.8), ("papel", 0.5, 0.6)],
        edicion="Las cartas y el teléfono de disco, que vibra al sonar. La frase de la carta aparece arriba.",
    ),
    dict(
        id="G04", escena="V · El precio", voz="NARRADOR",
        texto="En el pueblo, / el rechazo fue más cerca. // Sus hijos fueron acosados. / A uno lo *golpearon*.",
        era="1968", animo="oscuro",
        capas=[F("27_nino_camina_solo", zoom=(1.0, 1.2), centro=((0.5, 0.5), (0.5, 0.58))), PEL(marco=False)],
        sfx=[("viento", 0.0, 0.8)],
        edicion="Un niño camina solo por el camino del maíz al atardecer, de espaldas. No se identifica a nadie real.",
    ),
    dict(
        id="G05", escena="V · El precio", voz="NARRADOR",
        texto="El negocio de su familia perdió a sus clientes. // Hasta que *cerró*.",
        post=0.9, era="1968", animo="oscuro",
        capas=[F("25_calle_noche", zoom=(1.0, 1.45), centro=((0.5, 0.5), (0.47, 0.58))), PEL(marco=False)],
        sfx=[("viento", 0.0, 0.8), ("golpe_suave", -1.0, 0.6)],
        edicion="La calle principal de noche. La cámara se acerca lento a la puerta con el letrero «CERRADO».",
    ),
    dict(
        id="G06", escena="V · El precio", voz="NARRADOR",
        texto="En 2003, / ella calculaba que cerca de un veinte por ciento del pueblo / seguía *furioso*.",
        post=1.0, fundido=(0.0, 0.7), era="1968", animo="oscuro",
        capas=[F("25_calle_noche", zoom=(1.45, 1.5), centro=((0.47, 0.58), (0.47, 0.58)), blur=8, oscuro=0.55),
               T("20%", "dato_num", pos=(0.5, 0.48), ancla="mm", df=0.3, contar=True),
               T("DEL PUEBLO SEGUÍA FURIOSO  ·  2003", "dato_lbl", pos=(0.5, 0.64), ancla="mm", df=0.4),
               T("ESTIMACIÓN DE JANE ELLIOTT EN UNA ENTREVISTA", "nota", pos=(0.5, 0.7), ancla="mm", df=0.5)],
        sfx=[("viento", 0.0, 0.6), ("golpe_suave", 0.3, 0.5)], sfx_f=True,
        edicion="La calle desenfocada y oscura. El 20 % se cuenta en grande al centro. Fundido a negro.",
    ),
    # ============================ VI · VOLVER A MIRAR ============================
    dict(
        id="H01", escena="VI · Volver a mirar", voz="NARRADOR",
        texto="De vuelta en 1984. // La película termina. / Se encienden las luces.",
        fundido=(0.6, 0.0), era="1984", animo="frio", sfx_f=True,
        capas=[F(SALA, zoom=(1.06, 1.0), centro=((0.45, 0.52), (0.5, 0.5))), dict(t="parpadeo"), HAZ, LUZ_PANTALLA,
               RESP(0.5, 0.35, 1.0, 1.0, (70, 58, 44), 2.0, df=0.82, sube=0.5, parpadea=False),
               ANA_SALA(), CAP("VI  ·  VOLVER A MIRAR")],
        sfx=[("proyector", 0.0, 0.5), ("rollo_fin", 0.52, 0.8), ("golpe_suave", 0.82, 0.5)],
        edicion="La sala de 1984. La cola del rollo golpea suelta en el proyector y, en «luces», se encienden: la sala "
                "se entibia.",
    ),
    dict(
        id="H02", escena="VI · Volver a mirar", voz="NARRADOR",
        texto="Los ex alumnos dijeron que esa lección / los acompañó toda la vida.",
        era="1984", animo="frio",
        capas=[F(SALA, zoom=(1.08, 1.12), centro=((0.5, 0.55), (0.5, 0.55)), blur=7, oscuro=0.2),
               RESP(0.5, 0.3, 0.9, 0.9, (58, 50, 40), 0.6, parpadea=False),
               S("29_ana_adulta_hablando", h=0.62, pos=((0.36, 0.64), (0.37, 0.64))),
               S("29_tomas_adulto_brazos", h=0.76, pos=((0.66, 0.6), (0.65, 0.6))),
               T("A CLASS DIVIDED  ·  FRONTLINE, PBS (1985)", "tag", df=0.1, hasta_f=0.6)],
        sfx=[],
        edicion="Con las luces encendidas: Ana sentada habla; Tomás, de pie, escucha con los brazos cruzados.",
    ),
    dict(
        id="H03", escena="VI · Volver a mirar", voz="ANA",
        texto="Fue lo más importante que aprendí en la escuela. // Ese día supe que yo también podía ser *cruel*.",
        era="1984", animo="esperanza",
        capas=[F(SALA, zoom=(1.12, 1.16), centro=((0.4, 0.55), (0.4, 0.55)), blur=11, oscuro=0.3),
               RESP(0.5, 0.3, 0.9, 0.9, (58, 50, 40), 0.5, parpadea=False),
               S("29_ana_adulta_hablando", h=0.84, pos=(0.42, 0.62), escala=(1.0, 1.04)), FOCO(0.42, 0.5, 0.55, 0.55)],
        sfx=[],
        edicion="Ana adulta habla, sentada, con un gesto de la mano. Plano cercano.",
    ),
    dict(
        id="H04", escena="VI · Volver a mirar", voz="TOMAS",
        texto="Puede ser. // Pero teníamos ocho años. / ¿Qué niño de ocho años sabe / a qué está diciendo que sí?",
        post=0.9, era="1984", animo="tension",
        capas=[F(SALA, zoom=(1.12, 1.16), centro=((0.6, 0.55), (0.6, 0.55)), blur=11, oscuro=0.3),
               RESP(0.5, 0.3, 0.9, 0.9, (58, 50, 40), 0.5, parpadea=False),
               S("29_tomas_adulto_brazos", h=0.9, pos=(0.56, 0.56), escala=(1.0, 1.04)), FOCO(0.56, 0.45, 0.55, 0.55),
               T("TOMÁS  ·  1984", "tag_cafe", d=0.3, hasta=4.5)],
        sfx=[],
        edicion="Tomás adulto, de pie, brazos cruzados. Responde sin levantar la voz.",
    ),
    dict(
        id="H05", escena="VI · Volver a mirar", voz="NARRADOR",
        texto="Para sus críticos, / el ejercicio humilla / y puede dejar heridas. / Para sus defensores, / no hay mejor forma de entender la discriminación / que *sentirla*.",
        animo="tension",
        capas=[dict(t="dividido", a=OJO_A, b=OJO_C, zoom=(1.08, 1.16)),
               T("¿HUMILLA?", "palabra_azul", pos=(0.5, 0.29), ancla="mm", df=0.28),
               T("¿O ENSEÑA?", "palabra_cafe", pos=(0.5, 0.77), ancla="mm", df=0.62)],
        sfx=[("golpe_suave", 0.28, 0.5), ("golpe_suave", 0.62, 0.5)], sfx_f=True,
        edicion="Regresa la pantalla dividida del inicio, ahora con las dos posturas del debate.",
    ),
    dict(
        id="H06", escena="VI · Volver a mirar", voz="NARRADOR",
        texto="Jane Elliott lo siguió haciendo por décadas, / también con adultos. // Y muchos reaccionaron igual que los niños.",
        post=1.0, fundido=(0.0, 0.7), animo="oscuro",
        capas=[F("09_aula_cenital_vacia", zoom=(1.0, 1.16), centro=((0.5, 0.55), (0.5, 0.6)))],
        sfx=[("tictac", 0.0, 0.4)],
        edicion="El aula desde arriba, ahora vacía (mismo encuadre que la llena). Acercamiento lento. Fundido a negro.",
    ),
    # ============================ VII · FIN DEL ROLLO ============================
    dict(
        id="I01", escena="VII · Fin del rollo", voz="NARRADOR",
        texto="Ana nunca botó su collar.",
        fundido=(0.6, 0.0), animo="nostalgia",
        capas=[F("30_caja_recuerdos", zoom=(1.0, 1.2), centro=((0.5, 0.5), (0.48, 0.56))),
               CAP("VII  ·  FIN DEL ROLLO"), NOTA("ANA ES UN PERSONAJE FICTICIO", hasta=6)],
        sfx=[("tictac", 0.0, 0.25)],
        edicion="La caja de recuerdos a la luz de una lámpara: el cuaderno, fotos boca abajo y el collar encima.",
    ),
    dict(
        id="I02", escena="VII · Fin del rollo", voz="ANA",
        texto="No lo guardo para recordar lo mal que lo pasé. / Sino lo fácil que fue / creer que yo era *mejor*.",
        post=1.0, animo="nostalgia",
        capas=[F("30_caja_recuerdos", zoom=(1.2, 1.24), centro=((0.48, 0.56), (0.48, 0.56)), blur=5, oscuro=0.3),
               S("31_mano_collar", h=0.5, pos=((0.64, 0.82), (0.6, 0.5)), mov_dur=2.6)],
        sfx=[("tela", 0.4, 0.7)],
        edicion="La mano de Ana adulta saca el collar de la caja y lo levanta hacia la luz.",
    ),
    dict(
        id="I03", escena="VII · Fin del rollo", voz="NARRADOR",
        texto="Dos días. / Un color de ojos. / Un collar de tela. // ¿Se puede enseñar lo que duele la discriminación / sin hacer *daño*?",
        post=1.6, animo="oscuro", sfx_f=True,
        capas=[dict(t="dividido", a=OJO_A, b=OJO_C, zoom=(1.0, 1.12), hasta_f=0.56),
               T("DOS DÍAS.", "palabra", pos=(0.5, 0.5), ancla="mm", df=0.0, hasta_f=0.13),
               T("UN COLOR DE OJOS.", "palabra", pos=(0.5, 0.5), ancla="mm", df=0.15, hasta_f=0.28),
               T("UN COLLAR DE TELA.", "palabra", pos=(0.5, 0.5), ancla="mm", df=0.3, hasta_f=0.5),
               T("¿Se puede enseñar lo que duele", "cita", pos=(0.5, 0.46), ancla="ms", df=0.7),
               T("sin hacer daño?", "cita", pos=(0.5, 0.555), ancla="ms", df=0.76)],
        sfx=[("golpe_suave", 0.0, 0.4), ("golpe_suave", 0.15, 0.4), ("golpe_suave", 0.3, 0.4),
             ("golpe", 0.56, 0.6)],
        edicion="Los dos ojos por última vez, con las tres ideas del caso. Corte a negro y queda la pregunta escrita.",
    ),
    dict(
        id="I04", escena="Cierre", voz="NARRADOR",
        texto="¿Tú lo harías con tus alumnos? // Te leo en los comentarios. / Esto es GamiAula: / la educación, contada sin filtro.",
        post=1.2, fundido=(0.4, 0.8), animo="oscuro",
        capas=[NEGRO, RESP(0.5, 0.48, 0.5, 0.55, (34, 30, 24), 0.6),
               T("GAMIAULA", "marca", pos=(0.5, 0.48), ancla="mm", d=0.3, anim="parpadeo"),
               T("LA EDUCACIÓN, CONTADA SIN FILTRO", "cita_fuente", pos=(0.5, 0.6), ancla="mm", df=0.6),
               PEL(marco=False)],
        sfx=[("proyector", 0.0, 0.4)],
        edicion="Marca del canal que se enciende como un intertítulo. Espacio para la pantalla final de YouTube.",
    ),
    dict(
        id="I05", escena="Créditos", voz=None, texto="", dur=8.0, fundido=(0.5, 1.0), animo="oscuro",
        capas=[NEGRO,
               T("FUENTES", "creditos_tit", pos=(0.1, 0.24), ancla="ls", d=0.2),
               T("Smithsonian Magazine  ·  «Lesson of a Lifetime» (2005)", "creditos", pos=(0.1, 0.34), ancla="ls", d=0.4),
               T("PBS Frontline  ·  «A Class Divided» (26 mar 1985) y entrevistas", "creditos", pos=(0.1, 0.41),
                 ancla="ls", d=0.6),
               T("ABC News  ·  «The Eye of the Storm» (1970), dir. William Peters", "creditos", pos=(0.1, 0.48),
                 ancla="ls", d=0.8),
               T("University of Northern Iowa  ·  perfil de Jane Elliott", "creditos", pos=(0.1, 0.55), ancla="ls", d=1.0),
               T("The Conversation  ·  «A second look at Jane Elliott’s exercise»", "creditos", pos=(0.1, 0.62),
                 ancla="ls", d=1.2),
               T("Ana y Tomás son personajes ficticios. Todas las imágenes son recreaciones animadas.",
                 "nota", pos=(0.1, 0.74), ancla="ls", d=1.5)],
        sfx=[("rollo_fin", 0.1, 0.6)],
        edicion="Créditos de fuentes sobre negro, mientras se va el último traqueteo del rollo. "
                "Sirve como pantalla final de YouTube.",
    ),
]

# Notas de pronunciación para la locución.
PRONUNCIACION = [
    ("Riceville", "RÁIS-vil"),
    ("Iowa", "Á-io-ua"),
    ("Jane Elliott", "YÉIN É-liot"),
    ("Memphis", "MÉM-fis"),
    ("Martin Luther King", "MÁR-tin LÚ-ter KING"),
    ("The Tonight Show", "de tu-NÁIT shóu"),
    ("GamiAula", "ga-mi-ÁU-la"),
    ("1968 / 1970 / 1984 / 2003", "mil novecientos sesenta y ocho, mil novecientos setenta, "
                                  "mil novecientos ochenta y cuatro, dos mil tres"),
]

# Datos que se afirman en el video y su respaldo.
VERIFICACION = [
    ("King fue asesinado el 4 abr 1968 en Memphis; el ejercicio se hizo el día siguiente, viernes 5 de abril",
     "Wikipedia «Jane Elliott» / «A Class Divided»; Smithsonian «Lesson of a Lifetime»"),
    ("Riceville: pueblo agrícola de Iowa, de menos de mil habitantes y casi totalmente blanco; la clase era de tercer grado",
     "Smithsonian; PBS Frontline"),
    ("El periodista blanco que pregunta a un líder negro «¿quién va a mantener unida a su gente?»",
     "Relato de Jane Elliott (Smithsonian). Paráfrasis traducida."),
    ("Reglas del día uno: ojos azules superiores, 5 min más de recreo, repetir en el almuerzo, adelante; "
     "ojos cafés con vasos de papel en el bebedero, sin jugar con los de ojos azules, con collar",
     "Wikipedia; Smithsonian; PBS Frontline"),
    ("«Vi cómo niños maravillosos, cooperadores... en el espacio de quince minutos»",
     "Transcripción de Frontline «A Class Divided». Cita traducida."),
    ("Pelea en el recreo después de que a un niño le dijeran «ojos cafés»",
     "Relato de Elliott en Frontline y resúmenes secundarios. Se narra sin nombres ni detalles."),
    ("Al día siguiente invirtió los roles y dijo que les había mentido; menos crueldad la segunda vez",
     "Wikipedia «A Class Divided»; Frontline"),
    ("Los alumnos escribieron composiciones; el periódico local las publicó y AP tomó la historia",
     "Wikipedia «Jane Elliott»; Smithsonian"),
    ("Apareció en The Tonight Show; recibió cartas de apoyo y de odio (cita de la carta, traducida)",
     "Smithsonian «Lesson of a Lifetime»"),
    ("Rechazo en el pueblo: hijos acosados, uno golpeado; el negocio familiar boicoteado hasta cerrar",
     "Smithsonian; entrevistas a Elliott. VERIFICAR: qué negocio era y de quién (el video dice «su familia»)."),
    ("En 2003 estimaba que ~20 % del pueblo seguía furioso con ella",
     "Entrevista de 2003 citada por Wikipedia/Smithsonian"),
    ("Película de ABC «The Eye of the Storm» (1970) con su clase de 1970; reunión de 11 ex alumnos en agosto de 1984",
     "Wikipedia «The Eye of the Storm (1970 film)» y «A Class Divided»; PBS"),
    ("«A Class Divided», Frontline, 26 mar 1985; ganó un Emmy en 1986",
     "PBS / Wikipedia"),
    ("Críticas: el ejercicio humilla y puede dañar; defensores: enseña la discriminación desde la experiencia",
     "The Conversation; Smithsonian"),
    ("Siguió haciéndolo con adultos durante años",
     "Smithsonian; perfil de University of Northern Iowa"),
]

DESCRIPCION = """La maestra que dividió a su clase por el color de ojos | GamiAula

Abril de 1968. Un día después del asesinato de Martin Luther King, la profesora Jane Elliott le dijo a su clase de tercero básico, en Riceville (Iowa), que los niños de ojos azules eran mejores que los de ojos cafés. Fue uno de los ejercicios más famosos y más polémicos de la historia de la educación. ¿Fue una lección necesaria o un daño que nunca debió hacerse con niños?

Capítulos
{capitulos}

Fuentes
· Smithsonian Magazine · «Lesson of a Lifetime» (2005)
· PBS Frontline · «A Class Divided» (1985), transcripción y entrevistas
· ABC News · «The Eye of the Storm» (1970), dir. William Peters
· University of Northern Iowa · perfil de Jane Elliott
· The Conversation · análisis crítico del ejercicio «ojos azules / ojos cafés»

Ana y Tomás son personajes ficticios que representan a los alumnos de esa clase. No muestran a personas reales. Todas las imágenes son recreaciones animadas.

#educación #historia #ética #documental #discriminación
"""
