# Reels «encuentra el diferente» para GamiAula

Diez retos verticales del tipo *«¿Qué rana no salta nunca?»*, pintados con código usando los estilos de esta
skill (sin modelos de imagen). Cada reto es una cuadrícula con coordenadas (A–I, 1–10). Durante la cuenta atrás
todos los personajes se mueven igual salvo uno, y el público tiene que comentar la casilla.

| | Formato |
|---|---|
| Vídeo | MP4 H.264, 1080 × 1920 (9:16), 30 fps, ~19,5 s con solución / ~15 s solo el reto |
| Sonido | tic-tac durante la cuenta atrás (más rápido los últimos 3 s), bocina en «¡TIEMPO!», campanita en la solución |
| Zonas seguras | la cuadrícula y los textos no tocan la columna de botones de Instagram (derecha) ni el pie del texto (abajo) |
| Versiones | `*_reto.mp4` termina pidiendo comentarios; `*_solucion.mp4` muestra la respuesta; `*_portada.jpg` sirve de portada |

## Los 10 retos

| # | Reto | Estilo de la skill | Qué hay que ver | Respuesta | En clase |
|---|---|---|---|---|---|
| 1 | ¿Qué búho no parpadea nunca? | Vector plano nocturno (`flatvector`) | todos parpadean y miran a los lados; uno mira pero no parpadea | **F7** | atención sostenida |
| 2 | ¿Qué molinillo gira al revés? | Serigrafía Bauhaus (`bauhaus`) | todos giran como las agujas del reloj, cada uno a su ritmo; uno al revés | **C5** | sentido horario / antihorario |
| 3 | ¿Qué cuenta está mal? | Pizarra y tiza (`chalk`) | 40 multiplicaciones; una mal (7×8=54). Trampa: 6×9=54 sí está bien | **C7** | tablas de multiplicar |
| 4 | ¿Qué palabra está mal escrita? | Cuaderno de cuadrícula (`notebook`) | 50 veces «nube» a mano; una dice «nuve» | **D8** | ortografía b / v |
| 5 | ¿Dónde se esconde la letra d? | Imprenta de tipos (`letterpress`) | 90 letras «b» en negro y rojo; una es «d» | **G3** | discriminación b / d (lectoescritura) |
| 6 | ¿Qué bombilla no se enciende nunca? | Synthwave retro (`synthwave`) | se encienden y apagan al azar; una nunca | **H4** | atención |
| 7 | ¿Qué fantasma no desaparece nunca? | Acuarela (`watercolor`) | se desvanecen y vuelven; uno siempre está | **B9** | atención |
| 8 | ¿Qué pez no hace burbujas? | Collage de papel rasgado (`papercut`) | todos sueltan burbujas y se dan la vuelta; uno se gira pero no hace burbujas | **E6** | atención |
| 9 | ¿Qué reloj se ha parado? | Azulejo de Delft (`delft`) | 81 relojes con su segundero en marcha; uno parado | **C7** | la hora / el segundero |
| 10 | ¿Qué pollito no salta nunca? | Ceras infantiles (`crayon`) | dan saltitos al azar; uno nunca | **I5** | atención (el más parecido al original) |

## Cómo usarlos en GamiAula

- **En el aula:** proyecta el `*_reto.mp4`; cada alumno o equipo escribe la casilla en su mini-pizarra antes de
  «¡TIEMPO!». Luego proyecta el `*_solucion.mp4`. Los retos 3, 4 y 5 sirven además de repaso de contenido.
- **En Instagram/TikTok:** publica el `*_reto.mp4` (pide la casilla en comentarios) y la solución al día
  siguiente en historias o como segundo reel. Usa `*_portada.jpg` como portada.
- **Por puntos:** el que acierte antes suma puntos; con los 10 retos se arma una liga semanal.

## Generarlos

Requisitos: Python 3 con `numpy` y `Pillow` (los de la skill) y `ffmpeg`.

