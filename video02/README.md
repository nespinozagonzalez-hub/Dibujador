# GamiAula · YouTube 02 — "La maestra que dividió a su clase por el color de ojos"

Video documental armado por código a partir del arte de diseño (`docs/` + `assets/raw/`).
Estructura en flashback: un reencuentro en 1984 (Ana y Tomás, personajes ficticios) mira la película
de 1968 y la discute. Un mismo guion (`guion.py`) genera el video horizontal, los subtítulos,
la descripción de YouTube con capítulos y los dos PDF de trabajo. Solo video principal (sin shorts).

## Archivos

| Ruta | Qué es |
|---|---|
| `guion.py` | Guion, ganchos y dirección toma por toma (fuente única de verdad) |
| `tiempos.py` | Duraciones: real si hay voz grabada, estimada si no |
| `render.py` | Capas, cámara, proyector, reloj, cuenta regresiva, gradación por época, grano |
| `audio.py` | Música (drone), ambientes, efectos sintetizados y mezcla con la locución |
| `assets/raw/` | Imágenes extraídas del PDF "Arte para Edición" |
| `assets/arte/` | Fondos limpios y recortes con alfa (`tools/preparar_arte.py`) |
| `docs/GamiAula_YT02_Guion_Locucion.pdf` | Guion para grabar la voz (Narrador, Ana, Tomás) |
| `docs/GamiAula_YT02_Direccion_Edicion.pdf` | Estructura narrativa, ganchos y dirección con fotogramas |

## Uso

```bash
pip install numpy pillow scipy           # ffmpeg y Chromium/Playwright ya instalados
python tools/preparar_arte.py           # solo la primera vez (desde assets/raw)
python render.py youtube                # video horizontal en salida/ + copia _liviano.mp4 (≤100 MB)
python render.py cuadro E05 0.5         # un fotograma de control
python render.py fichas && python tools/documentos.py   # regenera los PDF
```

## Con la locución grabada

1. Dejar `voz/A02.wav`, `voz/A03.wav`… (un archivo por bloque, como indica el guion de locución).
2. `python render.py youtube`.

Los tiempos se ajustan solos a la voz real. Desaparecen los subtítulos quemados
(van en `salida/GamiAula_YT02_subtitulos.srt`) y el audio queda a −14 LUFS.
Efectos reales: dejar `sfx/<nombre>.wav` (por ejemplo `sfx/proyector.wav`) y reemplazan al sintetizado.

## Pendiente de verificar (no se afirma en el guion)
- Qué negocio tenía la familia y de quién era exactamente.
- Resultados de las tarjetas de fonética.
- Si los padres fueron informados o dieron permiso.
- Qué pasó con los collares al final.
