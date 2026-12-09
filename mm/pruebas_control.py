"""Pruebas de no regresión de la ronda de control (método de ChatGPT, canal #7).

- los archivos copiados del motor, las láminas, el YAML y las plantillas siguen idénticos (MANIFEST.sha256);
- calco_v2.py y calco_v3.py siguen como se publicaron en la PR #23 (v4 es una copia aparte);
- el perro canónico (SVG) sale IGUAL por la vía de calco.py, calco_v3.py y calco_v4.py, y coincide con la pieza publicada;
- calco_v3 es determinista (misma semilla → mismos píxeles), y calco_v4 con organico + tenues (variante D) también;
- la guardia de uniones de calco_v4 (prueba sintética): un hueco que en la lámina es papel no se cierra; uno que es
  tinta sí.

Aprobar estas pruebas NO es una aprobación estética: solo dice que no se rompió lo que ya estaba.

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

    def test_v4d_determinista(self):
        import calco_v4 as C4
        self.assertFalse(C4.P["organico"] or C4.P["tenues"], "B (por defecto) no debe usar las variantes C/D")
        ref, caja, *resto = C4.CELDAS["rumiacion_pelicula"]
        antes = dict(C4.P)
        try:
            C4.P.update(organico=True, tenues=True)
            a = C4.calcar(ref, caja, ancho=300, seed=7).h.img.copy()
            b = C4.calcar(ref, caja, ancho=300, seed=7).h.img.copy()
        finally:
            C4.P.clear(); C4.P.update(antes)
        self.assertTrue(np.array_equal(a, b))

    def test_guardia_uniones(self):
        import calco_v4 as C4
        def caso(gap_es_tinta):
            horiz = [(float(x), 20.0) for x in range(10, 41)]          # termina a 5 px de la vertical
            vert = [(45.0, float(y)) for y in range(5, 36)]
            guia = np.zeros((50, 60), bool)
            guia[20, 10:41] = True
            guia[5:36, 45] = True
            if gap_es_tinta:
                guia[20, 41:45] = True
            st = {}
            flags = C4.conectar([horiz, vert], 8.0, guia=guia, stats=st)
            return horiz, flags, st
        h, flags, st = caso(False)
        self.assertEqual((st["extendidos"], st["rechazados"]), (0, 1))
        self.assertEqual(h[-1], (40.0, 20.0), "no debe cerrar un hueco que en la lámina es papel")
        self.assertFalse(flags[0][1], "la punta queda libre")
        h, flags, st = caso(True)
        self.assertEqual((st["extendidos"], st["rechazados"]), (1, 0))
        self.assertEqual(h[-1], (45.0, 20.0), "debe cerrar un hueco que en la lámina es tinta")
        self.assertTrue(flags[0][1])


if __name__ == "__main__":
    unittest.main()
