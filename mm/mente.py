"""MENTE EN MOVIMIENTO · modelo de ilustración según la especificación mente_en_movimiento/universo_mm.yaml (v5).

Fuentes de verdad, según la jerarquía del YAML:
1. Nuestras hojas del motor (perro_depresion, rostros, peinados, cuerpos): personajes, línea, actuación y perro.
2. La hoja 01 «Biblioteca de metáforas»: composición narrativa.

Estilo (YAML):
- Línea #232323, de grosor 2.9 / 1.65 / 1.25 px a 1000 px de alto (contorno / detalle / cara). Puntas redondas,
  temblor de 0.5 px o menos cada 30 px.
- Color de lápiz de color o crayón seco con lavado transparente: lavado 0.22–0.45, acento 0.6–0.85, rayado 0.35–0.85.
- Desfase del color: 2 px o menos. Máximo 3 tintas por ilustración y entre 70 % y 88 % de la imagen sin color.
- Rayado cruzado entre 25° y 135°, separado 4–9 px, sólo para masas grandes (el perro gigante).
- Sombra de contacto muy fina.

Las caras salen de serie_salud.rostro_frente: las mismas 28 expresiones y 6 peinados del universo. A escala chica se
engrosa la línea para que respete el grosor del YAML.

Uso: python mente.py [--solo id1,id2]
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity as af
import lapiz as Lz
from serie_salud import rostro_frente

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento")
SPEC = os.path.join(AQUI, "mente_en_movimiento", "universo_mm.yaml")


# ============================================================ paleta
def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mezcla(a, b, t):
    ca, cb = hex2rgb(a), hex2rgb(b)
    return "#%02x%02x%02x" % tuple(round(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))


def tinta(hexcol, t):
    """Tinta al t (0–1) sobre blanco, como en el manual de Kirón."""
    return mezcla("#ffffff", hexcol, t)


# YAML · paleta (las de «marca: exploratorio» están decididas; las de Kirón son referencia).
PALETA = dict(
    papel="#F7F4EE", carbon="#232323", azul="#8E9DB3", naranja="#D97B54", amarillo="#F4C36F",
    lila="#C5B8D0", salvia="#A4BAA6", salmon="#E6A69C", niebla="#E0E0E0",
)
PALETA["grafito"] = mezcla(PALETA["carbon"], PALETA["papel"], 0.55)        # sombra de contacto, pantalón grafito
# Alternativa: la misma escena con los colores del manual de Kirón (Esmeralda, Pino, Mandarina, Pizarra, Niebla).
PALETA_KIRON = dict(
    papel="#F6F6F3", carbon="#232323", azul=tinta("#006D71", 0.45), naranja="#DE5E39", amarillo=tinta("#DE5E39", 0.4),
    lila=tinta("#5B6C73", 0.35), salvia=tinta("#006D71", 0.3), salmon=tinta("#DE5E39", 0.5), niebla="#E0E0E0",
    grafito=mezcla("#232323", "#F6F6F3", 0.55),
)
OPAC = dict(lavado=0.40, acento=0.75, rayado=0.6)


# ============================================================ formas
def elipse(cx, cy, rx, ry, rot=0):
    return af.rotate(af.scale(Point(cx, cy).buffer(1, 64), rx, ry), rot, origin=(cx, cy))


def capsula(p0, p1, r0, r1=None):
    r1 = r0 if r1 is None else r1
    return unary_union([Point(p0).buffer(r0, 32), Point(p1).buffer(r1, 32)]).convex_hull


def miembro(pts, radios):
    return unary_union([capsula(pts[i], pts[i + 1], radios[i], radios[i + 1]) for i in range(len(pts) - 1)])


def arco(cx, cy, rx, ry, a0, a1, n=40):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def suave(g, r=3):
    return g.buffer(r, 24).buffer(-r, 24)


def poligonos(g):
    if g is None or g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    return [p for p in getattr(g, "geoms", []) if isinstance(p, Polygon) and not p.is_empty]


class _Grueso:
    """Envoltorio de la Hoja que multiplica el ancho (y la separación del rayado) por k: deja usar las caras del
    universo, pensadas para retrato grande, en figuras chicas sin que la línea se vuelva un pelo."""

    def __init__(self, h, k):
        self._h, self._k = h, k

    def __getattr__(self, n):
        return getattr(self._h, n)

    def trazo(self, pts, medio="hb", w=None, *a, **kw):
        return self._h.trazo(pts, medio, None if w is None else w * self._k, *a, **kw)

    def linea_mano(self, pts, medio="hb", w=None, *a, **kw):
        return self._h.linea_mano(pts, medio, None if w is None else w * self._k, *a, **kw)

    def rayado(self, poligono, ang=45, sep=6.0, medio="hb", w=None, *a, **kw):
        return self._h.rayado(poligono, ang, sep * self._k ** 0.8, medio, None if w is None else w * self._k, *a, **kw)

    def rayado_forma(self, pts, lado=1, n=5, sep=5.0, medio="hb", w=1.0, *a, **kw):
        return self._h.rayado_forma(pts, lado, n, sep * self._k, medio, w * self._k, *a, **kw)


# ============================================================ lienzo
class Lienzo:
    """Hoja del motor + capas Mente en Movimiento: papel que tapa, lavado de color, rayado y línea."""

    def __init__(self, W=900, H=760, seed=1, paleta=None):
        self.W, self.H, self.ss = W, H, 2
        self.hex = dict(paleta or PALETA)
        self.P = {k: hex2rgb(v) for k, v in self.hex.items()}
        self.h = Lz.Hoja(W, H, ss=self.ss, seed=seed, tono=self.P["papel"], acabado="ted")
        self.papel0 = self.h.img.copy()
        self.esc = H / 1000.0                          # el YAML da los grosores a 1000 px de alto
        self.rng = random.Random(seed)
        Hp, Wp = self.h.img.shape[:2]
        r = np.random.default_rng(seed + 11)

        def ruido(sig):
            n = ndi.gaussian_filter(r.random((Hp, Wp)).astype(np.float32), sig * self.ss)
            return (n - n.min()) / (n.max() - n.min() + 1e-6)
        self.n_bajo, self.n_medio, self.n_fino = ruido(22), ruido(5), ruido(1.2)
        e = self.esc
        base = dict(diente=0.22, suave=0.3, opac=1.0, oscuro=0.95, borde=2.0, var=0.18, ti=0.45, tf=0.2,
                    grano="fino", color=self.P["carbon"])
        Lz.MEDIOS["mm_contorno"] = dict(base, w=2.9 * e)
        Lz.MEDIOS["mm_detalle"] = dict(base, w=1.65 * e, oscuro=0.9)
        Lz.MEDIOS["mm_cara"] = dict(base, w=1.25 * e, oscuro=0.9)
        Lz.MEDIOS["mm_raya"] = dict(w=1.25 * e, diente=0.7, suave=0.35, opac=0.85, oscuro=0.85, borde=1.0, var=0.3,
                                    ti=0.5, tf=0.35, grano="grueso", color=self.P["carbon"])

    # ---------------- utilidades
    def color(self, c):
        if isinstance(c, tuple):
            return c
        return self.P[c] if c in self.P else hex2rgb(c)

    def medio_color(self, c, oscurecer=0.0, solido=False):
        """Lápiz de color del color c (crayón seco), opcionalmente oscurecido hacia el carbón.
        solido=True: trazo macizo de acento (rayitas, ondas), sin el centro granulado."""
        rgb = self.color(c)
        if oscurecer:
            k = self.P["carbon"]
            rgb = tuple(int(rgb[i] + (k[i] - rgb[i]) * oscurecer) for i in range(3))
        nombre = ("mm_s_" if solido else "mm_c_") + "%02x%02x%02x" % rgb
        if nombre not in Lz.MEDIOS:
            if solido:
                Lz.MEDIOS[nombre] = dict(w=2.4 * self.esc, diente=0.25, suave=0.3, opac=0.95, oscuro=0.95, borde=1.6,
                                         var=0.2, ti=0.45, tf=0.25, grano="fino", color=rgb)
            else:
                Lz.MEDIOS[nombre] = dict(w=2.0 * self.esc, diente=0.8, suave=0.35, opac=0.85, oscuro=0.75, borde=1.0,
                                         var=0.3, ti=0.55, tf=0.4, grano="grueso", color=rgb)
        return nombre

    def _mascara(self, g, pad=8):
        s = self.ss
        minx, miny, maxx, maxy = g.bounds
        Hp, Wp = self.h.img.shape[:2]
        x0 = max(0, int(minx * s) - pad * s); y0 = max(0, int(miny * s) - pad * s)
        x1 = min(Wp, int(maxx * s) + pad * s); y1 = min(Hp, int(maxy * s) + pad * s)
        if x1 <= x0 or y1 <= y0:
            return None, 0, 0
        im = Image.new("L", (x1 - x0, y1 - y0), 0)
        d = ImageDraw.Draw(im)
        for p in poligonos(g):
            d.polygon([((x * s) - x0, (y * s) - y0) for x, y in p.exterior.coords], fill=255)
            for it in p.interiors:
                d.polygon([((x * s) - x0, (y * s) - y0) for x, y in it.coords], fill=0)
        return np.asarray(im, np.float32) / 255.0, y0, x0

    # ---------------- capas
    def tapar(self, g):
        """Repone el papel dentro de g: tapa lo de atrás como una capa opaca."""
        m, y0, x0 = self._mascara(g, pad=2)
        if m is None:
            return
        m = ndi.gaussian_filter(m, 0.6 * self.ss)[..., None]
        sl = (slice(y0, y0 + m.shape[0]), slice(x0, x0 + m.shape[1]))
        self.h.img[sl] = self.h.img[sl] * (1 - m) + self.papel0[sl] * m

    def lavado(self, g, color, opac=None, borde=0.22, corrimiento=None, moteado=0.35, seed=None):
        """Lápiz de color / lavado: moteado, borde apenas más cargado, corrido ≤2 px de la línea. Multiplica."""
        if g is None or g.is_empty:
            return
        opac = OPAC["lavado"] if opac is None else opac
        rng = random.Random(self.rng.random() if seed is None else seed)
        s = self.ss
        corr = 1.6 * self.esc if corrimiento is None else corrimiento
        m, y0, x0 = self._mascara(g, pad=10)
        if m is None:
            return
        m = ndi.shift(m, (rng.uniform(-1, 1) * corr * s, rng.uniform(-1, 1) * corr * s), order=1)
        sl = (slice(y0, y0 + m.shape[0]), slice(x0, x0 + m.shape[1]))
        mb = ndi.gaussian_filter(m, 1.0 * s)
        m2 = np.clip((mb - 0.5 + 0.22 * (self.n_medio[sl] - 0.5)) * 7 + 0.5, 0, 1)
        d = ndi.distance_transform_edt(m2 > 0.5) / s
        a = opac * (1 + moteado * (self.n_bajo[sl] - 0.5) + 0.6 * moteado * (self.n_fino[sl] - 0.5))
        a = a * (0.88 + 0.24 * (self.h.h_grueso[sl] - 0.5))          # el diente del papel queda más claro
        a = a + borde * opac * np.exp(-d / 2.4)
        a = (np.clip(a, 0, 1) * m2)[..., None]
        col = np.array(self.color(color), np.float32) / 255.0
        self.h.img[sl] = self.h.img[sl] * (1 - a * (1 - col))

    def rayado_cruzado(self, g, sep=6.0, capas=2, presion=None, ang0=None):
        """Rayado de grafito cruzado (25°–135°), para masas grandes y con peso."""
        presion = OPAC["rayado"] if presion is None else presion
        ang0 = self.rng.uniform(28, 40) if ang0 is None else ang0
        for p in poligonos(g.buffer(-1.5)):
            for c in range(capas):
                self.h.rayado(p, ang=ang0 + c * 90 + self.rng.uniform(-6, 6), sep=sep * self.esc / 0.76 * (1 + 0.1 * c),
                              medio="mm_raya", largo=0.97, seed=self.rng.random(), nervioso=0.35,
                              presion=presion * (1 - 0.12 * c), gancho=0.08)

    def textura(self, g, color, ang=62, sep=9.0, largo=0.45, presion=0.5, oscurecer=0.22):
        """Trazos cortos del mismo color, algo más oscuros: el grano del lápiz de color sobre el lavado."""
        nombre = self.medio_color(color, oscurecer)
        for p in poligonos(g.buffer(-3)):
            self.h.rayado(p, ang=ang, sep=sep, medio=nombre, w=1.4 * self.esc, largo=largo,
                          seed=self.rng.random(), nervioso=0.5, presion=presion, gancho=0.1)

    def linea(self, g, tipo="contorno", presion=1.0, repaso=0.22, partir=200.0, cerrada=True):
        """Contorno a mano (un pase con correcciones leves; nunca cierra perfecto)."""
        medio = "mm_" + tipo
        if isinstance(g, (list, tuple)):
            self.h.linea_mano(list(g), medio, closed=cerrada, partir=partir, repaso=repaso, seed=self.rng.random(),
                              presion=presion, peso_luz=0.0)
            return
        for p in poligonos(g):
            for anillo in [p.exterior] + list(p.interiors):
                pts = list(anillo.coords)[:-1]
                if len(pts) > 2:
                    self.h.linea_mano(pts, medio, closed=True, partir=partir, repaso=repaso, seed=self.rng.random(),
                                      presion=presion, peso_luz=0.0)

    def trazo(self, pts, tipo="detalle", presion=0.95):
        self.h.trazo(list(pts), "mm_" + tipo, presion=presion, seed=self.rng.random(), temblor=0.5)

    def forma(self, g, color=None, opac=None, linea="contorno", tapar=True, textura=False, rayado=False,
              sep_rayado=6.0, ang_textura=62):
        """Una pieza: tapa lo de atrás, lava, raya o texturiza, contornea."""
        if tapar:
            self.tapar(g)
        if color:
            self.lavado(g, color, opac=opac)
            if textura:
                self.textura(g, color, ang=ang_textura)
        if rayado:
            self.rayado_cruzado(g, sep=sep_rayado)
        if linea:
            self.linea(g, linea)

    def masa(self, g, linea=True):
        """Negro sólido de grafito (pupilas, huecos, sombras profundas)."""
        self.tapar(g)
        self.lavado(g, "carbon", opac=0.9, borde=0.0, corrimiento=0.3, moteado=0.15)
        if linea:
            self.linea(g, "detalle")

    def contacto(self, x0, x1, y, alto=5.0):
        """Sombra de contacto muy fina bajo el apoyo."""
        sombra = suave(Polygon([(x0, y), (x1, y), (x1 - 10, y + alto * self.esc), (x0 + 10, y + alto * self.esc)]), 2)
        self.lavado(sombra, "grafito", opac=0.35, borde=0.0, corrimiento=0, moteado=0.4)

    def suelo(self, x0, x1, y, densidad=1.0):
        """Línea de suelo de rayitas cortas."""
        x = x0
        while x < x1:
            l = self.rng.uniform(6, 16) * self.esc / 0.76
            self.trazo([(x, y + self.rng.uniform(-1, 1)), (x + l, y + self.rng.uniform(-1, 1))], "cara", presion=0.7)
            x += l + self.rng.uniform(8, 26) / densidad

    def rayitas(self, cx, cy, r0, r1, angulos, color=None):
        for a in angulos:
            t = math.radians(a)
            pts = [(cx + r0 * math.cos(t), cy + r0 * math.sin(t)), (cx + r1 * math.cos(t), cy + r1 * math.sin(t))]
            if color:
                self.h.trazo(pts, self.medio_color(color, 0.08, solido=True), w=2.6 * self.esc, presion=1.0, seed=self.rng.random())
            else:
                self.trazo(pts)

    def sin_color(self):
        """% de la imagen sin color (el YAML pide 70–88 %): papel, línea y grises neutros."""
        a = np.clip(self.h.img, 0, 1)
        sat = a.max(2) - a.min(2)
        papel = np.abs(a - self.papel0).sum(2) < 0.06
        return 100.0 * np.mean(papel | (sat < 0.05))

    def guardar(self, ruta):
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        return self.h.guardar(ruta, esfumado=False)


# ============================================================ personajes
def cabeza(L, cx, cy, r, pelo="corto", cara="calma", seed=0):
    """Cabeza del universo (rostro_frente) con radio vertical r. La cara tapa lo de atrás; la línea respeta el YAML."""
    s = r / 185.0
    L.tapar(elipse(cx, cy, 150 * s, 185 * s))
    k = max(1.0, (2.9 * L.esc) / (2.21 * s) * 0.82)
    rostro_frente(_Grueso(L.h, k), cx, cy, s, expresion=cara, pelo=pelo, seed=seed, sombra=False, hombros=False)


def mano(L, cx, cy, r, ang=0):
    """Mano mitón (plano general)."""
    g = elipse(cx, cy, r * 1.15, r * 0.85, ang)
    L.forma(g, None, linea="detalle")
    return g


def persona_abraza_rodillas(L, x, y, u, pelo="corto", cara="tristeza", mira=1, pantalon="azul", seed=0):
    """Sentada en el piso abrazando las rodillas, de tres cuartos. (x, y) = piso bajo la cadera; u = alto de cabeza.
    mira = 1: rodillas a la derecha; -1: espejado."""
    def P(px, py):
        return (x + mira * px * u, y + py * u)
    espalda = suave(Polygon([P(-0.62, -0.1), P(-0.66, -1.0), P(-0.46, -1.62), P(0.05, -1.7), P(0.28, -1.5),
                             P(0.34, -0.6), P(0.2, -0.05)]), 6)
    L.forma(espalda, None)
    for dz in (-0.16, 0.0):                       # pierna de atrás y de adelante
        pierna = unary_union([miembro([P(-0.22 + dz, -0.18), P(0.66 + dz, -1.26)], [0.32 * u, 0.27 * u]),
                              miembro([P(0.66 + dz, -1.26), P(0.84 + dz, -0.12)], [0.26 * u, 0.2 * u])])
        L.forma(pierna, pantalon, opac=OPAC["lavado"] + 0.05)
        L.forma(elipse(*P(1.04 + dz, -0.08), 0.27 * u, 0.12 * u), None, linea="detalle")
    brazo = miembro([P(0.06, -1.48), P(0.3, -0.96), P(0.84, -0.92)], [0.18 * u, 0.16 * u, 0.14 * u])
    L.forma(brazo, None)
    mano(L, *P(0.9, -0.94), 0.15 * u)
    cabeza(L, *P(0.1, -2.05), 0.5 * u, pelo=pelo, cara=cara, seed=seed)


def persona_de_pie(L, x, y, u, pelo="corto", cara="calma", brazos="costado", pantalon="azul", seed=0):
    """De pie, frontal, 5 cabezas de alto, hombros 1.7 anchos de cabeza (YAML). (x, y) = piso entre los pies."""
    def P(px, py):
        return (x + px * u, y - py * u)
    for lado in (-1, 1):                          # piernas y zapatos
        L.forma(miembro([P(lado * 0.2, 2.45), P(lado * 0.2, 0.12)], [0.21 * u, 0.15 * u]), pantalon)
        L.forma(elipse(*P(lado * 0.28, 0.07), 0.2 * u, 0.09 * u), "carbon", opac=0.55, linea="detalle")
    torso = suave(Polygon([P(-0.66, 3.72), P(0.66, 3.72), P(0.6, 2.95), P(0.5, 2.3), P(-0.5, 2.3), P(-0.6, 2.95)]),
                  0.16 * u)
    L.forma(torso, None)
    L.forma(capsula(P(0, 3.98), P(0, 3.7), 0.13 * u), None, linea="detalle")
    for lado in (-1, 1):
        if brazos == "pecho":                     # las dos manos sobre el pecho
            b = miembro([P(lado * 0.6, 3.6), P(lado * 0.66, 2.95), P(lado * 0.12, 3.18)], [0.15 * u, 0.13 * u, 0.12 * u])
            L.forma(b, None)
            mano(L, *P(lado * 0.1, 3.22), 0.13 * u, ang=lado * 25)
        else:
            b = miembro([P(lado * 0.62, 3.6), P(lado * 0.72, 2.85), P(lado * 0.74, 2.2)], [0.15 * u, 0.13 * u, 0.12 * u])
            L.forma(b, None)
            mano(L, *P(lado * 0.75, 2.1), 0.13 * u, ang=90)
    cabeza(L, *P(0, 4.5), 0.5 * u, pelo=pelo, cara=cara, seed=seed)


# ============================================================ metáforas
def depresion_perro_gigante(seed=3, paleta=None):
    """Depresión · El peso que acompaña. El perro canónico (plantillas_cuerpo.perro_depresion), sentado y de perfil,
    con masas separadas por una línea de papel; la persona chica abraza sus rodillas contra la pata."""
    L = Lienzo(900, 760, seed=seed, paleta=paleta)
    T = lambda g: af.affine_transform(g, [0.95, 0, 0, 0.95, 18, -40])        # 900×900 de la plantilla → este lienzo
    base = unary_union([elipse(540, 560, 168, 212, -22), capsula((440, 430), (330, 300), 78, 70),
                        elipse(300, 268, 86, 72, -8), capsula((262, 300), (172, 318), 42, 37),
                        Point(150, 312).buffer(17, 24),
                        LineString([(690, 748), (760, 750), (812, 732)]).buffer(13, cap_style=1)])
    anca = unary_union([Point(612, 636).buffer(124, 48), elipse(520, 752, 64, 18)])
    pata = unary_union([capsula((362, 470), (352, 744), 34, 28), elipse(322, 752, 50, 18)])
    oreja = capsula((340, 232), (392, 352), 20, 36)
    gap = 5
    pata_v = pata.difference(oreja.buffer(gap))
    anca_v = anca.difference(pata.buffer(gap))
    base_v = base.difference(unary_union([anca, pata, oreja]).buffer(gap))
    piso = 770 * 0.95 - 40
    L.contacto(150, 800, piso, alto=6)
    L.suelo(70, 840, piso + 10)
    for g, extra in ((base_v, 0.0), (anca_v, 0.04), (pata_v, 0.04), (oreja, 0.1)):
        g = T(g)
        L.forma(g, "azul", opac=OPAC["lavado"] + 0.05 + extra, rayado=True, sep_rayado=5.5 - 8 * extra)
    nariz = T(Point(150, 312).buffer(18, 24))
    L.masa(nariz)
    L.trazo([T(Point(p)).coords[0] for p in ((168, 336), (205, 342), (244, 338))], "contorno")
    ojo = T(elipse(276, 262, 14, 9))
    L.forma(ojo, None, linea="detalle")
    L.masa(T(Point(272, 266).buffer(5.5, 16)), linea=False)
    L.trazo([T(Point(p)).coords[0] for p in ((256, 254), (268, 247), (284, 247), (296, 255))], "detalle")
    # persona contra la pata delantera, mirando hacia afuera (a la izquierda)
    persona_abraza_rodillas(L, 300, piso, 92, pelo="corto", cara="tristeza", mira=-1, pantalon="grafito", seed=seed)
    return L


def panico_alarma(seed=5, paleta=None):
    """Ataque de pánico · La alarma que se retroalimenta. Una figura chica sentada DENTRO de una sirena
    semitransparente; círculos concéntricos hacia afuera y una flecha que vuelve sobre sí misma."""
    L = Lienzo(900, 760, seed=seed, paleta=paleta)
    cx, piso = 450, 640
    for i, r in enumerate((250, 305, 362)):       # círculos concéntricos: la alarma se repite
        for a0, a1 in ((196, 254), (286, 344)):
            L.h.trazo(arco(cx, piso - 120, r, r, a0, a1, 30), L.medio_color("naranja", 0.05), w=(2.8 - 0.5 * i) * L.esc,
                      presion=1.0 - 0.15 * i, seed=L.rng.random())
    L.contacto(cx - 230, cx + 230, piso + 34, alto=6)
    persona_abraza_rodillas(L, cx - 40, piso, 88, pelo="rodete", cara="ansiedad", mira=1, pantalon="azul", seed=seed)
    # cúpula: lavado naranja transparente POR ENCIMA de la persona (se ve a través) + contorno
    cupula = unary_union([box(cx - 205, piso - 250, cx + 205, piso),
                          Point(cx, piso - 250).buffer(205, 64).intersection(box(0, 0, 900, piso - 248))])
    L.lavado(cupula, "naranja", opac=0.3, borde=0.5, moteado=0.45)
    L.linea(cupula, "contorno")
    L.trazo(arco(cx - 120, piso - 250, 50, 110, 195, 245, 18), "detalle")           # brillo del vidrio
    L.trazo([(cx - 168, piso - 200), (cx - 168, piso - 90)], "detalle")
    zocalo = suave(box(cx - 236, piso, cx + 236, piso + 34), 6)
    L.forma(zocalo, "carbon", opac=0.55)
    L.rayitas(cx, piso - 250, 228, 282, (232, 252, 270, 288, 308), color="naranja")
    lazo = arco(cx + 290, piso - 330, 70, 60, 120, 470, 60)                         # la flecha que vuelve
    L.trazo(lazo, "detalle")
    fx, fy = lazo[-1]
    L.trazo([(fx - 14, fy - 10), (fx, fy), (fx - 16, fy + 6)], "detalle")
    return L


METAFORAS = {"depresion_perro_gigante": depresion_perro_gigante, "panico_alarma": panico_alarma}


def main():
    solo = None
    if "--solo" in sys.argv:
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",")
    os.makedirs(SALIDA, exist_ok=True)
    for nombre, fn in METAFORAS.items():
        if solo and nombre not in solo:
            continue
        L = fn()
        p = L.guardar(os.path.join(SALIDA, f"{nombre}.png"))
        print(f"{p}  · sin color {L.sin_color():.0f}%")


if __name__ == "__main__":
    main()
