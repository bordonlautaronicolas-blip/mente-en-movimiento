"""Prueba de video «Depresión» (29,6 s, 16:9, 24 fps) con los personajes que ya existen.

Elenco (sin personajes ni objetos nuevos):
- depresion_perro_gigante (canónica): perro y persona retraída de `perro_depresion.svg`, dibujados por el
  motor de lápiz y animados con títeres de deformación (capas.py + titeres.py).
- apoyo_compartido («Repartir el peso»): calco v4 de la lámina «Banco de metáforas visuales».

Uso:  python video.py               → mm/revision/video/depresion_prueba_v1.mp4 (+ hoja de cuadros clave)
      python video.py --cuadros 4.2,9.6,16.0   → solo esos cuadros en cache/cuadros/ (para revisar poses)
Estado: PRUEBA TÉCNICA de movimiento. Guion, casting, encuadres y tipografía: REQUIERE DIRECCIÓN DE ARTE.
"""
import math
import os
import subprocess
import sys
import time
import wave

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
MM = os.path.dirname(AQUI)
sys.path.insert(0, MM)
sys.path.insert(0, AQUI)

import capas  # noqa: E402
import lapiz as Lz  # noqa: E402
import titeres as Ti  # noqa: E402
from titeres import kf, io3, sale3, entra3, suave, sale_atras, c01  # noqa: E402

W, H, FPS = Ti.W, Ti.H, 24
DUR = 29.6
CACHE = capas.CACHE
SALIDA = os.path.join(MM, "revision", "video")
PAPEL_RGB = np.array([246, 244, 238], np.float32) / 255.0
FFMPEG = os.environ.get("MM_FFMPEG", "")

# ------------------------------------------------------------------ guion y tiempos (de la voz guía)
VOZ = [  # (id, inicio del archivo en s, fragmentos de subtítulo)
    ("L1", 0.80, ["La depresión no es solo estar triste."]),
    ("L2", 3.40, ["A veces se siente como un perro enorme", "que se instala a tu lado."]),
    ("L3", 7.70, ["Pesa. Quita energía, sueño y ganas,", "y hace que todo cueste más."]),
    ("L4", 14.10, ["No es debilidad ni falta de voluntad.", "Es un problema de salud, y tiene tratamiento."]),
    ("L5", 20.60, ["Hablarlo con alguien de confianza,", "o con un profesional, ayuda a repartir el peso."]),
]
CIERRE = ("Pedir ayuda también es un paso.",
          "Si estás en crisis o pensás en hacerte daño, buscá ayuda urgente en tu zona.")
T_LLEGA = 6.10        # el perro termina de crecer (YAML: expandir_contraer, 2,6 s, ease-in-out)
T_MORF0, T_MORF1 = 20.60, 21.85
T_SUBEN = 21.25       # las tres personas de «Repartir el peso» entran en ola


# ------------------------------------------------------------------ utilidades
def ffmpeg():
    if FFMPEG and os.path.exists(FFMPEG):
        return FFMPEG
    import shutil
    if shutil.which("ffmpeg"):
        return shutil.which("ffmpeg")
    raise SystemExit("Falta ffmpeg: definí MM_FFMPEG con la ruta a ffmpeg.exe (con libx264).")


def cargar_npz(nombre):
    z = np.load(os.path.join(CACHE, f"capa_{nombre}_{capas.TAM}.npz"))
    return Ti.Sprite(z["T"], z["tapa"], capas.K, capas.OFF)


def transmitancia(img, papel):
    T = np.clip(img / np.maximum(papel, 1.0), 0, 1)
    T[T.min(axis=2) > 0.975] = 1.0
    return T


def hoja_rayado(Wt, Ht, poligono, pasadas, seed, nombre):
    """Rayado del motor (Lz.Hoja.rayado) dentro de un polígono; devuelve transmitancia float32 HxWx3."""
    ruta = os.path.join(CACHE, f"_tex_{nombre}.png")
    if os.path.exists(ruta):
        return np.asarray(Image.open(ruta), np.float32) / 255.0
    h = Lz.Hoja(Wt, Ht, seed=seed, acabado="ted")
    for i, p in enumerate(pasadas):
        h.rayado(poligono, seed=seed * 10 + i, **p)
    tmp = os.path.join(CACHE, f"_tmp_{nombre}.png")
    h.guardar(tmp)
    blanco = os.path.join(CACHE, f"_tmpb_{nombre}.png")
    Lz.Hoja(Wt, Ht, seed=seed, acabado="ted").guardar(blanco)
    T = transmitancia(np.asarray(Image.open(tmp), np.float32), np.asarray(Image.open(blanco), np.float32))
    Image.fromarray((T * 255).round().astype(np.uint8)).save(ruta)
    return T


