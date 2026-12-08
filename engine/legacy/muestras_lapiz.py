"""Hoja de muestras de los medios de lapiz.py. Uso: python muestras_lapiz.py -> estudio_lapiz/muestras.png"""
import os, math, random
from shapely.geometry import Polygon
import lapiz as Lz
import trazo as T

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "estudio_lapiz")
os.makedirs(OUT, exist_ok=True)
h = Lz.Hoja(1400, 900, seed=3)
for row, medio in enumerate(["hb", "blando", "crayon", "gris", "tinta"]):
    y = 70 + row * 165
    for k, p in enumerate((0.45, 0.7, 1.0)):
        h.trazo([(40, y + k * 30), (180, y + k * 30 - 12), (330, y + k * 30 + 8)], medio, presion=p, seed=row * 10 + k)
    pts = T.garabato_meandro(470, y + 35, 90, 55, seed=row, vueltas=5)[0]
    h.trazo(pts, medio, presion=0.9, seed=row)
    poly = Polygon([(620, y - 20), (820, y - 20), (820, y + 90), (620, y + 90)])
    h.rayado(poly, ang=-50, sep=7 if medio != "gris" else 14, medio=medio, seed=row, nervioso=0.3)
    # círculo dibujado a mano
    circ = [(1000 + 60 * math.cos(t / 14 * 6.283), y + 35 + 55 * math.sin(t / 14 * 6.283)) for t in range(14)]
    h.linea_mano(circ, medio, closed=True, seed=row)
    h.trazo([(1150, y + 70), (1220, y - 10), (1300, y + 60), (1360, y)], medio, presion=1.0, seed=row + 50)
print(h.guardar(os.path.join(OUT, "muestras.png")))
