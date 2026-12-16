"""Extrae el arte del PDF ya volcado en assets/raw y lo deja con nombres de pieza.

Los fondos se copian como PNG. Los recortes "con alfa" vienen en el PDF con el
damero horneado: aquí se elimina por relleno desde los bordes (solo el damero
conectado al borde, para no comer zonas oscuras interiores).
Si el equipo de diseño entrega los PNG originales, basta con dejarlos en
assets/arte con el mismo nombre: el render los usa tal cual.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

RAW = Path(__file__).resolve().parent.parent / "assets" / "raw"
OUT = Path(__file__).resolve().parent.parent / "assets" / "arte"

FONDOS = {
    "img-004": "04_escuela_noche",
    "img-008": "07_sala_metas100",
    "img-010": "09_pasillo",
    "img-016": "15_tribunal",
    "img-018": "17_nino_banca",
    "img-020": "19_pizarron_meta",
    "img-003": "03_textura_titulo",
}
RECORTES = {
    "img-002": "02_hoja_lapiz",
    "img-005": "05_tablero_barras",
    "img-006": "06_marta_hablando",
    "img-007": "06_marta_pensando",
    "img-009": "08_borrador_papel",
    "img-011": "10_javier_luz_baja",
    "img-012": "11_javier_espaldas",
    "img-013": "12_carpeta",
    "img-014": "13_periodico",
    "img-015": "14_foto_fallecida",
    "img-017": "16_monitor_tachados",
    "img-019": "18_mano_examen",
    "img-021": "20_mano_borrador",
    "img-027": "ref_marta_expediente",
    "img-030": "ref_javier_tension",
    "img-034": "ref_nino_perfil",
    "img-037": "ref_nino_mirada_baja",
    "img-040": "ref_director_manos_atras",
    "img-042": "ref_director_observando",
}
CHECKER = np.array([[40, 43, 50], [33, 36, 43]], dtype=np.float32)


def quitar_damero(im: Image.Image, tol: float = 13.0) -> Image.Image:
    a = np.asarray(im.convert("RGB"), dtype=np.float32)
    d = np.min(np.linalg.norm(a[:, :, None, :] - CHECKER[None, None], axis=-1), axis=-1)
    # el damero es casi neutro (azul grisáceo): exigir baja saturación
    sat = a.max(-1) - a.min(-1)
    cand = (d < tol) & (sat < 22)
    lab, _ = ndimage.label(cand)
    borde = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fondo = np.isin(lab, list(borde))
    fondo = ndimage.binary_opening(fondo, iterations=1)
    fondo = ndimage.binary_dilation(fondo, iterations=1)
    alpha = (~fondo).astype(np.uint8) * 255
    alpha = np.asarray(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.9)))
    rgba = np.dstack([a.astype(np.uint8), alpha])
    out = Image.fromarray(rgba, "RGBA")
    return out.crop(out.getbbox())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for src, name in FONDOS.items():
        dst = OUT / f"{name}.png"
        if dst.exists() and "--forzar" not in sys.argv:
            continue
        Image.open(RAW / f"{src}.jpg").convert("RGB").save(dst)
    for src, name in RECORTES.items():
        dst = OUT / f"{name}.png"
        if dst.exists() and "--forzar" not in sys.argv:
            continue
        quitar_damero(Image.open(RAW / f"{src}.jpg")).save(dst)
    print("arte listo en", OUT)


if __name__ == "__main__":
    main()


def textura_negra(ruta, w=1920, h=1080, semilla=11):
    """Textura oscura de plastilina/papel para fondos de apertura, título y mesa."""
    g = np.random.default_rng(semilla)
    acc = np.zeros((h, w), np.float32)
    for escala, peso in ((8, 1.0), (24, 0.8), (80, 0.6), (240, 0.4)):
        n = g.normal(0, 1, (max(2, h // escala), max(2, w // escala))).astype(np.float32)
        acc += peso * np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))
    acc = (acc - acc.mean()) / acc.std()
    base = np.array([15, 17, 22], np.float32)
    img = base[None, None] + acc[..., None] * np.array([3.2, 3.4, 4.0], np.float32)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ruta)


if __name__ == "__main__":
    textura_negra(OUT / "01_textura_negra.png")