def pasadas_masa(esc, ang=-60):
    """Las tres pasadas de las masas de grafito de hibrido.renderizar (perro), a escala `esc`."""
    return [dict(ang=ang, sep=2.2 * esc, medio="blando", w=2.4 * esc, nervioso=0.35, presion=1.1),
            dict(ang=ang + 80, sep=3.2 * esc, medio="blando", w=2.0 * esc, nervioso=0.5, presion=0.95),
            dict(ang=ang + 35, sep=4.5 * esc, medio="crayon", w=2.2 * esc, nervioso=0.5, presion=0.8)]


def pasadas_zona(esc):
    """Las dos pasadas de las zonas grises (nivel 2) de hibrido.renderizar."""
    return [dict(ang=-55, sep=6.0 * esc, medio="hb", w=1.05 * esc, nervioso=0.5, presion=0.72),
            dict(ang=35, sep=7.0 * esc, medio="hb", w=1.0 * esc, nervioso=0.5, presion=0.65)]


# ------------------------------------------------------------------ elenco: perro y persona retraída
ESC_MOTOR = capas.TAM / 900.0          # escala del motor en las capas (anchos y separaciones)

RIG_PERRO = [
    dict(nombre="raiz", padre=None, piv=(565, 770)),
    dict(nombre="cabeza", padre="raiz", piv=(470, 430), pluma=34,
         region=[[(105, 170), (400, 165), (470, 245), (535, 330), (525, 420), (455, 440), (400, 415),
                  (330, 400), (105, 392)]]),
    dict(nombre="oreja", padre="cabeza", piv=(340, 214), pluma=13,
         region=[[(316, 204), (356, 193), (412, 258), (452, 338), (447, 397), (398, 402), (358, 330),
                  (324, 250)]]),
    dict(nombre="cola", padre="raiz", piv=(688, 748), pluma=13,
         region=[[(672, 710), (845, 698), (850, 772), (672, 784)]]),
    dict(nombre="ojo", padre="cabeza", piv=(276, 262), pluma=5, region=[(276, 262, 21)]),
]
RIG_PERSONA = [
    dict(nombre="raiz", padre=None, piv=(292, 768)),
    dict(nombre="torso", padre="raiz", piv=(302, 762), pluma=28,
         region=[[(158, 540), (305, 540), (332, 640), (338, 712), (250, 722), (160, 700)]]),
    dict(nombre="cabeza", padre="torso", piv=(262, 640), pluma=13, region=[(233, 603, 40)]),
]


def fase(per_de_t):
    """Fase acumulada 2π∫dt/per(t) en cada cuadro (la respiración cambia de ritmo sin saltos)."""
    n = int(DUR * FPS) + 2
    ph = np.zeros(n)
    for i in range(1, n):
        ph[i] = ph[i - 1] + 2 * math.pi / per_de_t(i / FPS) / FPS
    return ph


PH_PERRO = fase(lambda t: 3.6 if t < 7.5 else (4.4 if t < 13.9 else 3.9))
PH_PERSONA = fase(lambda t: 3.3 if t < 7.5 else (4.8 if t < 13.9 else 4.0))


def bache(t, t0, sube=0.08, baja=0.55):
    """Impulso 0→1→0 (llega rápido, se va lento)."""
    if t < t0:
        return 0.0
    if t < t0 + sube:
        return sale3((t - t0) / sube)
    return 1.0 - io3((t - t0 - sube) / baja)


def parpadeo(t, tiempos, dur=0.30):
    v = 0.0
    for t0 in tiempos:
        u = (t - t0) / dur
        if 0 <= u <= 1:
            v = max(v, sale3(u / 0.35) if u < 0.35 else (1.0 if u < 0.5 else 1 - io3((u - 0.5) / 0.5)))
    return v


def giro_cabeza_perro(t):
    base = kf(t, [(0, 0), (6.45, 0), (7.3, -6), (8.0, -6), (10.2, -26), (15.4, -26), (16.05, -31, io3),
                  (16.6, -31), (17.7, -26, io3), (20.6, -26)])
    micro = 1.1 * math.sin(t * 0.9 + 0.4) + 0.6 * math.sin(t * 2.3 + 1.7)
    return base + micro * (0.0 if t < T_LLEGA else min(1.0, (t - T_LLEGA) / 1.0))


def _oreja():
    """Arrastre de la oreja: resorte amortiguado que sigue al giro de la cabeza (superposición)."""
    n = int(DUR * FPS) + 2
    out = np.zeros(n)
    th, om = 0.0, 0.0
    dt = 1.0 / FPS
    for i in range(n):
        t = i / FPS
        obj = giro_cabeza_perro(t)
        if abs(t - T_LLEGA) < dt / 2:
            om += 150.0                                   # al aterrizar, la oreja cae y rebota
        for _ in range(4):
            om += (70.0 * (obj - th) - 8.5 * om) * dt / 4
            th += om * dt / 4
        out[i] = th - obj
    return out


