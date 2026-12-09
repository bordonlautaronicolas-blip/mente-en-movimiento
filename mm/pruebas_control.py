"""Pruebas de no regresión de la ronda de control (método de ChatGPT, canal #7).

- los archivos copiados del motor, las láminas, el YAML y las plantillas siguen idénticos (MANIFEST.sha256);
- calco_v2.py y calco_v3.py siguen como se publicaron en la PR #23 (v4 es una copia aparte);
- el perro canónico (SVG) sale IGUAL por la vía de calco.py, calco_v3.py y calco_v4.py, y coincide con la pieza publicada;
- calco_v3 es determinista (misma semilla → mismos píxeles).

Uso: python -m unittest pruebas_control -v      (≈ 1–2 min)
"""
import hashlib, os, sys, tempfile, unittest
import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
SHA_CALCO_V3 = "13d3551259fa6e0f28371a5a5e4a4bf8216e9dbd700257f7670ee4cbb47a6b35"
SHA_CALCO_V2 = "4bb44c70f42d1ab590b4fb4341881f07f8d7b54be8d2b6012b8bbaab84dc7095"


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def render_perro(modulo, carpeta):
    modulo.SALIDA = carpeta
    argv = sys.argv
    sys.argv = ["x", "depresion_perro_gigante"]
    try:
        modulo.main()
    finally:
        sys.argv = argv
    return np.asarray(Image.open(os.path.join(carpeta, "depresion_perro_gigante.png")).convert("RGB")).astype(np.int16)


class Control(unittest.TestCase):
    def test_manifiesto(self):
        with open(os.path.join(AQUI, "MANIFEST.sha256"), encoding="utf-8") as f:
            lineas = f.read().splitlines()
        for linea in lineas:
            h, ruta = linea.split(maxsplit=1)
            ruta = ruta.strip().lstrip("*")
            with self.subTest(ruta=ruta):
                self.assertEqual(sha(os.path.join(AQUI, ruta)), h)

    def test_calco_v2_intacto(self):
        self.assertEqual(sha(os.path.join(AQUI, "calco_v2.py")), SHA_CALCO_V2)

    def test_calco_v3_intacto(self):
        self.assertEqual(sha(os.path.join(AQUI, "calco_v3.py")), SHA_CALCO_V3)

    def test_perro_no_regresion(self):
        import calco, calco_v3, calco_v4
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b, tempfile.TemporaryDirectory() as c:
            p1, p3, p4 = render_perro(calco, a), render_perro(calco_v3, b), render_perro(calco_v4, c)
        for nom, p in (("v3", p3), ("v4", p4)):
            self.assertEqual(p1.shape, p.shape)
            self.assertEqual(int(np.abs(p1 - p).max()), 0, f"{nom} cambió el perro")
        pub = np.asarray(Image.open(os.path.join(AQUI, "revision", "piezas", "depresion_perro_gigante.jpg")).convert("RGB"))
        self.assertEqual(pub.shape, p1.shape)
        self.assertLess(float(np.abs(pub.astype(np.int16) - p1).mean()), 2.0, "difiere de la pieza publicada (JPG q90)")

    def test_v3_determinista(self):
        import calco_v3 as C3
        ref, caja, *resto = C3.CELDAS["autocritica_corrector"]
        a = C3.calcar(ref, caja, ancho=300, seed=7).h.img.copy()
        b = C3.calcar(ref, caja, ancho=300, seed=7).h.img.copy()
        self.assertTrue(np.array_equal(a, b))


if __name__ == "__main__":
    unittest.main()
