"""MODO HÍBRIDO: la FORMA la dibuja una persona y la EJECUCIÓN en lápiz la hace el motor (lapiz.py).

Entradas:
  - imagen (foto/escaneo de papel con marcador o lápiz oscuro, o PNG/JPG exportado de cualquier app): se extrae la
    LÍNEA CENTRAL de cada trazo (esqueleto), su GROSOR (transformada de distancia) y las MASAS negras (relleno);
  - SVG (Illustrator, Inkscape, Figma, Affinity): se leen los trazos y los rellenos.
Salida: el mismo dibujo rehecho a lápiz: línea principal con peso de luz y boceto debajo, sombra gris del lado de la
sombra en las formas cerradas grandes, masas de grafito y detalles finos.

Uso:
  python hibrido.py entrada.png [salida.png] [--acabado ted|lapiz] [--tam 1200] [--sin-sombra] [--sin-boceto]
  python hibrido.py entrada.svg [salida.png] ...
"""
import math, os, sys, random
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from shapely.geometry import Polygon, LineString, Point
import lapiz as Lz


# ============================================================ lectura de IMAGEN
def _vecinos(sk, y, x):
    H, W = sk.shape
    out = []
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if (dy or dx) and 0 <= y + dy < H and 0 <= x + dx < W and sk[y + dy, x + dx]:
                out.append((y + dy, x + dx))
    return out


def _trazar_esqueleto(sk):
    """Convierte el esqueleto (1 px) en polilíneas: recorre de nodo (punta o cruce) a nodo, y después los lazos."""
    ys, xs = np.nonzero(sk)
    deg = {}
    for y, x in zip(ys, xs):
        deg[(y, x)] = len(_vecinos(sk, y, x))
    nodos = {p for p, d in deg.items() if d != 2}
    visit = set()          # aristas visitadas (pares de píxeles)
    paths = []

    def seguir(a, b):
        path = [a, b]
        visit.add((a, b)); visit.add((b, a))
        prev, cur = a, b
        while cur not in nodos:
            nxt = [q for q in _vecinos(sk, *cur) if q != prev and (cur, q) not in visit]
            if not nxt:
                break
            q = nxt[0]
            visit.add((cur, q)); visit.add((q, cur))
            path.append(q)
            prev, cur = cur, q
        return path

    for n in nodos:
        for q in _vecinos(sk, *n):
            if (n, q) not in visit:
                paths.append(seguir(n, q))
    # lazos cerrados sin nodos
    restantes = {p for p in deg if deg[p] == 2}
    usados = {p for path in paths for p in path}
    for p in restantes - usados:
        if p in usados:
            continue
        nb = _vecinos(sk, *p)
        if not nb:
            continue
        path = [p, nb[0]]
        visit.add((p, nb[0])); visit.add((nb[0], p))
        prev, cur = p, nb[0]
        while True:
            nxt = [q for q in _vecinos(sk, *cur) if q != prev and (cur, q) not in visit]
            if not nxt:
                break
            q = nxt[0]
            visit.add((cur, q)); visit.add((q, cur))
            path.append(q)
            if q == p:
                break
            prev, cur = cur, q
        usados.update(path)
        paths.append(path)
    return [[(x, y) for y, x in path] for path in paths if len(path) >= 3]


def _unir_en_cruces(paths, tol=4.0, ang_max=40):
    """Une tramos que se tocan en un cruce y siguen la misma dirección (el esqueleto los corta en cada cruce)."""
    def dirf(p, extremo):
        q = p if extremo == "fin" else p[::-1]
        a, b = q[max(0, len(q) - 8)], q[-1]
        return math.atan2(b[1] - a[1], b[0] - a[0])
    cambio = True
    paths = [list(p) for p in paths]
    while cambio:
        cambio = False
        for i in range(len(paths)):
            if cambio:
                break
            for j in range(len(paths)):
                if i == j:
                    continue
                for ei in ("fin", "ini"):
                    for ej in ("ini", "fin"):
                        pi = paths[i][-1] if ei == "fin" else paths[i][0]
                        pj = paths[j][0] if ej == "ini" else paths[j][-1]
                        if math.dist(pi, pj) > tol:
                            continue
                        a1 = dirf(paths[i], ei)
                        a2 = dirf(paths[j], "fin" if ej == "fin" else "ini") + (math.pi if ej == "ini" else 0)
                        a2 = dirf(paths[j][::-1] if ej == "ini" else paths[j], "fin") + math.pi
                        d = abs((a1 - a2 + math.pi) % (2 * math.pi) - math.pi)
                        if d < math.radians(ang_max):
                            A = paths[i] if ei == "fin" else paths[i][::-1]
                            B = paths[j] if ej == "ini" else paths[j][::-1]
                            paths[i] = A + B[1:]
                            paths.pop(j)
                            cambio = True
                            break
                    if cambio:
                        break
                if cambio:
                    break
    return paths


