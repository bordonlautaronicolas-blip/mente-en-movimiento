"""Motor de trazo v2 — implementa estudio_trazo/ESPECIFICACION_ESTILO.md (§1, §2, §6).
Cada trazo es un polígono relleno alrededor de su línea central:
  centro   spline Catmull-Rom; esquinas netas por índice (corners=set) o todo recto (corners=True)
  presión  taper asimétrico inicio/fin (tmin>1 = gota) · variación lenta (var) · dirección (dir_amp) · curvatura (curv_amp)
           · engrosamiento en vértices (vtx)
  mano     temblor proporcional al largo (trem_len) con onda >= 0.8·L; tramos rectos con una sola comba (bow)
  borde    filtro por lapicera: aspereza (rough, rough_freq) y poros (pores, pore_freq anisótropo)
  extras   estrías internas (striae), grafito núcleo+halo (core), pasadas por forma (passes), opacidad
  cierre   'solape' | 'hueco' | 'tope' para contornos cerrados (nunca un loop perfecto)
Medidas en px para un dibujo de ~450 px (la hoja de 600 lo usa casi 1:1).
"""
import math, random

INK = "#0d0d0d"

_BASE = dict(w=2.0, tmin=1.0, tl=4, var=0.15, trem=0.4, wave=90, rough=0.0, rough_freq=0.35, pores=0.0,
             pore_freq="0.9 0.6", passes=1, color=INK, opacity=1.0, dir_amp=0.0, curv_amp=0.0, vtx=1.0, striae=0,
             core=False, trem_len=200, pass_jit=0.4, cierre="solape", serrucho=False, trem_hf=0.0, wave_hf=40)

PENS = {
    "pluma":      dict(w=1.85, tmin_ini=1.15, tl_ini=3, tmin_fin=1.15, tl_fin=2, var=0.15, trem=0.4, wave=90,
                       dir_amp=0.10, trem_len=200),
    "fineliner":  dict(w=2.9, tmin_ini=0.95, tl_ini=4, tmin_fin=0.72, tl_fin=12, var=0.15, trem=0.3, wave=120,
                       dir_amp=0.12),
    "monolinea_digital": dict(w=5.0, tmin_ini=0.95, tl_ini=4, tmin_fin=0.9, tl_fin=6, var=0.15, trem=0.9, wave=12,
                              serrucho=True),
    "plumin":     dict(w=0.8, tmin_ini=0.85, tl_ini=3, tmin_fin=0.6, tl_fin=6, var=0.15, trem=0.35, wave=40,
                       rough=0.4, rough_freq=0.6),
    "marcador":   dict(w=3.2, tmin_ini=0.75, tl_ini=6, tmin_fin=0.45, tl_fin=15, var=0.40, trem=0.4, wave=70,
                       rough=2.0, rough_freq=0.45, pores=0.0, curv_amp=0.4, dir_amp=0.12, striae=0, vtx=1.3, trem_hf=0.25, wave_hf=40,
                       cierre="hueco"),
    "pincel":     dict(w=3.0, tmin_ini=0.9, tl_ini=5, tmin_fin=0.72, tl_fin=8, var=0.32, trem=0.3, wave=90,
                       curv_amp=0.18, vtx=1.3, cierre="hueco"),
    "grueso":     dict(w=7.3, tmin_ini=0.96, tl_ini=3, tmin_fin=0.9, tl_fin=8, var=0.12, trem=0.4, wave=120,
                       rough=1.0, rough_freq=0.15, pores=0.0, curv_amp=0.12),
    "grafito":    dict(w=3.3, tmin_ini=0.8, tl_ini=8, tmin_fin=0.25, tl_fin=12, var=0.22, trem=0.5, wave=45,
                       rough=1.0, rough_freq=0.6, pores=0.0, pore_freq="1.1 0.5", color="#1c1c1f", dir_amp=0.12,
                       core=True, trem_hf=0.35, wave_hf=35),
    "birome":     dict(w=1.2, tmin_ini=1.25, tl_ini=2, tmin_fin=0.85, tl_fin=6, var=0.40, trem=0.3, wave=25,
                       rough=0.3, rough_freq=0.6, pores=0.03, color="#2a2030", opacity=0.85, trem_hf=0.3, wave_hf=25),
    "seca":       dict(w=4.5, tmin_ini=1.1, tl_ini=4, tmin_fin=0.55, tl_fin=14, var=0.45, trem=0.5, wave=60,
                       rough=1.5, rough_freq=0.10, pores=0.20, pore_freq="1.2 0.25", striae=5, cierre="hueco"),
    "boceto":     dict(w=1.2, tmin_ini=0.8, tl_ini=4, tmin_fin=0.3, tl_fin=8, var=0.15, trem=0.4, wave=80,
                       rough=0.3, rough_freq=0.5, passes=3, color="#141414", pass_jit=1.5),
    "cola":       dict(w=2.0, tmin_ini=1.0, tl_ini=2, tmin_fin=0.12, tl_fin=30),
    "letra_marcador": dict(w=5.5, tmin_ini=0.95, tl_ini=4, tmin_fin=0.88, tl_fin=6, var=0.12, trem=0.7, wave=60,
                           rough=1.4, rough_freq=0.15),
    "letra_palo": dict(w=2.0, tmin_ini=1.0, tl_ini=2, tmin_fin=1.0, tl_fin=2, var=0.10, trem=0.35, wave=120),
    "fibra":      dict(w=2.2, tmin_ini=0.9, tl_ini=5, tmin_fin=0.6, tl_fin=12, var=0.30, trem=0.6, wave=50,
                       rough=0.3, rough_freq=0.3),
    "sombra_gris": dict(w=6.0, tmin=1.0, tl=1, var=0.2, trem=0.3, wave=100, rough=1.5, rough_freq=0.3,
                        color="#A8A8A8", opacity=0.8),
}
# alias de la v1 (scripts anteriores)
PENS["monolinea"] = PENS["pluma"]


