"""Prueba de video «Depresión» v2 (29,6 s, 16:9, 24 fps): más movimiento y estilo unificado de grafito.

Sobre video.py (v1), que queda intacto: mismo guion, voz guía y tiempos. Lo que cambia:
- ESTILO: «Repartir el peso» (apoyo_compartido) sale del calco v5 (línea + rayado de grafito del motor, el
  mismo lenguaje del perro): ya no hay tonos raster de la lámina (piel beige, pantalón violeta, gorros grises).
- METÁFORAS: durante la línea 3 («Pesa. Quita energía, sueño y ganas, y hace que todo cueste más») la cámara
  viaja por el mismo papel desde la persona a dos piezas del banco, calcadas tal cual en v5 y animadas:
    agotamiento_bateria: se dibuja y la carga baja en tres golpes, con la voz, hasta quedar como en la
    lámina; la batería se encoge en cada golpe y la última barra titila.
    depresion_arrastrando_bola: tira dos veces de la cadena; la bola apenas se mece y vuelve a su lugar.
- MOVIMIENTO SECUNDARIO: deriva lenta de cámara; la persona retraída se mece y en «Pesa.» se hunde; el perro
  respira con un leve vaivén, mueve la oreja y la cola; en «Repartir el peso» cada persona se mece con su
  propio desfase.
Uso:  python video_v2.py --cuadros 8.3,10.4,12.6     → cache/cuadros_v2/ (+ hoja)
      python video_v2.py --parte i/3 --dir cache/render_v2   (×3 en paralelo)
      python video_v2.py --codificar cache/render_v2         → mm/revision/video/depresion_prueba_v2.mp4
Estado: PRUEBA TÉCNICA de movimiento. Casting de metáforas, encuadres, ritmo y tipografía: REQUIERE DIRECCIÓN
DE ARTE. Guion y textos (sin cambios desde v1): REQUIERE REVISIÓN CLÍNICA.
"""
import math
import os
import subprocess
import sys
import time

import cv2
import numpy as np
from PIL import Image

import video as V
import titeres as Ti
from titeres import kf, io3, sale3, entra3, suave, sale_atras, c01

W, H, FPS = V.W, V.H, V.FPS
CACHE = V.CACHE
CALCO5 = os.path.join(CACHE, "calco_v5")         # piezas del calco v5 (estudio_lapiz/mente_en_movimiento_v5)


# ------------------------------------------------------------------ cámara: viajes a las metáforas
T_BAT0, T_BAT1 = 9.05, 9.55          # persona → batería («Quita energía…»)
T_BOLA0, T_BOLA1 = 11.85, 12.35      # batería → bola («…y hace que todo cueste más»)
CAM_P2_FIN = (296.0, 550.0, 1.76)
CAM_BAT = (-887.0, 527.0, 1.45)
CAM_BOLA = (-2000.0, 515.0, 1.45)
_camara_v1 = V.camara


def deriva(t):
    """Deriva lenta de cámara (unidades de escena): la imagen nunca queda del todo quieta."""
    return (2.2 * math.sin(0.53 * t + 0.7) + 1.3 * math.sin(1.31 * t + 2.1),
            1.6 * math.sin(0.41 * t + 1.9) + 1.0 * math.sin(1.07 * t))


def viaje(t, t0, t1, a, b):
    u = io3((t - t0) / (t1 - t0))
    z = (a[2] + (b[2] - a[2]) * u) * (1 - 0.14 * math.sin(math.pi * u))     # se abre a mitad del viaje
    return Ti.Camara(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z)


