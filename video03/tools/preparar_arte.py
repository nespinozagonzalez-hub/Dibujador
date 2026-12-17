"""Prepara el arte del Video 3 desde los dos PDF de diseño (assets/raw).

  · Catálogo visual: escenas completas (1672×941) y referencias pequeñas → fondos y «fotos».
  · Catálogo PNG: recortes con alfa real (imagen + smask separadas por pdfimages) → sprites.

Uso: python tools/preparar_arte.py   (antes: pdfimages -all visual.pdf raw/visual/v ; pdfimages -png png.pdf raw/png/p)
"""
from pathlib import Path

from PIL import Image, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "assets" / "raw"
ARTE = RAIZ / "assets" / "arte"

# escenas: nombre ← imagen del catálogo visual
FONDOS = {
    "06_archivo_cerrado": "v-000.jpg",
    "06_archivo_mano": "v-015.jpg",
    "07_expediente": "v-016.jpg",
    "01_aula_reloj": "v-001.jpg",
    "01_aula_vacia": "v-005.jpg",
    "01_aula_llena": "v-006.jpg",
    "04_cierre_martina": "v-011.jpg",
    "13_aula_1763_pie": "v-002.jpg",
    "13_aula_1763_sentados": "v-030.jpg",
    "13_aula_1763_pie_b": "v-031.jpg",
    "15_ninos_1763": "v-034.jpg",
    "32_fabrica_marcha": "v-004.jpg",
    "32_fabrica_torre": "v-045.jpg",
    "14_maestro": "v-032.jpg",
    "08_mano_sello": "v-017.jpg",
}

# referencias pequeñas: se usan como fotografías antiguas pegadas en el expediente
FOTOS = {
    "foto_rey": "v-028.jpg",
    "foto_reglamento": "v-029.jpg",
    "foto_ciudad_llamas": "v-037.jpg",
    "foto_jinete": "v-038.jpg",
    "foto_escuela_pueblo": "v-039.jpg",
    "foto_liceo": "v-040.jpg",
    "foto_nino_pueblo": "v-041.jpg",
    "foto_humboldt": "v-042.jpg",
    "foto_mapa": "v-043.jpg",
    "foto_barco": "v-044.jpg",
    "foto_maestro": "v-033.jpg",
    "foto_martina": "v-013.jpg",
    "foto_ninos_sentados_2026": "v-009.jpg",
}

# recortes con alfa: nombre ← índice de la imagen RGB en el catálogo PNG (la máscara es índice + 1)
RECORTES = {
    "05_martina_mira_reloj": 2,
    "05_martina_mira_camara": 4,
    "04_martina_medio": 6,
    "04_martina_pie": 8,
    "04_rizado_pie": 10,
    "04_lentes_pie": 12,
    "04_mochila_pie": 14,
    "04_flequillo_pie": 16,
    "ref_martina_espaldas": 18,
    "04_rizado_sentado": 20,
    "04_lentes_sentada": 22,
    "04_mochila_medio": 24,
    "15_nina_cofia": 26,
    "15_nino_centro": 28,
    "15_nina_vestido": 30,
    "02_timbre_cuerpo": 32,
    "02_timbre_badajo": 34,
    "16_campana_cuerpo": 36,
    "16_campana_cuerda": 38,
    "03_reloj_esfera": 40,
    "03_reloj_horario": 42,
    "03_reloj_minutero": 44,
    "03_reloj_segundero": 46,
    "09_sello_a_medias": 48,
    "09_sello_interrogacion": 50,
    "09_sello_mito": 52,
    "09_sello_verdad": 54,
}


def nitidez(im, r=1.4, p=60):
    return im.filter(ImageFilter.UnsharpMask(radius=r, percent=p, threshold=2))


def fondos():
    for nom, src in FONDOS.items():
        im = Image.open(RAW / "visual" / src).convert("RGB")
        ancho = 2560 if im.width >= 1000 else 2200
        s = ancho / im.width
        im = im.resize((ancho, int(im.height * s)), Image.LANCZOS)
        nitidez(im).save(ARTE / f"{nom}.png")


def fotos():
    for nom, src in FOTOS.items():
        Image.open(RAW / "visual" / src).convert("RGB").save(ARTE / f"{nom}.png")


def recortes():
    for nom, i in RECORTES.items():
        rgb = Image.open(RAW / "png" / f"p-{i:03d}.png").convert("RGB")
        m = Image.open(RAW / "png" / f"p-{i + 1:03d}.png").convert("L")
        im = rgb.copy()
        im.putalpha(m)
        if nom.startswith(("09_", "03_reloj_h", "03_reloj_m", "03_reloj_s")):
            pass  # sellos y manecillas ya vienen grandes y limpios
        else:
            im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
            a = im.getchannel("A")
            im = nitidez(im.convert("RGB"), 1.2, 50).convert("RGBA")
            im.putalpha(a)
        bb = im.getchannel("A").getbbox()
        if bb and not nom.startswith("03_reloj"):  # las manecillas conservan el lienzo (el eje es el centro)
            im = im.crop(bb)
        im.save(ARTE / f"{nom}.png")


if __name__ == "__main__":
    ARTE.mkdir(parents=True, exist_ok=True)
    fondos()
    fotos()
    recortes()
    print(len(list(ARTE.glob("*.png"))), "piezas en", ARTE)
