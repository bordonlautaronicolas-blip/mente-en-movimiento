"""Capas animables del perro canónico de la depresión (prueba de video).

No modifica nada del motor: separa `estudio_lapiz/hibrido/plantillas/perro_depresion.svg` en capas
(cuerpo del perro, ojo, persona retraída, sombra del suelo), dibuja cada capa con el mismo motor de lápiz
que usa el calco (`hibrido.cargar_svg` + `hibrido.renderizar`) y guarda, por capa:

- `T`   : transmitancia por canal (imagen dibujada / papel en blanco del mismo tamaño y semilla). Componer
          con `fondo * T` reproduce exactamente el dibujo del motor sobre cualquier papel (multiplicar).
- `tapa`: máscara de lo que la capa tapa (rellenos blancos y masas negras del SVG), para la oclusión
          entre capas: la persona tapa al perro aunque el perro se mueva detrás.

Todas las capas comparten el mismo sistema de coordenadas: un rectángulo invisible de 0..900 fija la caja
que `cargar_svg` usa para normalizar, así que 1 unidad del SVG = K px en todas las capas.
"""
import copy
import math
import os
import sys
import xml.etree.ElementTree as ET

import cv2
import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
MM = os.path.dirname(AQUI)
sys.path.insert(0, MM)

import hibrido  # noqa: E402  (motor de lápiz existente, sin cambios)
import lapiz as Lz  # noqa: E402

SVG_PERRO = os.path.join(MM, "estudio_lapiz", "hibrido", "plantillas", "perro_depresion.svg")
CACHE = os.path.join(AQUI, "cache")
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)

TAM = int(os.environ.get("CAPAS_TAM", "3000"))  # lado del lienzo de cada capa en px (cubre 900/0.86 u. del SVG)
K = TAM * 0.86 / 900.0           # px por unidad del SVG
OFF = TAM * 0.07                 # margen de cargar_svg


def svg_a_px(x, y):
    return OFF + x * K, OFF + y * K


def px_a_svg(x, y):
    return (x - OFF) / K, (y - OFF) / K


def separar(ruta=SVG_PERRO, carpeta=CACHE):
    """Escribe un SVG por capa con los mismos elementos (y el mismo orden) que el original."""
    os.makedirs(carpeta, exist_ok=True)
    arbol = ET.parse(ruta)
    raiz = arbol.getroot()
    hijos = list(raiz)
    tag = lambda e: e.tag.split("}")[-1]
    masas = [e for e in hijos if tag(e) == "path" and "masa" in e.get("class", "")]
    ojo = [e for e in hijos if tag(e) in ("ellipse", "circle")] + \
          [e for e in hijos if tag(e) == "path" and e.get("fill") == "none"]
    persona = [e for e in hijos if tag(e) == "g"]
    suelo = [e for e in hijos if tag(e) == "path" and e.get("fill") == "#aaa"]
    capas = {"perro": masas, "ojo": ojo, "persona": persona, "suelo": suelo}
    usados = sum(len(v) for v in capas.values())
    assert usados == len(hijos), f"elementos sin capa: {len(hijos) - usados}"
    rutas = {}
    for nombre, elems in capas.items():
        nueva = ET.Element(raiz.tag, raiz.attrib)
        # ancla invisible: misma caja 0..900 en todas las capas (no se dibuja: sin relleno ni trazo)
        ET.SubElement(nueva, f"{{{NS}}}path", {"d": "M0,0 L900,0 L900,900 L0,900 Z", "fill": "none",
                                               "stroke": "none"})
        for e in elems:
            nueva.append(copy.deepcopy(e))
        r = os.path.join(carpeta, f"capa_{nombre}.svg")
        ET.ElementTree(nueva).write(r, encoding="utf-8", xml_declaration=False)
        rutas[nombre] = r
    return rutas


