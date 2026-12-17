# GamiAula · YouTube 03 — "El oscuro origen de por qué estudias 8 horas al día"

**Estado:** video armado con el arte de diseño. Previa sin locución (subtítulos quemados, sin marca de agua) lista,
junto con el guion de locución, la dirección de edición, el SRT y la descripción.

## Archivos
- `guion.py`: fuente única. Contiene los 45 bloques (voz y capas), la pronunciación, la verificación y la descripción.
- `render.py`: compositor. Uso: `python3 render.py youtube`, `fichas` o `cuadro ID frac`.
- `audio.py`: síntesis de efectos y música. `tiempos.py` calcula los tiempos.
- `tools/preparar_arte.py`: convierte los PDF de diseño (`assets/raw/`) en los PNG de `assets/arte/`.
- `tools/documentos.py`: genera `docs/GamiAula_YT03_Guion_Locucion.pdf` y `docs/GamiAula_YT03_Direccion_Edicion.pdf`.
- `salida/` (no se versiona): MP4 maestro, `_liviano.mp4` (≤100 MB), SRT y descripción.

## Locución
Grabar cada bloque con voz como `voz/A02.wav`, `voz/A03.wav`… (WAV 48 kHz, mono) y volver a correr
`python3 render.py youtube`. Los tiempos se ajustan solos, se quitan los subtítulos quemados y el audio queda en −14 LUFS.

## Estructura
00 Hoy, 7:59 (Chile 2026) · I El expediente · II Prusia 1763 · III La derrota 1806 · IV Dos escuelas ·
V La exportación (Horace Mann, Chile) · VI Las 8 horas (giro) · VII Veredicto (cierre en espejo).
Cada documento termina con un sello: VERDAD / A MEDIAS / VERDAD / VERDAD / MITO.

## Arte que faltó en la entrega de diseño (resuelto con código)
Soldaditos de juguete, Napoleón y Jena, Fichte y el auditorio, el mapa de rutas, Santiago 1890 y las escuelas.
Varias fotos llegaron solo como miniaturas: el rey, el reglamento, el jinete, Humboldt, el barco, el liceo y otras.
Si llegan en alta resolución, se dejan con el mismo nombre en `assets/arte/` y se vuelve a renderizar.

## Por verificar antes de publicar
- La traducción de la cita del reglamento de 1763 («temor de Dios», «otras cosas útiles»).
- Las cifras de la OCDE (Education at a Glance 2023: Chile 8.297 h, OCDE 7.634 h obligatorias en primaria y secundaria baja).
- La fuente primaria del lema de Robert Owen (1817).
