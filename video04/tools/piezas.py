"""Piezas del brief de imágenes del video 4: qué se ve, prompt, archivos y cómo se anima cada una."""

BASE = ("Fotografía cinematográfica de una maqueta artesanal hecha a mano con plastilina y materiales reales en miniatura. Huellas de dedos y pequeñas "
        "irregularidades visibles en la arcilla, pelo modelado en mechones gruesos, ropa de tela real a escala con costuras y trama a la vista, madera gastada. "
        "Personajes adolescentes y adultos con cuerpos de unas cinco cabezas de alto, manos bien formadas, ojos medianos y expresivos, cejas marcadas y gesto contenido. "
        "Colores terrosos y apagados, luz dirigida con sombras marcadas, bordes oscuros, grano fino.")

FONDO = "Encuadre horizontal 16:9, lente de 35 mm, el 16 % inferior del cuadro despejado. Sin personas. Sin texto, letras, números, logos, marcas de agua ni símbolos políticos."
COMPLETA = "Imagen completa en encuadre horizontal 16:9, el 16 % inferior del cuadro despejado. Sin texto, letras, números, logos, marcas de agua ni símbolos políticos."
RECORTE = "Sujeto aislado sobre fondo gris liso y uniforme para recortar, sin escenario ni sombra en el piso, con margen a los lados y arriba. Sin texto, letras, números, logos ni marcas de agua."

LUZ = {
    "rojo": "Única luz: foco rojo de cuarto oscuro desde un costado. Todo en rojos y negros, contraste alto.",
    "sol": "Sol cálido de tarde entrando de costado, sombras largas y suaves, ambiente acogedor.",
    "blanca": "Luz de mañana pareja y algo fría, de costado, sombras cortas y ordenadas.",
    "contra": "Contraluz fuerte desde el fondo, sombras largas hacia la cámara, ambiente tenso.",
    "madrugada": "Madrugada azul, casi oscura, con una sola fuente de luz cálida.",
    "tele": "Única luz: el resplandor azulado y frío de un televisor. Todo lo demás casi negro.",
    "hoy": "Luz fría de día nublado y tubos fluorescentes, colores deslavados.",
    "neutra": "Luz lateral cálida y suave desde la izquierda, con relleno tenue.",
}

NORA = "adolescente de 16 años, pelo castaño corto a la altura del mentón con cintillo turquesa apagado, lentes redondos de marco negro grueso, chaleco de lana mostaza apagado sobre blusa crema, falda de lana café"
PROFE = "profesor joven de unos 25 años, delgado, pelo castaño oscuro corto y algo desordenado, camisa crema arremangada, corbata café angosta, pantalón de cotelé café, cinturón y zapatos oscuros, rostro inventado"
ALUMNA = "adolescente de 15 años, pelo rubio oscuro largo y liso, pecas suaves, chaleco de lana amarillo sobre blusa crema, falda café, calcetas crema, rostro inventado"
PAPA = "hombre de unos 45 años, abrigo gris largo sobre pijama a rayas celestes, sombrero gris oscuro, rostro inventado"
GUARDIA = "adolescente de 16 años muy alto y flaco, pelo oscuro corto peinado con agua, orejas algo grandes, camisa clara, pantalón gris oscuro"
BIBLIO = "mujer de unos 50 años, pelo gris tomado en un moño bajo, lentes de carey, chaleco oscuro sobre blusa crema, falda larga, rostro inventado"
OLA_ROPA = "chaleco de lana turquesa profundo (#1F6C7C)"
SALUDO = "saludo con el codo doblado, el brazo pegado al cuerpo y la mano curva a la altura del hombro, dedos juntos doblados como una ola a punto de romper; el brazo nunca estirado"
SALA = "Sala de clases de un liceo público de California en 1967 vista desde el pizarrón hacia el fondo, a la altura de los ojos: muros crema con zócalo de tablas verde oliva, ventanal grande a la derecha, estantería baja con libros y un globo terráqueo al fondo, afiches de formas abstractas, piso de tablas de madera gastada, quince pupitres con silla"
PASILLO = "Pasillo largo de liceo visto desde un extremo en perspectiva central: muros de ladrillo con zócalo de tablas verde oliva, casilleros metálicos ocre, ventanas de marco verde, tubos de luz en el techo, piso encerado café, doble puerta de madera con vidrio al fondo"
REUNION = "Sala grande de liceo vista desde el fondo, a la altura de los ojos de alguien sentado: techo bajo, cortinas oscuras cerradas a los costados, un telón blanco enrollable al centro y, delante, un televisor de los años sesenta sobre un carrito metálico"

