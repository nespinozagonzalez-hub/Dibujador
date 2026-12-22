"""Guion del Video 4 (fuente única de verdad), versión de menos de 5 minutos: texto de locución, tiempos y rótulos.

Marcas:  " / " pausa corta · " // " pausa larga · *palabra* énfasis (solo para el PDF).
Las duraciones salen de tiempos.py: de la voz grabada si existe voz/<ID>.wav, o estimadas.
"""
TITULO = "El profesor que convirtió su clase en una dictadura"
CANAL = "GamiAula"


def B(id, escena, voz, texto, plano, dur=None, pre=.35, post=.55, rotulo=None, **k):
    return dict(id=id, escena=escena, voz=voz, texto=texto, plano=plano, fps=24, dur=dur, pre=pre, post=post, rotulo=rotulo, **k)


N, NO = "NARRADOR", "NORA"
BLOQUES = [
    B("A00", "La pantalla", None, "", "El televisor con nieve, muy de cerca.", dur=3),
    B("A01", "La pantalla", N, "Doscientos estudiantes esperan a su líder. // Nadie se mueve.", "La cámara retrocede sobre filas de espaldas."),
    B("A02", "La pantalla", N, "Hace unos días, / esto era una clase de *historia*.", "Caras iluminadas por el televisor."),
    B("A03", "La pantalla", N, "Un saludo. // Un carné. // Un *delator*.", "Tres golpes: la mano, la X roja y el susurro.", post=.6),
    B("A04", "La pantalla", N, "Y todo lo inventó un profesor… / para responder una pregunta.", "La silueta del profesor frente al televisor."),
    B("A05", "La pantalla", NO, "Yo saqué estas fotos. // Hay una que nunca revelé.", "Nora en el cuarto oscuro.", post=.8, rotulo="NORA · 16 AÑOS · PERSONAJE FICTICIO"),
    B("A06", "Título", None, "", "La ola crece y aparece el título.", dur=5),

    B("B01", "Una clase normal", N, "Palo Alto, California. / 1967. // Ron Jones es un profesor joven. / Sus alumnos lo adoran.", "La clase llena de sol y color, y Jones conversando.", rotulo="PALO ALTO, CALIFORNIA · 1967"),
    B("B02", "Una clase normal", N, "Ese día hablan de la Alemania nazi, / y un estudiante pregunta: // ¿cómo pudo tanta gente común / decir que *no sabía nada*?", "El estudiante que pregunta."),
    B("B03", "Una clase normal", N, "Jones no supo qué responder. // Entonces decidió *mostrárselo*.", "Primer plano de Jones.", post=.8),

    B("C01", "Disciplina", N, "Al otro día, / la sala amaneció distinta.", "Los pupitres se ordenan solos.", rotulo="DISCIPLINA"),
    B("C02", "Disciplina", N, "Espalda recta. / Pies juntos. / Manos atrás.", "Tres golpes: la fila, los pies, las manos."),
    B("C03", "Disciplina", N, "Para hablar había que pararse, / decir «señor Jones» / y responder en tres palabras o menos.", "Jones camina con el cronómetro."),
    B("C04", "Disciplina", N, "Era un ejercicio para un solo día. // Pero a los alumnos *les gustó*.", "Las caras del curso, una por una."),
    B("C05", "Disciplina", NO, "A mí también.", "Nora baja la cámara de fotos.", pre=.9, post=.9),

    B("D01", "Comunidad", N, "Después escribió un lema: / fuerza por la disciplina, / fuerza por la *comunidad*.", "El lema se escribe a tiza.", rotulo="COMUNIDAD"),
    B("D02", "Comunidad", N, "Le puso nombre: / la *Tercera Ola*.", "La bandera turquesa."),
    B("D03", "Comunidad", N, "Y un saludo: / la mano curva, / como una ola a punto de romper.", "El saludo, y después todo el pasillo saludando.", post=.7),

    B("E01", "Acción", N, "Llegaron los carnés. // Algunos traían una equis roja: / su dueño debía *delatar* / a quien rompiera las reglas.", "La tarjeta gira y aparece la X.", rotulo="ACCIÓN"),
    B("E02", "Acción", N, "Nadie sabía quiénes eran. / Así que todos empezaron a cuidarse / de *todos*.", "El susurro y su sombra."),
    B("E03", "Acción", N, "Un alumno se nombró guardaespaldas del profesor.", "Jones y su guardaespaldas por el pasillo."),
    B("E04", "Acción", N, "Partió en una sala. // Según Jones, / terminaron siendo más de *doscientos*.", "El patio desde arriba se llena de turquesa.", post=.8),

    B("F01", "Los Rompeolas", N, "Pero una alumna preguntó: / ¿por qué no podemos decir *lo que pensamos*?", "La alumna de amarillo entre las espaldas turquesa.", post=.7, rotulo="LOS ROMPEOLAS"),
    B("F02", "Los Rompeolas", N, "Jones la mandó a la biblioteca.", "Ella se aleja por el pasillo."),
    B("F03", "Los Rompeolas", N, "Ahí, / una bibliotecaria que había crecido en la Alemania nazi / le dijo que no se quedara de brazos cruzados.", "La bibliotecaria le habla en voz baja."),
    B("F04", "Los Rompeolas", N, "De madrugada, / su papá la llevó al liceo.", "El auto llega con las luces prendidas."),
    B("F05", "Los Rompeolas", N, "Llenaron el pasillo de carteles contra la Ola, / tan altos que nadie los alcanzara. // Los firmaron: / *Los Rompeolas*.", "El papá en la escalera y los carteles."),
    B("F06", "Los Rompeolas", N, "No duraron / ni una hora.", "Una mano arranca el cartel.", post=1.0),

    B("G01", "La reunión", N, "Entonces Jones anunció que la Ola *era real*: / un movimiento nacional, / con un líder que hablaría por televisión.", "La clase entera de turquesa.", rotulo="LA REUNIÓN"),
    B("G02", "La reunión", N, "Y así llegamos a esta sala.", "La cámara avanza hacia el televisor."),
    B("G03", "La reunión", N, "Pasa un minuto. // Pasan dos. // En la pantalla, / *nada*.", "Nieve. Caras que esperan.", post=.8),
    B("G04", "La reunión", N, "Según Jones, / alguien por fin gritó: / ¡no hay ningún líder!", "Un alumno de pie entre las filas."),
    B("G05", "La reunión", N, "Y no lo había.", "El televisor se apaga.", pre=.9, post=1.1),
    B("G06", "La reunión", N, "Encendió un proyector. // Y ahí estaban: / las mismas filas. / La misma *obediencia*.", "La multitud aparece en el telón.", post=.9),
    B("G07", "La reunión", N, "Les dijo que no eran mejores ni peores / que los alemanes que estaban estudiando.", "El guardaespaldas llora.", post=.9),

    B("H01", "El negativo", N, "¿Pasó todo *exactamente* así? // Los exalumnos no se ponen de acuerdo / en cuántos días duró, / ni en cuántos eran.", "La cuerda con las fotos.", rotulo="EL NEGATIVO"),
    B("H02", "El negativo", N, "Pero el diario del liceo lo contó ese mismo mes. // *Pasó.*", "El diario escolar cae sobre la mesa.", post=.8),
    B("H03", "El negativo", N, "Dos años después, / el liceo no le renovó el contrato a Jones. / Los exalumnos creen que la Ola / no fue la razón principal.", "Jones solo en la sala vacía."),
    B("H04", "El negativo", NO, "Me queda una foto.", "El último papel cae en la bandeja.", pre=.8, post=.8),
    B("H05", "El negativo", None, "", "La imagen aparece de a poco. La del centro es Nora.", dur=6.5),
    B("H06", "El negativo", NO, "Nadie me obligó.", "Nora mira a cámara.", pre=.9, post=1.5),

    B("I01", "Hoy", N, "¿Y tú? // ¿Habrías sido de los que saludan… / o de los que *preguntan*?", "La misma sala, hoy. Una sola alumna levanta la mano.", post=1.2, rotulo="HOY"),
    B("I02", "Cierre", N, "Te leo en los comentarios. // Esto es GamiAula: / la educación, contada sin filtro.", "Se apaga la luz roja.", post=1.0),
    B("I03", "Créditos", None, "", "Fuentes sobre negro.", dur=6),
]