def camara(t):
    if t < 7.5 or 13.9 <= t < V.T_MORF0:
        cam = _camara_v1(t)
    elif t >= V.T_MORF0:                               # más abierto que v1: los subtítulos no pisan los cuerpos
        cam = Ti.Camara(480, kf(t, [(V.T_MORF0, 520), (V.T_MORF1, 500, io3), (26.6, 500), (27.45, -420, io3)]),
                        kf(t, [(V.T_MORF0, 1.34), (V.T_MORF1, 1.20, io3), (26.6, 1.23)]))
    elif t < T_BAT0:
        cam = Ti.Camara(kf(t, [(7.5, 300), (T_BAT0, CAM_P2_FIN[0])]), kf(t, [(7.5, 548), (T_BAT0, CAM_P2_FIN[1])]),
                        kf(t, [(7.5, 1.70), (T_BAT0, CAM_P2_FIN[2])]))
    elif t < T_BAT1:
        cam = viaje(t, T_BAT0, T_BAT1, CAM_P2_FIN, CAM_BAT)
    elif t < T_BOLA0:
        cam = Ti.Camara(CAM_BAT[0], CAM_BAT[1], kf(t, [(T_BAT1, CAM_BAT[2]), (T_BOLA0, CAM_BAT[2] * 1.05)]))
    elif t < T_BOLA1:
        cam = viaje(t, T_BOLA0, T_BOLA1, (CAM_BAT[0], CAM_BAT[1], CAM_BAT[2] * 1.05), CAM_BOLA)
    else:
        cam = Ti.Camara(CAM_BOLA[0], CAM_BOLA[1], kf(t, [(T_BOLA1, CAM_BOLA[2]), (13.9, CAM_BOLA[2] * 1.06)]))
    dx, dy = deriva(t)
    cam.cx += dx
    cam.cy += dy
    return cam


# ------------------------------------------------------------------ movimiento secundario del elenco
T_PESA = 8.02                         # «Pesa.» en la voz guía (L3)
_pose_persona_v1, _pose_perro_v1, _ola_v1 = V.pose_persona, V.pose_perro, V.ola


def pose_persona(t, f):
    p = _pose_persona_v1(t, f)
    vida = 1 - suave((t - V.T_MORF0) / 0.4)
    mece = 1.4 * math.sin(0.5 * V.PH_PERSONA[f] + 0.6)          # balanceo lento, a medio ritmo de la respiración
    peso = V.bache(t, T_PESA - 0.04, 0.16, 1.3)                   # se hunde rápido y tarda en recuperarse
    p["torso"]["rot"] += (mece - 3.5 * peso) * vida
    p["torso"]["ty"] = p["torso"].get("ty", 0.0) + 6.0 * peso
    p["cabeza"]["rot"] += (-6.0 * peso + 0.8 * math.sin(0.9 * t + 1.2)) * vida
    p["raiz"]["sy"] -= 0.02 * peso
    return p


def _sacudida(t, t0, amp, frec=26.0, dec=5.0):
    return 0.0 if t < t0 else amp * math.exp(-dec * (t - t0)) * math.sin(frec * (t - t0))


def pose_perro(t, f):
    p = _pose_perro_v1(t, f)
    vivo = c01((t - V.T_LLEGA) / 1.0)
    p["oreja"]["rot"] += sum(_sacudida(t, t0, 7.0) for t0 in (9.0, 15.25, 18.35)) * vivo
    p["cola"]["rot"] += 3.0 * math.sin(2 * math.pi * t / 3.1 + 0.8) * vivo
    p["raiz"]["rot"] = 0.45 * math.sin(0.5 * V.PH_PERRO[f] + 2.0) * vivo
    return p


def ola(t):
    """Entrada en ola de v1 + vaivén propio de cada persona (los puños quedan en la roca)."""
    base = _ola_v1(t)

    def extra(X, Y):
        ex, ey = base(X, Y)
        k = c01((t - 22.2) / 0.6)
        if k <= 0:
            return ex, ey
        cuerpo = np.clip((Y - 540.0) / 150.0, 0, 1) * k
        fase = X / 115.0
        ex = ex + (3.2 * np.sin(2 * np.pi * (t - 22.2) / 2.3 + fase) * cuerpo).astype(np.float32)
        ey = ey + (2.0 * np.sin(2 * np.pi * (t - 22.2) / 1.8 + fase + 1.0) * cuerpo).astype(np.float32)
        return ex, ey
    return extra


def sin_grano(T):
    """Quita el grano del papel de la pieza (la escena ya tiene el suyo)."""
    return np.clip(T / 0.92, 0, 1)