def cargar_imagen(ruta, tam=1200, umbral=None, min_largo=12):
    """Devuelve (trazos, masas, (W, H)). trazos: [(puntos, grosor_px)], masas: [Polygon]."""
    from skimage.morphology import skeletonize, remove_small_objects, binary_opening, disk
    from skimage.filters import threshold_otsu
    im = Image.open(ruta).convert("L")
    k = tam / max(im.size)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    g = np.asarray(im, np.float32)
    # nivelar la iluminación de una foto de papel: dividir por el fondo suavizado
    fondo = ndi.grey_closing(g, size=(31, 31))
    fondo = ndi.gaussian_filter(fondo, 8)
    g = np.clip(g / np.maximum(fondo, 1) * 255, 0, 255)
    t = umbral if umbral is not None else min(threshold_otsu(g), 200)
    tinta = g < t
    tinta = remove_small_objects(tinta, 20)
    tinta = ndi.binary_fill_holes(tinta) & tinta | tinta
    dt = ndi.distance_transform_edt(tinta)
    sk = skeletonize(tinta)
    wsk = 2 * dt[sk]
    w_med = float(np.median(wsk)) if wsk.size else 3.0
    # masas: zonas mucho más anchas que la línea (pelo, huecos, sombras negras)
    r = max(2, int(w_med * 1.8))
    masa = binary_opening(tinta, disk(r))
    masas = []
    if masa.any():
        lab, n = ndi.label(masa)
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() < (w_med * 6) ** 2:
                continue
            ys, xs = np.nonzero(ndi.binary_dilation(m) & ~m)
            import cv2
            cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            for c in cs:
                pts = [(float(p[0][0]), float(p[0][1])) for p in c]
                if len(pts) > 6:
                    masas.append(Polygon(pts).buffer(0).simplify(1.0))
        sk = sk & ~ndi.binary_dilation(masa, iterations=int(w_med))
    paths = _trazar_esqueleto(sk)
    paths = _unir_en_cruces(paths)
    trazos = []
    for p in paths:
        L = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
        if L < min_largo:
            continue
        ls = LineString(p).simplify(0.8)
        pts = list(ls.coords)
        # grosor del trazo original (para elegir lapicera y peso)
        ws = [2 * dt[int(min(dt.shape[0] - 1, y)), int(min(dt.shape[1] - 1, x))] for x, y in p[::3]]
        trazos.append((pts, float(np.median(ws)) if ws else w_med))
    return trazos, masas, im.size