OREJA = _oreja()


def pose_perro(t, f):
    resp = math.sin(PH_PERRO[f])
    amp = 0.010 if t < 7.5 else (0.017 if t < 13.9 else 0.012)
    golpe = 0.05 * bache(t, T_LLEGA, 0.07, 0.6)
    raiz = dict(sy=1 + amp * resp - golpe, sx=1 - 0.5 * amp * resp + 0.6 * golpe)
    cabeza = dict(rot=giro_cabeza_perro(t), ty=2.5 * resp)
    cola = dict(rot=2.5 * math.sin(2 * math.pi * t / 5.3) - 6 * bache(t, T_LLEGA + 0.05, 0.1, 0.7))
    cierre = suave((t - 20.25) / 0.35)                  # al final cierra los ojos (calma)
    blink = max(parpadeo(t, [7.05, 9.1, 12.45, 16.95, 18.85]), cierre)
    return {"raiz": raiz, "cabeza": cabeza, "oreja": dict(rot=float(OREJA[f])), "cola": cola,
            "ojo": dict(sy=1 - 0.86 * blink)}


def afin_perro(t):
    u = io3((t - 3.5) / (T_LLEGA - 3.5))
    s = kf(t, [(3.5, 0.22), (5.85, 1.03, io3), (T_LLEGA + 0.25, 1.0, io3)])
    return Ti.afin(s, tx=(705 - 565) * (1 - u), ty=(650 - 770) * (1 - u), piv=(565, 770))


def pose_persona(t, f):
    resp = math.sin(PH_PERSONA[f])
    amp = 0.013 if t < 7.5 else (0.009 if t < 13.9 else 0.012)
    sobresalto = bache(t, T_LLEGA + 0.08, 0.1, 0.7)
    raiz = dict(sy=1 + amp * resp - 0.03 * sobresalto, sx=1 - 0.4 * amp * resp + 0.012 * sobresalto)
    torso = kf(t, [(0, 0), (1.0, 0), (2.0, 2.0), (2.6, 2.0), (3.4, 0), (6.2, 0), (6.32, -2.5, sale3),
                   (7.0, -1.5), (8.2, -1.5), (10.0, -4), (11.4, -4), (11.9, -2.5), (12.6, -5, entra3),
                   (14.4, -5), (14.85, -6.5), (15.55, 2.5, sale3), (16.2, 2.5), (17.4, -4.5, io3),
                   (18.2, -4.5), (19.0, -2.0), (20.6, -2.0)])
    cabeza = kf(t, [(0, 0), (1.0, 0), (1.8, 5), (2.6, 5), (3.4, 0), (6.2, 0), (6.32, -5, sale3), (7.0, -4),
                    (8.2, -4), (10.0, -9), (11.4, -9), (11.9, -4), (12.6, -10, entra3), (14.4, -10),
                    (14.85, -12), (15.55, 8, sale3), (16.2, 8), (17.4, -9, io3), (18.3, -9), (19.1, -3),
                    (20.6, -3)])
    return {"raiz": raiz, "torso": dict(rot=torso, ty=-3 * c01((t - 14.85) / 0.7) * (1 - c01((t - 16.2) / 1.2))),
            "cabeza": dict(rot=cabeza)}


def camara(t):
    if t < 7.5:
        cam = Ti.Camara(kf(t, [(0, 485), (7.5, 470)]), 520, kf(t, [(0, 1.20), (7.5, 1.30)]))
        if T_LLEGA <= t < T_LLEGA + 0.4:
            a = 3.2 * (1 - (t - T_LLEGA) / 0.4)
            cam.shx, cam.shy = a * math.sin(t * 95), a * math.cos(t * 71)
        return cam
    if t < 13.9:
        return Ti.Camara(kf(t, [(7.5, 300), (13.9, 292)]), kf(t, [(7.5, 548), (13.9, 552)]),
                         kf(t, [(7.5, 1.88), (13.9, 1.98)]))
    if t < T_MORF0:
        return Ti.Camara(kf(t, [(13.9, 470), (T_MORF0, 480)]), 520, kf(t, [(13.9, 1.30), (T_MORF0, 1.34)]))
    if t < 26.6:
        return Ti.Camara(480, kf(t, [(T_MORF0, 520), (T_MORF1, 470, io3)]),
                         kf(t, [(T_MORF0, 1.34), (T_MORF1, 1.40, io3)]))
    return Ti.Camara(480, kf(t, [(26.6, 470), (27.45, -420, io3)]), 1.40)


# ------------------------------------------------------------------ elenco: «Repartir el peso»
AP_X0, AP_Y0, AP_S = 102.0, 272.0, 0.42        # ubicación del calco en la escena (unidades por px)


