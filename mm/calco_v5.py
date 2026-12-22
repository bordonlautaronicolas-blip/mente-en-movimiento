"""CALCO v5 · ESTILO UNIFICADO «grafito» (pedido de la persona responsable, 9/12: «falta unificar el estilo»).
Sobre calco_v4.py, que queda intacto. Con P["grafito"] (por defecto) la pieza sale con el MISMO lenguaje que el perro
canónico (hibrido.renderizar): línea de lápiz + rayado de grafito sobre papel, en blanco y negro.
- la línea se calca igual que en v4 (variante D por defecto: grosor orgánico medido + líneas tenues);
- el tono raster de la lámina (lavados de color, grises, texturas) se reemplaza por rayado del motor según su
  oscuridad medida sin líneas: claro → papel; medio → una pasada (-55°, como las zonas del perro); oscuro → cruzado
  (+35°); muy oscuro → dos pasadas más densas. Los colores cuentan solo por su luminancia;
- las masas (pelo, siluetas negras) son masa de grafito como el pelo del perro: tres pasadas densas que siguen la
  forma y su borde a lápiz;
- las líneas de tinta de color se dibujan en grafito; papel del motor (el mismo tono que el video).
Umbrales en P: g_claro, g_medio, g_oscuro (tres pasadas) y g_negro (masa negra). Con CALCO_P='{"grafito": false}' sale igual que v4 (variante D).

CALCO v4 · prioridad TRAZO y PÍXELES (pedido de la persona responsable, 9/12). Sobre calco_v3.py, que queda intacto.

Cambios respecto de v3:
- cada línea larga es UN trazo continuo: linea_mano partía cada contorno en tramos con huecos chicos y repasos
  corridos (estilo lápiz a mano), que en un calco se ven como cortes;
- uniones sin muesca: el extremo de un trazo que toca otro no se afina (la punta afinada dejaba un hueco granulado
  en cada cruce; afinado leve P["union_t"]); si queda a menos de P["union"] px de la lámina de otro trazo, se extiende hasta tocarlo
  (peldaños que no llegaban a los largueros);
- puntas libres más limpias: el afinado de los extremos sueltos no baja de P["punta"] (antes 0,45 / 0,2: puntas
  deshilachadas);
- factor_w 0,64 → 0,61: sin cortes ni puntas afinadas la línea sumaba tinta (+1 a +8 % sobre la lámina);
  con 0,61 queda en ±4 %;
- salida en alta: se guarda el lienzo interno (2× = 1800 px de ancho) en vez de reducirlo a 900;
- relleno parejo: el tono claro se suaviza (mediana + gauss) para quitar manchas redondas y moteado; las masas no;
- guardia de uniones (revisión de ChatGPT en #24): un extremo solo se extiende si el tramo que lo separa del otro trazo
  es tinta en la lámina (≥ P["guardia_tinta"] de sus muestras). Si en la lámina hay papel, es una interrupción
  original: no se cierra y la punta queda libre. Cada pieza deja _registro_<id>.json con uniones hechas y rechazadas;
- organico (variante C, apagada por defecto): grosor y presión de cada punto medidos en la lámina (núcleo de la
  línea y oscuridad), suavizados a lo largo del trazo y acotados a [org_min, org_max] × la mediana del trazo, de
  modo que la variación nunca abre un corte. Sin temblor, sin ruido de presión ni cinemática inventada: la
  irregularidad sale solo de la fuente. Cerca de cada punta el grosor no pasa de la mediana (el núcleo se ensancha
  en los cruces) y los trazos se combinan por máximo: las uniones no forman «nudos» más oscuros;
- tenues (variante D, apagada por defecto): líneas finas y claras de la lámina (más claras que el umbral de tinta,
  p. ej. los hombros de las figuritas de la película) se detectan como oscuro angosto sobre su fondo (black top-hat
  de ~3 px de la lámina), angostas (< tenue_ancho), sobre papel (fondo ≥ tenue_fondo; no el borde de una mancha de
  tono), fuera de zonas de color, largas (≥ tenue_largo) y con largo propio (≥ tenue_lejos) lejos del halo de las
  líneas de tinta (así no
  se calca el anillo claro que rodea cada línea). Se calcan como línea con el medio de
  detalle y la presión de su contraste medido (0,55–1), en vez de quedar como mancha gris borrosa en el tono. Si un
  mismo trazo es en parte oscuro y en parte tenue (cabeza y hombros de una figurita), con organico el grosor y la
  presión se toman punto a punto en valor absoluto, para que la parte tenue no afine la oscura;
- probados y APAGADOS por defecto (empeoraban la forma o sumaban ruido): masa_nitida (relleno parejo dentro del
  contorno vectorizado: redondeaba los dientes de los engranajes y aplanaba el pelo) y enfocar_masas (unsharp).
  Límite: masas y rellenos no pueden ser más nítidos que la lámina (~200 px por celda); las líneas sí, son vectoriales.

CALCO v3 · sobre calco_v2.py (y calco.py), que quedan intactos. Segunda ronda de control (canal #7, 9/12).

Cambios respecto de v2:
- huecos chicos y cortos encerrados por la tinta (perforaciones de la cinta, ejes de carretes): el esqueleto
  los volvía cuentas o rulos. Esa zona no se calca como línea: queda en el tono, con los huecos de la fuente;
- masas y zonas perforadas no pasan por el filtro bilateral (conservan la textura de la fuente);
- líneas de tinta de color (cruces rojas): se dibujan con el color de su núcleo medido en la lámina, no en carbón,
  y el borrado
  cubre su halo; su borde de color ya no se calca como dos trazos paralelos (era el borde rosado).

CALCO v2 · ajustes técnicos de la revisión de ChatGPT (PR #22) sobre calco.py, que queda intacto.

Cambios respecto de calco.py (todos parametrizados en P):
- ampliación bicúbica (antes bilineal): esqueleto más fiel en detalles chicos;
- grosor medido sobre el núcleo oscuro de la línea, no sobre el halo del antialias; calibrado para que la
  cobertura de tinta iguale a la de la lámina (v1 tenía +20–37 %);
- el inpaint que borra las líneas cubre su halo: no quedan sombras grises a lo largo de los contornos;
- un «punto» tiene que ser redondo según sus ejes principales, no según su caja (un ojo cerrado en diagonal
  se dibujaba como punto);
- umbral más bajo para trazos cortos (los puntos quedan como en v1: con umbral bajo, un ojo cerrado se volvía punto);
- grano y grafito residual más contenidos: menos manchas sobre siluetas.

CALCO · copia una figura de una lámina TAL CUAL y la redibuja con el modelo Mente en Movimiento (mente.py).

Toma la caja de la ilustración (sin el texto de la celda), la amplía y separa:
- tinta fina: el esqueleto de cada línea se recorre como trazo, con el grosor relativo que tenía;
- masas negras: pelo, siluetas, pupilas;
- trama: zonas de rayado denso, como el perro, que se rehacen con rayado cruzado;
- color: cada zona se asigna al color más cercano de la paleta del YAML, con la carga medida;
- gris: sombras y lavados neutros.
Las formas, las poses y la composición son las de la lámina; cambia sólo la factura (línea, papel, lápiz de color).

Uso: python calco.py [id1,id2,...]      (ids de CELDAS)
"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize, disk
from skimage.color import rgb2lab
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
import mente as M

P = dict(interp=Image.BICUBIC, nucleo=0.42, factor_w=0.61, w_min=1.8, w_max=7.0, halo=1.25, largo_min=1.6,
         simpl=0.22, ak_min=0.075, grano=0.6,
         hueco_max=3.0, hueco_min=0.6, hueco_lado=4.0, hueco_zona=1.2, dist_tinta=20.0, union=1.6, union_t=0.8, punta=0.7, hd=True, suavizar_tono=1.6, masa_nitida=False, enfocar_masas=0.0, union_guardia=True, guardia_tinta=0.9,
         tenues=True, tenue_c=0.10, tenue_ancho=1.6, tenue_largo=4.0, tenue_lejos=2.0, tenue_fondo=0.85, organico=True, org_min=0.65, org_max=1.35, pres_min=0.85, pres_max=1.1, org_suave=2.5, halo_croma=2.2, grafito=True, g_claro=0.10, g_medio=0.30, g_oscuro=0.50, g_negro=0.45)
import json as _json
P.update(_json.loads(os.environ.get("CALCO_P", "{}")))          # pruebas: CALCO_P='{"factor_w": 0.6}'


def binary_opening(m, se):
    return ndi.binary_opening(m, structure=se)


def binary_closing(m, se):
    return ndi.binary_closing(m, structure=se, border_value=0)


def remove_small_objects(m, area):
    lab, n = ndi.label(m)
    if n == 0:
        return m
    t = np.bincount(lab.ravel())
    ok = t >= area
    ok[0] = False
    return ok[lab]


def llenar_huecos(m, area):
    """Rellena huecos más chicos que area (el moteado), conserva los grandes (brillos, ojos)."""
    return m | (~remove_small_objects(~m, area) & ~m) if area > 0 else m

AQUI = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.join(AQUI, "refs", "mente_en_movimiento")
SALIDA = os.environ.get("CALCO_SALIDA") or os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento_v5")

# id → (lámina, caja de la ilustración en px de la lámina). Fuente según el YAML (fuente_prioritaria / canónica).
H01 = os.path.join(REFS, "mm_biblioteca_metaforas.png")     # hoja 01 «Biblioteca de metáforas» (fuente prioritaria)
BAN = os.path.join(REFS, "mm_banco_metaforas.png")          # «Banco de metáforas visuales»
TRA = os.path.join(REFS, "mm_trabajo_6_paneles.png")        # «Metáforas de salud mental en el trabajo»
GA = os.path.join(REFS, "mm_guia_estilo_A.png")             # guía A · «Banco de metáforas visuales»
GB = os.path.join(REFS, "mm_guia_estilo_B.png")             # guía B · «Gran biblioteca de metáforas»
GC = os.path.join(REFS, "mm_guia_estilo_C.png")             # guía C · «Metáforas visuales por proceso o problema»

# id del YAML → (lámina, caja de la ilustración [, zonas a borrar]). Cada id sale de la lámina que muestra la versión
# canónica del YAML; las cajas no incluyen el texto de la celda (si un texto se mete, va en «borrar»).
CELDAS = {
    # el perro canónico es nuestro SVG del modo híbrido: se renderiza ese mismo archivo (tal cual)
    "depresion_perro_gigante": (os.path.join(AQUI, "estudio_lapiz", "hibrido", "plantillas", "perro_depresion.svg"), None),
    # hoja 01 · fila 1 «Experiencias y dificultades» (separadores x = 435, 627, 832, 1025, 1195, 1358)
    "depresion_arrastrando_bola": (H01, (236, 80, 431, 270)),          # alternativa del YAML
    "ansiedad_fabrica_futuros": (H01, (439, 80, 623, 270)),
    "rumiacion_pelicula": (H01, (631, 80, 828, 270)),
    "autocritica_corrector": (H01, (836, 80, 1021, 270)),
    "toc_sello": (H01, (1029, 80, 1191, 270)),
    "panico_alarma": (H01, (1200, 80, 1355, 268)),
    "trauma_ventana": (H01, (1362, 80, 1510, 270)),
    # hoja 01 · fila 2 «En el trabajo» (x = 344, 537, 766, 988, 1163, 1348); el burnout de esta fila es el motor, no va
    "sobrecarga_mochila": (H01, (348, 334, 533, 490)),
    "falta_apoyo_orquesta": (H01, (541, 334, 762, 490)),
    "mala_comunicacion_telefono": (H01, (770, 343, 984, 490)),
    "incertidumbre_mapa": (H01, (992, 334, 1159, 490)),
    "exigencias_cinta": (H01, (1167, 334, 1344, 490)),
    "desconexion_automatico": (H01, (1352, 334, 1512, 490)),
    # hoja 01 · fila 3 «Cómo lo ven los demás» (x = 353, 546, 763, 945, 1148, 1328)
    "lo_que_se_ve": (H01, (185, 549, 349, 681)),
    "lo_que_no_se_ve": (H01, (357, 549, 542, 681)),
    "estereotipos": (H01, (550, 549, 759, 681)),
    "invisibilidad_mascara": (H01, (767, 549, 941, 681)),
    "comparaciones_podio": (H01, (949, 559, 1144, 681)),
    "prejuicios_campana": (H01, (1152, 549, 1324, 681)),
    "costo_silencio_domo": (H01, (1332, 549, 1512, 681)),
    # hoja 01 · fila 4 «Tratamiento y procesos de cambio» (x = 353, 554, 761, 950, 1147, 1333)
    "terapia_mapa": (H01, (148, 740, 349, 853)),
    "psicoeducacion_linterna": (H01, (357, 740, 550, 853)),
    "exposicion_territorio": (H01, (558, 722, 757, 853), [(558, 712, 702, 739)]),
    "mindfulness_asiento": (H01, (765, 740, 946, 853)),
    "tratamiento_integral": (H01, (954, 740, 1143, 853)),
    "registro_reflexion": (H01, (1151, 740, 1329, 853)),
    "proceso_altibajos": (H01, (1337, 738, 1512, 853), [(1337, 712, 1500, 737)]),
    # hoja 01 · fila 5 «Habilidades para la vida» (x = 340, 553, 757, 954, 1146, 1331)
    "regulacion_termostato": (H01, (150, 906, 336, 1020)),
    "tolerancia_incertidumbre_diente": (H01, (344, 906, 549, 1020)),
    "flexibilidad_lentes": (H01, (557, 906, 753, 1020)),
    "autocompasion_abrazo": (H01, (761, 906, 950, 1020)),
    "limites_cerco": (H01, (958, 906, 1142, 1020)),
    "valores_brujula": (H01, (1150, 906, 1327, 1020)),
    "cambio_escalones": (H01, (1335, 906, 1512, 1020)),
    # banco de metáforas visuales
    "perfeccionismo_cinta": (BAN, (455, 350, 678, 512)),
    "habilidades_caja": (BAN, (722, 640, 905, 772)),
    "apoyo_compartido": (BAN, (1334, 622, 1530, 776)),
    "aceptacion_frasco": (BAN, (340, 884, 448, 1002), [(330, 850, 357, 912)]),
    "autocompasion_taza": (BAN, (510, 890, 622, 1000)),
    "flexibilidad_plan": (BAN, (930, 892, 1075, 1008)),
    "crecimiento_jardin": (BAN, (1118, 890, 1305, 1008)),
    "esperanza_horizonte": (BAN, (1322, 896, 1530, 1000)),
    # metáforas en el trabajo (paneles grandes)
    "depresion_trabajo": (TRA, (18, 350, 518, 598)),
    "tristeza_trabajo": (TRA, (640, 330, 905, 602)),
    "burnout_vela": (TRA, (562, 815, 940, 1005)),
    "ansiedad_trabajo": (TRA, (1060, 795, 1495, 1000)),
    # guía A
    "preocupacion_nube": (GA, (225, 625, 368, 728), [(328, 688, 420, 760)]),
    "estres_rocas": (GA, (14, 630, 142, 766)),
    "sobrecarga_emocional_ola": (GA, (12, 772, 148, 868)),
    "aislamiento_jaula": (GA, (255, 775, 340, 865)),
    "adaptacion_camaleon": (GA, (805, 775, 910, 860)),
    "resiliencia_maceta": (GA, (1000, 778, 1070, 872)),
    # guía B
    "tristeza_nube": (GB, (30, 584, 175, 686)),                         # «tormenta»: la nube con lluvia del YAML
    "pensamientos_intrusivos_radio": (GB, (425, 405, 597, 514)),
    "emociones_mascaras": (GB, (978, 403, 1125, 515)),
    "miedo_sombra": (GB, (400, 584, 532, 685)),
    "indecision_laberinto": (GB, (950, 598, 1125, 686)),
    "pensamiento_catastrofico_hilo": (GB, (1168, 596, 1325, 686)),
    "presion_megafono": (GB, (1365, 600, 1497, 686)),
    "procrastinacion_reloj": (GB, (36, 750, 168, 832)),
    "agotamiento_bateria": (GB, (228, 765, 336, 822)),
    "control_campana": (GB, (793, 744, 905, 828)),
    "recuperacion_brote": (GB, (1385, 750, 1476, 830)),
    # guía C
    "autoestima_espejo": (GC, (282, 527, 452, 646)),
    "evitacion_caparazon": (GC, (456, 556, 623, 646)),
    "obsesiones_disco": (GC, (799, 546, 976, 646)),
    "dependencia_hilos": (GC, (980, 528, 1173, 646)),
    "duelo_habitacion": (GC, (1178, 540, 1339, 646)),
    "atencion_linterna": (GC, (629, 723, 796, 848)),
    "regulacion_brujula": (GC, (1351, 726, 1532, 848)),
}
COLORES = ("azul", "naranja", "amarillo", "lila", "salvia", "salmon")


# ------------------------------------------------------------------ esqueleto → trazos
def recorrer(sk):
    """Convierte un esqueleto de 1 px en caminos (listas de (x, y)) entre puntas y cruces; también los anillos."""
    ys, xs = np.nonzero(sk)
    pix = set(zip(ys.tolist(), xs.tolist()))
    N = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

    def vec(p):
        return [(p[0] + a, p[1] + b) for a, b in N if (p[0] + a, p[1] + b) in pix]
    nodos = {p for p in pix if len(vec(p)) != 2}
    usadas, caminos = set(), []
    for n in nodos:
        for v in vec(n):
            e = (min(n, v), max(n, v))
            if e in usadas:
                continue
            usadas.add(e)
            cam, prev, cur = [n, v], n, v
            while cur not in nodos:
                sig = [w for w in vec(cur) if w != prev and (min(cur, w), max(cur, w)) not in usadas]
                if not sig:
                    break
                usadas.add((min(cur, sig[0]), max(cur, sig[0])))
                prev, cur = cur, sig[0]
                cam.append(cur)
            caminos.append(cam)
    vistos = {p for c in caminos for p in c}
    resto = pix - vistos
    while resto:                                   # anillos sin puntas
        p = resto.pop()
        cam, prev, cur = [p], None, p
        while True:
            sig = [w for w in vec(cur) if w != prev and w in resto]
            if not sig:
                break
            prev, cur = cur, sig[0]
            resto.discard(cur)
            cam.append(cur)
        caminos.append(cam)
    return [[(x, y) for y, x in c] for c in caminos]


def unir(caminos, tol=2.5):
    """Une caminos cuyas puntas se tocan (el esqueleto parte las líneas en cada cruce)."""
    caminos = [list(c) for c in caminos if len(c) >= 2]
    cambiado = True
    while cambiado:
        cambiado = False
        for i in range(len(caminos)):
            a = caminos[i]
            if a is None:
                continue
            for j in range(i + 1, len(caminos)):
                b = caminos[j]
                if b is None:
                    continue
                for ra, rb in ((False, False), (False, True), (True, False), (True, True)):
                    A = a[::-1] if ra else a
                    B = b[::-1] if rb else b
                    if math.dist(A[-1], B[0]) <= tol:
                        # sólo si siguen la misma dirección (no unir una T)
                        da = (A[-1][0] - A[max(0, len(A) - 6)][0], A[-1][1] - A[max(0, len(A) - 6)][1])
                        db = (B[min(len(B) - 1, 5)][0] - B[0][0], B[min(len(B) - 1, 5)][1] - B[0][1])
                        na, nb = math.hypot(*da), math.hypot(*db)
                        if na and nb and (da[0] * db[0] + da[1] * db[1]) / (na * nb) > 0.5:
                            caminos[i] = a = A + B[1:]
                            caminos[j] = None
                            cambiado = True
                            break
                if caminos[j] is None and cambiado:
                    continue
    return [c for c in caminos if c]


def chaikin(pts, n=2):
    for _ in range(n):
        if len(pts) < 3:
            return pts
        q = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        q.append(pts[-1])
        pts = q
    return pts


# ------------------------------------------------------------------ máscara → polígonos
def poligonos_de(mask, min_area=30.0, suav=1.5, simpl=0.8):
    m = mask.astype(np.uint8) * 255
    cs, jer = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if jer is None:
        return None
    jer = jer[0]
    out = []
    for i, c in enumerate(cs):
        if jer[i][3] != -1 or len(c) < 4:
            continue
        ext = c[:, 0, :].astype(float)
        hijos, k = [], jer[i][2]
        while k != -1:
            if len(cs[k]) >= 4:
                hijos.append(cs[k][:, 0, :].astype(float))
            k = jer[k][0]
        try:
            p = Polygon(ext, [h for h in hijos]).buffer(0)
        except Exception:
            continue
        if p.area < min_area:
            continue
        p = p.simplify(simpl).buffer(suav, 16).buffer(-suav, 16)
        if not p.is_empty:
            out.append(p)
    return unary_union(out) if out else None


def _grafito(L, base, papel_rgb, masa, esc, lum, papel_l):
    """v5 · el tono de la lámina (sin líneas) pasa a rayado de grafito con las pasadas del perro (hibrido.renderizar)."""
    lw = np.array([0.299, 0.587, 0.114], np.float32)
    osc = np.clip(1 - (base @ lw) / float(papel_rgb @ lw), 0, 1)
    osc = ndi.gaussian_filter(osc, 0.8 * esc)
    e2 = max(L.W, L.H) / 900.0
    area_min = (4 * esc) ** 2
    geoms = lambda g: [] if g is None else list(getattr(g, "geoms", [g]))

    def limpiar(m):
        m = binary_opening(m, disk(max(1, int(1.0 * esc))))
        return remove_small_objects(m, int(area_min))
    # solo lo negro de verdad (pelo, siluetas) es masa; una sombra oscura de tono (la mitad de la bola, un
    # pantalón gris) es rayado de tres pasadas, para que haya gradación
    lab_m, n_m = ndi.label(masa)                    # se decide por zona entera (pelo, pantalón, sombra), no por
    negra = np.zeros_like(masa)                     # píxel: así una zona no queda mitad negra y mitad rayada
    if n_m:
        med = np.asarray(ndi.median(lum, lab_m, index=np.arange(1, n_m + 1))) / papel_l
        negra = np.isin(lab_m, np.flatnonzero(med < P["g_negro"]) + 1)
        if os.environ.get("CALCO_V5_DEBUG"):
            print("masas (lum/papel):", np.round(np.sort(med), 2).tolist())
    masa = llenar_huecos(negra, int((1.6 * esc) ** 2))
    fuera = ~ndi.binary_dilation(masa, iterations=max(1, int(0.5 * esc)))
    m1 = limpiar((osc > P["g_claro"]) & fuera)
    m2 = limpiar((osc > P["g_medio"]) & fuera)
    m3 = limpiar((osc > P["g_oscuro"]) & fuera)
    for i, pg in enumerate(geoms(poligonos_de(m1, min_area=area_min, suav=1.0 * esc, simpl=0.3 * esc))):
        L.h.rayado(pg, ang=-55, sep=6.0 * e2, medio="hb", w=1.05 * e2, seed=500 + i, nervioso=0.5, presion=0.72)
    for i, pg in enumerate(geoms(poligonos_de(m2, min_area=area_min, suav=1.0 * esc, simpl=0.3 * esc))):
        L.h.rayado(pg, ang=35, sep=7.0 * e2, medio="hb", w=1.0 * e2, seed=600 + i, nervioso=0.5, presion=0.65)
    for i, pg in enumerate(geoms(poligonos_de(m3, min_area=area_min, suav=1.0 * esc, simpl=0.3 * esc))):
        L.h.rayado(pg, ang=-10, sep=4.2 * e2, medio="blando", w=1.4 * e2, seed=700 + i, nervioso=0.45, presion=0.8)
        L.h.rayado(pg, ang=80, sep=5.0 * e2, medio="hb", w=1.2 * e2, seed=750 + i, nervioso=0.5, presion=0.75)
    for i, pg in enumerate(geoms(poligonos_de(masa, min_area=(1.5 * esc) ** 2, suav=0.8 * esc, simpl=0.3 * esc))):
        minx, miny, maxx, maxy = pg.bounds
        ang = -60 if (maxx - minx) > (maxy - miny) else 70
        nucleo = pg.buffer(-0.6 * e2)
        if nucleo.is_empty:
            nucleo = pg
        L.h.rayado(nucleo, ang=ang, sep=2.2 * e2, medio="blando", w=2.4 * e2, seed=100 + i, nervioso=0.35, presion=1.1)
        L.h.rayado(nucleo, ang=ang + 80, sep=3.2 * e2, medio="blando", w=2.0 * e2, seed=200 + i, nervioso=0.5,
                   presion=0.95)
        L.h.rayado(nucleo, ang=ang + 35, sep=4.5 * e2, medio="crayon", w=2.2 * e2, seed=250 + i, nervioso=0.5,
                   presion=0.8)
        for j, g in enumerate(geoms(pg)):
            borde = list(g.exterior.coords)[:-1]
            if len(borde) > 6:
                L.h.linea_mano(borde, "mm_detalle", w=1.2 * e2, closed=True, partir=1e9, repaso=0.0,
                               seed=150 + i * 7 + j, peso_luz=0.0)


# ------------------------------------------------------------------ calco
def conectar(caminos, radio, guia=None, stats=None):
    """v4 · Para cada camino, (inicio_unido, fin_unido). Un extremo está unido si otro camino pasa a ≤ radio px; si
    pasa a más de 1,5 px, el extremo se extiende hasta su punto más cercano (cierra el hueco). Modifica caminos.
    guia: máscara de tinta de la lámina; con ella, el hueco solo se cierra si el tramo es tinta en la fuente."""
    stats = {} if stats is None else stats
    for c in ("extremos", "unidos", "extendidos", "rechazados"):
        stats.setdefault(c, 0)
    from scipy.spatial import cKDTree
    validos = [i for i, c in enumerate(caminos) if len(c) >= 2]
    if len(validos) < 2:
        return [(False, False)] * len(caminos)
    pts = np.concatenate([np.asarray(caminos[i], float) for i in validos])
    dueno = np.concatenate([[i] * len(caminos[i]) for i in validos])
    arbol = cKDTree(pts)
    out = []
    for i, cam in enumerate(caminos):
        if len(cam) < 2:
            out.append((False, False))
            continue
        flags = []
        for es_inicio in (True, False):
            p = cam[0] if es_inicio else cam[-1]
            vec = [j for j in arbol.query_ball_point(p, radio) if dueno[j] != i]
            if not vec:
                flags.append(False)
                continue
            j = min(vec, key=lambda j: (pts[j][0] - p[0]) ** 2 + (pts[j][1] - p[1]) ** 2)
            q = (float(pts[j][0]), float(pts[j][1]))
            stats["extremos"] += 1
            if math.dist(p, q) > 1.5:
                if guia is not None and P["union_guardia"]:
                    n_m = max(3, int(math.dist(p, q) * 2))
                    xs = np.clip(np.round(np.linspace(p[0], q[0], n_m)).astype(int), 0, guia.shape[1] - 1)
                    ys = np.clip(np.round(np.linspace(p[1], q[1], n_m)).astype(int), 0, guia.shape[0] - 1)
                    if guia[ys, xs].mean() < P["guardia_tinta"]:     # papel en la lámina: interrupción original
                        stats["rechazados"] += 1
                        stats.setdefault("rechazos", []).append([round(p[0], 1), round(p[1], 1), round(q[0], 1), round(q[1], 1)])
                        flags.append(False)
                        continue
                stats["extendidos"] += 1
                if es_inicio:
                    cam.insert(0, q)
                else:
                    cam.append(q)
            stats["unidos"] += 1
            flags.append(True)
        out.append(tuple(flags))
    return out


def perfil(cam, v, lo, hi, suave):
    """v4c · valores medidos a lo largo del camino → relativos a su mediana, sin picos de 1 px (mediana móvil),
    suavizados (gauss) y acotados a [lo, hi]. Devuelve un factor por punto del camino."""
    v = np.asarray(v, np.float32)
    med = float(np.median(v)) if len(v) else 1.0
    if med <= 1e-6:
        return np.ones(len(v), np.float32)
    k = max(1, int(suave))
    r = ndi.median_filter(v / med, size=2 * k + 1, mode="nearest")
    r = ndi.gaussian_filter1d(r, max(0.5, suave / 2), mode="nearest")
    return np.clip(r, lo, hi)


def trazo_fiel(h, pts, medio, anchos, presiones, cam):
    """v4c · trazo sin azar: el mismo dibujo de grafito que lapiz.Hoja.trazo (perfil, diente y grano del medio), pero el
    radio y la presión de cada punto vienen de la lámina (anchos/presiones, por punto de cam) en vez de ruido,
    temblor y cinemática. Los valores se pasan del camino original a la curva suavizada por largo relativo."""
    m = M.Lz.MEDIOS[medio]
    ss = h.ss
    c = h._spline(pts, False)
    if len(c) < 2:
        return
    def largo_rel(q):
        s = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(np.asarray(q, float), axis=0).T))])
        return s / (s[-1] or 1.0)
    tc, tq = largo_rel(c), largo_rel(cam)
    W = np.interp(tc, tq, anchos)
    Pz = np.interp(tc, tq, presiones)
    # extremos: el núcleo de la lámina se ensancha donde dos líneas se juntan; cerca de cada punta el grosor no pasa
    # de la mediana del trazo (si en la fuente afina, se respeta)
    s_c = tc * (np.hypot(*np.diff(np.asarray(c, float), axis=0).T).sum())
    cerca = (s_c < 2.0 * np.median(W)) | (s_c[-1] - s_c < 2.0 * np.median(W))
    W = np.where(cerca, np.minimum(W, np.median(W)), W)
    cs = [(x * ss, y * ss) for x, y in c]
    Pr = [float(max(0.0, min(1.4, p))) for p in Pz]
    Rr = [float(max(0.5, w * ss * (0.55 + 0.45 * min(1.25, p)))) for w, p in zip(W, Pz)]
    xs = [q[0] for q in cs]; ys = [q[1] for q in cs]
    rmax = max(Rr) + 2
    x0, y0 = max(0, int(min(xs) - rmax)), max(0, int(min(ys) - rmax))
    x1, y1 = min(h.W * ss, int(max(xs) + rmax) + 1), min(h.H * ss, int(max(ys) + rmax) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    from PIL import ImageDraw
    lab = Image.new("I", (x1 - x0, y1 - y0), 0)
    dr = ImageDraw.Draw(lab)
    for i in range(len(cs) - 1):
        dr.line([(cs[i][0] - x0, cs[i][1] - y0), (cs[i + 1][0] - x0, cs[i + 1][1] - y0)], fill=i + 1, width=1)
    L_ = np.array(lab, dtype=np.int32)
    if not L_.any():
        return
    d, inds = ndi.distance_transform_edt(L_ == 0, return_indices=True)
    idx = np.clip(L_[inds[0], inds[1]] - 1, 0, len(Rr) - 1)
    R = np.array(Rr, np.float32)[idx]
    Pp = np.array(Pr, np.float32)[idx]
    prof = np.clip(1 - (d / R) ** m["borde"], 0, 1)
    prof[d > R] = 0
    hh = (h.h_grueso if m["grano"] == "grueso" else h.h_fino)[y0:y1, x0:x1]
    eff = Pp * prof
    dep = np.clip((eff * (1 + m["diente"]) - hh * m["diente"]) / m["suave"], 0, 1) * m["opac"] * (eff > 0)
    a = dep * m["oscuro"]
    col = np.array(m["color"], np.float32) / 255.0
    # uniones planas: los trazos se combinan por máximo (no se oscurece donde dos se superponen, sin «nudos»)
    if getattr(h, "_fiel_base", None) is None:
        h._fiel_base = h.img.copy()
        h._fiel_A = np.zeros(h.img.shape[:2], np.float32)
        h._fiel_C = np.zeros_like(h.img)
    A = h._fiel_A[y0:y1, x0:x1]
    Cc = h._fiel_C[y0:y1, x0:x1]
    gana = a > A
    A[gana] = a[gana]
    Cc[gana] = col
    h.img[y0:y1, x0:x1] = h._fiel_base[y0:y1, x0:x1] * (1 - A[..., None]) + Cc * A[..., None]


def variante(nombre, u0, u1):
    """v4 · el mismo medio con el afinado de cada extremo según esté unido (P["union_t"]) o suelto (≥ P["punta"])."""
    m = M.Lz.MEDIOS[nombre]
    ti = P["union_t"] if u0 else max(m["ti"], P["punta"])     # unido: casi sin afinar (1,0 dejaba nudos oscuros
    tf = P["union_t"] if u1 else max(m["tf"], P["punta"])     # donde se superponen dos trazos a presión plena)
    k = f"{nombre}_t{int(ti * 100)}_{int(tf * 100)}"
    if k not in M.Lz.MEDIOS:
        M.Lz.MEDIOS[k] = dict(m, ti=ti, tf=tf)
    return k


def guardar(L, ruta):
    """v4 · con P["hd"], guarda el lienzo interno (ss = 2×) sin reducirlo; si no, como v3 (900 px)."""
    if not P["hd"]:
        return L.guardar(ruta)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    Image.fromarray((np.clip(L.h.img, 0, 1) * 255).astype(np.uint8), "RGB").save(ruta)
    return ruta


def color_nucleo(big, lum, cam, r):
    """Color de la línea medido en su píxel MÁS OSCURO alrededor de cada punto del esqueleto: un contorno negro pegado a
    un relleno naranja sale negro (en la mediana del camino se mezclaba con el naranja); una cruz roja sale roja."""
    H, W = lum.shape
    cols = []
    for x, y in cam[::2]:
        x, y = int(x), int(y)
        y0, y1, x0, x1 = max(0, y - r), min(H, y + r + 1), max(0, x - r), min(W, x + r + 1)
        win = lum[y0:y1, x0:x1]
        iy, ix = np.unravel_index(np.argmin(win), win.shape)
        cols.append(big[y0 + iy, x0 + ix])
    return np.median(np.array(cols, np.float32), 0)


def medio_de(L, c, ref_ab):
    """v3 · medio de la línea: carbón, o el color medido en la lámina si la línea es de color (cruces rojas).
    «De color» = su núcleo se aleja en a*b* del color de tinta propio de la celda (ref_ab, p. ej. el azul marino de
    la hoja 01), no un croma fijo: un rojo muy oscuro tiene tan poco croma como ese azul marino."""
    lab_c = rgb2lab(c[None, None, :])[0, 0]
    if np.hypot(lab_c[1] - ref_ab[0], lab_c[2] - ref_ab[1]) <= P["dist_tinta"]:
        return "mm_contorno"
    rgb = tuple(int(round(v * 255)) for v in np.clip(c, 0, 1))
    nombre = "mm_t_%02x%02x%02x" % rgb
    if nombre not in M.Lz.MEDIOS:
        M.Lz.MEDIOS[nombre] = dict(M.Lz.MEDIOS["mm_contorno"], color=rgb)
    return nombre


def calcar(ref, caja=None, ancho=900, seed=1, paleta=None, debug=None, borrar=None):
    im = Image.open(ref).convert("RGB")
    if caja:
        if borrar:                                   # texto que se mete en la caja: se tapa con el papel de la celda
            from PIL import ImageDraw
            im = im.copy()
            reg = np.asarray(im.crop(caja)).reshape(-1, 3)
            papel = tuple(int(v) for v in np.median(reg[reg.mean(1) > np.percentile(reg.mean(1), 70)], 0))
            dib = ImageDraw.Draw(im)
            for r in borrar:
                dib.rectangle(r, fill=papel)
        im = im.crop(caja)
    esc = ancho / im.width
    H = int(round(im.height * esc))
    big = np.asarray(im.resize((ancho, H), P["interp"])).astype(np.float32) / 255.0
    if P["grafito"] and paleta is None:              # v5 · papel del motor (el del perro y el video)
        paleta = dict(M.PALETA, papel="#f6f4ee")
    L = M.Lienzo(ancho, H, seed=seed, paleta=paleta)
    e = L.esc
    lum = big @ np.array([0.299, 0.587, 0.114], np.float32)
    sat = big.max(2) - big.min(2)
    papel_l = np.median(lum[lum > np.percentile(lum, 60)])
    papel_rgb = np.median(big[lum > np.percentile(lum, 60)], axis=0)
    r1 = max(1, int(round(esc)))                         # 1 px de la lámina, en px de trabajo

    tinta = (lum < papel_l * 0.5) | ((lum < papel_l * 0.62) & (sat < 0.2))
    tinta = remove_small_objects(tinta, max(4, r1 * r1 // 2))
    # masas: lo que sobrevive a una apertura de ~2.4 px de la lámina
    masa = binary_opening(tinta, disk(max(2, int(2.4 * esc))))
    masa = remove_small_objects(masa, int((3 * esc) ** 2))
    masa = llenar_huecos(binary_closing(masa, disk(max(1, int(1.5 * esc)))), int((1.6 * esc) ** 2))
    # trama: densidad alta de tinta en zonas grandes que no son masa sólida
    dens = ndi.gaussian_filter(tinta.astype(np.float32), 2.5 * esc)
    trama = (dens > 0.38) & ~ndi.binary_dilation(masa, iterations=r1)
    trama = binary_opening(binary_closing(trama, disk(int(2 * esc))), disk(int(2 * esc)))
    trama = remove_small_objects(trama, int((22 * esc) ** 2))

    # color: píxeles saturados que no son tinta → color de paleta más cercano (en a*b*)
    lab = rgb2lab(big)
    hexes = {c: L.hex[c] for c in COLORES}
    pal = {c: rgb2lab(np.array(M.hex2rgb(h), np.float32)[None, None, :] / 255.0)[0, 0] for c, h in hexes.items()}
    es_color = (sat > 0.1) & ~tinta & (np.hypot(lab[..., 1], lab[..., 2]) > 9)
    claves = list(pal)
    D = np.stack([(lab[..., 1] - pal[c][1]) ** 2 + (lab[..., 2] - pal[c][2]) ** 2 + 0.15 * (lab[..., 0] - pal[c][0]) ** 2
                  for c in claves], -1)
    asig = np.argmin(D, -1)
    gris = (~es_color) & (~tinta) & (lum < papel_l * 0.94) & (sat < 0.1)

    def carga(mask, color_rgb):
        """Opacidad que, multiplicada sobre el papel, da el tono medido."""
        col = np.array(color_rgb, np.float32) / 255.0
        den = np.clip(1 - col, 0.08, None)
        a = (1 - big[mask] / papel_rgb) / den
        w = (1 - col) > 0.12
        return float(np.clip(np.median(a[:, w]) if w.any() else 0.3, 0.18, 0.9))

    # 1) TONO CONTINUO: se borran las líneas finas, se suaviza la textura de la IA y cada píxel se descompone en
    #    un color de la paleta (carga a_c) + grafito (carga a_k), multiplicados sobre el papel.
    fina = tinta & ~ndi.binary_dilation(masa, iterations=max(1, r1 // 2))
    src8 = (np.clip(big, 0, 1) * 255).astype(np.uint8)
    # textura: rayado o garabato denso (nube, ola, sombra) → queda en el tono. Calcado como líneas se vuelve
    # mancha negra, porque el grosor del trazo escala con la ampliación y cada rayita de 1 px pasa a medir 5.
    sk0 = skeletonize(fina)
    dens_sk = ndi.gaussian_filter(sk0.astype(np.float32), 3 * esc) * esc            # líneas por px de la lámina
    q0 = ndi.binary_dilation(fina, iterations=max(1, int(P["halo"] * esc)))
    fondo = cv2.inpaint(src8, q0.astype(np.uint8) * 255, max(3, int(1.6 * esc)), cv2.INPAINT_TELEA)
    lum_f = ndi.gaussian_filter((fondo.astype(np.float32) / 255.0) @ np.array([0.299, 0.587, 0.114], np.float32), 2 * esc)
    nucleo = ndi.gaussian_filter((sk0 & (lum < papel_l * 0.35)).astype(np.float32), 3 * esc) * esc
    frac_nucleo = nucleo / np.maximum(dens_sk, 1e-4)
    # medido en las láminas: la textura es trazo gris sin núcleo negro (frac ≈ 0, lum ≈ 0,6 del papel); el dibujo,
    # aunque sea un ovillo denso o una figura dentro de un relleno, tiene núcleo (frac 0,6–1, lum 0,15–0,27)
    gris_sin_nucleo = ndi.binary_dilation(frac_nucleo < 0.4, iterations=r1)
    textura = gris_sin_nucleo & ((dens_sk > 0.25) | (lum_f < papel_l * 0.86) | trama)
    textura &= ndi.binary_dilation(fina, iterations=r1)
    textura = remove_small_objects(binary_closing(textura, disk(max(1, int(1.5 * esc)))), int((8 * esc) ** 2))
    fina = fina & ~textura
    # fragmentos cortos dentro de un relleno (garabatos sueltos de la textura): también quedan en el tono
    lab_f, _ = ndi.label(fina)
    for i, sl in enumerate(ndi.find_objects(lab_f)):
        if sl is not None and max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) < 12 * esc:
            comp = lab_f[sl] == i + 1
            if lum_f[sl][comp].mean() < papel_l * 0.82 and np.median(lum[sl][comp]) > papel_l * 0.38:
                textura[sl] |= comp                                   # gris, no negro: no es dibujo
    fina = fina & ~textura
    # puntos (ojos, «…»): manchas chicas y redondas; su esqueleto es un punto, así que se dibujan rellenas
    lab_f, _ = ndi.label(fina)
    puntos, es_punto = [], np.zeros_like(fina)
    for i, sl in enumerate(ndi.find_objects(lab_f)):
        if sl is None:
            continue
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if not (1.3 * esc < max(hh, ww) < 6.5 * esc and min(hh, ww) > 0.55 * max(hh, ww)):
            continue
        comp = lab_f[sl] == i + 1
        if lum_f[sl][comp].mean() < papel_l * 0.82:
            continue                                                  # sobre un relleno: es textura
        yy, xx = np.nonzero(comp)
        if len(yy) > 3:                                               # alargada en diagonal (ojo cerrado): es trazo
            ev = np.linalg.eigvalsh(np.cov(np.stack([xx, yy]).astype(float)))
            if ev[0] < 0.3 * ev[1]:
                continue
        area = comp.sum()
        if area < 0.5 * hh * ww or ndi.binary_fill_holes(comp).sum() > 1.25 * area:
            continue                                                  # anillo o trazo, no punto
        cy, cx = ndi.center_of_mass(comp)
        puntos.append((cx + sl[1].start, cy + sl[0].start, (hh + ww) / 4))
        es_punto[sl] |= comp
    # v3 · huecos chicos encerrados por la tinta → la zona queda en el tono (no se esqueletiza)
    huecos = ndi.binary_fill_holes(fina) & ~fina
    huecos = huecos & ~remove_small_objects(huecos, int((P["hueco_max"] * esc) ** 2))
    huecos = remove_small_objects(huecos, max(2, int((P["hueco_min"] * esc) ** 2)))
    lab_h, _ = ndi.label(huecos)                    # además, cortos: el espacio largo entre las rayas del lápiz no es
    for i, sl in enumerate(ndi.find_objects(lab_h)):  # una perforación (sacarlo borraba el contorno del lápiz)
        if sl is not None and max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) > P["hueco_lado"] * esc:
            huecos[sl] &= lab_h[sl] != i + 1
    perforada = ndi.binary_dilation(huecos, iterations=max(1, int(P["hueco_zona"] * esc))) & fina
    fina = fina & ~perforada
    # v3 · tinta de color: se borra con su halo y se redibuja con su color
    tenue = np.zeros_like(fina)
    if P["tenues"]:                                  # v4d · líneas finas y claras de la lámina (hombros de las figuritas,
        s_th = int(3 * esc) | 1                      # contornos de ventanas): con el umbral de tinta quedaban en el tono
        fondo_t = ndi.grey_closing(lum, size=(s_th, s_th))
        th = fondo_t - lum                                           # «black top-hat»: oscuro angosto sobre su fondo
        tenue = (th > P["tenue_c"] * papel_l) & ~tinta & (sat < 0.15) & ~es_color
        tenue &= fondo_t > P["tenue_fondo"] * papel_l                # sobre papel: no el borde de una mancha de tono
        tenue &= ~ndi.binary_dilation(masa | trama | textura | perforada, iterations=r1)
        tenue = remove_small_objects(binary_closing(tenue, disk(1)), int((1.2 * esc) ** 2))
        lab_t, n_t = ndi.label(tenue)
        if n_t:
            ancho_t = np.asarray(ndi.maximum(ndi.distance_transform_edt(tenue), lab_t, np.arange(1, n_t + 1)))
            lejos = ~ndi.binary_dilation(tinta, iterations=max(1, int(P["halo"] * esc)))   # fuera del halo de las líneas
            sk_t = skeletonize(tenue)
            largo_t = np.asarray(ndi.sum(sk_t, lab_t, np.arange(1, n_t + 1)))
            propio_t = np.asarray(ndi.sum(sk_t & lejos, lab_t, np.arange(1, n_t + 1)))
            ok = np.flatnonzero((ancho_t < P["tenue_ancho"] * esc) & (largo_t >= P["tenue_largo"] * esc)
                                & (propio_t >= P["tenue_lejos"] * esc)) + 1
            tenue = np.isin(lab_t, ok)
        fina = fina | tenue
        contraste_t = th
    sk = skeletonize(fina & ~es_punto)
    caminos = unir(recorrer(sk), tol=1.5 * r1)
    rn = max(1, int(0.8 * esc))
    nuc = tinta & (lum < papel_l * 0.35)
    ref_ab = np.median(lab[nuc][:, 1:], 0) if nuc.sum() > 20 else np.zeros(2)     # color de tinta propio de la celda
    medios = [medio_de(L, color_nucleo(big, lum, cam, rn), ref_ab) if len(cam) >= 2 else "mm_contorno" for cam in caminos]
    crom_ras = np.zeros(fina.shape, np.uint8)
    for cam, med in zip(caminos, medios):
        if med != "mm_contorno":
            cv2.polylines(crom_ras, [np.array(cam, np.int32).reshape(-1, 1, 2)], False, 1, thickness=max(1, int(2 * esc)))
    fina_crom = fina & crom_ras.astype(bool)
    quitar = ndi.binary_dilation(fina, iterations=max(1, int(P["halo"] * esc)))
    zona_crom = ndi.binary_dilation(fina_crom, iterations=max(1, int(P["halo_croma"] * esc)))
    quitar |= zona_crom & ~perforada
    base = cv2.inpaint(src8, quitar.astype(np.uint8) * 255, max(3, int(1.6 * esc)), cv2.INPAINT_TELEA)
    base_raw = base.copy()
    for _ in range(2):
        base = cv2.bilateralFilter(base, d=(int(3 * esc) | 1), sigmaColor=18, sigmaSpace=1.6 * esc)
    proteger = ndi.binary_dilation(masa | perforada, iterations=r1) & ~quitar
    base = np.where(proteger[..., None], base_raw, base)
    base = base.astype(np.float32) / 255.0
    labb = rgb2lab(base)
    labp = rgb2lab(papel_rgb[None, None, :])[0, 0]
    da, db = labb[..., 1] - labp[1], labb[..., 2] - labp[2]
    croma = np.hypot(da, db)
    dirs, cromas = [], []
    for c in claves:
        v = np.array([pal[c][1] - labp[1], pal[c][2] - labp[2]])
        cromas.append(np.hypot(*v)); dirs.append(v / (np.hypot(*v) + 1e-6))
    cos = np.stack([(da * d[0] + db * d[1]) / (croma + 1e-6) for d in dirs], -1)
    one = np.eye(len(claves), dtype=np.float32)[np.argmax(cos, -1)] * np.clip(croma - 5, 0, None)[..., None]
    one = np.stack([ndi.gaussian_filter(one[..., i], 1.5 * esc) for i in range(len(claves))], -1)
    idx = np.argmax(one, -1)                                   # color de paleta por zona (sin moteado de tono)
    proy = np.take_along_axis(cos, idx[..., None], -1)[..., 0] * croma
    a_c = np.clip(proy / (np.array(cromas)[idx] * 0.92), 0, 1.6) * (croma > 6)    # >1 = segunda pasada
    cols = np.array([np.array(L.P[c], np.float32) / 255.0 for c in claves])
    col_img = cols[idx]
    # tope por valor: si la paleta es más gris que la lámina, igualar el croma apila pasadas y oscurece de más
    # (un celeste claro salía pizarra). La carga no pasa de la que da la luminancia medida.
    lw = np.array([0.299, 0.587, 0.114], np.float32)
    g = np.clip(col_img @ lw, 0.05, 0.98)
    r_l = np.clip((base @ lw) / float(papel_rgb @ lw), 0.02, 1.0)
    a_lum = np.where(r_l >= g, (1 - r_l) / (1 - g), np.log(r_l) / np.log(g))
    a_c = np.minimum(a_c, a_lum * 1.08)
    tras_c = (1 - np.minimum(a_c, 1)[..., None] * (1 - col_img)) * col_img ** np.maximum(a_c - 1, 0)[..., None]
    lum_obj = base @ np.array([0.299, 0.587, 0.114], np.float32)
    lum_c = (papel_rgb[None, None, :] * tras_c) @ np.array([0.299, 0.587, 0.114], np.float32)
    k = np.array(L.P["carbon"], np.float32) / 255.0
    a_k = np.clip((1 - lum_obj / np.maximum(lum_c, 1e-3)) / (1 - k.mean()), 0, 1)
    a_c[a_c < 0.05] = 0
    a_k[a_k < P["ak_min"]] = 0
    if P["suavizar_tono"]:                          # v4 · relleno parejo: sin manchas redondas ni moteado
        k_med = int(P["suavizar_tono"] * esc) | 1
        fuera = ~ndi.binary_dilation(masa | perforada, iterations=2 * r1)      # las masas no se suavizan
        a_c = np.where(fuera, ndi.gaussian_filter(ndi.median_filter(a_c, size=k_med), 0.5 * esc), a_c)
        a_k = np.where(fuera, ndi.gaussian_filter(ndi.median_filter(a_k, size=k_med), 0.5 * esc), a_k)
    if P["grafito"]:                                  # v5 · tono → rayado de grafito del motor
        _grafito(L, base, papel_rgb, masa, esc, lum, papel_l)
    else:
        Hp, Wp = L.h.img.shape[:2]
        up = lambda x: cv2.resize(x.astype(np.float32), (Wp, Hp), interpolation=cv2.INTER_LINEAR)
        grano = 0.86 + P["grano"] * (0.28 * (L.h.h_grueso - 0.5) + 0.2 * (L.n_bajo - 0.5))
        A_c = np.clip(up(a_c) * grano, 0, 1.6)[..., None]
        A_k = np.clip(up(a_k) * (0.9 + 0.2 * (L.h.h_fino - 0.5)), 0, 1)[..., None]
        if P["masa_nitida"] and masa.any():           # v4 · masas oscuras con borde nítido a la resolución de salida
            lab_m, n_m = ndi.label(masa)
            val = np.zeros_like(a_k)
            med = ndi.median(a_k, lab_m, index=np.arange(1, n_m + 1))
            val[masa] = np.asarray(med)[lab_m[masa] - 1]
            mk = np.zeros((Hp, Wp), np.uint8)
            g = poligonos_de(masa, min_area=(1.5 * esc) ** 2, suav=0.8 * esc, simpl=0.3 * esc)
            geoms = [] if g is None else (list(g.geoms) if hasattr(g, "geoms") else [g])
            s_ = L.ss
            for pg in geoms:
                cv2.fillPoly(mk, [np.round(np.asarray(pg.exterior.coords) * s_ * 4).astype(np.int32)], 255,
                             lineType=cv2.LINE_AA, shift=2)
                for hole in pg.interiors:
                    cv2.fillPoly(mk, [np.round(np.asarray(hole.coords) * s_ * 4).astype(np.int32)], 0,
                                 lineType=cv2.LINE_AA, shift=2)
            mk = (mk.astype(np.float32) / 255.0)[..., None]
            V = cv2.resize(ndi.grey_dilation(val, size=3), (Wp, Hp), interpolation=cv2.INTER_NEAREST)[..., None]
            V = np.clip(V * (0.94 + 0.12 * (L.h.h_fino[..., None] - 0.5)), 0, 1)
            A_k = A_k * (1 - mk) + V * mk
            A_c = A_c * (1 - mk) + np.minimum(A_c, 0.25) * mk
        if P["enfocar_masas"] and masa.any():        # v4 · enfoque (unsharp) del tono en masas: borde más nítido sin
            zona = cv2.resize(ndi.binary_dilation(masa, iterations=2 * r1).astype(np.float32), (Wp, Hp))[..., None]  # aplanar
            sig = P["enfocar_masas"] * esc * L.ss / 2
            blur = ndi.gaussian_filter(A_k[..., 0], sig)[..., None]
            A_k = np.clip(A_k + zona * 1.2 * (A_k - blur), 0, 1)
        COL = np.stack([up(col_img[..., i]) for i in range(3)], -1)
        L.h.img = L.h.img * (1 - np.minimum(A_c, 1) * (1 - COL)) * COL ** np.maximum(A_c - 1, 0) * (1 - A_k * (1 - k))
    # trazos finos de color (rayitas, tildes): encima, macizos
    finos_color = []
    for i, c in enumerate(claves):
        m = es_color & (asig == i) & ~zona_crom          # v3 · el borde de una línea de color no es otro trazo
        if m.sum() < (3 * esc) ** 2:
            continue
        mc = binary_closing(remove_small_objects(m, int((1.5 * esc) ** 2)), disk(max(1, int(0.6 * esc))))
        lab_c, n_c = ndi.label(mc)
        if n_c == 0:
            continue
        dtc = ndi.distance_transform_edt(mc)
        anchos = np.asarray(ndi.maximum(dtc, lab_c, index=np.arange(1, n_c + 1)))
        largos = np.asarray(ndi.sum(mc, lab_c, index=np.arange(1, n_c + 1)))
        angostas = np.flatnonzero((anchos < 2.1 * esc) & (largos > (3 * esc) ** 2)) + 1
        es_trazo = np.isin(lab_c, angostas)
        if es_trazo.any():
            finos_color.append((c, es_trazo, dtc))
    # 5) líneas finas: esqueleto → trazos con el grosor relativo
    dt = ndi.distance_transform_edt(tinta & (lum < papel_l * P["nucleo"]))     # núcleo, sin halo
    for x, y, r in puntos:
        t = np.linspace(0, 2 * np.pi, 12)
        rr = max(0.45 * r, 0.6)
        L.h.trazo(list(zip(x + rr * np.cos(t), y + rr * np.sin(t))), "mm_contorno", w=float(np.clip(1.0 * r, 1.6, 12.0)),
                  presion=1.0, seed=L.rng.random(), temblor=0.2)
    reg = dict(organico=bool(P["organico"]), union_guardia=bool(P["union_guardia"]))
    guia = ndi.binary_dilation(tinta, iterations=1)                # tinta de la lámina (1 px de tolerancia)
    uniones = conectar(caminos, P["union"] * esc, guia=guia, stats=reg)   # v4 · extremos que tocan otro trazo
    oscuridad = np.clip(papel_l - ndi.minimum_filter(lum, size=2 * rn + 1), 0, None)
    for cam, medio, (u0, u1) in zip(caminos, medios, uniones):
        if len(cam) < 2:
            continue
        medio = variante("mm_contorno" if P["grafito"] else medio, u0, u1)   # v5 · tinta de color → grafito
        p_t, en_t = 1.0, 0.0
        if P["tenues"] and tenue.any():             # v4d · línea tenue: fina y con la presión de su contraste
            t_cam = np.array([tenue[int(y), int(x)] for x, y in cam])
            en_t = float(t_cam.mean())
            c_ref = max(1e-3, papel_l - float(np.median(lum[nuc]))) if nuc.any() else papel_l * 0.6
            pt_cam = np.clip(np.array([contraste_t[int(y), int(x)] for x, y in cam]) / c_ref, 0.55, 1.0)
            mixto = P["organico"] and 0.1 < en_t < 0.9   # oscura y tenue en el mismo trazo: se resuelve punto a punto
            if en_t > 0.5 and not mixto:
                p_t = float(np.median(pt_cam))
                medio = variante("mm_detalle", u0, u1)
        ls = LineString(cam)
        if ls.length < P["largo_min"] * esc:
            continue
        pts = list(ls.simplify(P["simpl"] * esc).coords)
        pts = chaikin(pts, 2)
        wsrc = (2 * np.median([dt[int(y), int(x)] for x, y in cam]) + 1) / esc       # grosor del núcleo, px de la lámina
        w = float(np.clip(P["factor_w"] * wsrc * esc, P["w_min"], P["w_max"]))          # grosor relativo a la figura, como en la lámina
        if P["organico"]:                         # variante C: grosor y presión medidos en la lámina, punto a punto
            wl = 2 * np.array([dt[int(y), int(x)] for x, y in cam]) + 1
            pl = np.array([oscuridad[int(y), int(x)] for x, y in cam])
            pres = perfil(cam, pl, P["pres_min"], P["pres_max"], P["org_suave"] * esc)
            if P["tenues"] and 0.1 < en_t < 0.9:     # mixto (cabeza oscura + hombros tenues): grosor absoluto medido,
                k_s = max(1, int(P["org_suave"] * esc))   # no relativo a la mediana (que la dominaría la parte tenue)
                w_abs = ndi.gaussian_filter1d(ndi.median_filter(wl.astype(np.float32), size=2 * k_s + 1, mode="nearest"),
                                              max(0.5, k_s / 2), mode="nearest")
                anchos = np.clip(P["factor_w"] * w_abs, P["w_min"], P["w_max"])
                pres = pres * ndi.gaussian_filter1d(np.where(t_cam, pt_cam, 1.0).astype(np.float32), max(0.5, k_s / 2),
                                                    mode="nearest")
            else:
                anchos = perfil(cam, wl, P["org_min"], P["org_max"], P["org_suave"] * esc) * w
                pres = p_t * pres
            trazo_fiel(L.h, pts, medio, anchos, pres, cam)
            continue
        if ls.length > 60 * e:
            L.h.linea_mano(pts, medio, w=w, closed=False, partir=1e9, repaso=0.0, seed=L.rng.random(),
                           presion=1.0 * p_t, peso_luz=0.0)
        else:
            L.h.trazo(pts, medio, w=w, presion=0.95 * p_t, seed=L.rng.random(), temblor=0.5)
    for c, m, dtc in finos_color:
        for cam in recorrer(skeletonize(m)):
            if len(cam) >= 2 and LineString(cam).length > 2.5 * esc:
                pts = chaikin(list(LineString(cam).simplify(0.35 * esc).coords), 2)
                wsrc = 2 * np.median([dtc[int(y), int(x)] for x, y in cam]) / esc
                w = float(np.clip(P["factor_w"] * wsrc * esc, P["w_min"] + 0.3, P["w_max"]))
                L.h.trazo(pts, "mm_detalle" if P["grafito"] else L.medio_color(c, 0.08, solido=True), w=w,
                          presion=0.9, seed=L.rng.random(), temblor=0.5)
    if debug:
        dbg = np.zeros((H, ancho, 3), np.uint8) + 255
        dbg[gris] = (200, 200, 200)
        for i, c in enumerate(claves):
            dbg[es_color & (asig == i)] = M.hex2rgb(L.hex[c])
        dbg[trama | textura] = (120, 120, 160)
        dbg[es_punto] = (0, 160, 0)
        dbg[masa] = (0, 0, 0)
        dbg[crom_ras.astype(bool) & fina] = (60, 60, 255)            # v3 · líneas que se dibujan en color
        dbg[sk] = (255, 0, 0)
        dbg[perforada] = (230, 140, 0)
        dbg[tenue & ~sk] = (0, 170, 170)                              # v4d · líneas tenues
        Image.fromarray(dbg).save(debug)
        # v4 · mapa de capas: qué es vector (se redibuja nítido a cualquier tamaño) y qué sigue siendo raster de la
        # lámina (~200 px por celda, ampliado): tono claro, masas oscuras y zonas perforadas
        cap = np.zeros((H, ancho, 3), np.uint8) + 255
        cap[(a_c > 0.05) | (a_k > P["ak_min"])] = (250, 214, 165)                     # tono raster
        cap[masa | perforada] = (225, 120, 50)                                          # masa raster
        for cam in caminos:
            if len(cam) >= 2:
                cv2.polylines(cap, [np.round(np.array(cam)).astype(np.int32).reshape(-1, 1, 2)], False, (20, 20, 20), 2)
        for x, y, r in puntos:
            cv2.circle(cap, (int(x), int(y)), max(1, int(r)), (20, 20, 20), -1)
        Image.fromarray(cap).save(debug.replace("_debug_", "_capas_"))
        reg["px_tono_raster"] = int(((a_c > 0.05) | (a_k > P["ak_min"])).sum())
        reg["px_masa_raster"] = int((masa | perforada).sum())
        reg["px_total"] = int(H * ancho)
    reg["caminos"] = int(sum(len(c) >= 2 for c in caminos))
    L.registro = reg
    return L


def main():
    ids = sys.argv[1].split(",") if len(sys.argv) > 1 else list(CELDAS)
    os.makedirs(SALIDA, exist_ok=True)
    for k in ids:
        ref, caja, *resto = CELDAS[k]
        borrar = resto[0] if resto else None
        if ref.endswith(".svg"):
            import hibrido
            trazos, masas, size, sombras = hibrido.cargar_svg(ref, 900)
            print(hibrido.renderizar(trazos, masas, size, os.path.join(SALIDA, f"{k}.png"), seed=3, sombras=sombras))
            continue
        L = calcar(ref, caja, ancho=900, seed=7, debug=os.path.join(SALIDA, f"_debug_{k}.png"), borrar=borrar)
        p = guardar(L, os.path.join(SALIDA, f"{k}.png"))
        with open(os.path.join(SALIDA, f"_registro_{k}.json"), "w", encoding="utf-8") as f:
            _json.dump(L.registro, f, ensure_ascii=False, indent=1)
        print(f"{p}  · sin color {L.sin_color():.0f}%")


if __name__ == "__main__":
    main()
