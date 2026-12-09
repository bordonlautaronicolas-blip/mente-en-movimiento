"""Títeres de deformación (puppet warp) para animar capas dibujadas por el motor, sin redibujarlas.

Cada capa es un sprite (transmitancia + máscara de oclusión) en coordenadas de unidad del SVG.
Un `Rig` reparte la capa entre huesos con pesos suaves (regiones con pluma) y jerarquía padre→hijo;
por cuadro se calcula el campo de desplazamiento por mezcla lineal de transformaciones (LBS) en una grilla
gruesa y se invierte por punto fijo para muestrear el sprite (cv2.remap). Así el rayado y las líneas viajan
pegados a la forma (G7: «hatching asociado a formas en movimiento») y las articulaciones se doblan sin
cortes de recorte.

También: vibración de línea (line boil) como desplazamiento suave pegado a la forma, que cambia cada
2 cuadros entre 3 variantes, y niveles mip para no generar aliasing al achicar.
"""
import math

import cv2
import numpy as np

W, H = 1920, 1080


# ---------------------------------------------------------------- curvas de tiempo
def c01(x):
    return min(1.0, max(0.0, x))


def suave(x):
    x = c01(x)
    return x * x * (3 - 2 * x)


def io3(x):
    x = c01(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def sale3(x):
    x = c01(x)
    return 1 - (1 - x) ** 3


def entra3(x):
    x = c01(x)
    return x ** 3


def sale_atras(x, s=1.6):
    x = c01(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def kf(t, claves):
    """Valor por claves [(t0, v0), (t1, v1, curva), ...]; la curva del tramo es la de la clave de llegada."""
    if t <= claves[0][0]:
        return claves[0][1]
    for a, b in zip(claves, claves[1:]):
        if t <= b[0]:
            f = b[2] if len(b) > 2 else io3
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * f(u)
    return claves[-1][1]


# ---------------------------------------------------------------- sprites
class Sprite:
    """Transmitancia uint8 HxWx3 (255 = papel) y tapa uint8 HxW, con niveles mip (INTER_AREA)."""

    def __init__(self, T, tapa, K, off):
        self.K, self.off = float(K), (float(off[0]), float(off[1])) if np.ndim(off) else (float(off), float(off))
        if T.dtype != np.uint8:
            T = (np.clip(T, 0, 1) * 255).round().astype(np.uint8)
        if tapa.dtype != np.uint8:
            tapa = (np.clip(tapa, 0, 1) * 255).round().astype(np.uint8)
        h, w = tapa.shape
        self.niveles = [(1.0, T, tapa)]
        f = 1.0
        while f > 0.2:
            f *= 0.7071
            size = (max(8, int(round(w * f))), max(8, int(round(h * f))))
            self.niveles.append((size[0] / w, cv2.resize(T, size, interpolation=cv2.INTER_AREA),
                                 cv2.resize(tapa, size, interpolation=cv2.INTER_AREA)))

    def nivel(self, escala):
        """Nivel mip para `escala` px de pantalla por px del sprite (el más chico que no pierda detalle)."""
        elegido = self.niveles[0]
        for n in self.niveles:
            if n[0] >= escala * 0.92:
                elegido = n
        return elegido


# ---------------------------------------------------------------- rig
def _mat(piv, rot=0.0, tx=0.0, ty=0.0, sx=1.0, sy=1.0, **_):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    px, py = piv
    A = np.array([[c * sx, -s * sy, 0], [s * sx, c * sy, 0], [0, 0, 1]], np.float64)
    A[0, 2] = px + tx - (A[0, 0] * px + A[0, 1] * py)
    A[1, 2] = py + ty - (A[1, 0] * px + A[1, 1] * py)
    return A


class Rig:
    """huesos: lista ordenada (padres antes que hijos) de dict(nombre, padre, piv, region, pluma).
    region: lista de polígonos en unidades, o función f(X, Y) -> influencia 0..1, o None (raíz)."""

    def __init__(self, huesos, caja, paso=5.0, semilla=0):
        self.huesos = huesos
        self.idx = {h["nombre"]: i for i, h in enumerate(huesos)}
        x0, y0, x1, y1 = caja
        self.x0, self.y0, self.paso = float(x0), float(y0), float(paso)
        gw, gh = int(math.ceil((x1 - x0) / paso)) + 1, int(math.ceil((y1 - y0) / paso)) + 1
        self.X, self.Y = np.meshgrid(x0 + np.arange(gw) * paso, y0 + np.arange(gh) * paso)
        self.caja = (x0, y0, x0 + (gw - 1) * paso, y0 + (gh - 1) * paso)
        self.infl = [self._influencia(h) for h in huesos]
        self._pesos = {}
        rng = np.random.default_rng(semilla)
        self.vibra = []                                       # 3 campos de vibración suaves, desvío 1
        for _ in range(3):
            n = rng.standard_normal((gh, gw, 2)).astype(np.float32)
            n = cv2.GaussianBlur(n, (0, 0), sigmaX=max(1.0, 7.0 / paso))
            self.vibra.append(n / (n.std() + 1e-6))

    def _influencia(self, h):
        reg = h.get("region")
        if reg is None:
            return np.ones_like(self.X, np.float32)
        if callable(reg):
            return np.clip(reg(self.X, self.Y), 0, 1).astype(np.float32)
        # polígonos rasterizados a 1 unidad, distancia con signo y pluma
        x0, y0, x1, y1 = self.caja
        ww, hh = int(x1 - x0) + 1, int(y1 - y0) + 1
        m = np.zeros((hh, ww), np.uint8)
        for poly in reg:
            if len(poly) == 3 and not isinstance(poly[0], (tuple, list)):     # círculo (cx, cy, r)
                cv2.circle(m, (int(poly[0] - x0), int(poly[1] - y0)), int(poly[2]), 255, -1)
            else:
                cv2.fillPoly(m, [np.array([(x - x0, y - y0) for x, y in poly], np.int32)], 255)
        din = cv2.distanceTransform(m, cv2.DIST_L2, 5)
        dout = cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)
        sd = din - dout
        f = float(h.get("pluma", 20.0))
        a = np.clip((sd + f) / (2 * f), 0, 1)
        a = a * a * (3 - 2 * a)
        gx = ((self.X - x0)).astype(np.float32)
        gy = ((self.Y - y0)).astype(np.float32)
        return cv2.remap(a.astype(np.float32), gx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def pesos(self, excluir=frozenset()):
        if excluir in self._pesos:
            return self._pesos[excluir]
        w = [None] * len(self.huesos)
        for i, h in enumerate(self.huesos):
            if h.get("padre") is None:
                w[i] = self.infl[i].copy()
                continue
            if h["nombre"] in excluir:
                w[i] = np.zeros_like(self.infl[i])
                continue
            p = self.idx[h["padre"]]
            w[i] = self.infl[i] * w[p]
            w[p] = w[p] - w[i]
        self._pesos[excluir] = w
        return w

    def mundo(self, pose):
        M = {}
        for h in self.huesos:
            L = _mat(h["piv"], **pose.get(h["nombre"], {}))
            M[h["nombre"]] = L if h.get("padre") is None else M[h["padre"]] @ L
        return M

    def campo(self, pose, excluir=frozenset(), extra=None):
        """Desplazamiento (gh, gw, 2) en unidades: punto de reposo -> punto deformado."""
        M = self.mundo(pose)
        w = self.pesos(frozenset(excluir))
        X, Y = self.X, self.Y
        dx = np.zeros_like(X, np.float64)
        dy = np.zeros_like(Y, np.float64)
        for i, h in enumerate(self.huesos):
            A = M[h["nombre"]]
            wi = w[i]
            if not np.any(wi):
                continue
            dx += wi * (A[0, 0] * X + A[0, 1] * Y + A[0, 2])
            dy += wi * (A[1, 0] * X + A[1, 1] * Y + A[1, 2])
        D = np.dstack([dx - X, dy - Y]).astype(np.float32)
        if extra is not None:
            ex, ey = extra(X, Y)
            D[..., 0] += ex
            D[..., 1] += ey
        return D


# ---------------------------------------------------------------- cámara y muestreo
class Camara:
    def __init__(self, cx, cy, z, shx=0.0, shy=0.0):
        self.cx, self.cy, self.z, self.shx, self.shy = cx, cy, z, shx, shy

    def a_pantalla(self, x, y):
        return (x - self.cx) * self.z + W / 2 + self.shx, (y - self.cy) * self.z + H / 2 + self.shy

    def a_escena(self, sx, sy):
        return (sx - W / 2 - self.shx) / self.z + self.cx, (sy - H / 2 - self.shy) / self.z + self.cy


def afin(s=1.0, tx=0.0, ty=0.0, piv=(0.0, 0.0), sx=None, sy=None):
    """Matriz 3x3 de la capa (unidades locales -> escena): escala alrededor de piv y traslación."""
    sx = s if sx is None else sx
    sy = s if sy is None else sy
    return np.array([[sx, 0, piv[0] * (1 - sx) + tx], [0, sy, piv[1] * (1 - sy) + ty], [0, 0, 1]], np.float64)


def _muestrear_campo(D, rig, px, py):
    gx = ((px - rig.x0) / rig.paso).astype(np.float32)
    gy = ((py - rig.y0) / rig.paso).astype(np.float32)
    return cv2.remap(D, gx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _distintas(mats, tol_lin=0.004, tol_tr=0.6):
    out = []
    for M in mats:
        if all(np.abs(M[:2, :2] - N[:2, :2]).max() > tol_lin or np.abs(M[:2, 2] - N[:2, 2]).max() > tol_tr
               for N in out):
            out.append(M)
    return out


def muestrear(spr, cam, A=None, rig=None, D=None, vibra=None, caja=None, margen=90, mats=None):
    """Devuelve (roi, T float32 hxwx3, a float32 hxw) de la capa en pantalla. roi = (x0, y0, x1, y1).
    vibra = (indice 0..2, amplitud en px de pantalla) o None.
    mats: transformaciones de mundo de los huesos (rig.mundo(pose).values()). La deformación no es
    inyectiva (un punto de pantalla puede venir de la cabeza bajada y, a la vez, del papel vacío), así
    que se busca una preimagen por hueso (inversa rígida + punto fijo), se aceptan las que cierran
    (|p + D(p) - r| < 0,8 px) y se combinan como tinta: mínimo de T, máximo de tapa."""
    A = np.eye(3) if A is None else A
    caja = caja or (rig.caja if rig is not None else None)
    x0, y0, x1, y1 = caja
    esq = np.array([[x0, y0, 1], [x1, y0, 1], [x0, y1, 1], [x1, y1, 1]], np.float64) @ A.T
    sx, sy = cam.a_pantalla(esq[:, 0], esq[:, 1])
    rx0, ry0 = int(max(0, np.floor(sx.min() - margen))), int(max(0, np.floor(sy.min() - margen)))
    rx1, ry1 = int(min(W, np.ceil(sx.max() + margen))), int(min(H, np.ceil(sy.max() + margen)))
    if rx1 <= rx0 or ry1 <= ry0:
        return None
    ys, xs = np.mgrid[ry0:ry1, rx0:rx1].astype(np.float32)
    qx, qy = cam.a_escena(xs, ys)
    Ai = np.linalg.inv(A)
    rx_ = (Ai[0, 0] * qx + Ai[0, 1] * qy + Ai[0, 2]).astype(np.float32)
    ry_ = (Ai[1, 0] * qx + Ai[1, 1] * qy + Ai[1, 2]).astype(np.float32)
    escala_capa = math.sqrt(abs(np.linalg.det(A[:2, :2])))
    candidatos = []
    if D is None:
        candidatos.append((rx_, ry_, None))
    else:
        tol = 0.8 / (cam.z * escala_capa)
        for M in _distintas(list(mats) if mats is not None else [np.eye(3)]):
            Mi = np.linalg.inv(M)
            px = (Mi[0, 0] * rx_ + Mi[0, 1] * ry_ + Mi[0, 2]).astype(np.float32)
            py = (Mi[1, 0] * rx_ + Mi[1, 1] * ry_ + Mi[1, 2]).astype(np.float32)
            for k in range(14):                             # punto fijo: p + D(p) = r
                d = _muestrear_campo(D, rig, px, py)
                if k < 7:
                    px, py = rx_ - d[..., 0], ry_ - d[..., 1]
                else:                                       # amortiguado: converge donde la malla se comprime
                    px, py = 0.5 * px + 0.5 * (rx_ - d[..., 0]), 0.5 * py + 0.5 * (ry_ - d[..., 1])
            d = _muestrear_campo(D, rig, px, py)
            res = np.hypot(px + d[..., 0] - rx_, py + d[..., 1] - ry_)
            candidatos.append((px, py, res < tol, res))
        # donde ningún hueso cierra, no se deja papel: se usa el candidato de menor residuo
        hueco = ~np.logical_or.reduce([c[2] for c in candidatos])
        if hueco.any():
            mejor = np.argmin(np.stack([c[3] for c in candidatos]), axis=0)
            for i, c in enumerate(candidatos):
                c[2][hueco & (mejor == i)] = True
        candidatos = [c[:3] for c in candidatos if c[2].any()]
    f, Tn, an = spr.nivel(cam.z * escala_capa / spr.K)
    T_out, a_out = None, None
    for px, py, ok in candidatos:
        if vibra is not None and rig is not None and vibra[1] > 0:
            amp = vibra[1] / (cam.z * escala_capa)          # px de pantalla -> unidades
            n = _muestrear_campo(rig.vibra[vibra[0]], rig, px, py)
            px, py = px + amp * n[..., 0], py + amp * n[..., 1]
        ux = ((spr.off[0] + px * spr.K) * f).astype(np.float32)
        uy = ((spr.off[1] + py * spr.K) * f).astype(np.float32)
        T = cv2.remap(Tn, ux, uy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
        a = cv2.remap(an, ux, uy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        if ok is not None:
            T[~ok] = 255
            a[~ok] = 0
        T_out = T if T_out is None else np.minimum(T_out, T)
        a_out = a if a_out is None else np.maximum(a_out, a)
    if T_out is None:
        return None
    return (rx0, ry0, rx1, ry1), T_out.astype(np.float32) / 255.0, a_out.astype(np.float32) / 255.0


def componer(img, fondo, capa, alfa=1.0, ocluir=True, tinta=1.0):
    """Multiplica la capa sobre img (in place). alfa: opacidad; tinta: intensidad del dibujo."""
    if capa is None or alfa <= 0:
        return
    (x0, y0, x1, y1), T, a = capa
    k = alfa * tinta
    sub = img[y0:y1, x0:x1]
    if ocluir:
        aa = (a * alfa)[..., None]
        sub[:] = sub * (1 - aa) + fondo[y0:y1, x0:x1] * aa
    if k < 1.0:
        T = 1.0 - k * (1.0 - T)
    sub *= T