```bash
cd reels
bash get_fonts.sh                   # opcional: letra manuscrita Kalam para el cuaderno (si no, usa una sans)
python3 render_all.py               # los 10 -> reels/videos/  (unos 4 min con 4 núcleos)
python3 render_all.py r03 r09       # solo algunos
python3 r01_buhos.py --stills 4,15  # fotogramas PNG sueltos (segundo 4 y 15) para revisar el aspecto
REELS_BRAND="GamiAula" python3 render_all.py   # el nombre que aparece en «Juega en …» / «Más retos en …»
```

## Hacer uno nuevo

Copia el script más parecido y cambia el título, la casilla de la respuesta y el dibujo:

- **Personajes que se mueven** (búhos, peces, pollitos…): subclase de `engine.Puzzle` con
  `setup()` (pinta los sprites con una hoja del estilo: `sheets.FVSheet`, `sticker.Art`, o cualquier lienzo
  recortado con `sheets.cutout`), `background()` (el fondo pintado con el estilo) y `draw(img, t, rev)` (coloca
  cada personaje en el instante `t`). `engine.events()` reparte los momentos al azar y garantiza que todos los
  personajes salvo la respuesta hagan su acción al menos 3 veces durante la cuenta atrás.
- **Casillas fijas** (cuentas, palabras, letras…): subclase de `staged.StagedPuzzle` con `stages()`, que
  devuelve la pizarra vacía, la pizarra con todas las casillas y la pizarra con la marca de la respuesta. El
  motor escribe las filas al empezar y hace aparecer la marca en la solución.

`answer = (columna, fila)` empieza en 0: `(5, 6)` es la **F7**. `explain` es la frase bajo «¡Es la F7!».

## Concursos por rondas y ritmo (segunda tanda)

Otro motor, `quiz.py`, hace vídeos de **varias rondas**: tarjeta de entrada → cada ronda (aparece la pregunta,
cuenta atrás, respuesta) → tarjeta final «¿Cuántos acertaste? Comenta tu puntuación». La cuenta atrás va al
compás de una música de fondo original (sintetizada, sin derechos de terceros). Cada serie es un script corto
con su estilo de la skill:

| Script | Juego | Estilo | Duración |
|---|---|---|---|
| `q01_dichos.py` | Adivina el **dicho con emojis** (🦐😴🌊 → «Camarón que se duerme…») | Editorial (risografía) | 58 s · largo 16:9: 20 dichos en 3 niveles, ~4 min |
| `q02_sin_vocales.py` | Adivina **sin vocales** (L RY LN → EL REY LEÓN); las vocales caen al resolver | Aurora (cristal esmerilado) | 58 s |
| `q03_sinonimos.py` | **Sinónimos** con 3 opciones: rompehielos (se vota con 1, 2 o 3 dedos) | PastelUI | 58 s |
| `q04_ecuaciones.py` | **Ecuaciones con emojis** (🍎 + 🍐 = 7 …) con la solución paso a paso: reto + vídeo explicativo | Blueprint (plano) | 52 s |
| `m01_ritmo.py` | **Ritmo con el cuerpo**: bajan notas por 4 carriles (piernas, palmas, arriba, al lado) y se hace el movimiento al llegar a la línea; 4 niveles que suben de velocidad | DreamHills (noche) | 49 s · largo 16:9: 5 niveles, ~1 min 45 |

```bash
python3 q01_dichos.py                       # reel vertical 1080x1920 -> videos/q01_dichos_emoji.mp4 (+ portada)
python3 q01_dichos.py --layout h --long     # versión larga 16:9 para YouTube o el proyector de clase
DICHOS_FILE=dichos.txt python3 q01_dichos.py   # con tus propios dichos (formato en dichos.txt)
python3 m01_ritmo.py --layout h --long      # pausa activa de ~2 min para proyectar
python3 q02_sin_vocales.py --stills 5,9     # fotogramas sueltos para revisar
python3 q02_sin_vocales.py --times          # el guion de tiempos de cada ronda
```

