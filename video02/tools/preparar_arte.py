"""Prepara el arte del Video 2 a partir de las imágenes volcadas del PDF (assets/raw).

- Fondos: se recortan las bandas negras de maqueta, se amplían x2 (Lanczos + enfoque suave).
- Recortes "PNG con alfa": en el PDF vienen sobre un gris pizarra liso (34,39,45).
  Se quita por relleno desde los bordes (solo lo conectado al borde) y se recorta.
- Láminas con varios personajes se separan en piezas por componentes conectados.
Si diseño entrega los PNG originales, basta con dejarlos en assets/arte con el mismo nombre.

Uso: python tools/preparar_arte.py [--forzar]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "assets" / "raw"
OUT = RAIZ / "assets" / "arte"
GRIS = np.array([34, 39, 45], np.float32)

# fondo: (fuente, nombre, filas a conservar o None)
FONDOS = [
    ("img-000", "12_ojo_azul", None),
    ("img-001", "13_ojo_cafe", None),
    ("img-002", "01_sala_proyeccion", None),
    ("img-006", "04_camino_amanecer", None),
    ("img-008", "06_pueblo_arriba", None),
    ("img-009", "07_cocina_tv", None),
    ("img-011", "09_aula_cenital_vacia", (36, 487)),
    ("img-012", "09_aula_cenital_llena", (36, 487)),
    ("img-013", "10_aula_pizarron", None),
    ("img-014", "11_pizarron", (61, 309)),
    ("img-025", "20_patio", None),
    ("img-030", "25_calle_noche", None),
    ("img-032", "27_nino_camina_solo", (72, 337)),
    ("img-033", "28_estudio_tv", None),
    ("img-035", "30_caja_recuerdos", None),
]

# recorte simple: (fuente, nombre)
RECORTES = [
    ("img-003", "02_proyector"),
    ("img-004", "03_ana_adulta_perfil"),
    ("img-005", "03_ana_adulta_boca"),
    ("img-017", "14_collar_caja"),
    ("img-018", "14_collar_manos"),
    ("img-019", "14_collar_puesto"),
    ("img-020", "15_ana_mano_alzada"),
    ("img-021", "16_tomas_collar"),
    ("img-023", "18_dos_filas"),
    ("img-024", "19_reloj"),
    ("img-027", "22_pelea"),
    ("img-028", "23_collar_cambia"),
    ("img-031", "26_cartas_telefono"),
    ("img-007", "05_ninos_caminando"),
    ("img-036", "31_mano_collar"),
    # referencias de personajes
    ("img-037", "ref_ana_frente"), ("img-038", "ref_ana_perfil"), ("img-039", "ref_ana_espaldas"),
    ("img-040", "ref_ana_caminando"), ("img-041", "ref_ana_mano_alzada"), ("img-042", "ref_ana_collar"),
    ("img-043", "ref_ana_llorando"),
    ("img-044", "ref_tomas_frente"), ("img-045", "ref_tomas_perfil"), ("img-046", "ref_tomas_espaldas"),
    ("img-047", "ref_tomas_caminando"), ("img-048", "ref_tomas_collar"), ("img-049", "ref_tomas_punos"),
    ("img-050", "ref_tomas_erguido"),
    ("img-069", "ref_maestra_pie_espaldas"), ("img-070", "ref_maestra_sentada_espaldas"),
    ("img-071", "ref_maestra_contraluz"), ("img-072", "ref_maestra_manos_collar"), ("img-073", "ref_maestra_tiza"),
    ("img-074", "ref_ana_adulta_perfil"), ("img-075", "ref_ana_adulta_boca"), ("img-076", "ref_ana_adulta_hablando"),
    ("img-077", "ref_ana_adulta_collar"),
    ("img-078", "ref_tomas_adulto_sentado"), ("img-079", "ref_tomas_adulto_brazos"),
    ("img-080", "ref_tomas_adulto_hablando"),
]
# compañeros: tres filas (sentado, de pie, corriendo) por niño
for base, fuente0 in (("azul", 51), ("cafe", 60)):
    for k in range(3):
        for j, pose in enumerate(("sentado", "fila", "corre")):
            RECORTES.append((f"img-{fuente0 + 3 * k + j:03d}", f"ref_{base}{k + 1}_{pose}"))

# láminas que se separan: (fuente, [nombres de izquierda a derecha])
SEPARAR = [
    ("img-010", ["08_maestra_silla", "08_taza"]),
    ("img-022", ["17_bebedero", "17_vasos"]),
    ("img-029", ["24_ana_tapada", "24_tomas_erguido"]),
    ("img-034", ["29_ana_adulta_hablando", "29_tomas_adulto_brazos"]),
]


def alfa(im: Image.Image, tol=16.0):
    a = np.asarray(im.convert("RGB"), dtype=np.float32)
    d = np.linalg.norm(a - GRIS, axis=-1)
    cand = d < tol
    lab, _ = ndimage.label(cand)
    borde = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fondo = np.isin(lab, list(borde))
    # huecos interiores (entre rayos de carretes, entre piernas, dentro del collar): gris casi exacto
    estricto = d < 10
    lab2, k2 = ndimage.label(estricto & ~fondo)
    if k2:
        tam = ndimage.sum(np.ones_like(lab2), lab2, index=range(1, k2 + 1))
        grandes = np.where(tam > 120)[0] + 1
        hueco = ndimage.binary_dilation(np.isin(lab2, grandes) , iterations=1) & (d < tol)
        fondo |= hueco
    fondo = ndimage.binary_opening(fondo, iterations=1)
    # medio tono en el borde del recorte: alfa suave según distancia al gris
    suave = np.clip((d - tol * 0.5) / (tol * 1.2), 0, 1)
    al = np.where(fondo, 0.0, 1.0)
    borde_fig = ndimage.binary_dilation(fondo, iterations=2) & ~fondo
    al = np.where(borde_fig, np.minimum(al, suave), al)
    al = ndimage.gaussian_filter(al, 0.7)
    # despill: los píxeles de borde llevan gris pizarra mezclado; se compensan hacia la figura
    k = np.clip(al, 0.25, 1)[..., None]
    rgb = np.clip((a - GRIS * (1 - k)) / k, 0, 255)
    rgb = np.where(al[..., None] > 0.97, a, rgb)
    return np.dstack([rgb.astype(np.uint8), (al * 255).astype(np.uint8)])


def ampliar(im: Image.Image, f=2.0):
    im = im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=55, threshold=2))


def guardar_recorte(rgba: np.ndarray, ruta: Path, f=2.0):
    im = Image.fromarray(rgba, "RGBA")
    bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    im = im.crop(bb)
    ampliar(im, f).save(ruta)


def separar(rgba: np.ndarray, n: int):
    m = rgba[..., 3] > 40
    m2 = ndimage.binary_closing(m, iterations=3)
    lab, k = ndimage.label(m2)
    tam = ndimage.sum(np.ones_like(lab), lab, index=range(1, k + 1))
    orden = np.argsort(tam)[::-1][:n] + 1
    xs = [ndimage.center_of_mass(lab == o)[1] for o in orden]
    piezas = []
    for o in [orden[i] for i in np.argsort(xs)]:
        sel = ndimage.binary_dilation(lab == o, iterations=3)
        p = rgba.copy()
        p[..., 3] = np.where(sel, p[..., 3], 0)
        piezas.append(p)
    return piezas


# láminas que se cortan en vertical por una columna fija (fracción del ancho)
CORTES = [("img-026", 0.2725, ["21_fila_cafe_puerta", "21_azules_corren"])]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    forzar = "--forzar" in sys.argv
    hecho = lambda nom: (OUT / f"{nom}.png").exists() and not forzar
    for src, nom, filas in FONDOS:
        if hecho(nom):
            continue
        im = Image.open(RAW / f"{src}.jpg").convert("RGB")
        if filas:
            im = im.crop((0, filas[0], im.width, filas[1] + 1))
        ampliar(im).save(OUT / f"{nom}.png")
    for src, nom in RECORTES:
        if hecho(nom):
            continue
        guardar_recorte(alfa(Image.open(RAW / f"{src}.jpg")), OUT / f"{nom}.png")
    for src, noms in SEPARAR:
        if all(hecho(n) for n in noms):
            continue
        rgba = alfa(Image.open(RAW / f"{src}.jpg"))
        for p, nom in zip(separar(rgba, len(noms)), noms):
            guardar_recorte(p, OUT / f"{nom}.png")
    for src, x, noms in CORTES:
        if all(hecho(n) for n in noms):
            continue
        rgba = alfa(Image.open(RAW / f"{src}.jpg"))
        c = int(rgba.shape[1] * x)
        izq, der = rgba.copy(), rgba.copy()
        izq[:, c:, 3] = 0
        der[:, :c, 3] = 0
        for pz in (izq, der):  # fuera restos de la figura vecina que quedaron del otro lado del corte
            lab, k = ndimage.label(pz[..., 3] > 40)
            if k > 1:
                tam = ndimage.sum(np.ones_like(lab), lab, index=range(1, k + 1))
                chicos = np.where(tam < tam.max() * 0.08)[0] + 1
                pz[..., 3] = np.where(ndimage.binary_dilation(np.isin(lab, chicos), iterations=2), 0, pz[..., 3])
        guardar_recorte(izq, OUT / f"{noms[0]}.png")
        guardar_recorte(der, OUT / f"{noms[1]}.png")
    print("arte listo en", OUT)


if __name__ == "__main__":
    main()


def reloj_sin_manecillas():
    """Borra las manecillas horneadas del reloj (19) para animarlas por código."""
    im = Image.open(OUT / "19_reloj.png").convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    cx, cy = 0.502 * w, 0.496 * h
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(xx - cx, yy - cy)
    lum = a[..., :3].mean(-1)
    mask = (lum < 110) & (r < 0.292 * w)
    mask = ndimage.binary_dilation(mask, iterations=4)
    ok = (~mask).astype(np.float32)
    out = a.copy()
    for c in range(3):
        num = ndimage.gaussian_filter(a[..., c] * ok, 10)
        den = ndimage.gaussian_filter(ok, 10) + 1e-4
        relleno = num / den + np.random.default_rng(c).normal(0, 3.0, (h, w))
        out[..., c] = np.where(mask, relleno, a[..., c])
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA").save(OUT / "19_reloj_esfera.png")


if __name__ == "__main__":
    reloj_sin_manecillas()