def P(pen):
    d = dict(_BASE)
    d.update(PENS[pen])
    d.setdefault("tmin_ini", d["tmin"]); d.setdefault("tmin_fin", d["tmin"])
    d.setdefault("tl_ini", d["tl"]); d.setdefault("tl_fin", d["tl"])
    return d


# ======================= filtros =======================
def _filter(fid, p, pores=None, pore_freq=None):
    # acabado de escaneo PRIMERO (borde de ~1 px y ganancia de tinta) para que no alise la aspereza que viene después
    parts = ['<feGaussianBlur in="SourceGraphic" stdDeviation="0.35" result="b"/>'
             '<feComponentTransfer in="b" result="s0"><feFuncA type="linear" slope="1.4" intercept="-0.15"/></feComponentTransfer>']
    src = "s0"
    if p["rough"]:
        parts.append(f'<feTurbulence type="fractalNoise" baseFrequency="{p["rough_freq"]}" numOctaves="2" seed="5" result="r"/>'
                     f'<feDisplacementMap in="{src}" in2="r" scale="{p["rough"]}" xChannelSelector="R" yChannelSelector="G" result="d"/>')
        src = "d"
    pr = p["pores"] if pores is None else pores
    if pr:
        t = 0.69 - 0.6 * pr
        fq = pore_freq or p["pore_freq"]
        parts.append(f'<feTurbulence type="fractalNoise" baseFrequency="{fq}" numOctaves="1" seed="11" result="n"/>'
                     f'<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -8 0 0 0 {8*t:.2f}" result="a"/>'
                     f'<feComposite in="{src}" in2="a" operator="in" result="p"/>')
    return (f'<filter id="{fid}" filterUnits="userSpaceOnUse" x="-3000" y="-3000" width="8000" height="8000">'
            + "".join(parts) + "</filter>")


def filters():
    out = []
    for name in PENS:
        p = P(name)
        out.append(_filter(f"pen-{name}", p))
        if p["core"]:
            out.append(_filter(f"pen-{name}-halo", p, pores=0.18, pore_freq="0.9 1.4"))
    return "".join(out)


# ======================= geometría =======================
def _spline(pts, closed=False, step=1.2):
    n = len(pts)
    if n < 2:
        return list(pts)
    if n == 2 and not closed:
        return _linear(pts, False, step)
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


def _linear(pts, closed=False, step=1.2):
    q = list(pts) + ([pts[0]] if closed else [])
    out = []
    for a, b in zip(q, q[1:]):
        m = max(1, int(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m) for k in range(m)]
    out.append(q[-1])
    return out


def _centerline(pts, closed, corners):
    """Devuelve (muestras, índices de muestra que son vértice, tramos rectos [(i0,i1)])."""
    if corners is True:
        q = list(pts) + ([pts[0]] if closed else [])
        c, vtx, segs = [], [], []
        for a, b in zip(q, q[1:]):
            i0 = len(c)
            m = max(1, int(math.dist(a, b) / 1.2))
            c += [(a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m) for k in range(m)]
            segs.append((i0, len(c)))
            vtx.append(i0)
        c.append(q[-1])
        return c, set(vtx[1:]) | ({0} if closed else set()), segs
    if corners:          # conjunto de índices de esquina
        idx = sorted(i for i in corners if 0 < i < len(pts) - 1)
        cuts = [0] + idx + [len(pts) - 1]
        c, vtx = [], set()
        for a, b in zip(cuts, cuts[1:]):
            sub = _spline(pts[a:b + 1], False)
            if c:
                vtx.add(len(c) - 1)
                sub = sub[1:]
            c += sub
        if closed:
            c += _linear([c[-1], c[0]])[1:]
        return c, vtx, []
    return _spline(pts, closed), set(), []


