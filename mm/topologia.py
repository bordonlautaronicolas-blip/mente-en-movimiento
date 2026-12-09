"""Control de forma: cortes introducidos, conexiones falsas y espacios negativos (pedido de ChatGPT en #24).

Todo se mide a 900 px de ancho contra la lámina (ampliada con bicúbica, como en el calco). Es una alarma técnica, no
una aprobación estética.

- corte introducido: tramo del esqueleto de las líneas de la lámina (el mismo que el motor vectoriza, rojo en
  _debug_<id>.png) que en la salida no tiene ninguna marca visible (luminancia < 70 % del papel) a ≤ 2 px. Se cuentan
  tramos de ≥ 3 px; se informa número y largo.
- tramo débil: hay marca, pero sin tinta plena (luminancia < 50 % del papel) a ≤ 1 px: la línea se deshilacha o
  queda granulada (el «corte con plumas» de v3). No cuenta las líneas que se dibujan en color.
- línea tenue sin línea: tramos de las líneas finas y claras de la lámina (las que la variante D detecta: esqueleto
  rojo de mente_en_movimiento_v4d/_debug_<id>.png que no está en el de v4) donde la salida no tiene tinta plena a
  ≤ 1 px: quedan como mancha gris o no están. Mide qué parte de esas líneas se recupera como línea.
- conexión falsa: un trazo de la salida que toca dos o más manchas de tinta separadas en la lámina (cada una con
  ≥ 6 px de solape). Se marca la tinta nueva que las une (salida sin tinta de la lámina a ≤ 3 px). La tinta de la
  lámina incluye sus líneas tenues: unir dos manchas por una línea que existe en la fuente no es una conexión falsa.
- espacio negativo: zona de papel encerrada por líneas (≥ 60 px, sin tocar el borde y fuera de las capas raster de
  _capas_<id>.png: en tono y masas el umbral depende del tono, no de la forma). «Nuevo» si la salida encierra
  un espacio que en la lámina estaba abierto; «perdido» si un espacio cerrado de la lámina queda abierto o relleno.

Uso: python topologia.py id1,id2   → revision/control/v4/topologia.md y topologia_<id>.jpg (mapas A | B | C | D)
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import calco as C

OUT = os.path.join(AQUI, "revision", "control", "v4")
VERS = [("A", "v3", "mente_en_movimiento_v3"), ("B", "v4", "mente_en_movimiento_v4"),
        ("C", "v4 orgánico", "mente_en_movimiento_v4c"), ("D", "v4 orgánico + tenues", "mente_en_movimiento_v4d")]
ANCHO = 900
K8 = np.ones((3, 3), bool)


def lamina(k):
    ref, caja, *_ = C.CELDAS[k]
    s = Image.open(ref).convert("RGB").crop(caja)
    return np.asarray(s.resize((ANCHO, round(s.height * ANCHO / s.width)), Image.BICUBIC)).astype(np.float32) / 255


def salida(k, carpeta, forma):
    im = Image.open(os.path.join(AQUI, "estudio_lapiz", carpeta, f"{k}.png")).convert("RGB")
    if im.size != (forma[1], forma[0]):
        im = im.resize((forma[1], forma[0]), Image.BOX)
    return np.asarray(im).astype(np.float32) / 255


def lum_rel(a):
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    return lum / np.median(lum[lum > np.percentile(lum, 60)]), a.max(2) - a.min(2)


def tinta(a):
    l, sat = lum_rel(a)
    t = (l < 0.5) | ((l < 0.62) & (sat < 0.2))
    lab, n = ndi.label(t, K8)
    tam = ndi.sum(t, lab, np.arange(1, n + 1))
    return np.isin(lab, np.flatnonzero(tam >= 12) + 1)


def huecos(t, raster):
    """Espacios de papel encerrados por LÍNEAS: se descartan los que caen en capas raster (tono, masas, perforadas),
    donde el umbral de tinta depende del tono y no de la forma."""
    lab, n = ndi.label(~t)
    borde = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())
    tam = ndi.sum(np.ones_like(t), lab, np.arange(1, n + 1))
    en_raster = ndi.sum(raster, lab, np.arange(1, n + 1))
    ok = [i + 1 for i in range(n) if tam[i] >= 60 and (i + 1) not in borde and en_raster[i] < 0.2 * tam[i]]
    return lab, ok


def tramos(m, minimo=3):
    lab, n = ndi.label(m, K8)
    if not n:
        return np.zeros_like(m), 0, 0
    largos = ndi.sum(m, lab, np.arange(1, n + 1))
    keep = largos >= minimo
    return np.isin(lab, np.flatnonzero(keep) + 1), int(keep.sum()), int(largos[keep].sum())


def medir(k, src, sk, sk_color, raster, tenue_ref, out):
    l_out, _ = lum_rel(out)
    marca = ndi.binary_dilation(l_out < 0.7, iterations=2)
    cortes, n_cortes, largo = tramos(sk & ~marca)
    plena = ndi.binary_dilation(l_out < 0.5, iterations=1)          # tinta plena a ≤ 1 px
    debiles, n_deb, largo_deb = tramos(sk & ~sk_color & marca & ~plena)
    tenues_sin, n_ten, largo_ten = tramos(tenue_ref & ~plena)

    t_src, t_out = tinta(src) | ndi.binary_dilation(tenue_ref, iterations=2), tinta(out)   # la lámina con sus líneas tenues
    ls, _ = ndi.label(t_src, K8)
    lo, no = ndi.label(t_out, K8)
    puente = np.zeros_like(t_out)
    falsas = 0
    cerca_src = ndi.binary_dilation(t_src, iterations=3)
    for i, sl in enumerate(ndi.find_objects(lo), 1):
        if sl is None:
            continue
        m = lo[sl] == i
        ids, cnt = np.unique(ls[sl][m], return_counts=True)
        toca = ids[(ids > 0) & (cnt >= 6)]
        if len(toca) >= 2:
            falsas += len(toca) - 1
            puente[sl] |= m & ~cerca_src[sl]

    hs, oks = huecos(t_src, raster)
    ho, oko = huecos(t_out, raster)
    nuevos, perdidos = np.zeros_like(t_out), np.zeros_like(t_out)
    src_h = np.isin(hs, oks)
    out_h = np.isin(ho, oko)
    for i in oko:
        m = ho == i
        if (m & src_h).sum() < 0.5 * m.sum():
            nuevos |= m
    for i in oks:
        m = hs == i
        if (m & out_h).sum() < 0.5 * m.sum():
            perdidos |= m
    n_nuevos = len(np.unique(ho[nuevos])) if nuevos.any() else 0
    n_perdidos = len(np.unique(hs[perdidos])) if perdidos.any() else 0
    return dict(cortes=n_cortes, largo=largo, debiles=n_deb, largo_deb=largo_deb, esqueleto=int(sk.sum()),
                tenues=n_ten, largo_ten=largo_ten, total_ten=int(tenue_ref.sum()),
                falsas=falsas, nuevos=n_nuevos, perdidos=n_perdidos, tinta=100 * float(t_out.mean())), \
        dict(cortes=cortes, debiles=debiles, tenues=tenues_sin, puente=puente, nuevos=nuevos, perdidos=perdidos)


def mapa(out, marcas, titulo):
    l, _ = lum_rel(out)
    g = (np.clip(0.55 + 0.45 * l, 0, 1) * 255).astype(np.uint8)
    rgb = np.stack([g] * 3, -1)
    for clave, col in (("perdidos", (255, 170, 60)), ("nuevos", (220, 60, 220))):
        borde = marcas[clave] & ~ndi.binary_erosion(marcas[clave], iterations=2)
        rgb[ndi.binary_dilation(borde)] = col
    rgb[ndi.binary_dilation(marcas["tenues"], iterations=2)] = (150, 60, 200)
    rgb[ndi.binary_dilation(marcas["debiles"], iterations=2)] = (0, 170, 170)
    rgb[ndi.binary_dilation(marcas["puente"], iterations=2)] = (40, 90, 255)
    rgb[ndi.binary_dilation(marcas["cortes"], iterations=3)] = (230, 20, 20)
    im = Image.fromarray(rgb)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 520, 26), fill=(255, 255, 255))
    d.text((6, 6), titulo, fill=(0, 0, 0))
    return im


def main(ids):
    os.makedirs(OUT, exist_ok=True)
    filas = []
    for k in ids:
        src = lamina(k)
        dbg = np.asarray(Image.open(os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento_v4", f"_debug_{k}.png")).convert("RGB"))
        sk = (dbg[..., 0] == 255) & (dbg[..., 1] == 0) & (dbg[..., 2] == 0)
        azul = (dbg[..., 0] == 60) & (dbg[..., 1] == 60) & (dbg[..., 2] == 255)      # líneas que se dibujan en color
        sk_color = sk & ndi.binary_dilation(azul, iterations=2)
        cap = np.asarray(Image.open(os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento_v4", f"_capas_{k}.png")).convert("RGB")).astype(int)
        raster = ndi.binary_dilation((np.abs(cap - (250, 214, 165)).sum(-1) < 30) | (np.abs(cap - (225, 120, 50)).sum(-1) < 30),
                                     iterations=3)
        dbg_d = np.asarray(Image.open(os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento_v4d", f"_debug_{k}.png")).convert("RGB"))
        sk_d = (dbg_d[..., 0] == 255) & (dbg_d[..., 1] == 0) & (dbg_d[..., 2] == 0)
        tenue_ref = sk_d & ~ndi.binary_dilation(sk, iterations=2)
        paneles = []
        for letra, nombre, carpeta in VERS:
            out = salida(k, carpeta, src.shape[:2])
            r, m = medir(k, src, sk, sk_color, raster, tenue_ref, out)
            filas.append((k, letra, nombre, r))
            paneles.append(mapa(out, m, f"{letra} · {nombre}: {r['cortes']} cortes, {r['debiles']} débiles, {r['tenues']} tenues sin línea, {r['falsas']} falsas"))
        w, h = paneles[0].size
        hoja = Image.new("RGB", (len(paneles) * (w + 10) - 10, h), "white")
        for i, p in enumerate(paneles):
            hoja.paste(p, (i * (w + 10), 0))
        hoja.save(os.path.join(OUT, f"topologia_{k}.jpg"), quality=88, optimize=True)
        print(k)
    with open(os.path.join(OUT, "topologia.md"), "w", encoding="utf-8") as f:
        f.write("# Control de forma: cortes, conexiones falsas y espacios negativos\n\n"
                "Generado por `topologia.py` a 900 px contra la lámina. Alarma técnica, **no** aprobación estética.\n"
                "Mapas: `topologia_<id>.jpg` (rojo = corte introducido, turquesa = tramo débil, violeta = línea tenue sin línea, azul = tinta nueva que une dos manchas, "
                "magenta = espacio cerrado nuevo, naranja = espacio de la lámina perdido).\n\n"
                "| pieza | versión | cortes (n / px) | tramos débiles (n / px) | tenues sin línea (n / px de total) | "
                "conexiones falsas | espacios nuevos | espacios perdidos | tinta % |\n|---|---|---|---|---|---|---|---|---|\n")
        for k, letra, nombre, r in filas:
            f.write(f"| {k} | {letra} · {nombre} | {r['cortes']} / {r['largo']} | {r['debiles']} / {r['largo_deb']} | "
                    f"{r['tenues']} / {r['largo_ten']} de {r['total_ten']} | "
                    f"{r['falsas']} | {r['nuevos']} | {r['perdidos']} | {r['tinta']:.1f} |\n")
    for k, letra, nombre, r in filas:
        print(k, letra, r)


if __name__ == "__main__":
    main(sys.argv[1].split(","))
