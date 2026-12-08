"""Expresiones faciales por PARÁMETROS y signos gráficos (estilo H, lápiz).
Una expresión es una combinación de piezas: cejas (inclinación, altura, curva), ojos (tipo, mirada), boca (tipo,
curva), extras (ojeras, lágrima) y un signo alrededor de la cabeza. Así una expresión nueva es una línea de datos,
no código nuevo. Coordenadas relativas al centro de la cara (cx, cy), escala s (cara de 150x185 px a s=1).
Ideas de vocabulario tomadas de una lista externa de expresiones y acompañamientos; dibujo propio."""
import math
from dibujos_salud import ovalo

#            ceja: (tipo, inclinación interior +sube/-baja, altura, curva) · ojo: (tipo, mirada) · boca: (tipo, curva)
EXPR = {
    "calma":          dict(ceja=None,                       ojo=("cerrado_feliz", 0), boca=("sonrisa", 0.6)),
    "serenidad":      dict(ceja=("suave", 0.0, 0.3, 0.4),   ojo=("cerrado_feliz", 0), boca=("sonrisa", 0.4)),
    "preocupacion":   dict(ceja=("recta", 1.0, 0.2, 0.0),   ojo=("punto", 0), boca=("ondulada", 0)),
    "cansancio":      dict(ceja=("recta", -0.15, -0.4, 0),  ojo=("entrecerrado", 0), boca=("recta", 0), extras=["ojeras"]),
    "ansiedad":       dict(ceja=("suave", 0.2, 1.0, 0.6),   ojo=("abierto", 0), boca=("o", 0), signo="tension"),
    "exhalacion":     dict(ceja=("suave", 0.0, 0.4, 0.3),   ojo=("cerrado_linea", 0), boca=("o_chica", 0), signo="ondas"),
    "nostalgia":      dict(ceja=("recta", 0.6, 0.2, 0.0),   ojo=("punto", -1), boca=("media", -0.2)),
    "agobio":         dict(ceja=("recta", 1.2, 0.3, 0.3),   ojo=("apretado", 0), boca=("ondulada", 0), signo="gotas"),
    "curiosidad":     dict(ceja=("asimetrica", 0, 0.6, 0.5), ojo=("abierto_chico", 0.6), boca=("media", 0.3)),
    "vulnerabilidad": dict(ceja=("recta", 0.8, 0.1, 0.0),   ojo=("punto_grande", 0), boca=("triste", 0.4), extras=["lagrima"]),
    "determinacion":  dict(ceja=("recta", -0.9, 0.0, 0.0),  ojo=("punto", 0), boca=("recta", 0)),
    "alivio":         dict(ceja=("suave", 0.0, 0.5, 0.5),   ojo=("feliz_arco", 0), boca=("sonrisa", 1.0), signo="destellos"),
    "desconexion":    dict(ceja=None,                       ojo=("punto_chico", 0), boca=("recta_corta", 0), signo="puntos"),
    "tristeza":       dict(ceja=("recta", 0.7, 0.0, 0.0),   ojo=("cerrado_triste", 0), boca=("triste", 0.6)),
}


