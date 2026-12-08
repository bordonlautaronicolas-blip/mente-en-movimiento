"""Metáforas de salud mental a lápiz (B/N). Ver estudio_lapiz/GUIA_DIBUJO_EDUCATIVO.md §4.
Uso: python metaforas.py -> estudio_lapiz/meta_*.png y estudio_lapiz/hoja_metaforas.png"""
import math, os, random
from shapely.geometry import Polygon
from PIL import Image
import lapiz as Lz
import trazo as T
from dibujos_salud import ovalo
from serie_salud import rostro_frente, hoja

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "estudio_lapiz")


def hojita(h, x, y, largo, ang, seed):
    """Hoja que flota: contorno en punta, nervio y un garabato chico encima (el pensamiento)."""
    a = math.radians(ang)
    ux, uy, vx, vy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    w = largo * 0.30
    # hoja lanceolada: base redondeada, punta aguda (no ovalada), con tallito
    prof = [(0, 0), (.12, .55), (.35, .95), (.62, .8), (.85, .38), (1.0, 0), (.85, -.36), (.62, -.78), (.35, -.92),
            (.12, -.52)]
    pts = [(x + ux * t * largo + vx * s * w, y + uy * t * largo + vy * s * w) for t, s in prof]
    h.sombra_gris([pts[6], pts[7], pts[8], pts[9]], lado=1, sep=1, seed=seed, cobertura=(0.8, 1.0), w=6)
    h.linea_mano(pts, "blando", closed=True, seed=seed + 1, w=1.9, partir=400)
    h.trazo([(x - ux * 22, y - uy * 22 + 3), (x, y), (x + ux * largo * 0.88, y + uy * largo * 0.88)], "hb", w=1.2,
            seed=seed + 2)
    # el pensamiento: un garabato chico apoyado SOBRE la hoja
    g = T.garabato_lazos(x + ux * largo * 0.48, y + uy * largo * 0.48 - w * 0.55, largo * 0.24, largo * 0.17,
                         vueltas=7, seed=seed + 3, cuerdas=False)[0]
    h.trazo(g, "blando", w=1.4, presion=0.95, seed=seed + 4)


def hojas_arroyo():
    h = Lz.Hoja(1000, 800, seed=81)
    orilla1 = [(-20, 250), (180, 220), (380, 280), (560, 360), (760, 380), (1020, 340)]
    orilla2 = [(-20, 520), (200, 480), (390, 530), (580, 610), (780, 640), (1020, 600)]
    h.sombra_gris(orilla1, lado=1, sep=3, seed=1, cobertura=(0.85, 1.0), w=12)
    h.linea_mano(orilla1, "blando", seed=2, w=2.4, partir=360)
    h.linea_mano(orilla2, "blando", seed=3, w=2.4, partir=360)
    rng = random.Random(4)
    for i in range(16):                      # corriente: rayitas paralelas a las orillas
        t = rng.uniform(0.05, 0.95)
        x = t * 1000
        y1 = 250 + (math.sin(t * 3.1) * 70 + t * 110)
        y = y1 + rng.uniform(60, 220)
        ln = rng.uniform(40, 90)
        h.trazo([(x, y), (x + ln * 0.5, y + ln * 0.08), (x + ln, y + ln * 0.1)], "hb", w=1.0, presion=0.6)
    for i, (x, y, L, a) in enumerate(((120, 370, 150, -14), (420, 440, 160, 16), (700, 515, 140, 6))):
        hojita(h, x, y, L, a, seed=10 + i * 10)
    # pasto en las orillas
    for i in range(10):
        x = rng.uniform(40, 960)
        y = 250 + math.sin(x / 1000 * 3.1) * 70 + x / 1000 * 110 - 30 + rng.uniform(-5, 5)
        h.trazo([(x, y + 14), (x + rng.uniform(-6, 6), y)], "blando", w=1.5, presion=0.8)
    return h


def nube(h, cx, cy, r, seed, oscura=False):
    pts = []
    rng = random.Random(seed)
    for k in range(9):
        a = math.pi + k / 8 * math.pi
        rr = r * (1 + 0.18 * math.sin(k * 2.1 + rng.uniform(0, 1)))
        pts.append((cx + rr * 1.5 * math.cos(a), cy + rr * 0.9 * math.sin(a)))
    pts += [(cx + r * 1.45, cy + r * 0.35), (cx - r * 1.45, cy + r * 0.35)]
    poly = Polygon(T._spline(pts, True, step=3)).buffer(0)
    if oscura:
        h.rayado(poly, ang=-40, sep=3.0, medio="blando", w=1.8, seed=seed + 1, nervioso=0.5, presion=0.95)
    h.linea_mano(pts, "blando", closed=True, seed=seed + 2, w=2.0, partir=300)
    return poly


def cielo_clima():
    h = Lz.Hoja(900, 900, seed=82)
    rostro_frente(h, 450, 480, 1.15, expresion="calma", pelo="ninguno", seed=5, hombros=True)
    # el clima adentro del cielo (la cabeza): dos nubes claras y una tormenta chica, todo dentro del cráneo
    nube(h, 372, 365, 26, seed=11)
    nube(h, 536, 345, 22, seed=12)
    nube(h, 455, 418, 30, seed=13, oscura=True)
    for i in range(5):                         # lluvia
        x = 428 + i * 14
        h.trazo([(x, 446), (x - 5, 468)], "hb", w=1.2, presion=0.8)
    h.trazo([(470, 444), (461, 466), (474, 465), (464, 490)], "blando", w=1.9, recto=True)   # rayo
    return h


