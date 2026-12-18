# Shorts · líneas doradas

Motor para YouTube Shorts (1080×1920, máx. 40 s) con estética de **dibujo de líneas doradas que brillan sobre negro**: el dibujo se traza solo, un sujeto brilla y el resto queda apagado y desenfocado, flotan brasas y los subtítulos van en serif itálica dorada.

<video src="demo/demo_collins.mp4"></video> → [`demo/demo_collins.mp4`](demo/demo_collins.mp4)

## Uso

```bash
pip install -r shorts/requirements.txt      # + ffmpeg en el sistema
python3 shorts/render.py shorts/specs/demo_collins.json              # video completo
python3 shorts/render.py shorts/specs/demo_collins.json --still 6.0  # un fotograma, para revisar
```

Cada short es un JSON (`specs/`): planos con su imagen, foco, cambio de foco (`rack`), zoom, tiempo de trazado; subtítulos con tiempos; y `audio` con tu locución.

## Reels «¿Y si…?» (`reels/`)

Tres shorts de prueba, dibujados enteramente con código (sin fotos ni IA de imágenes): asteroide, Petrov 1983 y tormenta solar de 1859. Guion, tiempos, títulos y hashtags en [`reels/PUBLICAR.md`](reels/PUBLICAR.md).

```bash
python3 shorts/reels/petrov.py                 # → reels/out/02_petrov.mp4 + versión sin subtítulos
python3 shorts/reels/petrov.py --still 3 10 20 # hoja de control con esos fotogramas
```

`ink.py` dibuja escenas con trazos (curvas, elipses, sombreado, letras de neón). Cada trazo ya trae su segundo de aparición, así que el dibujo se traza en sincronía con la voz. Cada plano puede llevar capas que aparecen y se apagan (`layers`), partes animadas (`anim`), destellos con sacudida (`flash`), cambio de brillo (`gain`) y cambio de foco (`rack`).

## Efectos de sonido (`sfx.py`, `reels/sonido.py`)

Todos los efectos se sintetizan con código, sin bancos de sonido. `sfx.auto_cues` lee el plano y añade solo:

- la plumilla (tinta negra) o el plumón (rojo) rayando el papel mientras se dibuja;
- un roce de papel en cada corte;
- un golpe en cada destello, más fuerte si la cámara se sacude.

`reels/sonido.py` suma lo propio de cada reel, a mano y al segundo:

- **Doomsday:** teléfono, radar con alarma, latidos, reloj que se acelera, revelación.
- **Armagedón:** bala, meteorito y explosión, azufre, viento, las X, «¿nosotros?».
- **Blackout:** ondas solares, morse, chispas y fuego, ciudad que se apaga, tormenta de 2012.

Los tres comparten la firma de la serie: golpe y campana en «¿Y SI…?», y tic-tac en «Tú decides».

```bash
python3 shorts/reels/doomsday_tinta.py   # primero el video
python3 shorts/reels/sonido.py           # después los efectos → out/*_efectos.wav y dentro de los MP4
```

La pista sale normalizada a −20 LUFS, para que la voz (a −14 LUFS aprox.) quede por encima.

## Montaje final con la voz (`reels/montaje.py`)

Pon la locución en `reels/voz/<doomsday|armagedon|blackout>.wav` y corre:

```bash
python3 shorts/reels/montaje.py            # → reels/out/final/*_FINAL.mp4 (+ sin subtítulos) y *_mezcla.wav
```

- **Pausas y ritmo:** deja las pausas en 0,3 s como máximo y acelera la voz sin cambiar el tono (rubberband) para que cada short dure 39 s (`TARGET`).
- **Ritmo:** el video se ajusta a la voz (`timewarp`). Cada frase del guion empieza donde la voz la dice (`LINES`) y algunos dibujos caen en la palabra exacta (`KNOTS`), por ejemplo los misiles en «uno, dos, cinco».
- **Subtítulos:** se rehacen con los tiempos reales.
- **Voz:** EQ (−graves turbios, +presencia en 3 kHz) y compresión, a −16 LUFS.
- **Efectos:** siguen los mismos tiempos. Se recortan en la banda de la voz y bajan solos cuando hablas (sidechain).
- **Mezcla final:** −14 LUFS, pico −1 dB.

## Cómo funciona (`neon.py`)

1. **Imagen base** → foto libre de derechos, imagen generada por IA o un dibujo hecho con `lib/`.
2. **Líneas** → XDoG (diferencia de gaussianas) + limpieza + un segundo trazo desplazado para el aire de boceto a mano.
3. **Orden de trazado** → cada línea crece desde el punto más cercano al foco (distancia geodésica), así el dibujo «se enciende» desde la cara.
4. **Foco** → el sujeto a nitidez completa; el resto al ~30 % y desenfocado; `rack` pasa el foco a otro sujeto.
5. **Brillo** → bloom en varias escalas + rampa de color tomada de la referencia (brasa → ámbar → oro → núcleo blanco).
6. **Cámara, brasas, parpadeo, grano, viñeta, subtítulos** → y salida H.264 con ffmpeg.

12,5 s de video tardan ≈ 1 min en CPU.

La foto de la demo es de la NASA (dominio público): Eileen Collins, primera mujer piloto (STS-63, 1995) y comandante (STS-93, 1999) de un transbordador.
