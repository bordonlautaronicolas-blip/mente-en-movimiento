"""Serie a lápiz/crayón (B/N): cerebros y personas de frente, con lapiz.py.
Uso: python serie_salud.py -> estudio_lapiz/serie_*.png, hoja_cerebros.png, hoja_rostros.png"""
import math, os, random
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import nearest_points
from PIL import Image
import lapiz as Lz
import trazo as T
from dibujos_salud import lineas_de_flujo, ovalo
import rasgos

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "estudio_lapiz")


# ======================================================================= utilidades
def remuestrear(pts, paso=5.0, cerrado=True):
    q = list(pts) + ([pts[0]] if cerrado else [])
    out = []
    for a, b in zip(q, q[1:]):
        n = max(1, int(math.dist(a, b) / paso))
        out += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n)]
    return out


def relieve(pts, amp=3.5, onda=42.0, seed=0, cerrado=True):
    """Ondula un contorno hacia afuera/adentro con lomas de ~onda px: la silueta de un cerebro no es lisa."""
    rng = random.Random(seed)
    c = remuestrear(pts, 4.0, cerrado)
    S, acc = [0.0], 0.0
    for a, b in zip(c, c[1:]):
        acc += math.dist(a, b); S.append(acc)
    ph1, ph2 = rng.uniform(0, 6.3), rng.uniform(0, 6.3)
    out = []
    n = len(c)
    for i, (x, y) in enumerate(c):
        a, b = c[i - 2], c[(i + 2) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dx, dy) or 1
        s = S[i]
        o = amp * (0.6 * math.sin(2 * math.pi * s / onda + ph1) ** 2 + 0.4 * math.sin(2 * math.pi * s / (onda * 2.7) + ph2))
        out.append((x - dy / m * o, y + dx / m * o))
    return out[::2]


def surcos(h, poly, sep, escala, seed, al_borde=0.35, w_mayor=1.7, w_menor=1.1, largo=(22, 130)):
    """Circunvoluciones con jerarquía: las líneas largas (surcos mayores) más oscuras y gruesas; un tercio de las que
    terminan cerca del borde se prolonga hasta tocarlo (los surcos nacen en el contorno)."""
    rng = random.Random(seed)
    lines = lineas_de_flujo(poly.buffer(-3), sep=sep, escala=escala, seed=seed, largo=largo)
    if not lines:
        return
    lens = sorted(sum(math.dist(a, b) for a, b in zip(l, l[1:])) for l in lines)
    corte = lens[int(len(lens) * 0.72)]
    borde = poly.exterior
    for ln in lines:
        L = sum(math.dist(a, b) for a, b in zip(ln, ln[1:]))
        pts = list(ln)
        for end in (0, -1):
            p = Point(pts[end])
            if borde.distance(p) < sep * 1.1 and rng.random() < al_borde:
                q = nearest_points(borde, p)[0]
                if end == 0:
                    pts.insert(0, (q.x, q.y))
                else:
                    pts.append((q.x, q.y))
        mayor = L >= corte
        h.trazo(pts, "blando" if mayor else "hb", w=w_mayor if mayor else w_menor,
                presion=rng.uniform(0.85, 1.0) if mayor else rng.uniform(0.7, 0.9))


# ======================================================================= cerebros
BASE_LATERAL = [(110, 290), (96, 232), (116, 166), (170, 116), (250, 86), (340, 80), (420, 96), (486, 132),
                (520, 186), (526, 242), (506, 286), (470, 312), (420, 320), (360, 324), (300, 332), (240, 328),
                (206, 310), (186, 286), (164, 296), (138, 302)]