# (código, nombre, ficha, prompt, [(archivo, pose)])
REPARTO = [
    ("nora", "Nora", "Fotógrafa del diario escolar, 16 años, ficticia. Es la testigo del relato.", f"{NORA}, cámara réflex de los años sesenta colgada al cuello.",
     [("frente", "de pie, de frente, manos en la cámara"), ("espaldas", "de pie, de espaldas"), ("fotografia", "mirando por el visor de la cámara, que le tapa un ojo"), ("baja_camara", "baja la cámara y deja ver la cara, media sonrisa"), ("ola", f"con {OLA_ROPA} en vez del mostaza, sin lentes, {SALUDO}")]),
    ("profe", "El profesor", "Ron Jones. Rasgos inventados, sin copiar fotos suyas. No es un villano: solo cambia la postura.", f"{PROFE}.",
     [("sentado", "sentado en el borde de un escritorio invisible, relajado, corbata suelta, conversando con las manos"), ("escribe", "de espaldas, con el brazo en alto como si escribiera en una pizarra"), ("firme", "de pie, manos atrás, espalda recta, corbata ajustada"), ("camina", "caminando hacia la cámara, serio"), ("cronometro", "caminando de perfil, mirando un cronómetro en la mano"), ("entrega", "de perfil, extiende una tarjeta de cartulina en blanco"), ("apaga", "inclinado hacia adelante, con la mano en una perilla invisible"), ("agotado", "sentado en una silla, hombros caídos, mirando el piso")]),
    ("alumna", "La alumna que pregunta", "Sherry Tousley. Rasgos inventados. La única que mantiene su color hasta el final.", f"{ALUMNA}.",
     [("sentada", "sentada, con la mano arriba"), ("de_pie", "de pie, brazos a los lados, preguntando con la boca apenas abierta"), ("camina", "caminando de espaldas, abraza dos libros"), ("camina_b", "misma vista y tamaño, el otro pie adelante"), ("cartel", "estira los brazos para pasar un papel amarillo enrollado hacia arriba"), ("escucha", "sentada, mirando hacia arriba a alguien, atenta")]),
    ("papa", "Su papá", "Rasgos inventados. Aparece solo de madrugada.", f"{PAPA}.",
     [("escalera", "de espaldas, subido en una escalera de tijera de madera, pega un papel muy arriba"), ("sostiene", "de perfil, sostiene la escalera con las dos manos y mira hacia arriba")]),
    ("guardia", "El guardaespaldas", "Alumno ficticio, 16 años. Tiene que dar pena, no miedo.", f"{GUARDIA}.",
     [("encorvado", "con chaleco de lana gris azulado, de pie, solo, encorvado, manos en los bolsillos, mirada baja"), ("firme", f"con {OLA_ROPA}, muy derecho, manos atrás, orgulloso"), ("camina", f"con {OLA_ROPA}, caminando hacia la cámara, mira hacia un costado"), ("llora", f"con {OLA_ROPA}, sentado en una silla, inclinado, llorando con una mano en la cara")]),
    ("biblio", "La bibliotecaria", "Persona real sin nombre conocido. Rasgos inventados.", f"{BIBLIO}.",
     [("ordena", "de perfil, con una pila de libros en los brazos"), ("habla", "inclinada hacia adelante, habla en voz baja, una mano apoyada en una mesa invisible")]),
]