class _Noise1D:
    def __init__(self, rng, wave):
        self.c = [(rng.uniform(0.6, 1.4) * 2 * math.pi / (wave * m), rng.uniform(0, 6.28), 1 / m) for m in (1, 2.3, 5.1)]
        self.norm = sum(a for _, _, a in self.c)

    def __call__(self, s):
        return sum(math.sin(f * s + ph) * a for f, ph, a in self.c) / self.norm


def _cum(c):
    S = [0.0]
    for a, b in zip(c, c[1:]):
        S.append(S[-1] + math.dist(a, b))
    return S


def _apply_cierre(c, mode, rng, frac=None):
    """c es una curva cerrada muestreada (c[-1]≈c[0]); la convierte en abierta según el cierre."""
    S = _cum(c)
    L = S[-1]
    if mode == "tope":
        return c
    if mode == "hueco":
        f = frac if frac is not None else rng.uniform(0.03, 0.08)
        cut = L * (1 - f)
        return [p for p, s in zip(c, S) if s <= cut]
    # solape: seguir de largo 3–6 px por la tangente del inicio
    ext = rng.uniform(3, 6)
    extra = [p for p, s in zip(c[1:], S[1:]) if s <= ext]
    return c + extra


def stroke_path(pts, pen="pluma", closed=False, w=None, seed=0, corners=False, cierre=None, hueco=None,
                _core=False):
    p = P(pen)
    rng = random.Random(seed)
    W = (p["w"] if w is None else w) * (0.55 if _core else 1.0)
    c, vtx, segs = _centerline(pts, closed, corners)
    is_ring = False
    if closed:
        mode = cierre or p["cierre"]
        if mode == "anillo":
            is_ring = True
        else:
            c = _apply_cierre(c, mode, rng, hueco)
            closed = False
    if len(c) < 2:
        return ""
    S = _cum(c)
    L = S[-1] or 1
    trem = min(p["trem"] * min(1.0, L / p["trem_len"]), 0.006 * L) if not p["serrucho"] else p["trem"]
    wave = p["wave"] if p["serrucho"] else max(p["wave"], 0.8 * L)
    wob, wv, pr = _Noise1D(rng, wave), _Noise1D(rng, max(p["wave"] * 0.8, 0.6 * L)), _Noise1D(rng, 120)
    hf = _Noise1D(rng, p["wave_hf"])
    # rumbos y curvatura suavizada
    n = len(c)
    hd, nrm = [], []
    for i in range(n):
        a, b = c[max(0, i - 2)], c[min(n - 1, i + 2)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dx, dy) or 1
        hd.append(math.atan2(dy, dx))
        nrm.append((-dy / m, dx / m))
    curv = [0.0] * n
    for i in range(1, n - 1):
        dh = (hd[i + 1] - hd[i - 1] + math.pi) % (2 * math.pi) - math.pi
        ds = (S[i + 1] - S[i - 1]) or 1
        curv[i] = abs(dh) / ds
    win = 6
    cs = [sum(curv[max(0, i - win):i + win + 1]) / len(curv[max(0, i - win):i + win + 1]) for i in range(n)]
    cmax = max(cs) or 1
    cn = [v / cmax for v in cs]
    # comba por tramo recto
    bow = [0.0] * n
    for i0, i1 in segs:
        if i1 - i0 > 2:
            Ls = S[min(i1, n - 1)] - S[i0]
            b = rng.uniform(-0.015, 0.015) * Ls
            for i in range(i0, min(i1, n)):
                bow[i] = b * math.sin(math.pi * (S[i] - S[i0]) / (Ls or 1))
    def ss(e):
        return e * e * (3 - 2 * e) if e < 1 else 1.0
    vlist = sorted(vtx)
    left, right, widths = [], [], []
    for i, (x, y) in enumerate(c):
        s = S[i]
        if is_ring:
            taper = 1.0
        else:
            ti = p["tmin_ini"] + (1 - p["tmin_ini"]) * ss(s / max(1e-3, min(p["tl_ini"], L / 3)))
            tf = p["tmin_fin"] + (1 - p["tmin_fin"]) * ss((L - s) / max(1e-3, min(p["tl_fin"], L / 3)))
            taper = ti * tf
        width = W * taper * min(1.35, max(0.7, 1 + p["var"] * wv(s) * 1.6))
        width *= 1 + p["dir_amp"] * math.cos(hd[i] - math.radians(110))
        width *= 1 + p["curv_amp"] * (cn[i] - 0.5)
        if p["vtx"] > 1 and vlist:
            dv = min(abs(S[i] - S[v]) for v in vlist)
            width *= 1 + (p["vtx"] - 1) * max(0.0, 1 - dv / (1.5 * W))
        if _core:     # el núcleo del grafito se apaga donde baja la presión lenta
            width *= max(0.75, min(1.0, (pr(s) * 0.5 + 0.5 - 0.2) / 0.2))
        nx, ny = nrm[i]
        off = (0 if segs else trem * wob(s) + p["trem_hf"] * hf(s)) + bow[i]
        cx, cy = x + nx * off, y + ny * off
        left.append((cx + nx * width / 2, cy + ny * width / 2))
        right.append((cx - nx * width / 2, cy - ny * width / 2))
        widths.append(width)
    f = lambda q: f"{q[0]:.2f},{q[1]:.2f}"
    if is_ring:
        return "M " + " L ".join(map(f, left)) + " Z M " + " L ".join(map(f, reversed(right))) + " Z"

    def cap(pa, pb, center, k=10):     # semicírculo hacia AFUERA del trazo (corrige la v1)
        r = math.dist(pa, pb) / 2
        a0 = math.atan2(pa[1] - center[1], pa[0] - center[0])
        return [(center[0] + r * math.cos(a0 - math.pi * j / k), center[1] + r * math.sin(a0 - math.pi * j / k))
                for j in range(1, k)]
    endc = ((left[-1][0] + right[-1][0]) / 2, (left[-1][1] + right[-1][1]) / 2)
    stc = ((left[0][0] + right[0][0]) / 2, (left[0][1] + right[0][1]) / 2)
    poly = left + cap(left[-1], right[-1], endc) + list(reversed(right)) + cap(right[0], left[0], stc)
    stroke_path.last = (c, widths, cn)        # para estrías
    return "M " + " L ".join(map(f, poly)) + " Z"