# ------------------------------------------------------------------ «Repartir el peso» desde el calco v5
# La lámina dibuja la sombra de abajo de la roca pegada al pelo. Para animar, la roca se completa: borde inferior
# (px de la pieza), sombra rayada en lugar de las manchas, y los puños pasan a la capa de las personas, por delante.
BORDE_INF = [(235, 649), (325, 655), (440, 654), (540, 648), (640, 636), (738, 628), (875, 624), (970, 634), (1045, 634),
             (1200, 653), (1350, 668), (1475, 679), (1560, 672), (1642, 642)]
PUÑOS = [[(636, 510), (700, 492), (772, 502), (772, 572), (750, 610), (738, 645), (652, 645), (640, 580)],
         [(1012, 552), (1035, 508), (1085, 492), (1140, 498), (1138, 560), (1126, 645), (1048, 645), (1040, 604),
          (1010, 600)]]
MANCHAS = [(262, 528, 552, 662), (578, 560, 652, 662), (1106, 572, 1182, 662), (1198, 545, 1495, 690)]
SUELTOS = [(590, 652, 616, 735), (572, 750, 610, 794), (1026, 862, 1100, 902)]     # restos de hojas de color


def _lineas_motor(hh, ww, trazos, seed):
    h, b = (V.Lz.Hoja(ww, hh, seed=seed, acabado="ted") for _ in range(2))
    for i, (pts, w) in enumerate(trazos):
        h.linea_mano(pts, "linea", w=w, closed=False, partir=1e9, repaso=0.0, seed=seed + i, peso_luz=0.0)
    out = []
    for n, x in (("a", h), ("b", b)):
        ruta = os.path.join(CACHE, f"_tmp_linea_{os.getpid()}_{n}.png")
        x.guardar(ruta)
        out.append(np.asarray(Image.open(ruta).convert("RGB"), np.float32))
        os.remove(ruta)
    return sin_grano(V.transmitancia(out[0], out[1]))


