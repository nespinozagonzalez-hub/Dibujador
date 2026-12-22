"""Pasa el catálogo de diseño a arte de montaje: extrae cada imagen, la agranda ×4 y le quita el fondo gris a los recortes.

Uso: python tools/preparar_arte.py catalogo.pdf [carpeta_zip]
Si existe la carpeta con los PNG originales, cada archivo con el mismo nombre reemplaza al del catálogo.
Modelos (en /tmp/mod): x4.onnx (Real-ESRGAN general x4v3) e isnet.onnx (rembg, isnet-general-use).
"""
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

ARTE, TMP, MOD = Path("/tmp/arte04"), Path("/tmp/cat"), Path("/tmp/mod")
FONDOS = {"01_reunion_fondo": 4, "04_cuarto_fondo": 19, "04_cuarto_apagado": 20, "05_bandeja_fondo": 21, "10_sala_desorden": 59, "10_sala_orden": 60, "13_pizarra": 68, "15_pies_a": 75, "15_pies_b": 76, "15_manos": 77,
          "18_ola_fondo": 84, "19_pasillo": 96, "23_muro": 113, "24_patio": 114, "26_biblioteca": 134, "27_estacionamiento": 136, "28_pasillo_noche": 138, "29_arranca_b": 145, "29_arranca_a": 146, "29_arranca_c": 147,
          "30_multitud": 149, "32_sala_vacia": 152, "34_ultima_foto": 154, "35_sala_hoy": 155}
ALFA = {"07_cuerda": 30, **{f"07_foto_{k + 1}": 32 + 2 * k for k in range(8)}, "18_ola_1": 85, "18_ola_2": 87, "18_ola_3": 89}
RECORTES = {"02_televisor": 14, "03_caras_a": 16, "06_nora_camara": 26, "08_negativo": 56, "09_camara": 57, "11_pregunta_a": 62, "12_profe_c": 65, "14_postura_c": 71, "16_cronometro": 78, "17_saludo_c": 81, "20_bandera_a": 100,
            "21_tarjeta_x": 104, "22_escolta_a": 109, "23_delator_b": 111, "25_alumna_a": 131, "31_silueta_a": 150, "33_diario": 153, "36_grita_b": 163,
            **{f"ref_nora_{n}": 165 + k for k, n in enumerate(("frente", "espaldas", "fotografia", "baja_camara", "ola"))},
            **{f"ref_profe_{n}": 170 + k for k, n in enumerate(("sentado", "escribe", "firme", "camina", "cronometro", "entrega", "apaga", "agotado"))},
            **{f"ref_alumna_{n}": 178 + k for k, n in enumerate(("sentada", "de_pie", "camina", "camina_b", "cartel", "escucha"))}, "ref_papa_escalera": 184, "ref_papa_sostiene": 185,
            **{f"ref_guardia_{n}": 186 + k for k, n in enumerate(("encorvado", "firme", "camina", "llora"))}, "ref_biblio_ordena": 190, "ref_biblio_habla": 191,
            **{f"curso_c{c + 1}_{n}": 192 + 6 * c + k for c in range(8) for k, n in enumerate(("suelto", "recto", "recto_ola", "saludo_ola", "espaldas", "espaldas_ola"))},
            # estas llegaron solo como miniatura: sirven para figuras chicas en cuadro
            "01_reunion_fila1": 11, "01_reunion_fila2": 12, "01_reunion_fila3": 13, "03_caras_b": 17, "03_caras_c": 18, "05_bandeja_papel": 22, "05_bandeja_manos_a": 23, "05_bandeja_manos_b": 24, "05_bandeja_manos_c": 25,
            "06_nora_bandeja": 27, "06_nora_boca": 28, "06_nora_cuelga": 29, "10_pupitre": 61, "11_pregunta_b": 63, "12_profe_a": 66, "12_profe_b": 67, "13_mano_tiza": 69, "13_borrador": 70, "14_postura_a": 72, "14_postura_b": 73, "14_postura_d": 74, "16_mano": 80,
            "17_saludo_a": 82, "17_saludo_b": 83, "18_ola_cabezas": 95, "19_pareja_1": 97, "19_pareja_2": 98, "19_pareja_3": 99, "20_emblema": 101, "20_bandera_b": 102, "20_bandera_c": 103, "21_tarjeta_frente": 105, "21_tarjeta_canto": 106, "21_tarjeta_reverso": 107, "21_mano": 108,
            "22_escolta_b": 110, "23_delator_a": 112, **{f"24_figura_{k + 1}": 115 + k for k in range(8)}, **{f"24_figura_ola_{k + 1}": 123 + k for k in range(8)}, "25_alumna_b": 132, "25_curso_espaldas": 133, "26_mesa": 135, "27_auto": 137,
            **{f"28_cartel_{k + 1}": 139 + k for k in range(6)}, "29_pedazos": 148, "31_silueta_b": 151, **{f"35_alumnos_{k + 1}": 156 + k for k in range(5)}, "35_alumna_a": 161, "35_alumna_b": 162, "36_grita_a": 164}