# ============================================================ lectura de SVG
def cargar_svg(ruta, tam=1200):
    from svgelements import SVG, Path, Shape
    svg = SVG.parse(ruta)
    trazos, masas = [], []
    xs, ys = [], []
    for el in svg.elements():
        if not isinstance(el, Shape):
            continue
        try:
            p = Path(el)
        except Exception:
            continue
        stroke_w = float(getattr(el, "stroke_width", 1.0) or 1.0)
        tiene_relleno = el.fill is not None and el.fill.value is not None and str(el.fill) not in ("none", "#ffffff",
                                                                                                   "white")
        tiene_trazo = el.stroke is not None and el.stroke.value is not None and str(el.stroke) != "none"
        for sub in p.as_subpaths():
            sp = Path(sub)
            L = sp.length(error=1e-2)
            if L < 2:
                continue
            n = max(8, int(L / 3))
            pts = [(pt.x, pt.y) for pt in (sp.point(i / n) for i in range(n + 1)) if pt is not None]
            if len(pts) < 2:
                continue
            xs += [q[0] for q in pts]; ys += [q[1] for q in pts]
            if tiene_relleno and not tiene_trazo and len(pts) > 4:
                masas.append(pts)
            else:
                trazos.append((pts, stroke_w))
    if not xs:
        return [], [], (tam, tam)
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    k = (tam * 0.86) / max(x1 - x0, y1 - y0, 1)
    ox, oy = tam * 0.07 - x0 * k, tam * 0.07 - y0 * k
    T = lambda pts: [(ox + x * k, oy + y * k) for x, y in pts]
    W, H = int((x1 - x0) * k + tam * 0.14), int((y1 - y0) * k + tam * 0.14)
    trazos = [(T(p), w * k) for p, w in trazos]
    masas = [Polygon(T(m)).buffer(0) for m in masas]
    return trazos, masas, (W, H)


