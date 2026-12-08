"""Mediciones de la auditoría del motor (Issue #4). Solo usa engine/legacy; no lo modifica.

Uso:  python tools/auditoria_medicion.py            -> imprime las mediciones
      python tools/auditoria_medicion.py --render   -> además guarda docs/auditoria/base_16x9.jpg
"""
import os
import sys
import tempfile
import time

import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "engine", "legacy"))

import lapiz as Lz  # noqa: E402
from serie_salud import cerebro_hilo, rostro_frente  # noqa: E402


def cronometrar(fn):
    t = time.perf_counter()
    r = fn()
    return r, time.perf_counter() - t


def a_array(h):
    with tempfile.TemporaryDirectory() as tmp:
        p = h.guardar(os.path.join(tmp, "x.png"))
        return np.asarray(Image.open(p).convert("RGB"), np.int16)


def escena_16x9(extra=False, seed=3):
    """Lo máximo que permite la API actual en 16:9: rostro + metáfora del hilo, a coordenadas absolutas."""
    h = Lz.Hoja(1920, 1080, seed=seed)
    if extra:  # un trazo agregado ANTES del resto, lejos de todo
        h.trazo([(40, 1040), (120, 1030)], "hb")
    rostro_frente(h, 1380, 470, 1.0, "preocupacion", "corto", seed=2)
    cerebro_hilo(h, seed=7)
    return h


def main():
    print("== Tiempos (1920x1080, ss=2)")
    h, t_hoja = cronometrar(lambda: Lz.Hoja(1920, 1080, seed=1))
    print(f"Hoja vacía: {t_hoja:.2f} s · memoria del lienzo: {h.img.nbytes / 2**20:.0f} MB "
          f"(+ 2 relieves {(h.h_fino.nbytes + h.h_grueso.nbytes) / 2**20:.0f} MB)")
    h, t_esc = cronometrar(escena_16x9)
    print(f"Escena 16:9 (rostro + cerebro_hilo): {t_esc:.2f} s por cuadro")

    print("== Determinismo")
    a, b = a_array(escena_16x9()), a_array(escena_16x9())
    print(f"Misma semilla, dos corridas: diferencia máxima = {int(np.abs(a - b).max())}")

    print("== Sensibilidad al orden (relevante para animación)")
    c = a_array(escena_16x9(extra=True))
    d = np.abs(a - c).max(axis=2)
    d[980:, :200] = 0   # se descarta la zona del trazo agregado
    print(f"Píxeles que cambian fuera del trazo agregado: {100 * (d > 8).mean():.2f} % "
          f"(los trazos sin seed= toman su azar de la secuencia de la Hoja)")

    print("== Efecto secundario de guardar()")
    h = escena_16x9()
    with tempfile.TemporaryDirectory() as tmp:
        p1 = np.asarray(Image.open(h.guardar(os.path.join(tmp, "1.png"))), np.int16)
        p2 = np.asarray(Image.open(h.guardar(os.path.join(tmp, "2.png"))), np.int16)
    print(f"Guardar dos veces la misma Hoja: diferencia media = {np.abs(p1 - p2).mean():.3f} "
          f"(con acabado 'lapiz', cada guardar() vuelve a esfumar)")

    if "--render" in sys.argv:
        out = os.path.join(RAIZ, "docs", "auditoria")
        os.makedirs(out, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            p = escena_16x9().guardar(os.path.join(tmp, "base.png"))
            Image.open(p).convert("RGB").save(os.path.join(out, "base_16x9.jpg"), quality=88)
        print("render:", os.path.join(out, "base_16x9.jpg"))


if __name__ == "__main__":
    main()