CURSO = [
    ("c1", "chico afroamericano, pelo rizado corto, chaleco de lana ladrillo, pantalón de cotelé gris"),
    ("c2", "chica de melena rubia corta y pecas, chaleco verde oliva con cuello blanco, falda azul oscura"),
    ("c3", "chico latino de pelo negro corto, polera de rayas azul y crema, pantalón beige"),
    ("c4", "chica de pelo castaño oscuro en cola de caballo, chaleco burdeos apagado, falda café"),
    ("c5", "chico pelirrojo con pecas, camisa de cuadros cobre y café, pantalón verde oscuro"),
    ("c6", "chica afroamericana de melena corta con cintillo, chaleco arena, falda terracota"),
    ("c7", "chico de rulos castaños y lentes, camisa de cuadros verde y crema, pantalón café"),
    ("c8", "chica asiática de pelo negro largo, chaleco azul noche con cuello blanco, falda café oscura"),
]
POSES_CURSO = [("suelto", "sentado de frente, desparramado, con su ropa de color"), ("recto", "sentado de frente, espalda recta, manos atrás, con su ropa de color"), ("recto_ola", "la misma pose recta, con chaleco turquesa"),
               ("saludo_ola", "de pie, con chaleco turquesa, haciendo el saludo de la Ola"), ("espaldas", "sentado de espaldas, con su ropa de color"), ("espaldas_ola", "sentado de espaldas, con chaleco turquesa")]

