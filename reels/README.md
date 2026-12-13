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
