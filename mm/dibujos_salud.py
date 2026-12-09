"""Dibujos a lápiz y crayón (blanco y negro) del universo de la salud mental, con lapiz.py.
Uso: python dibujos_salud.py -> estudio_lapiz/<nombre>.png y estudio_lapiz/hoja_salud.png"""
import math, os, random
from shapely.geometry import Polygon, Point, LineString
from PIL import Image
import lapiz as Lz
import trazo as T

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "estudio_lapiz")
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- utilidades
def lineas_de_flujo(poly, sep=14.0, paso=2.0, largo=(25, 140), escala=38.0, seed=0, giro=1.0):
    """Líneas de flujo con separación pareja (Jobard & Lefer) dentro de un polígono: sirven para los pliegues del
    cerebro (circunvoluciones). El campo de ángulos es un ruido suave que se enrosca."""
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(6)]
    def ang(x, y):
        return giro * (math.sin(x / escala + ph[0]) * 1.6 + math.sin(y / (escala * 0.8) + ph[1]) * 1.6 +
                       math.sin((x + y) / (escala * 1.7) + ph[2]) * 1.2 + math.sin((x - y) / (escala * 0.6) + ph[3]) * 0.8)
    cell = sep / 2
    grid = {}
    def ok(x, y, d):
        gx, gy = int(x / cell), int(y / cell)
        for i in range(gx - 2, gx + 3):
            for j in range(gy - 2, gy + 3):
                for (px, py) in grid.get((i, j), ()):
                    if (px - x) ** 2 + (py - y) ** 2 < d * d:
                        return False
        return True
    def add(pts):
        for (x, y) in pts:
            grid.setdefault((int(x / cell), int(y / cell)), []).append((x, y))
    inner = poly.buffer(-sep * 0.6)
    minx, miny, maxx, maxy = inner.bounds
    lines = []
    for _ in range(4000):
        x, y = rng.uniform(minx, maxx), rng.uniform(miny, maxy)
        if not inner.contains(Point(x, y)) or not ok(x, y, sep):
            continue
        pts = [(x, y)]
        for direction in (1, -1):
            cx, cy = x, y
            seg = []
            for _ in range(int(largo[1] / paso)):
                a = ang(cx, cy)
                cx += direction * math.cos(a) * paso
                cy += direction * math.sin(a) * paso
                if not inner.contains(Point(cx, cy)) or not ok(cx, cy, sep * 0.5):
                    break
                seg.append((cx, cy))
            pts = (seg[::-1] + pts) if direction == -1 else (pts + seg)
        L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        if L >= largo[0]:
            add(pts)
            lines.append(pts[::3])
    return lines


def ovalo(cx, cy, rx, ry, n=16, rot=0.0, wob=0.02, seed=0):
    rng = random.Random(seed)
    r = math.radians(rot)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + rng.uniform(-wob, wob)
        x, y = rx * k * math.cos(a), ry * k * math.sin(a)
        out.append((cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)))
    return out


