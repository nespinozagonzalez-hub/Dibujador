# GamiAula · YouTube 01 — "El día que 32 maestros cambiaron las notas"

Video documental armado por código a partir del arte de diseño (plastilina / maqueta noventera).
Un mismo guion (`guion.py`) genera el video horizontal, los shorts, los subtítulos, la descripción
de YouTube con capítulos y los dos PDF de trabajo.

## Archivos

| Ruta | Qué es |
|---|---|
| `guion.py` | Guion y dirección toma por toma (fuente única de verdad) |
| `tiempos.py` | Duraciones: real si hay voz grabada, estimada si no |
| `render.py` | Composición de capas, cámara, textos, grano y codificación |
| `audio.py` | Música (drone), ambientes, efectos y mezcla con la locución |
| `assets/arte/` | Fondos y recortes con alfa (extraídos de la carpeta de arte) |
| `docs/GamiAula_YT01_Guion_Locucion.pdf` | Guion para grabar la voz |
| `docs/GamiAula_YT01_Direccion_Edicion.pdf` | Dirección de edición con fotogramas |
| `tools/` | Preparación del arte y generación de PDF |

## Uso

```bash
pip install numpy pillow scipy           # ffmpeg y Chromium/Playwright ya instalados
python tools/preparar_arte.py           # solo la primera vez (desde assets/raw)
python render.py todo                   # video horizontal + 9 shorts en salida/
python render.py cuadro B07 0.5         # un fotograma de control
python render.py fichas && python tools/documentos.py   # regenera los PDF
```

## Con la locución grabada

1. Dejar `voz/B01.wav`, `voz/B02.wav`… (un archivo por bloque, como indica el guion de locución).
2. `python render.py todo`.

Los tiempos se ajustan solos a la voz real. Desaparecen la marca "previa" y los subtítulos quemados
del horizontal (van en `salida/GamiAula_YT01_subtitulos.srt`), y el audio queda a −14 LUFS.
Efectos o música reales: dejar `sfx/<nombre>.wav` (por ejemplo `sfx/mazo.wav`) y reemplazan al sintetizado.