F, S, R, C = "Fondo 4K", "Secuencia PNG", "PNG con alfa", "Imagen completa"
CIERRE = {F: FONDO, S: RECORTE, R: RECORTE, C: COMPLETA}
# num, ★, capítulo, nombre, tipo, planos del guion, luz, prompt, archivos, movimiento, cuidado
PIEZAS = [
    ("01", 1, "La pantalla · La reunión", "Sala de la reunión", F, "A01 G02 G05", "tele", f"{REUNION}. Filas de sillas de madera vacías. La pantalla del televisor brilla en blanco liso.",
     [("01_reunion_fondo", "la sala completa, sin público"), ("01_reunion_fila1 a fila3", "tres filas de público de espaldas, todos con chaleco turquesa, una fila por PNG")],
     "La cámara retrocede entre las filas. Cada fila se mueve a distinta velocidad.", "Mismo encuadre que la 32."),
    ("02", 1, "La pantalla", "Televisor con nieve", R, "A00 G03", "tele", "Televisor de los años sesenta visto de frente y muy de cerca, mueble de madera, dos perillas, antena de conejo, sobre un carrito metálico con ruedas. Pantalla de vidrio curvo, gris y lisa, apagada.",
     [("02_televisor", "aparato completo"), ("02_televisor_vidrio", "solo el vidrio, en gris liso")], "Acercamiento lento al vidrio. La nieve la pongo yo.", ""),
    ("03", 1, "La pantalla · La reunión", "Caras frente a la pantalla", S, "A02 G03 G07", "tele", f"Cinco adolescentes de distintos rasgos sentados en fila, de frente a la cámara, plano medio, todos con {OLA_ROPA}, cuello blanco. La luz azulada les llega desde abajo.",
     [("03_caras_a", "todos fijos y confiados"), ("03_caras_b", "la del centro mira de reojo al lado"), ("03_caras_c", "confusión, uno se tapa la boca y otra llora")], "Fundido corto entre poses, con la luz titilando.", "Mismos cinco alumnos, misma posición en las tres."),
    ("04", 1, "La pantalla · El negativo", "Cuarto oscuro", F, "A05 H01 I03", "rojo", "Cuarto oscuro fotográfico angosto de los años sesenta: mesón de madera con ampliadora, tres bandejas con líquido, frascos de vidrio café sin etiqueta, una cuerda con pinzas de madera que cruza el cuadro arriba.",
     [("04_cuarto_fondo", "cuarto con la luz roja prendida"), ("04_cuarto_apagado", "mismo encuadre, casi negro, con una línea de luz blanca bajo la puerta")], "Acercamiento lento. Al final la luz roja se apaga.", ""),
    ("05", 1, "Todos los capítulos", "La foto en la bandeja", C, "H01 H05 H06", "rojo", "Vista desde arriba, a plomo: una bandeja de revelado con líquido transparente y un papel fotográfico en blanco. Dos manos jóvenes de plastilina con mangas crema, una sostiene pinzas de bambú.",
     [("05_bandeja_fondo", "bandeja con líquido, sin papel ni manos"), ("05_bandeja_papel", "solo el papel en blanco, visto de frente"), ("05_bandeja_manos_a", "manos que hunden el papel"), ("05_bandeja_manos_b", "manos que lo mueven con las pinzas"), ("05_bandeja_manos_c", "manos que lo levantan, goteando")], "Es la transición entre capítulos: la imagen aparece sobre el papel en blanco.", "El papel va siempre blanco y sin imagen."),
    ("06", 1, "La pantalla · El negativo", "Nora en el cuarto oscuro", S, "A05 H05 H07 I03", "rojo", f"Plano medio de una {NORA}.",
     [("06_nora_bandeja", "mira hacia abajo, a la bandeja"), ("06_nora_camara", "levanta la vista y mira a la cámara, seria"), ("06_nora_boca", "se tapa la boca con la mano"), ("06_nora_cuelga", "cuelga una foto en blanco en una cuerda, brazos en alto")], "Fundido entre poses, con un parpadeo de la luz roja.", "Mismo tamaño y posición en las tres primeras."),
    ("07", 0, "El negativo", "Cuerda con fotos", R, "H02", "rojo", "Cuerda de algodón con ocho fotos rectangulares en blanco, con borde crema, colgadas con pinzas de madera.",
     [("07_cuerda", "solo la cuerda"), ("07_foto_1 a 8", "cada foto en blanco con su pinza")], "La cámara recorre la cuerda y las fotos se balancean.", ""),
    ("08", 0, "Transiciones", "Tira de negativos", R, "H01", "rojo", "Tira de película fotográfica de 35 mm con seis cuadros vacíos y transparentes, perforaciones a ambos lados, algo curvada.",
     [("08_negativo", "tira completa, con los cuadros transparentes")], "Pasa de lado a lado entre capítulos, con las fotos dentro.", ""),
    ("09", 0, "Disciplina", "Cámara de Nora", R, "C05", "neutra", "Cámara réflex de los años sesenta de frente, negra y plateada, sin marca, con correa de cuero gastada.",
     [("09_camara", "cámara completa"), ("09_camara_obturador", "láminas del obturador cerradas, vistas de frente")], "El obturador se cierra y corta a la foto siguiente.", ""),
    ("10", 1, "Una clase normal · Disciplina", "Sala de clases, 1967", F, "B01 B02 C01 C04 F01 G01", "sol", f"{SALA}. Los pupitres están desordenados, con cuadernos y chaquetas encima.",
     [("10_sala_desorden", "pupitres chuecos, sol cálido"), ("10_sala_orden", "mismo encuadre, pupitres en filas perfectas y mesas despejadas, luz de mañana más fría"), ("10_pupitre", "un pupitre con silla visto de frente, en PNG")], "Encima van los ocho alumnos del reparto. El curso cambia de ropa de a uno.", "Mismo encuadre que la 35. Es la sala que más se ve."),
    ("11", 1, "Una clase normal", "El estudiante que pregunta", S, "B02 B03", "sol", "Primer plano de un adolescente de 16 años, pelirrojo, con pecas, camisa de cuadros cobre y café. Mira hacia arriba, con una duda sincera.",
     [("11_pregunta_a", "boca cerrada, mano levantada junto a la cara"), ("11_pregunta_b", "misma pose, boca abierta hablando"), ("11_pregunta_mano", "solo la mano y el antebrazo levantados, vistos desde atrás")], "La boca alterna entre a y b. Acercamiento lento.", "Es el alumno c5 del curso."),
    ("12", 1, "Una clase normal", "El profesor, primer plano", S, "B04 A04", "sol", f"Primer plano de un {PROFE}. Fondo liso.",
     [("12_profe_a", "sorprendido, sin respuesta"), ("12_profe_b", "baja la mirada y piensa"), ("12_profe_c", "levanta la vista, decidido, media sonrisa")], "Tres poses en fundido lento. Es el giro que inicia todo.", "Mismo tamaño y posición en las tres."),
    ("13", 0, "Disciplina · Comunidad", "La pizarra", F, "A03 D01", "blanca", "Pizarra verde oscuro de sala de clases vista de frente, con marco de madera gastada y restos de polvo de tiza. Completamente vacía.",
     [("13_pizarra", "pizarra vacía"), ("13_mano_tiza", "mano adulta con manga crema y una tiza, en PNG"), ("13_borrador", "borrador de fieltro, en PNG")], "Los lemas se escriben solos, con la mano encima.", "Sin letras ni garabatos: los lemas los pongo yo."),
    ("14", 1, "Disciplina", "La postura", S, "C02 C03", "blanca", "Cinco adolescentes de distintos rasgos sentados en fila en sus pupitres, de frente a la cámara, con ropa de colores de 1967 (cotelé, cuadros, rayas). La chica del centro ya lleva un chaleco turquesa.",
     [("14_postura_a", "desparramados, cada uno a su manera"), ("14_postura_b", "enderezándose a la vez"), ("14_postura_c", "rectos, manos atrás, mirada al frente"), ("14_postura_d", "la del centro se pone de pie, firme, y habla")], "Las poses cambian con cada orden del narrador.", "Mismos alumnos, misma posición en las cuatro."),
    ("15", 0, "Disciplina", "Pies y manos", C, "C02", "blanca", "Vista a ras de piso, bajo una fila de cuatro pupitres: ocho zapatillas de lona y zapatos escolares de 1967, calcetas y bastas de cotelé, sobre piso de tablas.",
     [("15_pies_a", "pies cruzados y sueltos"), ("15_pies_b", "todos juntos y paralelos"), ("15_manos", "macro de dos manos tomadas detrás de la espalda, chaleco turquesa")], "Golpe seco de a hacia b.", ""),
    ("16", 0, "Disciplina", "Cronómetro", R, "C03", "blanca", "Cronómetro metálico antiguo visto de frente, esfera crema lisa solo con marcas, sin números.",
     [("16_cronometro", "sin aguja"), ("16_cronometro_aguja", "solo la aguja"), ("16_mano", "mano adulta que sostiene el cronómetro")], "La aguja gira.", "Esfera sin números."),
    ("17", 1, "Comunidad", "La mano que se curva", S, "A03 D03", "blanca", f"Plano medio de un adolescente con {OLA_ROPA}, de frente, codo doblado y antebrazo hacia arriba, la mano a la altura del hombro.",
     [("17_saludo_a", "mano abierta, relajada"), ("17_saludo_b", "los dedos empiezan a curvarse juntos"), ("17_saludo_c", "mano curva como una ola a punto de romper")], "La mano se curva y el corte pasa a la ola (18).", "Brazo nunca estirado, en ninguna pose."),
    ("18", 1, "Título · Comunidad", "La ola", F, "A06 D02", "blanca", "Mar de plastilina turquesa con surcos marcados a dedo y una ola enorme a punto de romper hacia la derecha, espuma crema en bolitas. Cielo liso color crema.",
     [("18_ola_fondo", "cielo y horizonte"), ("18_ola_1", "ola chica, en PNG"), ("18_ola_2", "ola mediana, en PNG"), ("18_ola_3", "ola grande con espuma, en PNG"), ("18_ola_cabezas", "la ola grande con la cresta formada por cabezas de alumnos vistas de espaldas, en PNG")], "Las tres olas suben a distinta velocidad. La tercera rompe en el título.", "Cielo despejado arriba a la izquierda para el título."),
    ("19", 1, "Comunidad · Acción", "Pasillo de día", F, "D04 E04 F02", "sol", f"{PASILLO}. De día, con sol entrando por las puertas del fondo.",
     [("19_pasillo", "pasillo vacío"), ("19_pareja_1 a 3", f"tres parejas de adolescentes con chaleco turquesa, de pie, en PNG: se hacen el saludo de codo doblado y mano curva")], "Un personaje camina y se achica hacia el fondo, y las parejas saludan a los lados.", "Mismo encuadre que la 28."),
    ("20", 0, "Comunidad · Acción", "Emblema y bandera", R, "D02 G01", "neutra", "Emblema de tres crestas de ola en relieve de plastilina crema sobre tela turquesa. La tercera cresta es la más grande. Formas redondas.",
     [("20_emblema", "insignia redonda"), ("20_bandera_a a c", "bandera turquesa que cuelga, con el emblema, tres caídas de tela")], "La bandera se mece alternando a, b y c.", "Sin rojo, sin círculo blanco, sin brazaletes."),
    ("21", 1, "Acción", "La tarjeta", S, "A03 E01 E02", "contra", "Tarjeta de cartulina crema gastada, tamaño carné, con un emblema de tres olas turquesa en relieve y sin texto.",
     [("21_tarjeta_frente", "de frente"), ("21_tarjeta_canto", "girada, casi de canto"), ("21_tarjeta_reverso", "reverso liso"), ("21_tarjeta_x", "reverso con una X roja pintada a mano"), ("21_mano", "mano joven con manga turquesa, abierta para recibirla")], "La tarjeta gira y aparece la X.", "La X es el único rojo intenso fuera del cuarto oscuro."),
    ("22", 1, "Acción", "Jones y su guardaespaldas", R, "E04", "contra", f"Un {PROFE}, caminando de frente. Un paso atrás, un {GUARDIA}, con {OLA_ROPA}, muy derecho, vigilando.",
     [("22_escolta_a", "un pie adelante"), ("22_escolta_b", "el otro pie adelante")], "Alterno a y b sobre el pasillo (19) mientras la cámara retrocede.", "Mismo tamaño y posición."),
    ("23", 1, "Acción", "El delator", S, "A03 E03", "contra", "Dos adolescentes de perfil con chaleco turquesa, uno le susurra al oído al otro tapándose la boca con la mano.",
     [("23_delator_a", "se acerca al oído"), ("23_delator_b", "susurra, y el otro mira de reojo a la cámara"), ("23_muro", "muro de ladrillo vacío, 16:9")], "La sombra en el muro crece. La sombra la hago yo.", ""),
    ("24", 1, "Acción", "El patio desde arriba", F, "E05", "contra", "Patio de liceo visto desde arriba, a plomo: césped, senderos de cemento que se cruzan, dos árboles y bancas, largas sombras de tarde.",
     [("24_patio", "patio vacío"), ("24_figura_1 a 8", "ocho adolescentes vistos desde arriba, a plomo, con ropa de colores"), ("24_figura_ola_1 a 8", "los mismos con chaleco turquesa")], "Las multiplico hasta doscientas, y cambian de color de a poco.", "Las figuras también van a plomo, no en ángulo."),
    ("25", 1, "Los Rompeolas", "La que pregunta", S, "F01", "blanca", f"Plano medio de una {ALUMNA}. De pie, tranquila y firme.",
     [("25_alumna_a", "boca cerrada, mira al frente"), ("25_alumna_b", "habla"), ("25_curso_espaldas", "ocho alumnos sentados de espaldas, todos con chaleco turquesa, en fila, en PNG")], "La cámara se acerca entre las espaldas turquesa hasta su cara.", "Es la única cara y el único amarillo del cuadro."),
    ("26", 1, "Los Rompeolas", "La biblioteca", F, "F03", "sol", "Biblioteca escolar vacía de los años sesenta: mesas largas de madera, estanterías altas llenas de libros sin títulos, un solo rayo de sol con polvo que cae sobre la mesa del centro.",
     [("26_biblioteca", "biblioteca vacía"), ("26_mesa", "la mesa del centro, en PNG")], "La alumna sentada y la bibliotecaria inclinada van como recortes. El polvo lo hago yo.", ""),
    ("27", 0, "Los Rompeolas", "El auto de madrugada", F, "F04", "madrugada", "Estacionamiento de un liceo de ladrillo antes del amanecer, neblina baja, un poste de luz, la puerta del edificio con luz cálida.",
     [("27_estacionamiento", "sin auto"), ("27_auto", "auto familiar de los años sesenta, celeste gastado, tres cuartos de frente, sin marca, en PNG")], "El auto entra de lado y se detiene. Los focos y la neblina los hago yo.", ""),
    ("28", 1, "Los Rompeolas", "Pasillo de los carteles", F, "F05", "madrugada", f"{PASILLO}. Antes del amanecer, casi a oscuras, con luz dorada que entra solo por la puerta del fondo.",
     [("28_pasillo_noche", "pasillo vacío"), ("28_cartel_1 a 6", "seis carteles de papel amarillo pintados a mano, cada uno con una ola partida por un rasgado, en PNG")], "La cámara avanza entre los carteles, pegados muy arriba.", "Mismo encuadre que la 19. Carteles sin letras."),
    ("29", 1, "Los Rompeolas", "Cartel arrancado", C, "F06", "blanca", "Primer plano de una mano adolescente con manga turquesa sobre un cartel de papel amarillo con una ola pintada, pegado en un muro de ladrillo.",
     [("29_arranca_a", "toma la esquina"), ("29_arranca_b", "el cartel se rompe por la mitad"), ("29_arranca_c", "queda solo un pedazo en el muro"), ("29_pedazos", "seis pedazos sueltos de papel amarillo, en PNG")], "Tres golpes rápidos y los pedazos caen.", ""),
    ("30", 1, "La reunión", "Lo que mostró el proyector", C, "G06", "contra", "Multitud inmensa de noche vista desde atrás, miles de cabezas en filas perfectas que se pierden en el horizonte, columnas de luz vertical hacia el cielo, banderas largas completamente lisas. Todo de plastilina, en blanco y negro.",
     [("30_multitud", "imagen completa en blanco y negro")], "Aparece dentro del telón de la sala (01) y calza con las filas del público.", "Sin símbolos, uniformes, brazos en alto ni líder."),
    ("31", 1, "La pantalla · La reunión", "No hay líder", R, "A04 G05 G07", "tele", f"Un {PROFE}, de pie y de frente, a contraluz: solo se ve la silueta con un borde de luz azulada.",
     [("31_silueta_a", "firme, manos atrás"), ("31_silueta_b", "hombros caídos, cabeza baja")], "Va delante del telón encendido. Pasa de a hacia b.", ""),
    ("32", 1, "El negativo", "La sala después", F, "H04", "hoy", f"{REUNION}. El televisor está apagado, varias sillas caídas, tarjetas de cartulina en el suelo, una puerta lateral abierta por donde entra luz de día.",
     [("32_sala_vacia", "sala vacía")], "El profesor agotado va como recorte. La cámara apenas se mueve.", "Mismo encuadre que la 01."),
    ("33", 0, "El negativo", "El diario escolar", R, "H03", "rojo", "Diario escolar tabloide doblado sobre una mesa, papel gastado, columnas de manchas grises en vez de letras y un recuadro vacío para una foto.",
     [("33_diario", "diario visto desde arriba")], "Cae sobre la mesa. El titular lo pongo yo.", "Nada legible."),
    ("34", 1, "El negativo", "La última foto", C, "H06 H07", "blanca", f"Plano medio de una fila de siete adolescentes de pie, todos con {OLA_ROPA}, todos hacen el mismo {SALUDO}. La del centro es una chica de 16 años de pelo castaño corto a la altura del mentón con cintillo, sin lentes, convencida y contenta.",
     [("34_ultima_foto", "imagen completa 16:9, a color")], "Se revela de a poco en la bandeja (05), y la cámara se acerca a Nora.", "Es la imagen más importante. Nora se tiene que reconocer sin lentes. Adjuntar su hoja."),
    ("35", 1, "Hoy", "La misma sala, hoy", F, "I01 I02", "hoy", "La misma sala de clases en 2026, vista desde el pizarrón, mismo encuadre: muros blancos, el mismo ventanal a la derecha, mesas y sillas plásticas grises en filas, proyector en el techo.",
     [("35_sala_hoy", "sala vacía"), ("35_alumnos_1 a 5", "cinco adolescentes actuales con uniforme azul oscuro, sentados, mirando el celular en la misma pose, cara iluminada por la pantalla, en PNG"), ("35_alumna_a", "adolescente actual con chaleco amarillo, mirando el celular"), ("35_alumna_b", "la misma, levanta la vista y mira a la cámara")], "Fundido desde la sala de 1967. Solo ella levanta la vista.", "Generarla con la 10 adjunta, para que calcen."),
    ("36", 1, "La reunión", "El que grita", R, "G04", "tele", f"Adolescente alto, visto de espaldas y tres cuartos, con {OLA_ROPA}, de pie, brazos abiertos, boca abierta gritando, borde de luz azulada.",
     [("36_grita_a", "se está levantando de la silla"), ("36_grita_b", "de pie, gritando")], "Se levanta entre las filas de la 01.", ""),
]