Para una serie nueva basta con una subclase de `quiz.Quiz` con `title`, `theme`, `paint(L)` (el fondo con la
tarjeta pintada en el estilo elegido; `L.card` es el rectángulo y `L.v` dice si es vertical) y `rounds()`, que
devuelve rondas `EmojiRound`, `NoVowelRound`, `ChoiceRound`, `EquationRound` o tarjetas `Card` (niveles). Las
pinturas de fondo se guardan en `.cache/` y solo se calculan la primera vez.

## Para YouTube: juegos largos de clase en 16:9

Tres videos de unos 10 minutos (1920x1080) para proyectar en la sala y subir a YouTube. Los textos para publicarlos
(título, descripción con capítulos, etiquetas, comentario fijado) están en el artefacto «Videos para YouTube».

| Script | Juego | Duración | Qué tiene |
|---|---|---|---|
| `y01_dichos_clase.py` | Adivina el dicho con emojis | 9:37 | 36 dichos en 4 niveles (1, 2, 3 y 5 puntos, máximo 90); un guion por letra bajo los emojis, la primera palabra como pista a mitad de tiempo y, al resolver, el dicho con **qué significa** |
| `y02_peliculas_clase.py` | Adivina la película sin vocales | 10:01 | 36 películas en 4 niveles (máximo 90); solo las consonantes, una pista a mitad de tiempo y, al resolver, las vocales vuelven a su sitio y salen los emojis de la película; los títulos se alargan nivel a nivel |
| `y03_ritmo_clase.py` | Pausa activa: ritmo con el cuerpo | 9:46 | práctica de cada movimiento (solo su carril encendido), 8 niveles de 88 a 116 bpm, un descanso guiado cada dos niveles (música suave y un círculo que respira: crece al inhalar, se achica al exhalar), reto final a 124 bpm y vuelta a la calma |

Los dos juegos de adivinar comparten `clase.py`: la tarjeta «Cómo jugar», las tarjetas de nivel, el sticker
«+N puntos», la tarjeta «Anoten sus puntos» al terminar cada nivel, la música que sube de tono en cada nivel, el
volumen para YouTube (−15 LUFS, picos bajo −1 dB) y los capítulos. Para un juego nuevo basta una lista `LEVELS` y
una clase que mezcle `ClassGame` con el estilo de un reel (ver y01 o y02). El ritmo usa el motor de `m01_ritmo.py`:
cada compás son 8 corcheas (`M` piernas, `P` palmas, `A` arriba, `L` al lado, `.` nada) y la clase se arma en `PLAN`.

```bash
python3 y02_peliculas_clase.py              # -> videos/y02_peliculas_clase_16x9.mp4 (+ _portada y _miniatura)
python3 y02_peliculas_clase.py --times      # duración y capítulos para la descripción
python3 y02_peliculas_clase.py --thumb      # solo la miniatura de 1280x720
python3 y03_ritmo_clase.py --stills 5,150   # revisar algunos fotogramas sin renderizar todo
```

## Reels con gancho: 15-60 s (tercera tanda)

Los de adivinar traen varias rondas, como el primer reel de dichos: cinco en `g01`, `g01b`, `g02` y `g03`, cuatro
en `g04` y `g10` (hay que leer más en cada una). El resto son un solo reto. `g01` ya está publicado: no se toca. El **gancho es el título desde el primer fotograma** (para que nadie pase de largo),
luego la cuenta atrás, la respuesta y una tarjeta final que pide un comentario concreto. Cada reel es un bloque
de datos en `ganchos.py`: se cambian los emojis, las palabras o las respuestas y se vuelve a generar (un dicho se
convierte en película, una cantante en un futbolista, el pulpo en otro animal…).