def cerebro_lateral(h, ox, oy, k=1.0, seed=0, sombra=True, tallo=True, sep=13.5):
    P = lambda pts: [(ox + x * k, oy + y * k) for x, y in pts]
    cont = relieve(P(BASE_LATERAL), amp=2.2 * k, onda=52 * k, seed=seed)
    cere = Polygon(cont).buffer(0)
    if sombra:
        h.sombra_gris(P([(150, 300), (240, 318), (330, 322), (430, 312), (500, 284)]), lado=-1, sep=3, seed=seed + 1,
                      cobertura=(0.75, 0.95), w=11 * k)
        h.sombra_gris(P([(506, 280), (522, 220), (500, 160)]), lado=-1, sep=3, seed=seed + 2, cobertura=(0.6, 0.9), w=9 * k)
        h.sombra_gris(P([(186, 290), (206, 306), (250, 322)]), lado=-1, sep=2, seed=seed + 3, cobertura=(0.8, 1.0), w=7 * k)
    if tallo:
        h.trazo(P([(352, 326), (360, 372), (372, 420), (378, 446)]), "blando", w=2.0 * k, seed=seed + 6)
        h.trazo(P([(392, 330), (398, 376), (406, 420), (410, 444)]), "blando", w=2.0 * k, seed=seed + 7)
        ccx, ccy, crx, cry = 448, 322, 70, 42
        cb = P([(ccx + crx * math.cos(math.radians(d)), ccy + cry * math.sin(math.radians(d))) for d in range(-10, 200, 15)])
        h.linea_mano(cb, "linea", seed=seed + 5, w=1.97 * k, partir=400, exterior=1, peso_luz=0.45)
        for i in range(1, 6):
            rr = 1 - i * 0.16
            arc = P([(ccx + 4 + crx * rr * math.cos(math.radians(d)), ccy - 4 + cry * rr * math.sin(math.radians(d)))
                     for d in range(10 + i * 4, 172 - i * 4, 12)])
            h.trazo(arc, "hb", w=1.1 * k, presion=0.8)
    surcos(h, cere, sep * k, 24 * k, seed + 8, largo=(18 * k, 95 * k))
    if sombra:
        h.rayado_forma(P([(230, 326), (300, 330), (380, 322), (450, 314), (500, 290)]), lado=-1, n=3, sep=6 * k,
                       medio="hb", w=1.0 * k, seed=seed + 15, presion=0.7)
    h.linea_mano(P([(206, 300), (262, 264), (330, 240), (392, 228)]), "blando", seed=seed + 9, w=1.9 * k)
    h.linea_mano(P([(338, 84), (326, 130), (330, 170), (312, 214), (318, 240)]), "blando", seed=seed + 10, w=2.1 * k)
    h.linea_mano(cont, "linea", closed=True, seed=seed + 12, w=2.30 * k, partir=300 * k, boceto=True)
    return cere


def hemisferio(cx, cy, lado, wmax, ry, seed=0, k=1.0):
    """Contorno de un hemisferio visto desde arriba/adelante: borde medial casi recto junto a la cisura,
    borde lateral abombado, más angosto adelante (arriba en la imagen) y redondeado atrás."""
    med, lat = [], []
    n = 22
    for i in range(n + 1):
        v = -1 + 2 * i / n                       # -1 adelante (arriba), +1 atrás (abajo)
        y = cy + v * ry
        ancho = wmax * math.sqrt(max(0.0, 1 - v * v)) ** 0.8 * (0.86 + 0.14 * v)
        mx = cx + lado * (5 * k + 4 * k * math.sqrt(max(0.0, 1 - v * v)))
        med.append((mx, y))
        lat.append((cx + lado * (5 * k + ancho), y))
    pts = med + lat[::-1]
    return relieve(pts, amp=2.2 * k, onda=40 * k, seed=seed)


def cerebro_superior(h, cx, cy, k=1.0, seed=0, wmax=118, ry=165, sombra=True, sep=13):
    polys = []
    for lado in (-1, 1):
        cont = hemisferio(cx, cy, lado, wmax * k, ry * k, seed=seed + lado, k=k)
        poly = Polygon(cont).buffer(0)
        if sombra:
            h.sombra_gris([(cx + lado * wmax * 0.8 * k, cy - ry * 0.55 * k), (cx + lado * (wmax + 2) * k, cy),
                           (cx + lado * wmax * 0.82 * k, cy + ry * 0.6 * k)], lado=-lado, sep=2, seed=seed + 20 + lado,
                          cobertura=(0.7, 0.95), w=10 * k)
        surcos(h, poly, sep * k, 21 * k, seed + 30 + lado, largo=(16 * k, 80 * k))
        h.linea_mano(cont, "linea", closed=True, seed=seed + 40 + lado, w=2.30 * k, partir=320 * k, boceto=True)
        polys.append(poly)
    return polys