def preparar_apoyo():
    """Separa el calco en roca (con rayado del motor) y personas. Devuelve (spr_roca, spr_personas, rig)."""
    img = np.asarray(Image.open(os.path.join(CACHE, "calco", "apoyo_compartido.png")), np.float32)
    mapa = np.asarray(Image.open(os.path.join(CACHE, "calco", "_capas_apoyo_compartido.png")).resize(
        (img.shape[1], img.shape[0]), Image.NEAREST), np.int32)
    hh, ww = img.shape[:2]
    papel = np.percentile(img.reshape(-1, 3), 99.5, axis=0)
    T = transmitancia(img, papel[None, None, :])
    tono = np.abs(mapa - np.array([250, 214, 165])).sum(2) < 40
    tono[int(0.5 * hh):] = False
    n, lab, st, _ = cv2.connectedComponentsWithStats(tono.astype(np.uint8), 8)
    roca = lab == (1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])))
    roca = cv2.morphologyEx(roca.astype(np.uint8), cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0
    from skimage.morphology import remove_small_holes
    roca = remove_small_holes(roca, max_size=6000)
    lum = img.mean(2) / 255.0
    linea = lum < 0.45
    zona = cv2.dilate(roca.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
    # rayado del motor en la roca (reemplaza el tono raster borroso del calco), a la escala de la escena
    cs, _ = cv2.findContours(roca.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    from shapely.geometry import Polygon
    poly = Polygon(c).buffer(0).simplify(1.0)
    esc_a = (ESC_MOTOR / capas.K) / AP_S
    Tr = hoja_rayado(ww, hh, poly.buffer(-1.5 * esc_a), pasadas_zona(esc_a) + [
        dict(ang=-20, sep=9.0 * esc_a, medio="hb", w=1.0 * esc_a, nervioso=0.5, presion=0.6)], 31, "roca")
    # líneas de la roca: componentes de línea que caen mayormente cerca de la roca (contorno y marcas
    # internas); de ellos, solo los píxeles cercanos (las manos y brazos que la tocan quedan con las personas)
    cerca = cv2.dilate(roca.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33))) > 0
    nl, lab_l = cv2.connectedComponents(linea.astype(np.uint8), connectivity=8)
    tot = np.bincount(lab_l.ravel(), minlength=nl)
    den = np.bincount(lab_l[cerca].ravel(), minlength=nl)
    de_roca = (den / np.maximum(tot, 1)) > 0.6
    de_roca[0] = False
    puños = np.zeros_like(linea)                       # manos que tocan la roca: quedan con las personas
    for x0, y0, x1, y1 in ((615, 470, 795, 665), (995, 470, 1160, 665), (515, 590, 625, 690),
                           (1145, 595, 1245, 695)):
        puños[y0:y1, x0:x1] = True
    linea_roca = (de_roca[lab_l] | ~puños) & cerca & linea
    linea_roca[:440] |= linea[:440]                    # arriba de los puños, toda línea es de la roca
    halo = cv2.dilate(linea_roca.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    linea_roca |= halo & (lum < 0.93) & ~puños         # el borde suave del trazo va con su línea
    T_roca = np.ones_like(T)
    T_roca[linea_roca | (zona & linea)] = T[linea_roca | (zona & linea)]
    T_roca *= Tr
    T_pers = T.copy()
    T_pers[zona | linea_roca] = 1.0
    T_pers[:440] = 1.0
    tapa_roca = cv2.GaussianBlur(roca.astype(np.float32), (0, 0), 1.2)
    K = 1.0 / AP_S
    off = (-AP_X0 * K, -AP_Y0 * K)
    spr_roca = Ti.Sprite(T_roca, tapa_roca, K, off)
    spr_pers = Ti.Sprite(T_pers, np.zeros((hh, ww), np.float32), K, off)
    # rig de las personas: los brazos se estiran con la roca (columnas de los brazos, rampa vertical)
    roca_f = cv2.GaussianBlur(roca.astype(np.float32), (0, 0), 6)

    def infl_roca(X, Y):
        px = ((X - AP_X0) * K).astype(np.float32)
        py = ((Y - AP_Y0) * K).astype(np.float32)
        r = cv2.remap(roca_f, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        col = np.zeros_like(X, np.float32)
        for a, b in ((470, 800), (990, 1320)):
            col = np.maximum(col, np.clip((px - a) / 40.0, 0, 1) * np.clip((b - px) / 40.0, 0, 1))
        rampa = np.clip((1000 - py) / (1000 - 640), 0, 1)
        return np.maximum(r, col * rampa)

    rig = Ti.Rig([dict(nombre="raiz", padre=None, piv=(480, 800)),
                  dict(nombre="roca", padre="raiz", piv=(480, 545), region=infl_roca)],
                 (AP_X0 - 10, AP_Y0 - 10, AP_X0 + ww * AP_S + 10, AP_Y0 + hh * AP_S + 10), paso=5.0, semilla=5)
    return spr_roca, spr_pers, rig


def pose_roca(t):
    bob = -3.5 * math.sin(2 * math.pi * (t - 22.2) / 1.8) * c01((t - 22.2) / 0.6) if t > 22.2 else 0.0
    alza = kf(t, [(24.9, 0), (25.7, -10, io3)])
    apoyo = 0.035 * bache(t, 21.98, 0.07, 0.45)
    return dict(ty=bob + alza + 6 * apoyo, sy=1 - apoyo, sx=1 + 0.5 * apoyo)


def ola(t):
    def extra(X, Y):
        demora = 0.22 * np.clip((X - 200) / 450.0, 0, 1)
        u = np.clip((t - T_SUBEN - demora) / 0.75, 0, 1)
        e = 1 + 2.3 * (u - 1) ** 3 + 1.3 * (u - 1) ** 2
        return np.zeros_like(X, np.float32), ((1 - e) * 300.0).astype(np.float32)
    return extra


# ------------------------------------------------------------------ metamorfosis perro → roca
class Metamorfosis:
    """Interpola las siluetas por distancia con signo (SDF) en el espacio de la escena. Al empezar, el
    relleno es el propio rayado del perro (congelado en su última pose); después pasa al rayado gris de
    la roca. A mitad de camino se abren (morfología) las astillas finas que deja la interpolación."""

    def __init__(self, masc_perro, masc_roca, tex_densa, tex_clara):
        self.s0, self.s1 = self._sdf(masc_perro > 0.5), self._sdf(masc_roca > 0.5)
        self.tex = (tex_densa, tex_clara)

    @staticmethod
    def _sdf(m):
        m8 = m.astype(np.uint8)
        return (cv2.distanceTransform(1 - m8, cv2.DIST_L2, 5) - cv2.distanceTransform(m8, cv2.DIST_L2, 5)
                ).astype(np.float32)

    def capa(self, t, cam, perro):
        u = io3((t - T_MORF0) / (T_MORF1 - T_MORF0))
        S = (1 - u) * self.s0 + u * self.s1
        r = int(round(1 + 7 * math.sin(math.pi * u)))
        if 0.02 < u < 0.98:
            m = (S < 0).astype(np.uint8)
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2))
            S = self._sdf(m > 0)
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        qx, qy = cam.a_escena(xs, ys)
        Sv = cv2.remap(S, qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * cam.z
        a = np.clip(0.5 - Sv, 0, 1)
        borde = np.clip(2.6 - np.abs(Sv + 0.5), 0, 1) * 0.95 * suave(u / 0.12)
        tx = ((qx - 60) * 1.4).astype(np.float32)
        ty = ((qy - 120) * 1.4).astype(np.float32)
        Tc = cv2.remap(self.tex[1], tx, ty, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        Tp = np.ones((H, W, 3), np.float32)
        ap = np.zeros((H, W), np.float32)
        if perro is not None:
            (x0, y0, x1, y1), T, aa = perro
            Tp[y0:y1, x0:x1], ap[y0:y1, x0:x1] = T, aa
        base = Tp * ap[..., None] + (Tc * Tc) * (1 - ap[..., None])     # fuera del perro: gris más oscuro
        k = suave((u - 0.2) / 0.7)
        T = base * (1 - k) + Tc * k
        T = 1 - a[..., None] * (1 - T)
        T = T * (1 - borde[..., None] * 0.92)
        return (0, 0, W, H), T.astype(np.float32), np.maximum(a, borde)


# ------------------------------------------------------------------ texto
FUENTE = "C:/Windows/Fonts/seguisb.ttf"
FUENTE_NOTA = "C:/Windows/Fonts/segoeui.ttf"


def _texto_img(txt, tam, fuente, color=(34, 34, 38)):
    f = ImageFont.truetype(fuente, tam)
    x0, y0, x1, y1 = f.getbbox(txt)
    pad = 24
    im = Image.new("L", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), 0)
    ImageDraw.Draw(im).text((pad - x0, pad - y0), txt, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255.0
    halo = np.asarray(im.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    return a, np.clip(halo * 1.4, 0, 1), np.array(color, np.float32) / 255.0


def poner_texto(img, fondo, txt_img, cx, cy, alfa=1.0, dy=0.0):
    a, halo, col = txt_img
    h, w = a.shape
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2 + dy))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya or alfa <= 0:
        return
    sa = a[ya - y0:yb - y0, xa - x0:xb - x0, None] * alfa
    sh = halo[ya - y0:yb - y0, xa - x0:xb - x0, None] * alfa * 0.85
    sub = img[ya:yb, xa:xb]
    sub[:] = sub * (1 - sh) + fondo[ya:yb, xa:xb] * sh
    sub[:] = sub * (1 - sa) + col * sa


def tiempos_subtitulos():
    """Ubica cada fragmento en la voz real: proporción de letras, ajustada al silencio más cercano."""
    subs = []
    for lid, t0, frags in VOZ:
        w = wave.open(os.path.join(CACHE, "voz", f"{lid}.wav"))
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
        hop = sr // 100
        rms = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, "same"))[::hop]
        voz = rms > 350
        idx = np.nonzero(voz)[0]
        v0, v1 = idx[0] / 100.0, idx[-1] / 100.0
        silencios = []
        k = idx[0]
        while k < idx[-1]:
            if not voz[k]:
                j = k
                while j < len(voz) and not voz[j]:
                    j += 1
                if j - k >= 12:
                    silencios.append((k + j) / 200.0)
                k = j
            else:
                k += 1
        letras = [len(x) for x in frags]
        bordes = [v0]
        acum = 0
        for L in letras[:-1]:
            acum += L
            est = v0 + (v1 - v0) * acum / sum(letras)
            cerca = [s for s in silencios if abs(s - est) < 0.6]
            bordes.append(min(cerca, key=lambda s: abs(s - est)) if cerca else est)
        bordes.append(v1 + 0.35)
        for i, txt in enumerate(frags):
            subs.append((t0 + bordes[i] - 0.05, t0 + bordes[i + 1], txt))
    return subs