def _tapa(ruta, tam=TAM):
    """Máscara (float 0..1, tam×tam) de los rellenos blancos y negros de la capa, con antialias."""
    from svgelements import SVG, Path, Shape
    ss = 4
    m = np.zeros((tam * ss, tam * ss), np.uint8)
    for el in SVG.parse(ruta).elements():
        if not isinstance(el, Shape) or el.fill is None or el.fill.value is None:
            continue
        lum = hibrido._lum(el.fill)
        if not (lum >= 0.85 or lum < 0.15):
            continue
        p = abs(Path(el))
        for sub in p.as_subpaths():
            sp = Path(sub)
            L = sp.length(error=1e-2)
            if L < 2:
                continue
            n = max(8, int(L / 1.5))
            pts = [svg_a_px(q.x, q.y) for q in (sp.point(i / n) for i in range(n + 1)) if q is not None]
            arr = (np.array(pts) * ss).astype(np.int32)
            cv2.fillPoly(m, [arr], 255, lineType=cv2.LINE_AA)
    return cv2.resize(m, (tam, tam), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0


def dibujar(nombre, ruta, seed=3, tam=TAM, sombra=True):
    """Dibuja una capa con el motor y devuelve (T float32 HxWx3, tapa float32 HxW)."""
    trazos, masas, size, sombras = hibrido.cargar_svg(ruta, tam)
    assert size == (tam, tam), size
    tmp = os.path.join(CACHE, f"_{nombre}_{seed}_{tam}.png")
    if trazos or masas:
        hibrido.renderizar(trazos, masas, size, tmp, seed=seed, sombras=sombras, sombra=sombra)
    else:                                   # solo zonas de rayado (la sombra del suelo)
        h = Lz.Hoja(tam, tam, seed=seed, acabado="ted")
        esc = tam / 900.0
        for i, (poly, nivel) in enumerate(sombras):
            h.rayado(poly, ang=-55, sep=6.0 * esc, medio="hb", w=1.05 * esc, seed=500 + i, nervioso=0.5,
                     presion=0.72)
        h.guardar(tmp)
    blanco = os.path.join(CACHE, f"_papel_{seed}_{tam}.png")
    if not os.path.exists(blanco):
        Lz.Hoja(tam, tam, seed=seed, acabado="ted").guardar(blanco)
    img = np.asarray(Image.open(tmp), np.float32)
    pap = np.asarray(Image.open(blanco), np.float32)
    T = np.clip(img / np.maximum(pap, 1.0), 0.0, 1.0)
    T[T > 0.985] = 1.0                      # restos de redondeo del papel
    return T, _tapa(ruta, tam)


def preparar(forzar=False):
    """Dibuja (o lee del caché) todas las capas. Devuelve {nombre: (T, tapa)}."""
    rutas = separar()
    out = {}
    for nombre, ruta in rutas.items():
        f = os.path.join(CACHE, f"capa_{nombre}_{TAM}.npz")
        if os.path.exists(f) and not forzar:
            z = np.load(f)
            out[nombre] = (z["T"].astype(np.float32) / 255.0, z["tapa"].astype(np.float32) / 255.0)
            continue
        T, tapa = dibujar(nombre, ruta, sombra=(nombre == "persona"))
        np.savez_compressed(f, T=(T * 255).round().astype(np.uint8), tapa=(tapa * 255).round().astype(np.uint8))
        out[nombre] = (T, tapa)
    return out


def control(capas, ruta):
    """Hoja de control: las capas compuestas y una grilla en unidades del SVG (cada 50) para riggear."""
    fondo = np.full((TAM, TAM, 3), 244.0, np.float32)
    orden = ["suelo", "perro", "ojo", "persona"]
    img = fondo.copy()
    for n in orden:
        T, tapa = capas[n]
        if n == "persona":
            img = img * (1 - tapa[..., None]) + fondo * tapa[..., None]
        img = img * T
    img = img.astype(np.uint8)
    for u in range(0, 901, 50):
        x, _ = svg_a_px(u, 0)
        _, y = svg_a_px(0, u)
        col = (230, 60, 60) if u % 100 == 0 else (240, 170, 170)
        cv2.line(img, (int(x), 0), (int(x), TAM - 1), col, 1)
        cv2.line(img, (0, int(y)), (TAM - 1, int(y)), col, 1)
        if u % 100 == 0:
            cv2.putText(img, str(u), (int(x) + 3, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 2)
            cv2.putText(img, str(u), (3, int(y) - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 2)
    Image.fromarray(img).save(ruta, quality=90)
    return ruta


if __name__ == "__main__":
    import time
    t = time.time()
    c = preparar(forzar="--forzar" in sys.argv)
    print(f"capas listas en {time.time() - t:.1f} s:", {k: v[0].shape for k, v in c.items()})
    print(control(c, os.path.join(CACHE, "control_capas.jpg")))