S = {}


def modelo(n):
    if n not in S:
        import onnxruntime as o
        op = o.SessionOptions()
        op.intra_op_num_threads = 1
        S[n] = o.InferenceSession(str(MOD / n), op, providers=["CPUExecutionProvider"])
    return S[n]


def agranda(im):
    y = modelo("x4.onnx").run(None, {"x": (im[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None]})[0][0]
    return (y.transpose(1, 2, 0)[..., ::-1].clip(0, 1) * 255).round().astype(np.uint8)


def mate(im):
    """Alfa: red de recorte, corregida con la distancia al gris del catálogo."""
    h, w = im.shape[:2]
    borde = np.concatenate([im[:3].reshape(-1, 3), im[:, :3].reshape(-1, 3), im[:, -3:].reshape(-1, 3)])
    gris = np.median(borde, 0)
    x = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32)
    x = x / max(1, x.max()) - .5
    s = modelo("isnet.onnx")
    red = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
    red = (red - red.min()) / (np.ptp(red) + 1e-6)
    red = cv2.resize(red, (w, h), interpolation=cv2.INTER_LINEAR)
    d = np.linalg.norm(im.astype(np.float32) - gris, axis=2)
    col = np.clip((d - 7) / 16, 0, 1)
    # el gris unido al borde es fondo; lo que está encerrado por la figura se conserva si la red lo confirma
    n, et = cv2.connectedComponents((col < .5).astype(np.uint8), connectivity=4)
    fuera = np.isin(et, np.unique(np.concatenate([et[0], et[:, 0], et[:, -1]]))) & (col < .5)
    a = np.where(fuera, np.where(red > .93, red, 0), np.maximum(col, red))
    a = np.where((red < .04) & (d < 40), 0, a)
    a = cv2.GaussianBlur(cv2.erode(a.astype(np.float32), np.ones((3, 3))), (0, 0), 1.1)
    # descontamina el borde del gris
    f = np.clip((im - gris * (1 - a[..., None])) / np.maximum(a[..., None], .35), 0, 255)
    im = np.where((a[..., None] < .98), f, im).astype(np.uint8)
    return np.dstack([im, (a * 255).astype(np.uint8)])


def recorta(q, m=6):
    ys, xs = np.where(q[..., 3] > 12)
    return q[max(0, ys.min() - m):ys.max() + m, max(0, xs.min() - m):xs.max() + m]


def uno(t):
    n, k, tipo, orig = t
    sal = ARTE / f"{n}.png"
    if orig:
        im = cv2.imread(orig, cv2.IMREAD_UNCHANGED)
        cv2.imwrite(str(sal), im)
        return n
    im = cv2.imread(str(TMP / f"x-{k:03d}.png"))
    y = agranda(im)
    if tipo == "fondo":
        y = cv2.resize(y, (2880, 1620), interpolation=cv2.INTER_AREA)
    elif tipo == "alfa":
        a = cv2.resize(cv2.imread(str(TMP / f"x-{k + 1:03d}.png"), 0), (y.shape[1], y.shape[0]), interpolation=cv2.INTER_CUBIC)
        y = recorta(np.dstack([y, a]))
    else:
        if im.shape[0] < 120:
            y = agranda(cv2.resize(y, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
        y = recorta(mate(y))
    cv2.imwrite(str(sal), y, [cv2.IMWRITE_PNG_COMPRESSION, 2])
    return n


if __name__ == "__main__":
    ARTE.mkdir(exist_ok=True)
    TMP.mkdir(exist_ok=True)
    if not (TMP / "x-000.png").exists():
        subprocess.run(["pdfimages", "-png", sys.argv[1], str(TMP / "x")], check=True)
    zipdir = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    orig = {p.stem: str(p) for p in zipdir.rglob("*.png")} if zipdir else {}
    ts = [(n, k, t, orig.get(n)) for t, d in (("fondo", FONDOS), ("alfa", ALFA), ("recorte", RECORTES)) for n, k in d.items() if orig.get(n) or not (ARTE / f"{n}.png").exists()]
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(4) as ex:
        print(len(list(ex.map(uno, ts))), "piezas")