def cerebro_hilo(h, seed=0):
    """Metáfora: el pliegue del cerebro se vuelve un hilo que sale, se enreda y termina derecho."""
    cere = cerebro_lateral(h, 60, 80, k=0.95, seed=seed, sep=15)
    x0, y0 = 60 + 186 * 0.95, 80 + 300 * 0.95
    nudo = T.garabato_meandro(x0 + 170, y0 + 220, 125, 85, seed=seed + 3, vueltas=6)[0]
    path = [(x0, y0), (x0 + 10, y0 + 60), (x0 + 50, y0 + 130)] + nudo[::2] + \
           [(nudo[-1][0] + 120, nudo[-1][1] + 40), (nudo[-1][0] + 300, nudo[-1][1] + 60), (nudo[-1][0] + 470, nudo[-1][1] + 64)]
    h.trazo(path, "blando", w=1.8, presion=0.95, seed=seed + 4)


# ======================================================================= rostros de frente
def rostro_frente(h, cx=450, cy=430, s=1.0, expresion="calma", pelo="corto", seed=0, sombra=True, hombros=True,
                  sin_craneo=False):
    rng = random.Random(seed)
    RX, RY = 150 * s, 185 * s
    X = lambda u: cx + u * s
    Y = lambda v: cy + v * s
    cara = ovalo(cx, cy, RX, RY, n=22, wob=0.012, seed=seed + 1)
    if sombra:
        h.sombra_gris([(X(110), Y(-130)), (X(146), Y(-30)), (X(136), Y(70)), (X(90), Y(150))], lado=1, sep=2,
                      seed=seed + 2, cobertura=(0.6, 0.9), w=11 * s)
    if sin_craneo:   # sólo la mitad de abajo (el cráneo lo ocupa otra cosa)
        arco = [(cx + RX * math.cos(math.radians(d)), cy + RY * math.sin(math.radians(d))) for d in range(-25, 206, 12)]
        h.linea_mano(arco, "linea", seed=seed + 3, w=2.21 * s, partir=480 * s, exterior=1, peso_luz=0.45, boceto=True)
    else:
        h.linea_mano(cara, "linea", closed=True, seed=seed + 3, w=2.21 * s, boceto=True)
    # orejas
    for lado in (-1, 1):
        ex = cx + lado * RX * 0.985
        h.trazo([(ex, Y(8)), (ex + lado * 20 * s, Y(14)), (ex + lado * 22 * s, Y(50)), (ex + lado * 6 * s, Y(68))],
                "linea", w=1.89 * s, seed=seed + 5 + lado)
    # ---------------- pelo
    def masa(poly, ang_izq=-62, ang_der=62, raya=None, sep=2.6):
        rx_ = raya if raya is not None else cx
        izq = poly.intersection(Polygon([(0, 0), (rx_, 0), (rx_, 2000), (0, 2000)]))
        der = poly.intersection(Polygon([(rx_, 0), (2000, 0), (2000, 2000), (rx_, 2000)]))
        h.rayado(izq, ang=ang_izq, sep=sep * s, medio="blando", w=2.2 * s, seed=seed + 71, nervioso=0.4, presion=1.05)
        h.rayado(der, ang=ang_der, sep=sep * s, medio="blando", w=2.2 * s, seed=seed + 72, nervioso=0.4, presion=1.05)
        h.rayado(poly, ang=88, sep=6 * s, medio="blando", w=1.8 * s, seed=seed + 73, nervioso=0.8, presion=0.8)
    cara_poly = Polygon(ovalo(cx, cy + 10 * s, RX * 0.975, RY * 0.95, n=24, wob=0.0))
    if pelo in ("corto", "desordenado"):
        ext = [(cx + (RX + 30 * s) * math.cos(math.radians(d)), cy - 12 * s + (RY + 37 * s) * math.sin(math.radians(d)))
               for d in range(158, 383, 9)]
        masa(Polygon(ext).buffer(0).difference(cara_poly.buffer(2)).buffer(-1), raya=cx - 32 * s)
        if pelo == "desordenado":
            for i in range(16):
                a = math.radians(rng.uniform(195, 345))
                r0 = rng.uniform(1.12, 1.2)
                x0, y0 = cx + RX * r0 * math.cos(a), cy - 12 * s + RY * r0 * math.sin(a)
                ln = rng.uniform(18, 46) * s
                b = a + rng.uniform(-0.9, 0.9)
                h.trazo([(x0, y0), (x0 + math.cos(b) * ln * 0.5 + rng.uniform(-6, 6), y0 + math.sin(b) * ln * 0.5),
                         (x0 + math.cos(b) * ln, y0 + math.sin(b) * ln)], "blando", w=1.6 * s, presion=0.85)
    elif pelo == "rodete":
        casco = [(cx + (RX + 8 * s) * math.cos(math.radians(d)), cy - 4 * s + (RY + 10 * s) * math.sin(math.radians(d)))
                 for d in range(170, 371, 10)]
        masa(Polygon(casco).buffer(0).difference(cara_poly.buffer(2)).buffer(-1), ang_izq=-35, ang_der=35, raya=cx)
        bun = Polygon(ovalo(cx, cy - RY - 52 * s, 62 * s, 54 * s, wob=0.03, seed=seed + 9))
        h.rayado(bun, ang=-30, sep=2.6 * s, medio="blando", w=2.2 * s, seed=seed + 74, nervioso=0.5, presion=1.05)
        h.rayado(bun, ang=40, sep=5 * s, medio="blando", w=1.8 * s, seed=seed + 75, nervioso=0.6, presion=0.85)
    elif pelo == "largo":
        # corona + dos cortinas que caen por detrás de las orejas hasta los hombros
        izq = [(cx - RX - 40 * s, Y(235)), (cx - RX - 46 * s, Y(120)), (cx - RX - 38 * s, Y(0))]
        der = [(cx + RX + 38 * s, Y(0)), (cx + RX + 46 * s, Y(120)), (cx + RX + 40 * s, Y(235))]
        corona = [(cx + (RX + 30 * s) * math.cos(math.radians(d)), cy - 12 * s + (RY + 34 * s) * math.sin(math.radians(d)))
                  for d in range(186, 355, 8)]
        base = [(cx + RX * 0.7, Y(235)), (cx + RX * 0.8, Y(120)), (cx - RX * 0.8, Y(120)), (cx - RX * 0.7, Y(235))]
        contorno = izq + corona + der + base
        poly = Polygon(contorno).buffer(0).difference(cara_poly.buffer(3)).buffer(-1)
        masa(poly, ang_izq=-75, ang_der=75, raya=cx + 22 * s)
        for lado in (-1, 1):   # las puntas, más sueltas
            for k in range(5):
                x0 = cx + lado * (RX + (4 + k * 8) * s)
                h.trazo([(x0, Y(205)), (x0 + lado * 3 * s, Y(232)), (x0 + lado * (5 + rng.uniform(-2, 4)) * s, Y(250))],
                        "blando", w=1.6 * s, presion=0.85)
    elif pelo == "rizado":
        # rulos: silueta festoneada (bultos grandes) + rulitos sueltos adentro, sobre un tono suave de grafito
        cyh = cy - 16 * s
        sil = []
        n_b = 13
        for i in range(n_b * 12 + 1):
            u = i / (n_b * 12)
            d = math.radians(160 + 220 * u)
            bump = abs(math.sin(u * n_b * math.pi)) ** 0.6
            rx_, ry_ = RX + (46 + 16 * bump) * s, RY + (40 + 16 * bump) * s
            sil.append((cx + rx_ * math.cos(d), cyh + ry_ * math.sin(d)))
        zona = Polygon(sil + [(cx, cy)]).buffer(0).difference(cara_poly.buffer(4))
        h.rayado(zona, ang=60, sep=3.6 * s, medio="hb", w=1.3 * s, seed=seed + 76, nervioso=0.9, presion=0.6)
        for j in range(0, len(sil) - 1, 36):
            h.trazo(sil[max(0, j - 2):j + 38], "blando", w=1.9 * s, presion=1.0, seed=seed + 300 + j)
        # rulitos: lazos abiertos de tamaño variable, repartidos sin grilla dentro de la zona
        hechos = []
        intentos = 0
        while len(hechos) < 70 and intentos < 4000:
            intentos += 1
            d = math.radians(rng.uniform(165, 375))
            t = rng.uniform(0.25, 0.92)
            x0 = cx + (RX + (8 + t * 50) * s) * math.cos(d)
            y0 = cyh + (RY + (6 + t * 46) * s) * math.sin(d)
            r0 = rng.uniform(6, 11) * s
            if not zona.buffer(-r0 * 0.6).contains(Point(x0, y0)):
                continue
            if any(math.dist((x0, y0), q) < (r0 + rr) * 0.95 for q, rr in hechos):
                continue
            hechos.append(((x0, y0), r0))
            f0 = rng.uniform(0, 6.28)
            vu = rng.uniform(0.8, 1.25)
            pts = [(x0 + r0 * math.cos(f0 + k / 16 * vu * 6.283), y0 + r0 * 0.9 * math.sin(f0 + k / 16 * vu * 6.283))
                   for k in range(17)]
            h.trazo(pts, "blando", w=1.5 * s, presion=0.95, seed=seed + 400 + len(hechos))
    # ---------------- cara: expresión por parámetros (rasgos.py)
    rasgos.dibujar(h, cx, cy, s, RX, RY, expresion, seed=seed)
    # sombra del mentón sobre el cuello: rayado que sigue la curva de la mandíbula
    if sombra and hombros:
        mand = [(cx + RX * 0.55 * math.cos(math.radians(d)), cy + RY * 0.99 * math.sin(math.radians(d)))
                for d in range(55, 126, 10)]
        h.rayado_forma(mand, lado=-1, n=3, sep=5 * s, medio="hb", w=1.0 * s, seed=seed + 95, presion=0.7)
    # nariz
    h.trazo([(X(4), Y(48)), (X(-6), Y(96)), (X(8), Y(102))], "hb", w=1.4 * s, presion=0.85)
    if hombros:
        h.trazo([(X(-50), Y(178)), (X(-52), Y(250)), (X(-120), Y(282)), (X(-250), Y(310)), (X(-290), Y(370))], "linea",
                w=2.13 * s, seed=seed + 90)
        h.trazo([(X(50), Y(178)), (X(52), Y(250)), (X(120), Y(282)), (X(250), Y(310)), (X(290), Y(370))], "linea",
                w=2.13 * s, seed=seed + 91)