| Reel | Gancho | Qué pasa en pantalla | Estilo | Duración |
|---|---|---|---|---|
| `g01` dichos en emojis | ¿Qué dicho se esconde en estos emojis? | 5 dichos, 6 s cada uno: 🦐😴🌊 «Camarón que se duerme…», 👄💀🐟 «Por la boca muere el pez», 👀🚫❤️🚫, ⏰🌅🙏, 🐒👗=🐒; cierre «¿Cuántos adivinaste? __/5» | Editorial | 55,5 s |
| `g01b` películas en emojis | ¿Qué película se esconde…? | el mismo reel con 5 películas, 5 s cada una: Frozen, El rey león, Titanic, Toy Story, Up | PastelUI | 48 s |
| `g02` películas sin vocales | ¿Reconoces estas películas con puras consonantes? | 5 películas (N NCH N L MS, HRRY PTTR, L BLL Y L BST…), cada una con su pista a mitad de la cuenta atrás; las vocales vuelven a su sitio | Aurora | 55,5 s |
| `g03` ¿quién es? | ¿Con cuántos emojis adivinas al personaje? | 5 personajes, 3 pistas que se destapan una a una: Shakira, Lionel Messi, Frida Kahlo, Albert Einstein, Gabriela Mistral | Synthwave | 62 s |
| `g04` la palabra justa | ¿Qué significa la palabra destacada? | 4 frases con su palabra (abarrotada, sigiloso, insípida, efímero) y 3 opciones; al resolver, la sala se llena de gente o salen emojis que la representan | Cuaderno | 54 s |
| `g05` el mercado sin números | ¿Cuánto vale el jamón? | 🍞🍞 = 4 🪙, 🍞🍐 = 5 🪙, 🍐🍖 = 4 🪙 → 🍖 = 1 🪙, con la deducción paso a paso | Pizarra | 24 s |
| `g06` el robot intruso | Uno de estos robots jamás prende su luz | cuadrícula 4×4: todos se encienden una vez menos C3; al final se repite la secuencia rápida para comprobarlo | Plano | 23 s |
| `g07` ¿qué desapareció? | Mira bien esta mochila. Algo va a desaparecer | 6 objetos, se tapan, desaparece la llave y se mezclan; al final, ANTES y AHORA lado a lado | Acuarela | 21,5 s |
| `g08` sigue el pulso | Cuando la ficha llegue a la línea, haz el gesto | demo palmas · muslos · palmas · pausa y una ronda con arriba y al lado; iconos, nombres y una tira con el compás para seguirlo sin sonido | DreamHills (amanecer) | 30,5 s |
| `g09` el sí y el no prohibidos | Responde sin decir «sí» ni «no» | 3 preguntas, 2 segundos cada una (con su anillo de tiempo); después, respuestas que sí valen | Editorial pop | 16,5 s |
| `g10` dos verdades y una falsa | ¿Cuál es inventada? Animales del mar | pulpo, tortuga marina, ballena azul y tiburón: tres datos cada uno, sello INVENTADA y la explicación | Cianotipia | 57 s |

```bash
python3 ganchos.py list                 # la serie
python3 ganchos.py g05                  # un reel -> videos/g05_mercado.mp4 (+ _portada.jpg)
python3 ganchos.py all                  # todos (g08 va aparte: python3 g08_pulso.py)
python3 ganchos.py g10 --stills 4,10    # fotogramas para revisar
```

Los tipos de ronda nuevos están en `hooks.py` (`ClueRound`, `SentenceRound`, `MemoryRound`, `RapidRound`,
`TruthsRound`, `BlinkGridRound`) y se pueden usar también en vídeos de varias rondas para YouTube.

## Cápsulas de contenido para docentes (cuarta tanda)