def preparar_apoyo():
    """Como video.preparar_apoyo, con la pieza del calco v5: la roca ya trae el rayado del motor (se usa tal
    cual) y las personas son línea y grafito. Devuelve (spr_roca, spr_personas, rig)."""
    img = np.asarray(Image.open(os.path.join(CALCO5, "apoyo_compartido.png")).convert("RGB"), np.float32)
    mapa = np.asarray(Image.open(os.path.join(CALCO5, "_capas_apoyo_compartido.png")).convert("RGB").resize(
        (img.shape[1], img.shape[0]), Image.NEAREST), np.int32)
    hh, ww = img.shape[:2]
    papel = np.percentile(img.reshape(-1, 3), 99.5, axis=0)
    T = V.transmitancia(img, papel[None, None, :])
    tono = np.abs(mapa - np.array([250, 214, 165])).sum(2) < 40
    tono[int(0.5 * hh):] = False
    n, lab, st, _ = cv2.connectedComponentsWithStats(tono.astype(np.uint8), 8)
    roca = lab == (1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])))
    roca = cv2.morphologyEx(roca.astype(np.uint8), cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0
    from skimage.morphology import remove_small_holes
    roca = remove_small_holes(roca, max_size=6000)
    T = sin_grano(T)
    X, Y = np.meshgrid(np.arange(ww), np.arange(hh))
    bx, by = np.array(BORDE_INF, float).T
    arriba = Y < np.interp(np.arange(ww), bx, by)[None, :]
    centro = (X >= bx[0]) & (X <= bx[-1])
    manchas = np.zeros((hh, ww), bool)
    for x0, y0, x1, y1 in MANCHAS:
        manchas[y0:y1, x0:x1] = True
    puños = np.zeros((hh, ww), np.uint8)
    for pol in PUÑOS:
        cv2.fillPoly(puños, [np.array(pol, np.int32)], 1)
    puños = puños > 0
    # roca completa: la máscara de la lámina + todo lo que queda encima del borde inferior en el centro
    roca = np.where(centro, (roca | (Y > 480)) & arriba, roca)
    zona = cv2.dilate(roca.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))) > 0
    de_la_roca = np.where(centro, arriba, zona) | (Y < 440)
    T_roca = np.ones_like(T)
    T_roca[de_la_roca] = T[de_la_roca]
    banda = centro & (Y > np.interp(np.arange(ww), bx, by)[None, :] - 16)
    rehacer = (manchas | puños | banda) & de_la_roca & centro
    T_roca[rehacer] = 1.0
    from shapely.geometry import box
    sombra = V.hoja_rayado(ww, hh, box(200, 480, 1700, 700), V.pasadas_zona(2.0), 71, "roca_sombra")
    T_roca[rehacer] = sin_grano(sombra)[rehacer]
    T_roca *= _lineas_motor(hh, ww, [(BORDE_INF, 9.0)], 73)
    T_pers = T.copy()
    abajo = centro & (Y < np.interp(np.arange(ww), bx, by)[None, :] + 9)      # resto de la línea de la roca
    T_pers[(de_la_roca | abajo) & ~puños] = 1.0
    for x0, y0, x1, y1 in SUELTOS:
        T_pers[y0:y1, x0:x1] = 1.0
    T_pers *= _lineas_motor(hh, ww, [([(645, 565), (648, 600), (650, 652)], 9.0),
                                     ([(1132, 545), (1129, 600), (1121, 652)], 9.0)], 75)   # borde tapado del brazo
    tapa_roca = cv2.GaussianBlur(roca.astype(np.float32), (0, 0), 1.2)
    tapa_pers = cv2.GaussianBlur(cv2.erode(puños.astype(np.uint8), np.ones((9, 9))).astype(np.float32), (0, 0), 1.2)
    K = 1.0 / V.AP_S
    off = (-V.AP_X0 * K, -V.AP_Y0 * K)
    spr_roca = Ti.Sprite(T_roca, tapa_roca, K, off)
    spr_pers = Ti.Sprite(T_pers, tapa_pers, K, off)
    roca_f = cv2.GaussianBlur(roca.astype(np.float32), (0, 0), 6)

    def infl_roca(X, Y):
        px = ((X - V.AP_X0) * K).astype(np.float32)
        py = ((Y - V.AP_Y0) * K).astype(np.float32)
        r = cv2.remap(roca_f, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        col = np.zeros_like(X, np.float32)
        for a, b in ((470, 800), (990, 1320)):
            col = np.maximum(col, np.clip((px - a) / 40.0, 0, 1) * np.clip((b - px) / 40.0, 0, 1))
        rampa = np.clip((1000 - py) / (1000 - 640), 0, 1)
        return np.maximum(r, col * rampa)

    rig = Ti.Rig([dict(nombre="raiz", padre=None, piv=(480, 800)),
                  dict(nombre="roca", padre="raiz", piv=(480, 545), region=infl_roca)],
                 (V.AP_X0 - 10, V.AP_Y0 - 10, V.AP_X0 + ww * V.AP_S + 10, V.AP_Y0 + hh * V.AP_S + 10),
                 paso=5.0, semilla=5)
    return spr_roca, spr_pers, rig


V.camara, V.pose_persona, V.pose_perro, V.ola, V.preparar_apoyo = camara, pose_persona, pose_perro, ola, preparar_apoyo


# ------------------------------------------------------------------ metáfora 1: agotamiento_bateria
BAT_X0, BAT_Y0, BAT_S = -1250.0, 330.0, 0.40       # ubicación en el papel (unidades por px de la pieza)
BAT_DER = 532                                      # línea derecha del bloque de carga en la lámina (px)
BAT_LLENA = 1430                                   # línea derecha con carga completa (mismo margen que a la izq.)
BAT_GOLPES = (9.95, 10.74, 11.20)                  # «energía», «sueño», «ganas»


class Bateria:
    """La pieza en v5 sin rayado (solo línea) se separa en cuerpo y bloque de carga. El bloque se arma en cada
    cuadro: borde izquierdo fijo, bordes de arriba y abajo estirados (son horizontales), borde derecho
    desplazado y rayado del motor recortado. En el nivel 0 queda exactamente como la lámina."""

    def __init__(self):
        img = np.asarray(Image.open(os.path.join(CACHE, "v5lineas", "agotamiento_bateria.png")).convert("RGB"),
                         np.float32)
        papel = np.percentile(img.reshape(-1, 3), 99.5, axis=0)
        T = sin_grano(V.transmitancia(img, papel[None, None, :]))
        self.hh, self.ww = T.shape[:2]
        self.y0, self.y1 = 195, 790
        self.cuerpo = T.copy()
        self.cuerpo[self.y0:self.y1, 205:560] = 1.0
        self.izq = T[self.y0:self.y1, 205:290].copy()
        self.med = T[self.y0:self.y1, 290:480].copy()
        self.der = T[self.y0:self.y1, 480:560].copy()
        from shapely.geometry import box
        self.rayado = V.hoja_rayado(self.ww, self.hh, box(250, 222, BAT_LLENA - 8, 758), V.pasadas_zona(2.0), 61,
                                    "bateria_carga")
        self.K = 1.0 / BAT_S
        self.off = (-BAT_X0 * self.K, -BAT_Y0 * self.K)
        self.cero = np.zeros((self.hh, self.ww), np.float32)

    @staticmethod
    def nivel(t):
        """1 = carga completa, 0 = la carga de la lámina. Baja en tres golpes con la voz (con rebote)."""
        a, b, c = BAT_GOLPES
        return kf(t, [(a, 1.0), (a + 0.36, 0.62, sale_atras), (b, 0.62), (b + 0.32, 0.30, sale_atras), (c, 0.30),
                      (c + 0.32, 0.0, sale_atras)])

    def capa(self, t, cam):
        dx = int(round(self.nivel(t) * (BAT_LLENA - BAT_DER)))
        y0, y1 = self.y0, self.y1
        B = np.ones_like(self.cuerpo)
        xr = BAT_DER + dx - 8
        B[:, :xr] = sin_grano(self.rayado[:, :xr])
        B[y0:y1, 205:290] *= self.izq
        wm = 190 + dx
        if wm > 2:
            B[y0:y1, 290:290 + wm] *= cv2.resize(self.med, (wm, y1 - y0), interpolation=cv2.INTER_LINEAR)
        B[y0:y1, 290 + wm:370 + wm] *= self.der
        tit = 0.0                                         # la última barra titila
        for t0 in (11.62, 11.86):
            u = (t - t0) / 0.18
            if 0 <= u <= 1:
                tit = max(tit, math.sin(math.pi * u))
        B = 1 - (1 - 0.8 * tit) * (1 - B)
        T = self.cuerpo * B
        frente = kf(t, [(T_BAT0 + 0.25, -60.0), (T_BAT1 + 0.35, self.ww + 60.0, sale3)])   # se dibuja al llegar
        rampa = np.clip((frente - np.arange(self.ww, dtype=np.float32)) / 70.0, 0, 1)[None, :, None]
        T = 1 - (1 - T) * rampa
        q = 0.035 * sum(V.bache(t, g, 0.06, 0.35) for g in BAT_GOLPES)
        tiembla = 1.6 * math.sin(t * 61) * V.bache(t, BAT_GOLPES[2] + 0.3, 0.05, 0.5)
        A = Ti.afin(sx=1 + 0.5 * q, sy=1 - q, tx=tiembla, piv=(BAT_X0 + 830 * BAT_S, BAT_Y0 + 842 * BAT_S))
        spr = Ti.Sprite(T, self.cero, self.K, self.off)
        return Ti.muestrear(spr, cam, A, caja=(BAT_X0, BAT_Y0, BAT_X0 + self.ww * BAT_S, BAT_Y0 + self.hh * BAT_S),
                            margen=6)


# ------------------------------------------------------------------ metáfora 2: depresion_arrastrando_bola
BOLA_X0, BOLA_Y0, BOLA_S = -2350.0, 180.0, 0.40
TIRONES = ((12.42, 1.0), (13.05, 1.35))           # «hace», «cueste más»


def _pb(px, py):
    return (BOLA_X0 + px * BOLA_S, BOLA_Y0 + py * BOLA_S)


class Bola:
    """Títere de la pieza v5: el cuerpo respira, el torso (con brazo y cabeza) tira hacia adelante y la bola,
    con retraso y resorte, se mece y vuelve: el esfuerzo no la mueve."""

    def __init__(self):
        img = np.asarray(Image.open(os.path.join(CALCO5, "depresion_arrastrando_bola.png")).convert("RGB"),
                         np.float32)
        papel = np.percentile(img.reshape(-1, 3), 99.5, axis=0)
        T = sin_grano(V.transmitancia(img, papel[None, None, :]))
        hh, ww = T.shape[:2]
        K = 1.0 / BOLA_S
        self.spr = Ti.Sprite(T, np.zeros((hh, ww), np.float32), K, (-BOLA_X0 * K, -BOLA_Y0 * K))
        cuerpo = [_pb(x, y) for x, y in ((830, 1500), (840, 1290), (980, 820), (990, 560), (1060, 360), (1300, 150),
                                          (1660, 120), (1690, 450), (1450, 520), (1420, 1000), (1570, 1400),
                                          (1575, 1500))]
        torso = [_pb(x, y) for x, y in ((985, 850), (990, 640), (1040, 450), (1120, 330), (1250, 270), (1340, 230),
                                         (1420, 140), (1650, 130), (1680, 420), (1500, 500), (1400, 470),
                                         (1390, 990), (1275, 990), (1265, 860))]
        cab, bola = _pb(1490, 300), _pb(424, 1144)
        self.rig = Ti.Rig([
            dict(nombre="raiz", padre=None, piv=_pb(900, 1480)),
            dict(nombre="cuerpo", padre="raiz", piv=_pb(1180, 1478), pluma=14, region=[cuerpo]),
            dict(nombre="torso", padre="cuerpo", piv=_pb(1180, 845), pluma=22, region=[torso]),
            dict(nombre="cabeza", padre="torso", piv=_pb(1370, 380), pluma=10, region=[(cab[0], cab[1], 175 * BOLA_S)]),
            dict(nombre="bola", padre="raiz", piv=_pb(424, 1490), pluma=12, region=[(bola[0], bola[1], 395 * BOLA_S)]),
        ], (BOLA_X0 - 10, BOLA_Y0 - 10, BOLA_X0 + ww * BOLA_S + 10, BOLA_Y0 + hh * BOLA_S + 10), paso=5.0, semilla=9)
        self.caja = self.rig.caja
        n = int(V.DUR * FPS) + 2                      # la bola sigue al tirón con retraso y resorte
        self.giro = np.zeros(n)
        th, om, dt = 0.0, 0.0, 1.0 / FPS
        for i in range(n):
            obj = 2.6 * self.tension(i / FPS - 0.10)
            for _ in range(4):
                om += (60.0 * (obj - th) - 6.5 * om) * dt / 4
                th += om * dt / 4
            self.giro[i] = th

    @staticmethod
    def tension(t):
        v = 0.0
        for t0, amp in TIRONES:
            v = max(v, amp * kf(t, [(t0, 0.0), (t0 + 0.20, 1.0, sale3), (t0 + 0.48, 1.0), (t0 + 0.95, 0.15, io3)]))
        return v

    def pose(self, t, f):
        e = self.tension(t)
        resp = math.sin(2 * math.pi * t / 3.0)
        return {"cuerpo": dict(sy=1 + 0.008 * resp - 0.015 * e, sx=1 + 0.008 * e),
                "torso": dict(rot=6.5 * e + 0.35 * math.sin(t * 55) * e + 0.6 * resp),
                "cabeza": dict(rot=4.0 * e + 1.0 * math.sin(0.8 * t)),
                "bola": dict(rot=float(self.giro[min(f, len(self.giro) - 1)]))}

    def capa(self, t, f, cam, vib):
        pose = self.pose(t, f)
        D = self.rig.campo(pose)
        return Ti.muestrear(self.spr, cam, None, self.rig, D, vib, mats=self.rig.mundo(pose).values())


# ------------------------------------------------------------------ escena
class Escena2(V.Escena):
    def __init__(self):
        super().__init__()
        self.bat = Bateria()
        self.bola = Bola()

    def cuadro(self, f):
        t = f / FPS
        cam = camara(t)
        img = self.fondo.copy()
        vib = ((f // 2) % 3, 1.1)
        a_suelo = 1 - suave((t - V.T_MORF0) / 0.5)
        c = Ti.muestrear(self.suelo, cam, rig=self.rig_suelo, vibra=vib)
        if c is not None and a_suelo > 0:
            (x0, y0, x1, y1), T, a = c
            frente = kf(t, [(0, 60.0), (0.9, 900.0, sale3)])
            xs = cam.a_escena(np.arange(x0, x1, dtype=np.float32), 0)[0]
            rampa = np.clip((frente - xs) / 40.0, 0, 1)[None, :]
            T = 1 - (1 - T) * rampa[..., None]
            Ti.componer(img, self.fondo, ((x0, y0, x1, y1), T, a * rampa), alfa=a_suelo)
        a_perro = suave((t - 3.5) / 0.35)
        if a_perro > 0 and t < V.T_MORF0:
            pose = pose_perro(t, f)
            A = V.afin_perro(t)
            M = self.rig_perro.mundo(pose)
            D = self.rig_perro.campo(pose, excluir={"ojo"})
            mc = [v for k, v in M.items() if k != "ojo"]
            Ti.componer(img, self.fondo, Ti.muestrear(self.perro, cam, A, self.rig_perro, D, vib, mats=mc), a_perro)
            D2 = self.rig_perro.campo(pose)
            e = np.array([[236, 226, 1], [316, 226, 1], [236, 300, 1], [316, 300, 1]], float) @ M["ojo"].T
            Ti.componer(img, self.fondo, Ti.muestrear(self.ojo, cam, A, self.rig_perro, D2, vib, margen=30,
                                                      caja=(e[:, 0].min(), e[:, 1].min(), e[:, 0].max(), e[:, 1].max()),
                                                      mats=[M["cabeza"], M["ojo"]]), a_perro)
        if V.T_MORF0 <= t <= V.T_MORF1 + 0.15:
            a_m = 1 - suave((t - V.T_MORF1 + 0.1) / 0.25)
            pose = self.pose_morf
            D = self.rig_perro.campo(pose, excluir={"ojo"})
            mc = [v for k, v in self.rig_perro.mundo(pose).items() if k != "ojo"]
            perro = Ti.muestrear(self.perro, cam, V.afin_perro(V.T_MORF0), self.rig_perro, D, vib, mats=mc)
            Ti.componer(img, self.fondo, self.morf.capa(t, cam, perro), a_m)
        a_pers = 1 - suave((t - V.T_MORF0) / 0.4)
        if a_pers > 0:
            pp = pose_persona(t, f)
            D = self.rig_persona.campo(pp)
            Ti.componer(img, self.fondo, Ti.muestrear(self.persona, cam, None, self.rig_persona, D, vib,
                                                      mats=self.rig_persona.mundo(pp).values()), a_pers)
        # metáforas de la línea 3 (en el mismo papel, a la izquierda de la persona)
        if T_BAT0 <= t <= T_BOLA1 + 0.05:
            Ti.componer(img, self.fondo, self.bat.capa(t, cam), ocluir=False)
        if T_BOLA0 <= t < 13.9:
            Ti.componer(img, self.fondo, self.bola.capa(t, f, cam, vib), ocluir=False)
        if t >= V.T_MORF1 - 0.15:
            pr = V.pose_roca(t)
            a_roca = suave((t - V.T_MORF1 + 0.15) / 0.25)
            tinta = kf(t, [(22.2, 1.0), (26.0, 0.85)])
            A = Ti.afin(sx=pr["sx"], sy=pr["sy"], ty=pr["ty"], piv=(480, 545))
            c = Ti.muestrear(self.roca, cam, A, caja=(V.AP_X0, V.AP_Y0, V.AP_X0 + 760, V.AP_Y0 + 600))
            Ti.componer(img, self.fondo, c, a_roca, tinta=tinta)
        if t >= V.T_SUBEN:
            pa = {"roca": V.pose_roca(t)}
            D = self.rig_apoyo.campo(pa, extra=ola(t))
            Ti.componer(img, self.fondo, Ti.muestrear(self.personas, cam, None, self.rig_apoyo, D, vib,
                                                      mats=self._mats_ola(t, pa)))
        for a, b, ti in self.subs:
            if a - 0.2 <= t <= b + 0.2:
                al = suave((t - a) / 0.15) * (1 - suave((t - b) / 0.15))
                V.poner_texto(img, self.fondo, ti, W / 2, 1034, al)
        if t >= 26.9:
            t1, t2 = self.cierre
            al = suave((t - 26.95) / 0.5)
            V.poner_texto(img, self.fondo, t1, W / 2, 500, al, dy=14 * (1 - sale3((t - 26.95) / 0.6)))
            al2 = suave((t - 27.35) / 0.5)
            V.poner_texto(img, self.fondo, t2, W / 2, 590, al2, dy=10 * (1 - sale3((t - 27.35) / 0.6)))
        return (np.clip(img, 0, 1) * 255).round().astype(np.uint8)


CLAVES = [1.5, 4.8, 8.25, 9.75, 10.5, 11.7, 12.62, 13.25, 15.6, 20.9, 22.6, 25.8]


def main():
    esc = Escena2()
    if "--cuadros" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--cuadros") + 1].split(",")]
        carpeta = os.path.join(CACHE, "cuadros_v2")
        os.makedirs(carpeta, exist_ok=True)
        out = []
        for t in ts:
            im = esc.cuadro(int(round(t * FPS)))
            Image.fromarray(im).save(os.path.join(carpeta, f"t{t:05.2f}.jpg"), quality=92)
            out.append((t, im))
        print(V.hoja_contacto(out, os.path.join(carpeta, "_hoja.jpg")))
        return
    n = int(round(V.DUR * FPS))
    if "--parte" in sys.argv:
        i, k = map(int, sys.argv[sys.argv.index("--parte") + 1].split("/"))
        carpeta = sys.argv[sys.argv.index("--dir") + 1]
        os.makedirs(carpeta, exist_ok=True)
        t0 = time.time()
        for f in range(i, n, k):
            ruta = os.path.join(carpeta, f"f{f:04d}.png")
            if not os.path.exists(ruta):
                Image.fromarray(esc.cuadro(f)).save(ruta, compress_level=1)
            if f % (k * 24) == i:
                print(f"parte {i}: cuadro {f}/{n} ({time.time() - t0:.0f} s)", flush=True)
        return
    if "--codificar" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--codificar") + 1]
        os.makedirs(V.SALIDA, exist_ok=True)
        wav = V.pista_audio(os.path.join(CACHE, "voz", "pista.wav"))
        mp4 = os.path.join(V.SALIDA, "depresion_prueba_v2.mp4")
        subprocess.run([V.ffmpeg(), "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                        os.path.join(carpeta, "f%04d.png"), "-i", wav, "-c:v", "libx264", "-preset", "slow",
                        "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a",
                        "160k", "-shortest", mp4], check=True)
        fotos = [(c, np.asarray(Image.open(os.path.join(carpeta, f"f{int(round(c * FPS)):04d}.png"))))
                 for c in CLAVES]
        print(mp4, f"{os.path.getsize(mp4) / 1e6:.1f} MB")
        print(V.hoja_contacto(fotos, os.path.join(V.SALIDA, "depresion_prueba_v2_cuadros.jpg")))
        return
    raise SystemExit("Usá --cuadros, --parte i/n --dir carpeta, o --codificar carpeta (ver docstring).")


if __name__ == "__main__":
    main()