def rostro_con_cerebro(h, seed=0):
    """La persona de frente con el cerebro como cúpula de la cabeza (el cráneo es el cerebro)."""
    cx, cy, s = 450, 500, 1.0
    yc = cy - 185 * 0.42 - 70          # el cerebro apoya sobre las sienes y tapa los extremos del arco de la cara
    cerebro_superior(h, cx, yc, k=1.0, seed=seed, wmax=156, ry=118, sombra=False, sep=12.5)
    rostro_frente(h, cx, cy, s, expresion="calma", pelo="ninguno", seed=seed, sin_craneo=True)


# ======================================================================= hojas
def hoja(nombres_fns, salida, hgt=560):
    ims = []
    for nombre, fn in nombres_fns:
        h = fn()
        p = h.guardar(os.path.join(OUT, f"serie_{nombre}.png"))
        ims.append(Image.open(p))
        print(p)
    th = [im.resize((int(im.width * hgt / im.height), hgt), Image.LANCZOS) for im in ims]
    S = Image.new("RGB", (sum(t.width for t in th) + 10 * (len(th) - 1), hgt), "#d8d4cc")
    x = 0
    for t in th:
        S.paste(t, (x, 0)); x += t.width + 10
    S.save(os.path.join(OUT, salida))


def main():
    def c1():
        h = Lz.Hoja(900, 760, seed=11); cerebro_lateral(h, 90, 110, 1.25, seed=3); return h
    def c2():
        h = Lz.Hoja(900, 900, seed=12); cerebro_superior(h, 450, 450, 1.25, seed=5); return h
    def c3():
        h = Lz.Hoja(1100, 900, seed=13); cerebro_hilo(h, seed=7); return h
    hoja([("cerebro_lateral", c1), ("cerebro_superior", c2), ("cerebro_hilo", c3)], "hoja_cerebros.png")

    def r(expr, pelo, sd):
        def f():
            h = Lz.Hoja(900, 900, seed=40 + sd); rostro_frente(h, 450, 430, 1.0, expr, pelo, seed=sd); return h
        return f
    def combo():
        h = Lz.Hoja(900, 900, seed=60); rostro_con_cerebro(h, seed=9); return h
    hoja([("rostro_calma", r("calma", "corto", 1)), ("rostro_preocupacion", r("preocupacion", "rodete", 2)),
          ("rostro_cansancio", r("cansancio", "desordenado", 3)), ("rostro_ansiedad", r("ansiedad", "ninguno", 4)),
          ("rostro_cerebro", combo)], "hoja_rostros.png")


if __name__ == "__main__":
    main()