Reels de 45 a 51 s que explican una idea de didáctica con un escenario dibujado, según la dirección de GamiAula
(segunda versión del documento): fondo celeste, tinta azul, coral y petróleo para marcar cambios, un plano general
que no se mueve, una acción clara por momento y la comparación quieta al menos dos segundos. El primer cuadro ya
tiene la pregunta en una línea y un cambio con golpe sonoro. Cada plano tiene su rótulo arriba («FILAS / Trabajo
individual»), subrayado a mano en el momento en que cambia. El borde derecho y la franja de abajo quedan libres
para la interfaz de Instagram.

**Dibujo.** Las piezas se dibujan como papel entintado a mano (técnicas de `lib/sketchbook.py`): relleno de
plumón con vetas de lápiz, un poco corrido de su línea; contorno de tinta azul que tiembla, engorda y adelgaza y
cierra con un pequeño cruce; achurado de lápiz para dar volumen; papel con grano. En pantalla las líneas «hierven»
como en la animación dibujada (el escenario se redibuja con otro temblor 7,5 veces por segundo). La letra es
Shantell Sans (licencia OFL; `bash get_fonts.sh` la baja a `fonts/`), una letra de plumón que se lee bien en el celular.

**Voz.** `voz.py` lee cada línea del guion con una voz sintética en español (Piper es_MX, sin conexión) como
pista guía, con subtítulos sincronizados y la música baja debajo. Para usar la voz de Nico, graba cada línea de
`voz/<cápsula>/guion.txt` como `voz/<cápsula>/NN.wav`: la grabación reemplaza a la voz sintética y los tiempos
se ajustan solos. Mezcla final a −15 LUFS con picos bajo −1 dB.

| Cápsula | Portada | Qué se ve | Fuente | Duración |
|---|---|---|---|---|
| `c06` organización del aula | ¿Y si movemos nueve pupitres? | nueve pupitres saltan a tres alturas y aparece un «?»; aterrizan en filas con una hoja cada uno (trabajo individual), forman una U con dos bocadillos frente a frente (conversación) y pasan de a tríos a islas con un recorte del proyecto; la sala se encoge al lado de los otros dos planos | Wannarka y Ruhl, 2008 | 46 s |
| `c01` taxonomía de Bloom | ¿Entendió las reglas? | primera versión del guion (se rehace con la pirámide de la versión 2) | Krathwohl, 2002 | 44 s |
| `c05` cooperación y roles | Uno hace todo | primera versión del guion (se rehace con diseña / arma / prueba) | Johnson y Johnson, 2009 | 45 s |

```bash
bash get_fonts.sh && bash get_voice.sh  # una vez: letras y voz guía (en fonts/ y .voces/)
python3 c06_sala.py                     # -> videos/c06_organizacion_aula.mp4 (+ _portada.jpg, voz/c06.../guion.txt)
python3 c06_sala.py --stems             # además videos/stems/<cápsula>/voz.m4a, musica.m4a, efectos.m4a
python3 c06_sala.py --stills 0,8,20,40  # fotogramas para revisar
```

El motor está en `capsula.py` (piezas dibujadas, personajes, manos, tarjetas que se dan vuelta, trazos que se
dibujan, cámara, rótulos por plano, subtítulos, voz, música suave original y sonidos de papel, lápiz, maqueta y
fichas). Cada cápsula es un archivo con sus planos y tiempos.

Pendientes de la serie: Bloom y roles con el guion nuevo, Marzano y Kendall, piensa-conversa-comparte,
rompecabezas (Jigsaw), estaciones de aprendizaje, pregunta bisagra, DUA y andamiaje (guiones de GamiAula), más
técnicas cooperativas simples (Pujolàs), neuromitos, estudiar mejor (recuperar y espaciar), tiempo de espera
(Rowe) y gamificar no es poner puntos.

## Shorts de simulación «¿quién gana?» (quinta tanda)

