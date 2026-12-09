"""Motor de LÁPIZ y CRAYÓN en raster (blanco y negro).
Modelo físico simplificado, tomado de la literatura de NPR:
  - Sousa & Buchanan (1999), "Computer-generated graphite pencil rendering": el papel es un relieve (height field)
    y el grafito se adhiere a las crestas del grano; con más presión llena también los valles.
  - Rudolf, Mould & Neufeld (2003), "Simulating wax crayons": papel como height field; la cera se deposita según
    el perfil de contacto y la fuerza.
Implementación:
  papel     relieve h(x,y) en [0,1] (ruido multi-escala + fibras, ecualizado) — uno fino (lápiz) y uno grueso (crayón)
  trazo     línea central suave; presión p(s) con afinado de puntas y variación lenta; radio r(s)
            perfil de punta redonda: cada píxel toma la presión y el radio del punto de la línea más cercano
            (transformada de distancia con índices) y cae hacia el borde
  depósito  dep = clip((p·perfil·(1+diente) − h·diente) / suavidad) · opacidad   (diente = cuánto muerde el grano)
  mezcla    el papel se oscurece multiplicativamente (las pasadas se acumulan como el grafito)
Se dibuja a 2x y se reduce (antialias). Medios: hb, blando, crayon, gris (sombra suave tipo TED v22), tinta.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

MEDIOS = {
    #          radio px  diente  suavidad opac  oscuro  borde  var   punta_ini punta_fin  grano      color
    "hb":     dict(w=1.3, diente=0.75, suave=0.55, opac=0.95, oscuro=0.78, borde=1.6, var=0.25, ti=0.35, tf=0.25, grano="fino", color=(48, 48, 54)),
    "blando": dict(w=2.0, diente=0.65, suave=0.45, opac=1.0, oscuro=0.92, borde=1.3, var=0.30, ti=0.45, tf=0.3, grano="fino", color=(24, 24, 28)),
    "crayon": dict(w=4.2, diente=0.85, suave=0.30, opac=1.0, oscuro=0.95, borde=0.7, var=0.25, ti=0.6, tf=0.45, grano="grueso", color=(18, 18, 20)),
    "gris":   dict(w=9.0, diente=0.55, suave=0.9, opac=0.30, oscuro=0.55, borde=1.2, var=0.20, ti=0.5, tf=0.3, grano="fino", color=(60, 60, 64)),
    "tinta":  dict(w=1.8, diente=0.12, suave=0.25, opac=1.0, oscuro=0.97, borde=3.0, var=0.30, ti=0.3, tf=0.15, grano="fino", color=(14, 14, 16)),
    # línea principal tipo TED v22 (medida: ancho ~3 a 450 px, borde casi liso 1.1, muy oscura 0.92, afina 0.69)
    # v22 de cerca: arranca con apoyo, engorda en curvas y termina en punta muy fina (relación grueso/fino ~3x)
    "linea":  dict(w=2.2, diente=0.22, suave=0.30, opac=1.0, oscuro=0.97, borde=2.4, var=0.32, ti=0.55, tf=0.10, grano="fino", color=(18, 18, 20)),
    # gris de MARCADOR del v22: liso, translúcido, sin grano; donde se cruzan dos pasadas se oscurece
    "gris_ted": dict(w=9.0, diente=0.05, suave=0.12, opac=0.26, oscuro=0.62, borde=5.0, var=0.10, ti=0.7, tf=0.45, grano="fino", color=(92, 92, 98)),
}
LUZ = (-0.6, -0.8)        # luz de arriba a la izquierda (vector hacia la luz)
ACABADO = "lapiz"         # "lapiz": gris con grano + esfumado leve · "ted": gris de marcador liso (v22)


def _ruido(rng, H, W, escala):
    """Ruido isótropo sin cuadrícula: blanco suavizado con gaussiana de sigma ~ escala/2, normalizado."""
    z = ndi.gaussian_filter(rng.random((H, W)).astype(np.float32), sigma=max(0.6, escala / 2.0), mode="wrap")
    return (z - z.mean()) / (z.std() + 1e-6)


def _ecualizar(a):
    r = a.ravel().argsort().argsort().astype(np.float32)
    return (r / r.size).reshape(a.shape)


class Hoja:
    def __init__(self, W, H, ss=2, seed=1, tono=(246, 244, 238), acabado=None):
        self.W, self.H, self.ss = W, H, ss
        self.acabado = acabado or ACABADO
        self.tono = np.array(tono, np.float32) / 255.0
        Wp, Hp = W * ss, H * ss
        rng = np.random.default_rng(seed)
        fino = 0.5 * _ruido(rng, Hp, Wp, 2) + 0.3 * _ruido(rng, Hp, Wp, 5) + 0.2 * _ruido(rng, Hp, Wp, 13)
        fibra = ndi.uniform_filter1d(rng.random((Hp, Wp)), size=9 * ss, axis=1)       # fibras horizontales
        fino = fino + 0.25 * (fibra - fibra.mean()) / (fibra.std() + 1e-6) * fino.std()
        self.h_fino = _ecualizar(fino)
        grueso = 0.55 * _ruido(rng, Hp, Wp, 3 * ss) + 0.3 * _ruido(rng, Hp, Wp, 7 * ss) + 0.15 * _ruido(rng, Hp, Wp, 2)
        self.h_grueso = _ecualizar(grueso)
        base = np.array(tono, np.float32)[None, None, :] / 255.0
        papel = base * (0.985 + 0.03 * (self.h_fino[..., None] - 0.5))                 # el grano apenas se ve
        self.img = np.repeat(papel, 1, axis=0).astype(np.float32)
        self.rng = random.Random(seed)

    # ---------------- trazo ----------------
    def _spline(self, pts, closed=False, step=1.0):
        n = len(pts)
        if n < 2:
            return list(pts)
        g = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
        out = []
        for i in range(n if closed else n - 1):
            p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
            m = max(2, int(math.dist(p1, p2) / step))
            for k in range(m):
                t = k / m
                t2, t3 = t * t, t * t * t
                out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                        (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
        out.append(g(0) if closed else pts[-1])
        return out

    def trazo(self, pts, medio="hb", w=None, presion=1.0, seed=None, closed=False, temblor=0.6, onda=60.0,
              recto=False, exterior=0, peso_luz=0.0):
        """exterior = +1/-1 indica de qué lado del trazo queda AFUERA de la forma (orientación del contorno);
        con peso_luz > 0 la línea engrosa del lado de la sombra y adelgaza del lado iluminado."""
        if medio == "gris" and self.acabado == "ted":
            medio = "gris_ted"
        m = MEDIOS[medio]
        rng = random.Random(self.rng.random() if seed is None else seed)
        ss = self.ss
        if recto:
            c = []
            for a, b in zip(pts, pts[1:]):
                k = max(1, int(math.dist(a, b)))
                c += [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for t in range(k)]
            c.append(pts[-1])
        else:
            c = self._spline(pts, closed)
        if len(c) < 2:
            return
        S = [0.0]
        for a, b in zip(c, c[1:]):
            S.append(S[-1] + math.dist(a, b))
        L = S[-1] or 1.0
        f1, f2, ph1, ph2 = rng.uniform(.7, 1.3), rng.uniform(1.8, 2.6), rng.uniform(0, 6.3), rng.uniform(0, 6.3)
        def nz(s, wave):
            return 0.65 * math.sin(2 * math.pi * s / (wave * f1) + ph1) + 0.35 * math.sin(2 * math.pi * s / (wave * f1 / f2) + ph2)
        W = (m["w"] if w is None else w)
        tl = min(L / 3, max(6.0, W * 7))
        # cinemática de la mano (ley de potencia 2/3, Viviani; teoría cinemática de Plamondon): la velocidad cae donde
        # la curvatura sube -> más tiempo apoyado -> más grafito. v ∝ κ^(-1/3); presión ∝ v^(-0.4), acotada.
        n = len(c)
        kap = [0.0] * n
        for i in range(2, n - 2):
            h1 = math.atan2(c[i][1] - c[i - 2][1], c[i][0] - c[i - 2][0])
            h2 = math.atan2(c[i + 2][1] - c[i][1], c[i + 2][0] - c[i][0])
            dh = abs((h2 - h1 + math.pi) % (2 * math.pi) - math.pi)
            kap[i] = dh / max(1e-3, S[i + 2] - S[i - 2])
        win = 4
        kap = [sum(kap[max(0, i - win):i + win + 1]) / len(kap[max(0, i - win):i + win + 1]) for i in range(n)]
        vel = [(k + 0.004) ** (-1 / 3) for k in kap]
        vm = sum(vel) / n
        cin = [min(1.3, max(0.8, (v / vm) ** -0.4)) for v in vel] if L > 30 else [1.0] * n
        cs, Pr, Rr = [], [], []
        for i, (x, y) in enumerate(c):
            s = S[i]
            a, b = c[max(0, i - 2)], c[min(len(c) - 1, i + 2)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            mm = math.hypot(dx, dy) or 1
            nx, ny = -dy / mm, dx / mm
            e1 = min(1.0, s / tl); e2 = min(1.0, (L - s) / tl)
            sm = lambda e: e * e * (3 - 2 * e)
            taper = (m["ti"] + (1 - m["ti"]) * sm(e1)) * (m["tf"] + (1 - m["tf"]) * sm(e2))
            p = presion * taper * (1 + m["var"] * nz(s, 90)) * cin[i]
            if exterior and peso_luz:
                ox_, oy_ = nx * exterior, ny * exterior            # normal hacia afuera de la forma
                d = -(ox_ * LUZ[0] + oy_ * LUZ[1])                  # >0: la cara mira lejos de la luz (sombra)
                p *= 1 + peso_luz * d
            off = temblor * nz(s + 37, onda) * min(1.0, L / 120)
            cs.append(((x + nx * off) * ss, (y + ny * off) * ss))
            Pr.append(max(0.0, min(1.4, p)))
            Rr.append(max(0.5, W * ss * (0.55 + 0.45 * min(1.25, p))))
        xs = [q[0] for q in cs]; ys = [q[1] for q in cs]
        rmax = max(Rr) + 2
        x0, y0 = max(0, int(min(xs) - rmax)), max(0, int(min(ys) - rmax))
        x1, y1 = min(self.W * ss, int(max(xs) + rmax) + 1), min(self.H * ss, int(max(ys) + rmax) + 1)
        if x1 <= x0 or y1 <= y0:
            return
        bw, bh = x1 - x0, y1 - y0
        lab = Image.new("I", (bw, bh), 0)
        dr = ImageDraw.Draw(lab)
        for i in range(len(cs) - 1):
            dr.line([(cs[i][0] - x0, cs[i][1] - y0), (cs[i + 1][0] - x0, cs[i + 1][1] - y0)], fill=i + 1, width=1)
        L_ = np.array(lab, dtype=np.int32)
        if not L_.any():
            return
        d, inds = ndi.distance_transform_edt(L_ == 0, return_indices=True)
        idx = L_[inds[0], inds[1]] - 1
        R = np.array(Rr, np.float32)[idx]
        P = np.array(Pr, np.float32)[idx]
        prof = np.clip(1 - (d / R) ** m["borde"], 0, 1)
        prof[d > R] = 0
        h = (self.h_grueso if m["grano"] == "grueso" else self.h_fino)[y0:y1, x0:x1]
        eff = P * prof
        dep = np.clip((eff * (1 + m["diente"]) - h * m["diente"]) / m["suave"], 0, 1) * m["opac"] * (eff > 0)
        a = (dep * m["oscuro"])[..., None]
        col = np.array(m["color"], np.float32)[None, None, :] / 255.0
        region = self.img[y0:y1, x0:x1]
        self.img[y0:y1, x0:x1] = region * (1 - a) + col * a

    # ---------------- gestos de mano ----------------
    def linea_mano(self, pts, medio="hb", w=None, closed=False, partir=260.0, repaso=0.25, seed=0, presion=1.0,
                   recto=False, peso_luz=None, boceto=False, exterior=0):
        """Contorno dibujado como lo haría una mano: tramos de ~partir px que se solapan o dejan huecos chicos,
        y a veces un repaso corrido 1–2 px. Un contorno cerrado nunca cierra perfecto.
        peso_luz: engrosa del lado de la sombra (por defecto 0.45 en contornos cerrados).
        boceto: deja debajo una pasada tenue de construcción, levemente corrida.
        recto: las esquinas se pasan un poco de largo (sobrepaso), como al dibujar rápido."""
        rng = random.Random(seed)
        if closed and not exterior:
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
            exterior = -1 if area > 0 else 1
        if peso_luz is None:
            peso_luz = 0.45 if closed or exterior else 0.0
        if boceto:
            jit = [(x + rng.uniform(-2.5, 2.5), y + rng.uniform(-2.5, 2.5)) for x, y in pts]
            self.linea_mano(jit, "hb", w=0.9, closed=closed, partir=partir * 0.7, repaso=0, seed=seed + 991,
                            presion=0.38, recto=recto, peso_luz=0, boceto=False)
        if recto:      # densificar conservando las esquinas (y volver al inicio si es cerrado)
            q = list(pts) + ([pts[0]] if closed else [])
            c = []
            for a, b in zip(q, q[1:]):
                k = max(1, int(math.dist(a, b) / 2.0))
                c += [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for t in range(k)]
            c.append(q[-1])
        else:
            c = self._spline(pts, closed, step=2.0)
        if closed:
            ext = int(rng.uniform(2, 6))
            c = c + c[1:ext] if rng.random() < 0.6 else c[:-int(rng.uniform(2, 6))]
        S = [0.0]
        for a, b in zip(c, c[1:]):
            S.append(S[-1] + math.dist(a, b))
        L = S[-1]
        n = max(2 if closed else 1, int(round(L / (partir * rng.uniform(0.8, 1.25)))))
        cuts = sorted(rng.uniform(0.15, 0.85) * L for _ in range(n - 1))
        bounds = [0.0] + cuts + [L]
        for k in range(len(bounds) - 1):
            a = bounds[k] - (rng.uniform(2, 7) if k > 0 and rng.random() < 0.6 else -rng.uniform(0, 3) if k > 0 else 0)
            b = bounds[k + 1]
            seg = [p for p, s in zip(c, S) if a <= s <= b]
            if len(seg) < 2:
                continue
            if recto:     # quedarse con las esquinas reales del tramo (más extremos) para dibujarlo recto
                keep = [seg[0]]
                for i in range(1, len(seg) - 1):
                    a, b, cc = seg[i - 1], seg[i], seg[i + 1]
                    if abs((b[0] - a[0]) * (cc[1] - b[1]) - (b[1] - a[1]) * (cc[0] - b[0])) > 0.5:
                        keep.append(b)
                keep.append(seg[-1])
                # sobrepaso: cada tramo recto se pasa 2–6 px de sus extremos
                def ext(p, q):
                    d = math.dist(p, q) or 1
                    e = rng.uniform(2, 6)
                    return (p[0] + (p[0] - q[0]) / d * e, p[1] + (p[1] - q[1]) / d * e)
                if len(keep) >= 2:
                    keep[0] = ext(keep[0], keep[1])
                    keep[-1] = ext(keep[-1], keep[-2])
                seg = keep
            else:
                seg = seg[::2] if len(seg) > 6 else seg
            self.trazo(seg, medio, w=w, presion=presion * rng.uniform(0.9, 1.05), seed=rng.random(), recto=recto,
                       exterior=exterior, peso_luz=peso_luz)
            if rng.random() < repaso:
                o = rng.uniform(0.8, 1.8)
                ang = rng.uniform(0, 6.28)
                seg2 = [(x + o * math.cos(ang), y + o * math.sin(ang)) for x, y in seg[int(len(seg) * .1):int(len(seg) * .8)]]
                if len(seg2) > 2:
                    self.trazo(seg2, medio, w=(w or MEDIOS[medio]["w"]) * 0.8, presion=presion * 0.7, seed=rng.random(),
                               recto=recto)

    def sombreado(self, poligono, nivel=1, ang=45, sep=7.0, medio="hb", w=1.0, seed=0, presion=0.75):
        """Sombra por rayado (guías de dibujo): líneas que no se tocan; nivel 2 suma una capa cruzada a ~90°,
        nivel 3 una tercera más junta. Más capas y más juntas = más oscuro."""
        self.rayado(poligono, ang=ang, sep=sep, medio=medio, w=w, seed=seed, nervioso=0.25, presion=presion)
        if nivel >= 2:
            self.rayado(poligono, ang=ang + 90, sep=sep * 1.1, medio=medio, w=w, seed=seed + 1, nervioso=0.25,
                        presion=presion * 0.9)
        if nivel >= 3:
            self.rayado(poligono, ang=ang + 45, sep=sep * 0.8, medio=medio, w=w, seed=seed + 2, nervioso=0.3,
                        presion=presion * 0.85)

    def rayado(self, poligono, ang=45, sep=6.0, medio="hb", w=None, largo=1.0, seed=0, nervioso=0.0, presion=0.8,
               gancho=0.15):
        """Rayado suelto dentro de un polígono (shapely): trazos paralelos que afinan, con largos y ángulos que varían."""
        from shapely.geometry import LineString
        rng = random.Random(seed)
        minx, miny, maxx, maxy = poligono.bounds
        cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
        D = math.hypot(maxx - minx, maxy - miny)
        t = -D / 2
        while t < D / 2:
            a = math.radians(ang + rng.uniform(-3, 3) * (1 + nervioso * 3))
            ux, uy, vx, vy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
            px, py = cx + vx * t, cy + vy * t
            ln = LineString([(px - ux * D, py - uy * D), (px + ux * D, py + uy * D)]).intersection(poligono)
            for g in getattr(ln, "geoms", [ln]):
                if g.is_empty or g.length < 4:
                    continue
                (x0, y0), (x1, y1) = g.coords[0], g.coords[-1]
                k0 = rng.uniform(0, 0.15) ; k1 = rng.uniform(0.75, 1.0) * largo
                pa = (x0 + (x1 - x0) * k0, y0 + (y1 - y0) * k0)
                pb = (x0 + (x1 - x0) * k1, y0 + (y1 - y0) * k1)
                mid = ((pa[0] + pb[0]) / 2 + vx * rng.uniform(-1, 1) * nervioso * 4, (pa[1] + pb[1]) / 2 + vy * rng.uniform(-1, 1) * nervioso * 4)
                pts = [pa, mid, pb]
                if rng.random() < gancho:       # gancho: al levantar, la punta vuelve 2–4 px de costado
                    hk = rng.uniform(2, 4) * rng.choice((-1, 1))
                    pts.append((pb[0] - ux * 3 + vx * hk, pb[1] - uy * 3 + vy * hk))
                self.trazo(pts, medio, w=w, presion=presion * rng.uniform(0.8, 1.1), seed=rng.random())
            t += sep * rng.uniform(0.75, 1.25)

    def rayado_forma(self, pts, lado=1, n=5, sep=5.0, medio="hb", w=1.0, seed=0, presion=0.75, gancho=0.12,
                     cobertura=(0.45, 0.85)):
        """Rayado que SIGUE la forma: líneas paralelas al contorno, corridas hacia adentro (del lado `lado`),
        cada una más corta que la anterior; así la sombra envuelve el volumen en vez de cortarlo en diagonal."""
        rng = random.Random(seed)
        c = self._spline(pts, False, step=3.0)
        S = [0.0]
        for a, b in zip(c, c[1:]):
            S.append(S[-1] + math.dist(a, b))
        L = S[-1]
        for k in range(n):
            o = lado * (sep * (k + 1) + rng.uniform(-1, 1))
            frac = rng.uniform(*cobertura) * (1 - k / (n + 1))
            mid = rng.uniform(0.35, 0.65) * L
            a0, a1 = mid - frac * L / 2, mid + frac * L / 2
            seg = []
            for i, (x, y) in enumerate(c):
                if a0 <= S[i] <= a1:
                    p, q = c[max(0, i - 2)], c[min(len(c) - 1, i + 2)]
                    dx, dy = q[0] - p[0], q[1] - p[1]
                    mm = math.hypot(dx, dy) or 1
                    seg.append((x - dy / mm * o, y + dx / mm * o))
            if len(seg) > 2:
                seg = seg[::2]
                if rng.random() < gancho:
                    x1, y1 = seg[-1]; x0, y0 = seg[-2]
                    seg.append((x1 + (y1 - y0) * 0.6 * lado, y1 - (x1 - x0) * 0.6 * lado))
                self.trazo(seg, medio, w=w, presion=presion * rng.uniform(0.85, 1.05), seed=rng.random())

    def sombra_gris(self, pts, lado=1, sep=6.0, seed=0, cobertura=(0.55, 0.9), w=None, presion=0.9):
        """Sombra tipo TED v22: una o dos pasadas anchas de gris suave pegadas al contorno por dentro, que no
        cubren todo el largo."""
        rng = random.Random(seed)
        c = self._spline(pts, False, step=3.0)
        S = [0.0]
        for a, b in zip(c, c[1:]):
            S.append(S[-1] + math.dist(a, b))
        L = S[-1]
        W = w or MEDIOS["gris"]["w"]
        a0 = rng.uniform(0, 1 - cobertura[1]) * L
        a1 = a0 + rng.uniform(*cobertura) * L
        seg = []
        for i, (x, y) in enumerate(c):
            if a0 <= S[i] <= a1:
                p, q = c[max(0, i - 2)], c[min(len(c) - 1, i + 2)]
                dx, dy = q[0] - p[0], q[1] - p[1]
                mm = math.hypot(dx, dy) or 1
                o = lado * (W + sep)
                seg.append((x - dy / mm * o, y + dx / mm * o))
        if len(seg) > 2:
            self.trazo(seg[::2], "gris", w=W, presion=presion, seed=rng.random(), temblor=1.5, onda=120)
            # segunda pasada: más corta, un poco más adentro y con otro ángulo de mano
            if len(seg) > 8 and rng.random() < 0.8:
                k0 = int(len(seg) * rng.uniform(0.1, 0.3)); k1 = int(len(seg) * rng.uniform(0.6, 0.9))
                o2 = lado * W * rng.uniform(0.5, 0.9)
                seg2 = []
                for i in range(k0, k1):
                    p, q = seg[max(0, i - 2)], seg[min(len(seg) - 1, i + 2)]
                    dx, dy = q[0] - p[0], q[1] - p[1]
                    mm = math.hypot(dx, dy) or 1
                    seg2.append((seg[i][0] - dy / mm * o2, seg[i][1] + dx / mm * o2))
                if len(seg2) > 2:
                    self.trazo(seg2[::2], "gris", w=W * 0.8, presion=presion * 0.9, seed=rng.random(), temblor=2.0,
                               onda=140)

    # ---------------- salida ----------------
    def esfumar(self, fuerza=0.22, sigma=5.0):
        """El grafito se corre con la mano: alrededor de las zonas oscuras queda un velo gris muy leve."""
        lum = self.img.mean(axis=2) / self.tono.mean()
        D = np.clip(1 - lum, 0, 1)
        B = ndi.gaussian_filter(D, sigma=sigma * self.ss)
        add = np.clip(B - D, 0, 1) * fuerza
        self.img *= (1 - add[..., None] * 0.9)

    def guardar(self, ruta, esfumado=None):
        if esfumado if esfumado is not None else (self.acabado == "lapiz"):
            self.esfumar()
        im = Image.fromarray((np.clip(self.img, 0, 1) * 255).astype(np.uint8), "RGB")
        im = im.resize((self.W, self.H), Image.LANCZOS)
        im.save(ruta)
        return ruta