def dibujar(h, cx, cy, s, RX, RY, nombre, seed=0, signo=True):
    e = EXPR[nombre]
    X = lambda u: cx + u * s
    Y = lambda v: cy + v * s
    oy = Y(28)
    exs = ((X(-60), -1), (X(60), 1))
    w_det = 1.9 * s
    # ---------- cejas
    if e.get("ceja"):
        tipo, incl, alto, curva = e["ceja"]
        for ex, lado in exs:
            base = Y(-6 - alto * 16)
            k_incl = incl if tipo != "asimetrica" else (0.3 if lado < 0 else -0.3)
            k_alto = 0 if tipo != "asimetrica" else (-18 if lado < 0 else 5)       # una ceja bien arriba y arqueada
            k_curva = curva if tipo != "asimetrica" else (1.6 if lado < 0 else 0.0)
            outer = (ex + lado * 24 * s, base + (k_incl * 6 + k_alto) * s)
            inner = (ex - lado * 18 * s, base - (k_incl * 9 - k_alto) * s)
            mid = ((outer[0] + inner[0]) / 2, (outer[1] + inner[1]) / 2 - k_curva * 6 * s)
            h.trazo([inner, mid, outer], "blando", w=w_det * 1.05, seed=seed + 1 + lado)
    # ---------- ojos
    tipo, mirada = e["ojo"]
    for ex, lado in exs:
        sd = seed + 10 + lado
        if tipo == "cerrado_feliz":
            h.trazo([(ex - 22 * s, oy), (ex, oy + 9 * s), (ex + 22 * s, oy + 2 * s)], "blando", w=w_det, seed=sd)
        elif tipo == "cerrado_triste":
            h.trazo([(ex - 20 * s, oy + 6 * s), (ex, oy - 2 * s), (ex + 20 * s, oy + 6 * s)], "blando", w=w_det, seed=sd)
        elif tipo == "cerrado_linea":
            h.trazo([(ex - 20 * s, oy + 3 * s), (ex + 20 * s, oy + 4 * s)], "blando", w=w_det, seed=sd)
        elif tipo == "feliz_arco":
            h.trazo([(ex - 18 * s, oy + 6 * s), (ex, oy - 6 * s), (ex + 18 * s, oy + 6 * s)], "blando", w=w_det, seed=sd)
        elif tipo == "apretado":       # ojos apretados > <
            d = -lado
            h.trazo([(ex - d * 14 * s, oy - 8 * s), (ex + d * 8 * s, oy), (ex - d * 14 * s, oy + 8 * s)], "blando",
                    w=w_det, seed=sd, recto=True)
        elif tipo == "entrecerrado":
            h.trazo([(ex - 22 * s, oy), (ex, oy + 3 * s), (ex + 22 * s, oy)], "blando", w=w_det, seed=sd)
            h.trazo([(ex - 2 * s, oy + 6 * s), (ex + 2 * s, oy + 7 * s)], "blando", w=3.4 * s, presion=1.05, seed=sd + 1)
        elif tipo in ("abierto", "abierto_chico"):
            r = 11 if tipo == "abierto" else 8
            h.linea_mano(ovalo(ex, oy, r * s, (r + 1) * s, n=10, seed=sd), "blando", closed=True, w=1.7 * s, seed=sd,
                         peso_luz=0)
            h.trazo([(ex + mirada * 3 * s - 1.5 * s, oy + 1 * s), (ex + mirada * 3 * s + 1.5 * s, oy + 2 * s)], "blando",
                    w=4.2 * s, presion=1.1, seed=sd + 1)
        else:                           # punto, punto_grande, punto_chico (con mirada)
            ww = {"punto": 4.2, "punto_grande": 5.4, "punto_chico": 3.2}[tipo]
            px = ex + mirada * 9 * s
            h.trazo([(px - 1.5 * s, oy), (px + 1.5 * s, oy + 2 * s)], "blando", w=ww * s, presion=1.1, seed=sd)
    # ---------- boca
    tipo, curva = e["boca"]
    my = Y(140)
    if tipo == "sonrisa":
        h.trazo([(X(-28), my - 4 * s * curva), (X(0), my + 6 * s * curva), (X(28), my - 6 * s * curva)], "blando", w=1.8 * s,
                seed=seed + 20)
    elif tipo == "triste":
        h.trazo([(X(-24), my + 5 * s * curva), (X(0), my - 4 * s * curva), (X(24), my + 6 * s * curva)], "blando",
                w=1.8 * s, seed=seed + 20)
    elif tipo == "recta":
        h.trazo([(X(-22), my), (X(22), my + 1 * s)], "blando", w=1.8 * s, seed=seed + 20)
    elif tipo == "recta_corta":
        h.trazo([(X(-12), my), (X(12), my + 1 * s)], "blando", w=1.7 * s, seed=seed + 20)
    elif tipo == "ondulada":
        h.trazo([(X(-30), my + 4 * s), (X(-10), my - 2 * s), (X(10), my + 2 * s), (X(30), my - 4 * s)], "blando",
                w=1.8 * s, seed=seed + 20)
    elif tipo == "media":       # media sonrisa / media mueca, asimétrica
        h.trazo([(X(-16), my + 1 * s), (X(6), my + 1 * s), (X(22), my - 8 * s * curva - 2 * s)], "blando", w=1.8 * s,
                seed=seed + 20)
    elif tipo in ("o", "o_chica"):
        r = 9 if tipo == "o" else 6
        h.linea_mano(ovalo(X(0), my, r * s, (r + 2) * s, n=10, seed=seed + 21), "blando", closed=True, w=1.7 * s,
                     seed=seed + 22, peso_luz=0)
    # ---------- extras
    for ex_ in e.get("extras", []):
        if ex_ == "ojeras":
            for ex, lado in exs:
                h.trazo([(ex - 14 * s, oy + 16 * s), (ex, oy + 22 * s), (ex + 14 * s, oy + 17 * s)], "hb", w=1.3 * s,
                        presion=0.7, seed=seed + 30 + lado)
        elif ex_ == "lagrima":
            ex = X(-60)
            h.trazo([(ex + 4 * s, oy + 10 * s), (ex + 2 * s, oy + 26 * s), (ex + 5 * s, oy + 34 * s)], "hb", w=1.4 * s,
                    presion=0.85, seed=seed + 33)
    # ---------- signo
    if signo and e.get("signo"):
        SIGNOS[e["signo"]](h, cx, cy, s, RX, RY, seed + 40)