Once shorts verticales de 29 a 36 s para hacer embudo hacia los videos largos. No hay animación a mano: un motor de
física 2D (`sim.py`) mueve bolitas, anillos, rampas y paletas, y lo que pasa en pantalla es lo que dio la simulación.
La semilla (`seed`) solo elige **cuál** corrida se publica: se prueban varias con `--seeds` y se queda la que
termina a tiempo y con un final apretado. Todos abren con la pregunta en pantalla, cuentan en vivo (quedan, puntos,
vida, tiempo), cierran con la tarjeta del ganador y vuelven al primer cuadro para que el short se repita solo.

| Short | Qué pasa | Serie | Semilla | Duración |
|---|---|---|---|---|
| `s01` piedra, papel o tijera | 15 de cada uno en una arena que se achica; al tocarse, el que pierde desaparece | Batalla #N | 15 | 36 s |
| `s02` carrera de banderas | 20 países de Latinoamérica bajan por 6 rampas con paletas que giran; el último en llegar queda eliminado y no corre el episodio siguiente | Episodio N · quedan M | por episodio (`SEEDS`) | 32 s |
| `s03` anillos | 4 animales en 8 anillos que giran; salir por el hueco rompe el anillo y suma un punto | Reto #N | 0 | 30,5 s |
| `s04` guerra de colores | 4 frutas pintan un tablero de 24×24 (como Pong Wars); las estrellas dan una bolita extra | Guerra #N | 9 | 33 s |
| `s05` sumo de animales | 8 animales se empujan en una plataforma que se achica | Torneo #N | 6 | 32 s |
| `s06` ¿cuántos rebotes? | la pelota crece en cada rebote; cada rebote es una nota del «Himno de la alegría» | Reto #N | 6 | 32 s |
| `s07` bostezo contagioso | 30 estudiantes; el bostezo se contagia al chocar | Reto #N | 3 | 30 s |
| `s08` batalla de útiles | 6 útiles con 100 de vida; cada choque quita vida, a veces crítico; los últimos se persiguen | Batalla #N | 10 | 29 s |
| `s09` el último país dentro | 20 banderas en un anillo que gira y cuyo hueco se abre | Ronda N | 4 | 34 s |
| `s10` fútbol de bolitas | Chile vs Argentina, 4 por lado, 30 s de partido | Partido #N | 6 | 34,5 s |

```bash
python3 s01_piedra_papel_tijera.py                # -> videos/s01_piedra_papel_tijera.mp4 (+ _portada.jpg)
python3 s01_piedra_papel_tijera.py --seeds 0-30   # quién gana y cuándo, para cada semilla (sin video)
python3 s01_piedra_papel_tijera.py --seed 22      # el video con otra semilla
python3 s05_sumo.py --stills 3,15,29              # fotogramas para revisar
python3 s02_carrera_banderas.py --ep 3            # el episodio 3 corre sin los eliminados del 1 y el 2
```

Para el episodio siguiente de una serie: cambiar el número en `series` (y en el texto de la tarjeta) y elegir otra
semilla con `--seeds`. En la carrera de banderas basta con agregar la semilla del episodio en `SEEDS`: los
eliminados anteriores se calculan solos repitiendo los episodios previos.

## Más ideas para la próxima tanda

- ¿Qué fracción no vale ½? (2/4, 3/6, 5/10 … y una 3/5) · pizarra
- ¿Qué palabra no lleva tilde? («árbol» × 49 y un «arbol») · cuaderno
- ¿Qué verbo no está en pasado? · imprenta
- ¿Qué planeta gira al revés? (y de paso: Venus lo hace de verdad) · vector plano / synthwave
- ¿Qué semáforo no cambia nunca? · bloques planos
- ¿Qué hoja no se mueve con el viento? · acuarela de otoño
- ¿Qué abeja no vuelve a la colmena? · ceras
- ¿Qué bandera está al revés? · serigrafía
- ¿Qué gota no cae? (ciclo del agua) · acuarela
- ¿Qué número es impar? (una pared de pares) · azulejo / imprenta