# ============================================================ renderizado
def renderizar(trazos, masas, size, salida, acabado="ted", sombra=True, boceto=True, seed=1):
    W, H = size
    h = Lz.Hoja(W, H, seed=seed, acabado=acabado)
    rng = random.Random(seed)
    if not trazos and not masas:
        raise SystemExit("No se encontraron trazos en la entrada.")
    anchos = sorted(w for _, w in trazos) or [3.0]
    w_med = anchos[len(anchos) // 2]
    largos = sorted(sum(math.dist(a, b) for a, b in zip(p, p[1:])) for p, _ in trazos)
    largo_ref = largos[int(len(largos) * 0.6)] if largos else 100
    escala = max(W, H) / 900.0
    # 1) sombras grises (debajo de todo), del lado opuesto a la luz y hacia DENTRO de la forma.
    #    "Dentro" se estima con una máscara de la figura: se rasterizan las líneas, se cierran los huecos
    #    (también siluetas abiertas abajo) y se rellenan. Sirve para formas cerradas y para contornos partidos.
    if sombra:
        from skimage.draw import line as _sk_line
        from skimage.morphology import disk as _disk
        m = np.zeros((H, W), bool)
        for pts, w in trazos:
            for a, b in zip(pts, pts[1:]):
                rr, cc = _sk_line(int(a[1]), int(a[0]), int(b[1]), int(b[0]))
                ok = (rr >= 0) & (rr < H) & (cc >= 0) & (cc < W)
                m[rr[ok], cc[ok]] = True
        # bustos y figuras suelen quedar abiertos abajo: se cierra la base uniendo los extremos más bajos
        ys_, xs_ = np.nonzero(m)
        if len(ys_):
            y_max = ys_.max()
            banda = ys_ > y_max - 0.08 * H
            x0_, x1_ = xs_[banda].min(), xs_[banda].max()
            m[y_max, x0_:x1_ + 1] = True
        r = max(6, int(28 * escala))
        mp = np.pad(m, r + 2)
        mp = ndi.binary_closing(ndi.binary_dilation(mp, iterations=2), structure=_disk(r))
        dentro = ndi.binary_fill_holes(mp)[r + 2:-(r + 2), r + 2:-(r + 2)]

        def _en(x, y):
            xi, yi = int(round(x)), int(round(y))
            return 0 <= xi < W and 0 <= yi < H and dentro[yi, xi]

        off = 10 * escala
        for pts, w in trazos:
            L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
            if len(pts) < 8 or L < 90 * escala:
                continue
            marcas, lados = [], []
            for i in range(len(pts)):
                a, b = pts[max(0, i - 2)], pts[min(len(pts) - 1, i + 2)]
                dx, dy = b[0] - a[0], b[1] - a[1]
                mm = math.hypot(dx, dy) or 1
                nx, ny = -dy / mm, dx / mm                      # normal "izquierda"
                x, y = pts[i]
                izq, der = _en(x + nx * off, y + ny * off), _en(x - nx * off, y - ny * off)
                if izq == der:                                  # no es borde de figura
                    marcas.append(False); lados.append(0); continue
                s_in = 1 if izq else -1                         # lado interior
                ox, oy = -nx * s_in, -ny * s_in                 # normal exterior
                marcas.append(-(ox * Lz.LUZ[0] + oy * Lz.LUZ[1]) > 0.3)
                lados.append(s_in)
            # tramos continuos del lado de la sombra con el mismo lado interior
            tramo, lado_t = [], 0
            for p_, s_, l_ in list(zip(pts, marcas, lados)) + [(None, False, 0)]:
                if s_ and (not tramo or l_ == lado_t):
                    tramo.append(p_); lado_t = l_
                else:
                    if len(tramo) > 8 and sum(math.dist(a, b) for a, b in zip(tramo, tramo[1:])) > 60 * escala:
                        h.sombra_gris(tramo, lado=lado_t, sep=2 * escala, seed=rng.random() * 1e6,
                                      cobertura=(0.75, 0.95), w=10 * escala)
                    tramo = [p_] if s_ else []; lado_t = l_
    # 2) masas de grafito (pelo, huecos): relleno denso que sigue la forma
    for i, poly in enumerate(masas):
        if poly.is_empty:
            continue
        minx, miny, maxx, maxy = poly.bounds
        ang = -60 if (maxx - minx) > (maxy - miny) else 70
        # el relleno se hace en un polígono apenas encogido para que el borde lo defina la línea, no las puntas
        nucleo = poly.buffer(-1.5 * escala)
        if nucleo.is_empty:
            nucleo = poly
        h.rayado(nucleo, ang=ang, sep=2.2 * escala, medio="blando", w=2.4 * escala, seed=100 + i, nervioso=0.35,
                 presion=1.1)
        h.rayado(nucleo, ang=ang + 80, sep=3.2 * escala, medio="blando", w=2.0 * escala, seed=200 + i, nervioso=0.5,
                 presion=0.95)
        h.rayado(nucleo, ang=ang + 35, sep=4.5 * escala, medio="crayon", w=2.2 * escala, seed=250 + i, nervioso=0.5,
                 presion=0.8)
        geoms = getattr(poly, "geoms", [poly])
        for j, g in enumerate(geoms):
            borde = list(g.exterior.coords)[:-1]
            if len(borde) > 6:
                h.linea_mano(borde, "linea", w=max(1.4, w_med / 2.0), closed=True, seed=150 + i * 7 + j,
                             partir=260 * escala, peso_luz=0.45)
    # 3) líneas: los trazos largos/gruesos son la línea principal; los cortos/finos, detalle
    for i, (pts, w) in enumerate(sorted(trazos, key=lambda t: -sum(math.dist(a, b) for a, b in zip(t[0], t[0][1:])))):
        L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        cerrado = len(pts) > 6 and math.dist(pts[0], pts[-1]) < max(10, w * 3)
        principal = L >= largo_ref * 0.5 and w >= w_med * 0.7
        ww = max(1.0, min(4.0, w / 2.0))           # el grosor medido guía el ancho (radio en el motor)
        if principal:
            h.linea_mano(pts[:-1] if cerrado else pts, "linea", w=ww * 1.0, closed=cerrado, seed=300 + i,
                         partir=320 * escala, boceto=boceto and L > 120 * escala,
                         peso_luz=0.45 if cerrado else 0.0)
        else:
            h.trazo(pts, "blando", w=max(0.9, ww * 0.8), presion=0.95, seed=400 + i)
    h.guardar(salida)
    return salida


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__); return
    ent = args[0]
    sal = args[1] if len(args) > 1 else os.path.splitext(ent)[0] + "_lapiz.png"
    opt = sys.argv
    acab = opt[opt.index("--acabado") + 1] if "--acabado" in opt else "ted"
    tam = int(opt[opt.index("--tam") + 1]) if "--tam" in opt else 1200
    if ent.lower().endswith(".svg"):
        trazos, masas, size = cargar_svg(ent, tam)
    else:
        trazos, masas, size = cargar_imagen(ent, tam)
    print(f"{len(trazos)} trazos, {len(masas)} masas")
    print(renderizar(trazos, masas, size, sal, acabado=acab, sombra="--sin-sombra" not in opt,
                     boceto="--sin-boceto" not in opt))


if __name__ == "__main__":
    main()