# ---------------------------------------------------------------- 1 cerebro
def cerebro():
    h = Lz.Hoja(900, 760, seed=11)
    ox, oy, k = 90, 110, 1.25
    P = lambda pts: [(ox + x * k, oy + y * k) for x, y in pts]
    contorno = P([(110, 290), (96, 232), (116, 166), (170, 116), (250, 86), (340, 80), (420, 96), (486, 132),
                  (520, 186), (526, 242), (506, 286), (470, 312), (420, 320), (360, 324), (300, 332), (240, 328),
                  (206, 310), (186, 286), (164, 296), (138, 302)])
    cere = Polygon(contorno).buffer(0)
    # sombra gris por dentro, abajo (antes que la línea)
    h.sombra_gris(P([(150, 300), (240, 318), (330, 322), (430, 312), (500, 284)]), lado=-1, sep=2, seed=1,
                  cobertura=(0.75, 0.95), w=11)
    h.sombra_gris(P([(500, 280), (518, 220), (500, 160)]), lado=-1, sep=2, seed=2, cobertura=(0.6, 0.9), w=9)
    # cerebelo: elipse con arcos paralelos, debajo del lóbulo occipital
    # tronco: nace debajo del lóbulo temporal y queda detrás del cerebelo
    h.trazo(P([(352, 326), (360, 372), (372, 420), (378, 446)]), "blando", seed=6)
    h.trazo(P([(392, 330), (398, 376), (406, 420), (410, 444)]), "blando", seed=7)
    # cerebelo: medio óvalo que asoma bajo el occipital, con folias en arco (no rayas rectas)
    ccx, ccy, crx, cry = 448, 322, 70, 42
    cb = P([(ccx + crx * math.cos(a), ccy + cry * math.sin(a)) for a in
            [math.radians(d) for d in range(-10, 200, 15)]])
    h.linea_mano(cb, "blando", seed=5, w=2.2, partir=400)
    for i in range(1, 6):
        rr = 1 - i * 0.16
        arc = P([(ccx + 4 + crx * rr * math.cos(a), ccy - 4 + cry * rr * math.sin(a)) for a in
                 [math.radians(d) for d in range(10 + i * 4, 172 - i * 4, 12)]])
        h.trazo(arc, "hb", w=1.1, presion=0.8)
    # circunvoluciones: líneas de flujo
    sylvio = P([(206, 300), (262, 262), (330, 238), (392, 226)])
    central = P([(338, 84), (326, 130), (330, 170), (312, 214), (318, 240)])
    for ln in lineas_de_flujo(cere.buffer(-4), sep=17, escala=26, seed=8, largo=(22, 120)):
        h.trazo(ln, "hb", w=1.25, presion=0.85)
    h.linea_mano(sylvio, "blando", seed=9, w=2.2)
    h.linea_mano(central, "blando", seed=10, w=2.0)
    # contorno al final, con mano
    h.linea_mano(contorno, "blando", closed=True, seed=12, w=2.4, partir=300)
    return h


# ---------------------------------------------------------------- 2 perfil pensativo con cerebro insinuado
def perfil():
    h = Lz.Hoja(900, 900, seed=21)
    cabeza = [(250, 840), (246, 720), (222, 600), (214, 470), (250, 340), (340, 250), (460, 232), (560, 268),
              (620, 340), (636, 420), (690, 488), (650, 504), (662, 540), (646, 556), (656, 588), (628, 620),
              (582, 628), (566, 700), (572, 840)]
    # cerebro insinuado en gris dentro del cráneo
    cr = Polygon(ovalo(420, 400, 170, 120, rot=-6, seed=2))
    for ln in lineas_de_flujo(cr, sep=20, escala=24, seed=3, largo=(20, 90)):
        h.trazo(ln, "gris", w=3.2, presion=0.8)
    h.sombra_gris([(236, 760), (226, 620), (228, 480), (262, 360)], lado=-1, sep=3, seed=4, cobertura=(0.6, 0.9))
    # línea del perfil: tinta de pincel en 3 tramos, con esquinas de nariz y mentón
    h.linea_mano(cabeza[:10], "tinta", seed=5, w=2.6, partir=380)
    h.linea_mano(cabeza[9:16], "tinta", seed=6, w=2.4, partir=500, recto=False)
    h.linea_mano(cabeza[15:], "tinta", seed=7, w=2.6, partir=400)
    # oreja, ojo cerrado, ceja
    h.trazo([(392, 470), (414, 448), (430, 470), (424, 500), (404, 516)], "tinta", w=2.0, seed=8)
    h.trazo([(560, 418), (578, 428), (598, 424)], "tinta", w=1.9, seed=9)
    h.trazo([(552, 384), (580, 378), (604, 390)], "blando", w=1.8, seed=10)
    return h


# ---------------------------------------------------------------- 3 cabeza de frente con garabato (crayón)
def cabeza_garabato():
    h = Lz.Hoja(900, 900, seed=31)
    # cara: arco en U de sien a sien (el garabato tapa el cráneo y el contorno entra en él sin cerrarse)
    arco = [(450 + 128 * math.cos(math.radians(d)), 470 + 152 * math.sin(math.radians(d))) for d in range(-20, 205, 15)]
    h.linea_mano(arco, "crayon", seed=2, w=4.2, partir=520)
    for s in (-1, 1):
        x = 450 + s * 128
        h.trazo([(x, 470), (x + s * 22, 478), (x + s * 24, 516), (x + s * 6, 536)], "crayon", w=3.6, seed=3 + s)
    h.trazo([(400, 612), (396, 660), (360, 680), (240, 700), (196, 740), (190, 800)], "crayon", w=4.2, seed=6)
    h.trazo([(500, 612), (504, 660), (540, 680), (660, 700), (704, 740), (710, 800)], "crayon", w=4.2, seed=7)
    pts = T.garabato_lazos(450, 335, 215, 150, vueltas=20, seed=8, cuerdas=False)[0]
    h.trazo(pts, "crayon", w=4.4, presion=1.0, seed=9)
    rng = random.Random(4)
    for i in range(14):           # satélites sueltos
        a = math.radians(rng.uniform(195, 345))
        d = rng.uniform(1.05, 1.3)
        x, y = 450 + math.cos(a) * 215 * d, 335 + math.sin(a) * 150 * d
        if rng.random() < 0.5:
            h.trazo([(x, y), (x + rng.uniform(-3, 3), y + rng.uniform(-3, 3))], "crayon", w=4.5, seed=20 + i)
        else:
            t = a + math.pi / 2
            h.trazo([(x - math.cos(t) * 12, y - math.sin(t) * 12), (x + math.cos(t) * 12, y + math.sin(t) * 12)],
                    "crayon", w=3.8, seed=40 + i)
    return h


