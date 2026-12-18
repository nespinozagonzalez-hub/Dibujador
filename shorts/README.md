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

## Cómo funciona (`neon.py`)

1. **Imagen base** → foto libre de derechos, imagen generada por IA o un dibujo hecho con `lib/`.
2. **Líneas** → XDoG (diferencia de gaussianas) + limpieza + un segundo trazo desplazado para el aire de boceto a mano.
3. **Orden de trazado** → cada línea crece desde el punto más cercano al foco (distancia geodésica), así el dibujo «se enciende» desde la cara.
4. **Foco** → el sujeto a nitidez completa; el resto al ~30 % y desenfocado; `rack` pasa el foco a otro sujeto.
5. **Brillo** → bloom en varias escalas + rampa de color tomada de la referencia (brasa → ámbar → oro → núcleo blanco).
6. **Cámara, brasas, parpadeo, grano, viñeta, subtítulos** → y salida H.264 con ffmpeg.

12,5 s de video tardan ≈ 1 min en CPU.

La foto de la demo es de la NASA (dominio público): Eileen Collins, primera mujer piloto (STS-63, 1995) y comandante (STS-93, 1999) de un transbordador.