def pista_audio(ruta):
    sr = 48000
    pista = np.zeros(int(DUR * sr) + sr, np.float32)
    for lid, t0, _ in VOZ:
        w = wave.open(os.path.join(CACHE, "voz", f"{lid}.wav"))
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
        i = int(t0 * sr)
        pista[i:i + len(a)] += a
    pista = pista[:int(DUR * sr)]
    with wave.open(ruta, "wb") as o:
        o.setnchannels(1)
        o.setsampwidth(2)
        o.setframerate(sr)
        o.writeframes(np.clip(pista, -32767, 32767).astype(np.int16).tobytes())
    return ruta


# ------------------------------------------------------------------ escena
class Escena:
    def __init__(self):
        t = time.time()
        fondo = os.path.join(CACHE, "_fondo_1920.png")
        if not os.path.exists(fondo):
            Lz.Hoja(W, H, seed=11, acabado="ted").guardar(fondo)
        self.fondo = np.asarray(Image.open(fondo), np.float32) / 255.0
        self.perro, self.ojo = cargar_npz("perro"), cargar_npz("ojo")
        self.persona, self.suelo = cargar_npz("persona"), cargar_npz("suelo")
        self.rig_perro = Ti.Rig(RIG_PERRO, (95, 150, 870, 805), paso=5.0, semilla=1)
        self.rig_persona = Ti.Rig(RIG_PERSONA, (115, 520, 365, 800), paso=4.0, semilla=2)
        self.rig_suelo = Ti.Rig([dict(nombre="raiz", padre=None, piv=(450, 790))], (90, 740, 860, 830), 6.0, 3)
        self.roca, self.personas, self.rig_apoyo = preparar_apoyo()
        self.subs = [(a, b, _texto_img(x, 46, FUENTE)) for a, b, x in tiempos_subtitulos()]
        self.cierre = (_texto_img(CIERRE[0], 66, FUENTE), _texto_img(CIERRE[1], 32, FUENTE_NOTA, (70, 70, 74)))
        self.morf = self._metamorfosis()
        print(f"escena lista en {time.time() - t:.1f} s")

    def _metamorfosis(self):
        cam = Ti.Camara(W / 2, H / 2, 1.0)                  # 1 px = 1 unidad de escena
        f0 = int(round(T_MORF0 * FPS))
        pose = pose_perro(T_MORF0, f0)
        self.pose_morf = pose
        D = self.rig_perro.campo(pose, excluir={"ojo"})
        mc = [v for k, v in self.rig_perro.mundo(pose).items() if k != "ojo"]
        c = Ti.muestrear(self.perro, cam, afin_perro(T_MORF0), self.rig_perro, D, margen=4, mats=mc)
        m0 = np.zeros((H, W), np.float32)
        (x0, y0, x1, y1), _, a = c
        m0[y0:y1, x0:x1] = a
        c = Ti.muestrear(self.roca, cam, Ti.afin(1.0), caja=(AP_X0, AP_Y0, AP_X0 + 760, AP_Y0 + 600), margen=4)
        m1 = np.zeros((H, W), np.float32)
        (x0, y0, x1, y1), _, a = c
        m1[y0:y1, x0:x1] = a
        esc = ESC_MOTOR * 1.4 / capas.K                    # rayado a la escala del perro en pantalla
        from shapely.geometry import box
        rect = box(0, 0, 1200, 1100)
        td = hoja_rayado(1200, 1100, rect, pasadas_masa(esc), 41, "densa")
        tc = hoja_rayado(1200, 1100, rect, pasadas_zona(esc) + [
            dict(ang=-20, sep=9.0 * esc, medio="hb", w=1.0 * esc, nervioso=0.5, presion=0.6)], 43, "clara")
        return Metamorfosis(m0, m1, td.astype(np.float32), tc.astype(np.float32))

    def _mats_ola(self, t, pa):
        """Candidatos para la entrada en ola: cada persona sube con su propio desfase (traslación en y)."""
        M = [self.rig_apoyo.mundo(pa)["raiz"]]
        out = []
        for X in (250.0, 480.0, 700.0):
            dy = float(ola(t)(np.array([[X]]), np.array([[0.0]]))[1][0, 0])
            for m in M:
                out.append(np.array([[1, 0, 0], [0, 1, dy], [0, 0, 1]]) @ m)
        return out

    def cuadro(self, f):
        t = f / FPS
        cam = camara(t)
        img = self.fondo.copy()
        vib = ((f // 2) % 3, 1.1)
        # suelo (se dibuja de izquierda a derecha al empezar; se va con la metamorfosis)
        a_suelo = 1 - suave((t - T_MORF0) / 0.5)
        c = Ti.muestrear(self.suelo, cam, rig=self.rig_suelo, vibra=vib)
        if c is not None and a_suelo > 0:
            (x0, y0, x1, y1), T, a = c
            frente = kf(t, [(0, 60.0), (0.9, 900.0, sale3)])
            xs = cam.a_escena(np.arange(x0, x1, dtype=np.float32), 0)[0]
            rampa = np.clip((frente - xs) / 40.0, 0, 1)[None, :]
            T = 1 - (1 - T) * rampa[..., None]
            Ti.componer(img, self.fondo, ((x0, y0, x1, y1), T, a * rampa), alfa=a_suelo)
        # perro (cuerpo y ojo con el mismo rig; el ojo además parpadea)
        a_perro = suave((t - 3.5) / 0.35)
        if a_perro > 0 and t < T_MORF0:
            pose = pose_perro(t, f)
            A = afin_perro(t)
            M = self.rig_perro.mundo(pose)
            D = self.rig_perro.campo(pose, excluir={"ojo"})
            mc = [v for k, v in M.items() if k != "ojo"]
            Ti.componer(img, self.fondo, Ti.muestrear(self.perro, cam, A, self.rig_perro, D, vib, mats=mc), a_perro)
            D2 = self.rig_perro.campo(pose)
            e = np.array([[236, 226, 1], [316, 226, 1], [236, 300, 1], [316, 300, 1]], float) @ M["ojo"].T
            Ti.componer(img, self.fondo, Ti.muestrear(self.ojo, cam, A, self.rig_perro, D2, vib, margen=30,
                                                      caja=(e[:, 0].min(), e[:, 1].min(), e[:, 0].max(), e[:, 1].max()),
                                                      mats=[M["cabeza"], M["ojo"]]), a_perro)
        # metamorfosis
        if T_MORF0 <= t <= T_MORF1 + 0.15:
            a_m = 1 - suave((t - T_MORF1 + 0.1) / 0.25)
            pose = self.pose_morf
            D = self.rig_perro.campo(pose, excluir={"ojo"})
            mc = [v for k, v in self.rig_perro.mundo(pose).items() if k != "ojo"]
            perro = Ti.muestrear(self.perro, cam, afin_perro(T_MORF0), self.rig_perro, D, vib, mats=mc)
            Ti.componer(img, self.fondo, self.morf.capa(t, cam, perro), a_m)
        # persona retraída
        a_pers = 1 - suave((t - T_MORF0) / 0.4)
        if a_pers > 0:
            pp = pose_persona(t, f)
            D = self.rig_persona.campo(pp)
            Ti.componer(img, self.fondo, Ti.muestrear(self.persona, cam, None, self.rig_persona, D, vib,
                                                      mats=self.rig_persona.mundo(pp).values()), a_pers)
        # «Repartir el peso»: roca y personas
        if t >= T_MORF1 - 0.15:
            pr = pose_roca(t)
            a_roca = suave((t - T_MORF1 + 0.15) / 0.25)
            tinta = kf(t, [(22.2, 1.0), (26.0, 0.8)])
            A = Ti.afin(sx=pr["sx"], sy=pr["sy"], ty=pr["ty"], piv=(480, 545))
            c = Ti.muestrear(self.roca, cam, A, caja=(AP_X0, AP_Y0, AP_X0 + 760, AP_Y0 + 600))
            Ti.componer(img, self.fondo, c, a_roca, tinta=tinta)
        if t >= T_SUBEN:
            pa = {"roca": pose_roca(t)}
            D = self.rig_apoyo.campo(pa, extra=ola(t))
            Ti.componer(img, self.fondo, Ti.muestrear(self.personas, cam, None, self.rig_apoyo, D, vib,
                                                      mats=self._mats_ola(t, pa)), ocluir=False)
        # subtítulos y cierre
        for a, b, ti in self.subs:
            if a - 0.2 <= t <= b + 0.2:
                al = suave((t - a) / 0.15) * (1 - suave((t - b) / 0.15))
                poner_texto(img, self.fondo, ti, W / 2, 1034, al)
        if t >= 26.9:
            t1, t2 = self.cierre
            al = suave((t - 26.95) / 0.5)
            poner_texto(img, self.fondo, t1, W / 2, 500, al, dy=14 * (1 - sale3((t - 26.95) / 0.6)))
            al2 = suave((t - 27.35) / 0.5)
            poner_texto(img, self.fondo, t2, W / 2, 590, al2, dy=10 * (1 - sale3((t - 27.35) / 0.6)))
        return (np.clip(img, 0, 1) * 255).round().astype(np.uint8)


def hoja_contacto(cuadros, ruta, cols=4, ancho=480):
    h = int(ancho * H / W)
    filas = (len(cuadros) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * ancho + (cols + 1) * 12, filas * (h + 34) + 12), (230, 230, 226))
    d = ImageDraw.Draw(hoja)
    f = ImageFont.truetype(FUENTE_NOTA, 18)
    for i, (t, im) in enumerate(cuadros):
        x, y = 12 + (i % cols) * (ancho + 12), 12 + (i // cols) * (h + 34)
        hoja.paste(Image.fromarray(im).resize((ancho, h), Image.LANCZOS), (x, y))
        d.text((x, y + h + 4), f"{t:.2f} s", font=f, fill=(40, 40, 40))
    hoja.save(ruta, quality=90)
    return ruta


def main():
    esc = Escena()
    if "--cuadros" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--cuadros") + 1].split(",")]
        os.makedirs(os.path.join(CACHE, "cuadros"), exist_ok=True)
        out = []
        for t in ts:
            im = esc.cuadro(int(round(t * FPS)))
            Image.fromarray(im).save(os.path.join(CACHE, "cuadros", f"t{t:05.2f}.jpg"), quality=92)
            out.append((t, im))
        print(hoja_contacto(out, os.path.join(CACHE, "cuadros", "_hoja.jpg")))
        return
    n = int(round(DUR * FPS))
    if "--parte" in sys.argv:                        # render en paralelo: --parte i/n --dir carpeta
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
    os.makedirs(SALIDA, exist_ok=True)
    wav = pista_audio(os.path.join(CACHE, "voz", "pista.wav"))
    if "--codificar" in sys.argv:                    # une los PNG del render en paralelo con la voz
        carpeta = sys.argv[sys.argv.index("--codificar") + 1]
        mp4 = os.path.join(SALIDA, "depresion_prueba_v1.mp4")
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                        os.path.join(carpeta, "f%04d.png"), "-i", wav, "-c:v", "libx264", "-preset", "slow",
                        "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a",
                        "160k", "-shortest", mp4], check=True)
        claves = [1.5, 4.8, 6.25, 9.5, 12.8, 15.6, 17.0, 20.9, 21.3, 22.6, 25.8, 28.5]
        fotos = [(c, np.asarray(Image.open(os.path.join(carpeta, f"f{int(round(c * FPS)):04d}.png"))))
                 for c in claves]
        print(mp4, f"{os.path.getsize(mp4) / 1e6:.1f} MB")
        print(hoja_contacto(fotos, os.path.join(SALIDA, "depresion_prueba_v1_cuadros.jpg")))
        return
    mp4 = os.path.join(SALIDA, "depresion_prueba_v1.mp4")
    cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", "-shortest", mp4]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    claves = [1.5, 4.8, 6.25, 9.5, 12.8, 15.6, 17.0, 20.9, 21.5, 22.6, 25.8, 28.5]
    fotos = []
    t0 = time.time()
    for f in range(n):
        im = esc.cuadro(f)
        pr.stdin.write(im.tobytes())
        t = f / FPS
        if any(abs(t - c) < 0.5 / FPS for c in claves):
            fotos.append((t, im))
        if f % 48 == 0:
            print(f"cuadro {f}/{n}  ({time.time() - t0:.0f} s)", flush=True)
    pr.stdin.close()
    pr.wait()
    print(mp4, f"{os.path.getsize(mp4) / 1e6:.1f} MB")
    print(hoja_contacto(fotos, os.path.join(SALIDA, "depresion_prueba_v1_cuadros.jpg")))


if __name__ == "__main__":
    main()