def radio():
    h = Lz.Hoja(900, 800, seed=83)
    caja = [(220, 330), (680, 330), (690, 600), (210, 600)]
    h.sombra_gris([(680, 340), (690, 470), (686, 590)], lado=1, sep=2, seed=1, cobertura=(0.8, 1.0), w=12)
    h.linea_mano(caja, "linea", closed=True, seed=2, w=2.30, recto=True, partir=420, boceto=True)
    h.trazo([(236, 610), (236, 640)], "blando", w=2.2); h.trazo([(664, 610), (664, 640)], "blando", w=2.2)
    h.trazo([(560, 330), (640, 200)], "blando", w=1.9)                         # antena
    parl = Polygon(ovalo(355, 465, 95, 95, n=20, wob=0.0))
    h.sombreado(parl, nivel=2, ang=35, sep=7, medio="hb", w=1.0, seed=3, presion=0.7)
    h.linea_mano(ovalo(355, 465, 95, 95, n=18, seed=4), "blando", closed=True, seed=5, w=2.2)
    for cx in (560, 630):                                                     # perillas
        h.linea_mano(ovalo(cx, 420, 24, 24, n=12, seed=cx), "blando", closed=True, seed=cx + 1, w=2.0)
    h.trazo([(560, 420), (548, 402)], "blando", w=2.0)                         # volumen bajo
    h.trazo([(630, 420), (646, 404)], "blando", w=2.0)
    h.linea_mano([(520, 500), (670, 500), (670, 560), (520, 560)], "hb", closed=True, seed=7, w=1.4, recto=True)
    for i in range(7):
        x = 535 + i * 20
        h.trazo([(x, 510), (x, 550 - (i % 3) * 6)], "hb", w=1.1, presion=0.7)
    # lo que sale del parlante: garabatos que se escapan
    for k, (x, y, r) in enumerate(((150, 250, 55), (300, 170, 45), (90, 400, 40))):
        g = T.garabato_lazos(x, y, r, r * 0.75, vueltas=6, seed=20 + k, cuerdas=False)[0]
        h.trazo(g, "blando", w=1.5, presion=0.85)
    for i, (a0, r0) in enumerate(((200, 120), (215, 150), (230, 180))):         # ondas de sonido
        arc = [(355 + r0 * math.cos(math.radians(a)), 465 + r0 * math.sin(math.radians(a))) for a in range(a0, a0 + 60, 8)]
        h.trazo(arc, "hb", w=1.3, presion=0.75)
    return h


def brujula():
    h = Lz.Hoja(900, 900, seed=84)
    cx, cy, R = 450, 450, 230
    h.sombra_gris([(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(-40, 120, 10)],
                  lado=1, sep=3, seed=1, cobertura=(0.8, 1.0), w=14)
    h.linea_mano(ovalo(cx, cy, R, R, n=24, wob=0.006, seed=2), "linea", closed=True, seed=3, w=2.38, partir=520, boceto=True)
    h.linea_mano(ovalo(cx, cy, R - 26, R - 26, n=24, wob=0.006, seed=4), "hb", closed=True, seed=5, w=1.4, partir=600)
    for k in range(32):
        a = math.radians(k * 360 / 32 - 90)
        r1 = R - 26
        r0 = r1 - (22 if k % 8 == 0 else 13 if k % 4 == 0 else 7)
        h.trazo([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], "hb",
                w=1.6 if k % 8 == 0 else 1.1, presion=0.9)
    # aguja: rombo, mitad norte rellena de grafito denso (donde está la idea)
    norte = Polygon([(cx, cy - 165), (cx + 26, cy), (cx - 26, cy)])
    sur = [(cx, cy + 165), (cx + 26, cy), (cx - 26, cy)]
    h.rayado(norte, ang=-70, sep=2.4, medio="blando", w=2.2, seed=6, nervioso=0.3, presion=1.08)
    h.rayado(norte, ang=60, sep=4, medio="blando", w=1.8, seed=7, nervioso=0.4, presion=0.9)
    h.linea_mano([(cx, cy - 165), (cx + 26, cy), (cx, cy + 165), (cx - 26, cy)], "blando", closed=True, seed=8, w=2.2,
                 recto=True, partir=300)
    h.linea_mano(ovalo(cx, cy, 12, 12, n=10, seed=9), "blando", closed=True, seed=10, w=2.0)
    # N, como letra a mano
    h.trazo([(cx - 12, cy - 186), (cx - 12, cy - 214), (cx + 12, cy - 186), (cx + 12, cy - 214)], "blando", w=2.2, recto=True)
    return h


def main():
    hoja([("meta_hojas_arroyo", hojas_arroyo), ("meta_cielo_clima", cielo_clima), ("meta_radio", radio),
          ("meta_brujula", brujula)], "hoja_metaforas.png")


if __name__ == "__main__":
    main()
