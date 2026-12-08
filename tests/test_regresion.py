"""Regresión del motor importado: con semilla fija, cada pieza tiene que dar la misma imagen que su referencia.

Uso:
    python -m unittest tests.test_regresion -v
    python tests/test_regresion.py --regenerar   # solo si un cambio de píxeles es intencional y está revisado
"""
import hashlib
import os
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEGACY = os.path.join(RAIZ, "engine", "legacy")
REFS = os.path.join(RAIZ, "tests", "referencias")
sys.path.insert(0, LEGACY)

import lapiz as Lz  # noqa: E402
from serie_salud import cerebro_lateral, cerebro_hilo, rostro_frente  # noqa: E402


# Mismos parámetros que serie_salud.main(), para que las referencias coincidan con las hojas del estudio.
def pieza_cerebro_lateral():
    h = Lz.Hoja(900, 760, seed=11)
    cerebro_lateral(h, 90, 110, 1.25, seed=3)
    return h


def pieza_cerebro_hilo():
    h = Lz.Hoja(1100, 900, seed=13)
    cerebro_hilo(h, seed=7)
    return h


def pieza_rostro_preocupacion():
    h = Lz.Hoja(900, 900, seed=42)
    rostro_frente(h, 450, 430, 1.0, "preocupacion", "rodete", seed=2)
    return h


PIEZAS = {
    "cerebro_lateral": pieza_cerebro_lateral,
    "cerebro_hilo": pieza_cerebro_hilo,
    "rostro_preocupacion": pieza_rostro_preocupacion,
}

# Tolerancia para diferencias de punto flotante entre máquinas; un cambio real de dibujo la supera de lejos.
MEDIA_MAX = 0.25      # diferencia media por canal (0–255)
P999_MAX = 3          # percentil 99,9 de la diferencia


def renderizar(nombre, carpeta):
    ruta = os.path.join(carpeta, f"{nombre}.png")
    PIEZAS[nombre]().guardar(ruta)
    return ruta


class TestManifiesto(unittest.TestCase):
    def test_originales_sin_modificar(self):
        with open(os.path.join(LEGACY, "MANIFEST.sha256"), encoding="utf-8") as f:
            for linea in f:
                esperado, nombre = linea.split()
                with open(os.path.join(LEGACY, nombre), "rb") as g:
                    self.assertEqual(hashlib.sha256(g.read()).hexdigest(), esperado, nombre)


class TestRegresion(unittest.TestCase):
    def _comparar(self, nombre):
        ref = os.path.join(REFS, f"{nombre}.png")
        self.assertTrue(os.path.exists(ref), f"falta la referencia {ref}")
        with tempfile.TemporaryDirectory() as tmp:
            a = np.asarray(Image.open(renderizar(nombre, tmp)).convert("RGB"), np.int16)
        b = np.asarray(Image.open(ref).convert("RGB"), np.int16)
        self.assertEqual(a.shape, b.shape)
        d = np.abs(a - b)
        self.assertLessEqual(d.mean(), MEDIA_MAX, f"{nombre}: media {d.mean():.3f}")
        self.assertLessEqual(np.percentile(d, 99.9), P999_MAX, f"{nombre}: p99.9 {np.percentile(d, 99.9)}")

    def test_cerebro_lateral(self):
        self._comparar("cerebro_lateral")

    def test_cerebro_hilo(self):
        self._comparar("cerebro_hilo")

    def test_rostro_preocupacion(self):
        self._comparar("rostro_preocupacion")


if __name__ == "__main__":
    if "--regenerar" in sys.argv:
        os.makedirs(REFS, exist_ok=True)
        for n in PIEZAS:
            print(renderizar(n, REFS))
    else:
        unittest.main()