def _striae(c, widths, cn, k, rng):
    """Estrías blancas finas en los tramos rápidos (curvatura baja)."""
    out = []
    n = len(c)
    for j in range(k):
        off = rng.uniform(-0.3, 0.3)
        i = rng.randint(0, 10)
        while i < n - 3:
            if cn[i] < 0.3 and rng.random() < 0.5:
                ln = rng.randint(15, 40)
                seg = []
                for t in range(i, min(n - 1, i + ln)):
                    a, b = c[max(0, t - 1)], c[min(n - 1, t + 1)]
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    m = math.hypot(dx, dy) or 1
                    seg.append((c[t][0] - dy / m * off * widths[t], c[t][1] + dx / m * off * widths[t]))
                if len(seg) > 2:
                    out.append(f'<path d="M {" L ".join(f"{x:.2f},{y:.2f}" for x, y in seg)}" fill="none" stroke="#000" '
                               f'stroke-width="{rng.uniform(0.3, 0.6):.2f}" stroke-linecap="round"/>')
                i += ln + rng.randint(4, 16)
            else:
                i += 3
    return "".join(out)


_MASK = [0]


def _xform(pts, rng, jit):
    cx = sum(x for x, _ in pts) / len(pts)
    cy = sum(y for _, y in pts) / len(pts)
    a = math.radians(rng.uniform(-1.5, 1.5))
    k = 1 + rng.uniform(-0.02, 0.02)
    tx, ty = rng.uniform(-jit, jit), rng.uniform(-jit, jit)
    return [(cx + k * ((x - cx) * math.cos(a) - (y - cy) * math.sin(a)) + tx,
             cy + k * ((x - cx) * math.sin(a) + (y - cy) * math.cos(a)) + ty) for x, y in pts]


def stroke(pts, pen="pluma", closed=False, w=None, seed=0, corners=False, cierre=None, hueco=None, color=None):
    """SVG de un trazo. `pts` puede ser una lista o una tupla (puntos, esquinas) devuelta por un gesto."""
    if isinstance(pts, tuple) and len(pts) == 2 and isinstance(pts[1], (set, frozenset)):
        pts, corners = pts
    p = P(pen)
    rng = random.Random(seed * 7 + 1)
    col = color or p["color"]
    out = []
    for k in range(p["passes"]):
        q = pts if k == 0 else _xform(pts, rng, p["pass_jit"])
        wk = (w or p["w"]) * (1 if k == 0 else 0.75)
        op = p["opacity"] * (1, 0.85, 0.7)[min(k, 2)]
        if p["core"]:
            halo = stroke_path(q, pen, closed, wk, seed + 31 * k, corners, cierre, hueco)
            core = stroke_path(q, pen, closed, wk, seed + 31 * k, corners, cierre, hueco, _core=True)
            out.append(f'<path d="{halo}" fill="{col}" opacity="{0.9 * op:.2f}" filter="url(#pen-{pen}-halo)"/>')
            out.append(f'<path d="{core}" fill="{col}" opacity="{0.95 * op:.2f}" filter="url(#pen-{pen})"/>')
            continue
        d = stroke_path(q, pen, closed, wk, seed + 31 * k, corners, cierre, hueco)
        fr = ' fill-rule="evenodd"' if (closed and (cierre or p["cierre"]) == "anillo") else ""
        mask = ""
        if p["striae"] and k == 0 and hasattr(stroke_path, "last"):
            st = _striae(*stroke_path.last, p["striae"], rng)
            if st:
                _MASK[0] += 1
                mid = f"st{_MASK[0]}"
                out.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="8000" height="8000">'
                           f'<rect x="-3000" y="-3000" width="8000" height="8000" fill="#fff"/>{st}</mask>')
                mask = f' mask="url(#{mid})"'
        blend = ' style="mix-blend-mode:multiply"' if p["opacity"] < 1 else ""
        out.append(f'<g{mask}{blend}><path d="{d}" fill="{col}"{fr} opacity="{op:.2f}" filter="url(#pen-{pen})"/></g>')
    return "".join(out)


