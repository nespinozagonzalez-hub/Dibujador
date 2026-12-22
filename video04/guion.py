"""Guion del Video 4 (fuente única de verdad): texto de locución, tiempos y rótulos.

Marcas:  " / " pausa corta · " // " pausa larga · *palabra* énfasis (solo para el PDF).
`fps` = cuadros únicos por segundo (8 en planos quietos, 12 cuando la cámara acompaña a alguien).
Las duraciones salen de tiempos.py: de la voz grabada si existe voz/<ID>.wav, o estimadas.
"""
TITULO = "El profesor que convirtió su clase en una dictadura"
CANAL = "GamiAula"


def B(id, escena, voz, texto, plano, fps=8, dur=None, pre=.35, post=.55, rotulo=None, **k):
    return dict(id=id, escena=escena, voz=voz, texto=texto, plano=plano, fps=fps, dur=dur, pre=pre, post=post, rotulo=rotulo, **k)


N, NO = "NARRADOR", "NORA"
BLOQUES = [
    B("A00", "La pantalla", None, "", "Macro del televisor con nieve en una sala a oscuras. La cámara se acerca apenas.", dur=3.5),
    B("A01", "La pantalla", N, "Doscientos estudiantes esperan a su líder. // Nadie se mueve.",
      "La cámara retrocede sobre las cabezas del público: filas y filas mirando la nieve.", fps=12),
    B("A02", "La pantalla", N, "Hace unos días, / esto era una clase de *historia*.",
      "Caras iluminadas solo por el televisor. Una empieza a mirar hacia el lado."),
    B("A03", "La pantalla", N, "Un lema. / Un saludo. / Un carné. / Un *delator*.",
      "Ráfaga de cuatro planos: la tiza, la mano curva, la X roja y un susurro.", post=.5),
    B("A04", "La pantalla", N, "Y todo lo inventó un profesor… / para responder una pregunta.",
      "El profesor a contraluz frente al público. Solo silueta."),
    B("A05", "La pantalla", NO, "Yo saqué estas fotos. // Hay una que nunca revelé.",
      "Cuarto oscuro. Nora levanta la vista de la bandeja y mira a cámara.", post=.9, rotulo="NORA · 16 AÑOS · PERSONAJE FICTICIO"),
    B("A06", "Título", None, "", "La ola de plastilina crece y rompe. Título.", dur=5.5, fps=12),

    B("B01", "Una clase normal", N, "Palo Alto, California. / Primavera de 1967. // Ron Jones es un profesor joven, / recién salido de la universidad. / Sus alumnos lo adoran.",
      "La cámara entra a la sala llena de sol y color. Jones conversa sentado en su escritorio.", fps=12, rotulo="PALO ALTO, CALIFORNIA · 1967"),
    B("B02", "Una clase normal", N, "Ese día habla de la Alemania nazi. / Y un estudiante levanta la mano.",
      "Desde atrás del curso: una mano sube en primer plano y Jones la mira."),
    B("B03", "Una clase normal", N, "¿Cómo pudo tanta gente común / decir que *no sabía nada*?",
      "Primer plano del estudiante que pregunta. Acercamiento lento."),
    B("B04", "Una clase normal", N, "Jones no supo qué responder. // Entonces decidió *mostrárselo*.",
      "Primer plano de Jones. Baja la mirada, piensa y vuelve a levantarla.", post=.8),

    B("C01", "Disciplina", N, "El lunes, / la sala amaneció distinta.",
      "La cámara recorre pupitres perfectamente alineados y vacíos.", fps=12),
    B("C02", "Disciplina", N, "Espalda recta. / Pies juntos. / Manos atrás.",
      "Cinco alumnos se enderezan a la vez, a saltos. Macro de los pies que se juntan."),
    B("C03", "Disciplina", N, "Para hablar había que pararse, / decir «señor Jones» / y responder en tres palabras o menos.",
      "Una alumna se pone de pie, firme, y contesta. Jones camina con el cronómetro."),
    B("C04", "Disciplina", N, "Era un ejercicio para un solo día. // Pero a los alumnos *les gustó*.",
      "La cámara recorre las caras del curso: una por una, empiezan a sonreír.", fps=12),
    B("C05", "Disciplina", NO, "A mí también.", "Nora baja la cámara de fotos y deja ver su cara.", pre=.8, post=1.0),

    B("D01", "Comunidad", N, "Al otro día / escribió dos lemas en la pizarra: / fuerza por la disciplina, / fuerza por la comunidad.",
      "Los lemas se escriben solos a tiza mientras Jones observa al curso."),
    B("D02", "Comunidad", N, "Le pusieron nombre: / la *Tercera Ola*.", "El mar de plastilina: tres crestas, y la tercera es la más alta.", fps=12),
    B("D03", "Comunidad", N, "Y un saludo. // La mano curva, / como una ola a punto de romper.",
      "Un alumno levanta la mano: abierta, luego curva, a la altura del hombro."),
    B("D04", "Comunidad", N, "En los pasillos, / bastaba ese gesto / para saber quién era *de los tuyos*.",
      "La cámara sigue a una alumna por el pasillo. Los que se cruzan con ella saludan.", fps=12, post=.8),

    B("E01", "Acción", N, "Después llegaron los *carnés* de miembro.", "Jones entrega un carné. La mano que lo recibe lo da vuelta."),
    B("E02", "Acción", N, "Algunos traían una equis roja. / Su dueño debía informar / quién rompía las reglas.",
      "Macro: el carné gira y aparece la X roja.", post=.7),
    B("E03", "Acción", N, "Nadie sabía quiénes eran. // Así que todos empezaron a cuidarse / de *todos*.",
      "Un alumno susurra al oído de otro. Su sombra en la pared es enorme.", post=.7),
    B("E04", "Acción", N, "Un alumno se nombró guardaespaldas del profesor. / Y no se separó más de él.",
      "La cámara retrocede por el pasillo delante de Jones. El guardia camina un paso atrás.", fps=12),
    B("E05", "Acción", N, "Partió en una sala. // Según Jones, / terminaron siendo más de *doscientos*.",
      "El patio desde arriba. Los puntos de color se van volviendo turquesa.", post=.9),

    B("F01", "Los Rompeolas", N, "Pero una alumna preguntó: / ¿por qué no podemos decir *lo que pensamos*?",
      "Entre un curso entero de turquesa, una alumna de amarillo se pone de pie. La cámara la rodea.", fps=12, post=.8),
    B("F02", "Los Rompeolas", N, "Jones la mandó a la biblioteca.", "Ella camina sola por el pasillo con sus libros. La cámara la sigue.", fps=12, post=.8),
    B("F03", "Los Rompeolas", N, "Ahí, una bibliotecaria que había crecido en la Alemania nazi / le dijo que no se quedara de brazos cruzados.",
      "Biblioteca vacía, un rayo de sol. La bibliotecaria se inclina y le habla en voz baja.", post=.7),
    B("F04", "Los Rompeolas", N, "De madrugada, / su papá la llevó en auto al liceo.", "Un auto con las luces prendidas llega entre la neblina.", fps=12),
    B("F05", "Los Rompeolas", N, "Colgaron carteles contra la Ola, / tan altos que nadie los pudiera alcanzar. // Los firmó como *Los Rompeolas*.",
      "El papá en la escalera y la alumna abajo. La cámara avanza entre los carteles amarillos.", fps=12, post=.7),
    B("F06", "Los Rompeolas", N, "No duraron / ni una hora.", "Una mano arranca un cartel. Los pedazos caen al suelo.", post=1.1),

    B("G01", "La reunión", N, "Entonces Jones anunció que la Ola *era real*. // Un movimiento nacional, / con un líder que iba a hablar por televisión.",
      "Jones habla frente a un curso donde ya no queda ningún color. El guardia, a su lado."),
    B("G02", "La reunión", N, "Y así llegamos a esta sala.", "La cámara avanza a la altura de las cabezas hacia el televisor.", fps=12),
    B("G03", "La reunión", N, "Pasa un minuto. // Pasan dos. // En la pantalla, / *nada*.", "Caras que esperan. Primeras dudas. Una mira a la otra.", post=.9),
    B("G04", "La reunión", N, "Según Jones, / un alumno por fin gritó: / no hay ningún líder, / ¿cierto?", "Un alumno se pone de pie entre las siluetas."),
    B("G05", "La reunión", N, "No. // *No hay ningún líder.*", "Jones apaga el televisor. La sala queda casi negra.", pre=.8, post=1.3),
    B("G06", "La reunión", N, "Encendió un proyector. // Y ahí estaban: / las mismas filas. / La misma *obediencia*.",
      "En el telón aparece una multitud de espaldas, en blanco y negro. El público repite las mismas filas.", post=.9),
    B("G07", "La reunión", N, "Les dijo que los habían usado. // Y que no eran mejores ni peores / que los alemanes que estaban estudiando.",
      "La luz del proyector sobre las caras. El guardia llora.", post=1.0),

    B("H01", "El negativo", N, "¿Pasó todo *exactamente* así? // No lo sabemos.", "Una foto sale de la bandeja borrosa y manchada."),
    B("H02", "El negativo", N, "Los exalumnos no se ponen de acuerdo / en cuántos días duró, / cuántos eran, / ni cuántos se resistieron.",
      "La cámara recorre la cuerda con las fotos colgadas. Algunas están veladas.", fps=12),
    B("H03", "El negativo", N, "Pero el diario del liceo lo contó ese mismo mes. // *Pasó.*", "El diario escolar sobre la mesa, bajo la luz roja.", post=.8),
    B("H04", "El negativo", N, "Dos años después, / el liceo no le renovó el contrato a Jones. / Los exalumnos creen que la Ola / no fue la razón principal.",
      "Jones solo en la sala vacía, entre sillas caídas y carnés en el suelo."),
    B("H05", "El negativo", NO, "Me queda una foto.", "Nora hunde el último papel en la bandeja.", pre=.8, post=1.0),
    B("H06", "El negativo", None, "", "La imagen aparece de a poco: una fila de alumnos haciendo el saludo. La del centro es Nora.", dur=7.0),
    B("H07", "El negativo", NO, "Nadie me obligó.", "Nora mira la foto. Mira a cámara.", pre=1.0, post=1.8),

    B("I01", "Hoy", N, "¿Se puede enseñar qué es el fascismo / haciéndoselo *vivir* a tus alumnos?", "La misma sala, hoy. Todos miran su celular en la misma postura.", fps=12, rotulo="HOY"),
    B("I02", "Hoy", N, "¿Y tú? // ¿Habrías sido de los que saludan… / o de los que *preguntan*?", "Una sola alumna, de amarillo, levanta la vista y mira a cámara.", post=1.3),
    B("I03", "Cierre", N, "Te leo en los comentarios. // Esto es GamiAula: / la educación, contada sin filtro.", "Nora cuelga la foto y apaga la luz roja.", post=1.4),
    B("I04", "Créditos", None, "", "Fuentes sobre negro.", dur=9.0),
]