# ---------------------------------------------------------------- 4 rostro de frente con ojos cerrados (lápiz)
def rostro():
    h = Lz.Hoja(900, 900, seed=41)
    cara = ovalo(450, 430, 150, 185, n=20, wob=0.012, seed=2)
    h.sombra_gris([(560, 300), (596, 400), (586, 500), (540, 580)], lado=1, sep=2, seed=3, cobertura=(0.7, 0.95), w=12)
    h.linea_mano(cara, "blando", closed=True, seed=4, w=2.3)
    # pelo: masa de trazos de crayón arriba (como mechones), sin contorno
    # pelo como MASA de grafito (así lo resuelven las referencias): relleno denso de lápiz blando siguiendo la
    # caída del pelo, con el grano del papel asomando; el borde lo da el propio relleno, sin contorno
    ext = [(450 + 180 * math.cos(math.radians(d)), 418 + 222 * math.sin(math.radians(d))) for d in range(158, 383, 9)]
    cara_top = Polygon(ovalo(450, 440, 146, 176, n=24, wob=0.0, seed=1))
    pelo = Polygon(ext).buffer(0).difference(cara_top.buffer(2)).buffer(-1)
    raya_x = 418
    izq = pelo.intersection(Polygon([(0, 0), (raya_x, 0), (raya_x, 900), (0, 900)]))
    der = pelo.intersection(Polygon([(raya_x, 0), (900, 0), (900, 900), (raya_x, 900)]))
    h.rayado(izq, ang=-62, sep=2.6, medio="blando", w=2.2, seed=71, nervioso=0.4, presion=1.05)
    h.rayado(der, ang=62, sep=2.6, medio="blando", w=2.2, seed=72, nervioso=0.4, presion=1.05)
    h.rayado(pelo, ang=88, sep=6, medio="blando", w=1.8, seed=73, nervioso=0.8, presion=0.8)
    # cuello y hombros
    h.trazo([(400, 608), (398, 680), (330, 712), (200, 740), (160, 800)], "blando", w=2.3, seed=8)
    h.trazo([(500, 608), (502, 680), (570, 712), (700, 740), (740, 800)], "blando", w=2.3, seed=9)
    # ojos cerrados, nariz, boca: pocas marcas, bajas
    h.trazo([(372, 452), (392, 462), (414, 456)], "blando", w=1.9, seed=10)
    h.trazo([(486, 456), (508, 462), (528, 452)], "blando", w=1.9, seed=11)
    h.trazo([(452, 470), (444, 520), (458, 526)], "hb", w=1.4, seed=12)
    h.trazo([(424, 566), (450, 572), (478, 564)], "blando", w=1.8, seed=13)
    return h


def main():
    piezas = [("cerebro", cerebro), ("perfil_pensativo", perfil), ("cabeza_garabato_crayon", cabeza_garabato),
              ("rostro_ojos_cerrados", rostro)]
    ims = []
    for nombre, fn in piezas:
        p = fn().guardar(os.path.join(OUT, f"{nombre}.png"))
        ims.append(Image.open(p))
        print(p)
    hgt = 560
    th = [im.resize((int(im.width * hgt / im.height), hgt), Image.LANCZOS) for im in ims]
    S = Image.new("RGB", (sum(t.width for t in th) + 10 * (len(th) - 1), hgt), "#d8d4cc")
    x = 0
    for t in th:
        S.paste(t, (x, 0)); x += t.width + 10
    S.save(os.path.join(OUT, "hoja_salud.png"))


if __name__ == "__main__":
    main()