def mass(d, pen="pluma", color=INK):
    """Mancha negra sólida (pelo, pantalón, café, hueco) con el borde de la lapicera."""
    return f'<path d="{d}" fill="{color}" filter="url(#pen-{pen})"/>'


def poly_d(pts, closed=True):
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts) + (" Z" if closed else "")


# ======================= gestos (§2) =======================
def _confine(x, y, h, cx, cy, rx, ry, rad, m0, gain):
    m = math.hypot((x - cx) / rx, (y - cy) / ry)
    if m > m0:
        want = math.atan2(cy - y, cx - x)
        diff = (want - h + math.pi) % (2 * math.pi) - math.pi
        return diff / rad * (m - m0) * gain
    return 0.0


def garabato_meandro(cx, cy, rx, ry, vueltas=8.0, seed=0, salida=None, lazo=0.16):
    """§2.1 Cuerda enredada (ref_20): curvatura suave SIN sesgo (lazos de radio ~lazo·R, curvas en S) + horquillas
    (giros de 2.2–3 rad) cada 0.15–0.3 del ancho + 15 % de codos angulosos + anti-círculo + rebote en el borde.
    Devuelve (puntos, esquinas). `salida`: el hilo sale por la periferia y llega a ese punto en el mismo trazo."""
    r = random.Random(seed)
    R = (rx + ry) / 2
    rad = lazo * R
    nk = _Noise1D(r, wave=2 * math.pi * rad * 1.3)
    paso = max(1.0, rad / 9)
    largo = vueltas * 2 * math.pi * R * 0.9
    a0 = r.uniform(0, 6.28)               # arranca cerca del borde (m≈0.7), no en el centro
    x, y = cx + 0.7 * rx * math.cos(a0), cy + 0.7 * ry * math.sin(a0)
    h = a0 + math.pi / 2
    occ = [[0] * 6 for _ in range(6)]
    inside = [[math.hypot((i + 0.5) / 3 - 1, (j + 0.5) / 3 - 1) < 0.95 for i in range(6)] for j in range(6)]
    pts, corners = [(x, y)], set()
    s, acc, sign = 0.0, 0.0, r.choice((-1, 1))
    next_ev = r.uniform(0.15, 0.3) * 2 * rx
    pulse = []
    while s < largo:
        k = (1.0 / rad) * 1.5 * nk(s)
        if s >= next_ev:
            sign = -sign if r.random() < 0.65 else sign
            tot = sign * r.uniform(2.2, 3.0)
            if r.random() < 0.15:
                h += tot * 0.5
                corners.add(len(pts) // 3)
                tot *= 0.5
            nsteps = max(2, int(r.uniform(0.06, 0.1) * 2 * rx / paso))
            pulse = [tot / nsteps] * nsteps
            acc = 0.0
            next_ev = s + r.uniform(0.15, 0.3) * 2 * rx
        dk = pulse.pop(0) / paso if pulse else 0.0
        if abs(acc) > 1.5 * math.pi:
            k -= math.copysign(0.8 / rad, acc)
        k += _confine(x, y, h, cx, cy, rx, ry, rad, 0.75, 8)
        # densidad pareja: empujar hacia la celda vecina menos visitada (grilla 6x6 sobre el bbox)
        gi = min(5, max(0, int((x - cx + rx) / (2 * rx) * 6)))
        gj = min(5, max(0, int((y - cy + ry) / (2 * ry) * 6)))
        occ[gj][gi] += 1
        best = None
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                ni, nj = gi + di, gj + dj
                if (di or dj) and 0 <= ni < 6 and 0 <= nj < 6 and inside[nj][ni]:
                    if best is None or occ[nj][ni] < best[0]:
                        best = (occ[nj][ni], ni, nj)
        if best:
            tx_ = cx - rx + (best[1] + 0.5) * 2 * rx / 6
            ty_ = cy - ry + (best[2] + 0.5) * 2 * ry / 6
            diff = (math.atan2(ty_ - y, tx_ - x) - h + math.pi) % (2 * math.pi) - math.pi
            k += math.copysign(0.35 / rad, diff) * min(1.0, abs(diff))
        dh = (k + dk) * paso
        h += dh
        acc += dh
        x += math.cos(h) * paso
        y += math.sin(h) * paso
        s += paso
        pts.append((x, y))
    pts = pts[::3]
    if salida:
        # cortar en el punto de la periferia más cercano a la salida y seguir en S hasta el destino
        best = max(range(len(pts) // 2, len(pts)), key=lambda i: -math.dist(pts[i], salida) +
                   0.6 * math.hypot((pts[i][0] - cx) / rx, (pts[i][1] - cy) / ry) * R)
        pts = pts[:best + 1]
        ex, ey = pts[-1]
        dx, dy = salida[0] - ex, salida[1] - ey
        Ls = math.hypot(dx, dy) or 1
        nx, ny = -dy / Ls, dx / Ls
        for t in (0.2, 0.4, 0.6, 0.8, 1.0):
            a = 0.1 * Ls * math.sin(t * 3 * math.pi) if t < 1 else 0
            pts.append((ex + dx * t + nx * a, ey + dy * t + ny * a))
    corners = {c for c in corners if c < len(pts) - 6}
    return pts, corners


def garabato_lazos(cx, cy, rx, ry, vueltas=26, seed=0, salida=None, cuerdas=True):
    """§2.2 Ovillo denso (ref_14): lazos de radio log-uniforme 0.15–0.6R, centro que salta (sin roseta), sentido que
    cambia cada 2–4 lazos, cuerdas ocasionales y 10 % de picos. Devuelve (puntos, esquinas)."""
    r = random.Random(seed)
    R = (rx + ry) / 2
    pts, corners = [], set()
    tx, ty = cx, cy
    ang = r.uniform(0, 6.28)
    sgn, cnt = r.choice((-1, 1)), r.randint(2, 4)
    for v in range(vueltas):
        a = r.uniform(0, 6.28)
        st = r.uniform(0.3, 0.6) * R
        tx, ty = tx + (cx - tx) * 0.15, ty + (cy - ty) * 0.15      # caminata con vuelta al centro: no se amontona en un borde
        tx, ty = tx + math.cos(a) * st, ty + math.sin(a) * st
        m = math.hypot((tx - cx) / rx, (ty - cy) / ry)
        if m > 0.8:
            tx, ty = cx + (tx - cx) / m * 0.8, cy + (ty - cy) / m * 0.8
        rr = R * math.exp(r.uniform(math.log(0.28), math.log(0.62)))
        asp, tilt = r.uniform(1, 1.3), r.uniform(-.3, .3)
        npt = r.randint(6, 9)
        cnt -= 1
        if cnt <= 0:
            sgn, cnt = -sgn, r.randint(2, 4)
        for i in range(npt):
            ang += sgn * 2 * math.pi / npt * r.uniform(.85, 1.15)
            jr = rr * r.uniform(0.88, 1.12)
            ex, ey = math.cos(ang) * jr * asp, math.sin(ang) * jr
            pts.append((tx + ex * math.cos(tilt) - ey * math.sin(tilt), ty + ex * math.sin(tilt) + ey * math.cos(tilt)))
            if r.random() < 0.04 / npt * 4:
                corners.add(len(pts) - 1)
        if cuerdas and r.random() < 0.15:      # cuerda en dirección al azar (no al centro: evita la estrella)
            ox, oy = pts[-1]
            ln = r.uniform(0.6, 1.0) * R
            a2 = r.uniform(0, 2 * math.pi)
            for t in (0.33, 0.66, 1.0):
                pts.append((ox + math.cos(a2) * ln * t + r.uniform(-2, 2), oy + math.sin(a2) * ln * t + r.uniform(-2, 2)))
            tx, ty = pts[-1]
    if salida:     # el hilo sale del lazo más bajo y cercano, en el mismo trazo, casi vertical
        best = max(range(int(len(pts) * 0.8), len(pts)), key=lambda i: pts[i][1] - 0.5 * abs(pts[i][0] - salida[0]))
        pts = pts[:best + 1]
        ex, ey = pts[-1]
        for t in (0.25, 0.5, 0.75, 1.0):
            pts.append((ex + (salida[0] - ex) * t + 0.025 * (salida[1] - ey) * math.sin(t * math.pi),
                        ey + (salida[1] - ey) * t))
        corners = {c for c in corners if c < best}
    return pts, corners


def garabato_orbitas(cx, cy, rx, ry, vueltas=16, seed=0, f_rng=(0.35, 1.0), ba_rng=(0.6, 1.0), tilt=0.25,
                     centrales=0):
    """§2.3 Elipses apiladas (caos en globo, ovillo chato ref_10)."""
    r = random.Random(seed)
    pts, ang = [], 0.0
    specs = [(r.uniform(*f_rng), r.uniform(*ba_rng)) for _ in range(vueltas)]
    specs += [(r.uniform(0.15, 0.2), r.uniform(0.6, 0.9)) for _ in range(centrales)]
    for f, ba in specs:
        a, b = rx * f, ry * f * ba
        ox, oy = r.uniform(-.15, .15) * rx, r.uniform(-.15, .15) * ry
        tl = r.uniform(-tilt, tilt)
        for i in range(10):
            ang += 2 * math.pi / 10
            ex, ey = math.cos(ang) * a, math.sin(ang) * b
            pts.append((cx + ox + ex * math.cos(tl) - ey * math.sin(tl), cy + oy + ex * math.sin(tl) + ey * math.cos(tl)))
    return pts


def garabato_espiral(cx, cy, R, vueltas=5, seed=0):
    """§2.4 Espiral del orden: paso radial constante 0.17R, aspecto 1.2:1, ±6 % de radio, salida tangente."""
    r = random.Random(seed)
    nz = _Noise1D(r, wave=3.0)
    pts = []
    r0 = 0.03 * R
    for i in range(int(vueltas * 24) + 1):
        th = i / 24 * 2 * math.pi
        rr = (r0 + 0.17 * R * th / (2 * math.pi)) * (1 + 0.06 * nz(th))
        pts.append((cx + 1.2 * rr * math.cos(-th), cy + rr * math.sin(-th)))
    return pts


def ovillo(cx, cy, R, pen="fineliner", seed=0, w=None, entrada=0.0):
    """§2.6 Bola de lana: contorno abierto + 3–4 bandas de arcos concéntricos con centro afuera; cada banda se esconde
    detrás de las anteriores (termina en T). Devuelve SVG."""
    r = random.Random(seed)
    p = P(pen)
    W = w or p["w"]
    uid = f"ov{seed}_{int(cx)}_{int(cy)}"
    out = [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="#fff"/>']
    bands = []
    thetas = [r.uniform(-10, 10), 60 + r.uniform(-10, 10), 120 + r.uniform(-10, 10), 90 + r.uniform(-8, 8)]
    for k, th in enumerate(thetas[:r.choice((3, 4))]):
        a = math.radians(th + 180)
        D = r.uniform(0.8, 1.2) * R
        ox, oy = cx + math.cos(a) * D, cy + math.sin(a) * D
        sp = 0.12 * R
        n = r.randint(4, 6)
        d0 = max(0.25 * R, D - R * r.uniform(0.2, 0.6))
        bands.append((ox, oy, d0, sp, n))
    for k, (ox, oy, d0, sp, n) in enumerate(bands):
        mid = f"{uid}m{k}"
        prev = "".join(f'<circle cx="{b[0]:.1f}" cy="{b[1]:.1f}" r="{b[2] + b[3] * (b[4] - 1) / 2:.1f}" fill="none" '
                       f'stroke="#000" stroke-width="{b[3] * (b[4] - 1) + W * 1.6:.1f}"/>' for b in bands[:k])
        out.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="8000" height="8000">'
                   f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R - W * 0.3:.1f}" fill="#fff"/>{prev}</mask><g mask="url(#{mid})">')
        ang0 = math.atan2(cy - oy, cx - ox)
        for j in range(n):
            rad = d0 + sum(sp * 1.06 ** q for q in range(j))
            sw = (0.9 - 0.08 * j)
            arc = [(ox + rad * math.cos(ang0 + t), oy + rad * math.sin(ang0 + t)) for t in
                   [(-sw + 2 * sw * q / 14) * (R * 1.3 / rad) for q in range(15)]]
            out.append(stroke(arc, pen, w=W * 0.8, seed=seed * 50 + k * 7 + j))
        out.append("</g>")
    a0 = entrada + r.uniform(-.2, .2)
    circ = [(cx + R * math.cos(a0 + 0.35 + t / 20 * (2 * math.pi - 0.5)), cy + R * math.sin(a0 + 0.35 + t / 20 * (2 * math.pi - 0.5)))
            for t in range(21)]
    out.append(stroke(circ, pen, w=W, seed=seed + 99))
    return "".join(out)


def escombros(cx, cy, R, pen="grueso", seed=0, w=None, n=None):
    """§2.8 Satélites alrededor del ovillo: puntos, rayitas tangenciales y glifos en 270° arriba."""
    r = random.Random(seed)
    W = w or P(pen)["w"]
    n = n or r.randint(12, 20)
    out = []
    a = math.radians(-225)
    for i in range(n):
        a += math.radians(270 / n) * r.uniform(0.4, 1.6)
        d = R * r.uniform(1.05, 1.5)
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        kind = r.random()
        if kind < 0.5:
            rr = W * (r.uniform(0.5, 0.75) if i != 3 else 1.5)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.1f}" fill="{INK}" filter="url(#pen-{pen})"/>')
        elif kind < 0.88:
            ln = W * r.uniform(3, 7) / 2
            t = a + math.pi / 2 + math.radians(r.uniform(-30, 30))
            out.append(stroke([(x - math.cos(t) * ln, y - math.sin(t) * ln), (x + math.cos(t) * ln, y + math.sin(t) * ln)],
                              pen, w=W * 0.8, seed=seed + i))
        else:
            g = 0.12 * R
            glyph = r.choice(["0", "inf", "S"])
            rot = math.radians(r.uniform(-40, 40))
            if glyph == "0":      # cero abierto
                q = [(g * .5 * math.cos(t / 9 * 5.6 + .4), g * .8 * math.sin(t / 9 * 5.6 + .4)) for t in range(10)]
            elif glyph == "inf":  # lemniscata
                q = [(g * .8 * math.cos(t / 10 * 6.283) / (1 + math.sin(t / 10 * 6.283) ** 2),
                      g * .8 * math.sin(t / 10 * 6.283) * math.cos(t / 10 * 6.283) / (1 + math.sin(t / 10 * 6.283) ** 2))
                     for t in range(11)]
            else:                 # S
                q = [(g * .45 * math.cos(a), -g * .5 + g * .25 * math.sin(a)) for a in (0.3, 1.6, 3.1)] + \
                    [(g * .45 * math.cos(a), g * .25 + g * .25 * math.sin(a)) for a in (-1.6, 0.0, 1.6, 2.9)]
            q = [(x + u * math.cos(rot) - v * math.sin(rot), y + u * math.sin(rot) + v * math.cos(rot)) for u, v in q]
            out.append(stroke(q, pen, w=W * .7, seed=i))
    return "".join(out)


def rayado(clip_d, box, ang=45, gap=3.2, w=0.8, nervioso=False, seed=0, uid="r"):
    """§2.10 Rayado de pluma (sombra): rayas paralelas recortadas por la silueta, con flick al final."""
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    L = math.hypot(x1 - x0, y1 - y0)
    out = [f'<clipPath id="{uid}"><path d="{clip_d}"/></clipPath><g clip-path="url(#{uid})">']
    t = -L / 2
    while t < L / 2:
        a = math.radians(ang + r.uniform(-10, 10) if nervioso else ang + r.uniform(-3, 3))
        ux, uy, vx, vy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        px, py = cx + vx * t, cy + vy * t
        out.append(stroke([(px - ux * L / 2, py - uy * L / 2), (px + ux * L / 2, py + uy * L / 2)], "cola", w=w, seed=seed + int(t * 10)))
        t += gap * r.uniform(0.8, 1.2)
    out.append("</g>")
    return "".join(out)


def mano_pinza(x, y, palma=60.0, hilo=None, pen="grafito", w=None, seed=0, largo_brazo=160):
    """§3.4 pose 'pinza' (ref_17): una sola polilínea abierta: muñeca izq -> palma -> lazo pulgar-índice (por donde
    pasa el hilo) -> 3 dedos salchicha -> palma -> muñeca der. (x, y) = centro del lazo. Devuelve SVG."""
    r = random.Random(seed)
    P_ = palma
    d = 0.45 * P_
    lx, ly = x, y
    ant = 0.38 * P_                      # medio ancho del antebrazo
    bx = x + 0.15 * P_                   # eje de la muñeca
    pts, corners = [], set()
    pts += [(bx - ant, y + largo_brazo), (bx - ant, y + 0.9 * P_), (bx - ant - 0.08 * P_, y + 0.45 * P_)]
    # lazo pulgar-índice (elipse 1:0.85), arranca abajo a la izquierda y da una vuelta
    for k in range(11):
        a = math.radians(140) - k / 10 * 2 * math.pi
        pts.append((lx + d / 2 * math.cos(a), ly + d / 2 * 0.85 * math.sin(a)))
    # tres dedos salchicha apilados hacia la derecha-abajo
    fw = 0.3 * P_
    base_x = lx + d / 2
    for i, (ln, ang) in enumerate(((1.05, 0), (0.95, 8), (0.75, 18))):
        L = 2.5 * fw * ln
        cy_ = ly + d * 0.35 + i * fw * 0.95
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        bxl, byl = base_x, cy_
        f5 = [(bxl, byl - fw / 2), (bxl + ux * L * .6 - nx * fw / 2, byl + uy * L * .6 - fw / 2),
              (bxl + ux * L, byl + uy * L), (bxl + ux * L * .6 + nx * fw / 2, byl + uy * L * .6 + fw / 2)]
        pts += f5
        corners.add(len(pts))            # valle entre dedos
        pts.append((bxl + fw * 0.1, byl + fw / 2))
    pts += [(bx + ant + 0.05 * P_, y + 0.95 * P_), (bx + ant, y + 1.2 * P_), (bx + ant, y + largo_brazo)]
    poly = poly_d(pts)
    out = [f'<path d="{poly}" fill="#fff"/>', stroke((pts, corners), pen, w=w, seed=seed)]
    return "".join(out)