# =============================================================== signos gráficos
def _destello(h, x, y, r, seed):
    h.trazo([(x, y - r), (x + 0.5, y + r)], "blando", w=1.6, seed=seed)
    h.trazo([(x - r, y), (x + r, y + 0.5)], "blando", w=1.6, seed=seed + 1)
    d = r * 0.5
    h.trazo([(x - d, y - d), (x + d, y + d)], "hb", w=1.1, presion=0.7, seed=seed + 2)
    h.trazo([(x - d, y + d), (x + d, y - d)], "hb", w=1.1, presion=0.7, seed=seed + 3)


def signo_destellos(h, cx, cy, s, RX, RY, seed):
    _destello(h, cx - RX * 1.25, cy - RY * 0.95, 13 * s, seed)
    _destello(h, cx + RX * 1.3, cy - RY * 0.7, 9 * s, seed + 10)


def signo_espiral(h, cx, cy, s, RX, RY, seed):
    x0, y0, R = cx + RX * 1.3, cy - RY * 0.85, 26 * s
    pts = [(x0 + R * (i / 60) * math.cos(i / 60 * 3.5 * 6.283), y0 + R * 0.85 * (i / 60) * math.sin(i / 60 * 3.5 * 6.283))
           for i in range(61)]
    h.trazo(pts, "blando", w=1.6 * s, presion=0.9, seed=seed)


def signo_ondas(h, cx, cy, s, RX, RY, seed):
    """Aire que sale de la boca: tres ondas que se alejan hacia un costado."""
    for k in range(3):                 # empiezan afuera de la cara, a la altura de la boca
        y = cy + (118 + k * 15) * s
        x0 = cx + RX * 1.04 + k * 8 * s
        h.trazo([(x0, y), (x0 + 26 * s, y - 5 * s), (x0 + 52 * s, y + 3 * s), (x0 + 78 * s, y - 3 * s)], "hb",
                w=1.3 * s, presion=0.75 - k * 0.1, seed=seed + k)


def signo_gotas(h, cx, cy, s, RX, RY, seed):
    for k, (dx, dy, r) in enumerate(((1.36, -0.45, 9), (1.46, -0.15, 7))):
        x, y = cx - RX * dx, cy + RY * dy
        pts = [(x, y - r * 1.6 * s)] + [(x + r * s * math.cos(a), y + r * s * math.sin(a))
                                        for a in [math.radians(d) for d in range(-20, 210, 25)]] + [(x, y - r * 1.6 * s)]
        h.trazo(pts, "blando", w=1.5 * s, seed=seed + k)


def signo_puntos(h, cx, cy, s, RX, RY, seed):
    for k in range(3):
        x, y = cx + RX * 1.15 + k * 16 * s, cy - RY * 0.9 - k * 6 * s
        h.trazo([(x - 1.5 * s, y), (x + 1.5 * s, y + 1.5 * s)], "blando", w=4.0 * s, presion=1.05, seed=seed + k)


def signo_tension(h, cx, cy, s, RX, RY, seed):
    for i, (a, r) in enumerate(((200, 1.3), (225, 1.35), (315, 1.35), (340, 1.3))):
        ar = math.radians(a)
        p0 = (cx + RX * r * math.cos(ar), cy - 30 * s + RY * r * math.sin(ar))
        p1 = (cx + RX * (r + 0.12) * math.cos(ar), cy - 30 * s + RY * (r + 0.12) * math.sin(ar))
        h.trazo([p0, p1], "blando", w=1.9 * s, seed=seed + i)


SIGNOS = dict(destellos=signo_destellos, espiral=signo_espiral, ondas=signo_ondas, gotas=signo_gotas,
              puntos=signo_puntos, tension=signo_tension)
