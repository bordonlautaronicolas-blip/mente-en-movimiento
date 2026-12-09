"""lámina | A v3 | B v4 | C v4 orgánico | D v4 orgánico + tenues, misma composición y mismos recortes.

- Pieza entera: cada columna a 900 px de ancho (la lámina ampliada con bicúbica; B, C y D reducidas 2× exacto).
- Zonas: recortes de revision/control/roi.yaml (rostro, manos, contorno; más «figuritas» en rumiación, donde actúa D)
  a la escala de salida de v4 (1800 px). A sale a 900 px: se amplía 2× solo para mostrarla al mismo tamaño.
- En la lámina se recuadran las zonas `no_recuperable_desde_fuente` del informe de control.
Uso: python comparar_v4.py id1,id2   → revision/control/v4/<id>.jpg y <id>_zonas.jpg
"""
import os, sys
import yaml
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import calco as C

OUT = os.path.join(AQUI, "revision", "control", "v4")
VERS = [("A · v3", "mente_en_movimiento_v3"), ("B · v4", "mente_en_movimiento_v4"),
        ("C · v4 orgánico", "mente_en_movimiento_v4c"), ("D · v4 orgánico + tenues", "mente_en_movimiento_v4d")]
ZONAS = {"ansiedad_fabrica_futuros": ["rostro", "pelo", "engranajes"],
         "rumiacion_pelicula": ["rostro", "mano_pelo", "figuritas"],
         "autocritica_corrector": ["rostro", "figura_mano", "escalera"]}
EXTRA = {("rumiacion_pelicula", "figuritas"): [300, 150, 620, 420]}          # px de 900, no está en roi.yaml
NO_RECUP = {"ansiedad_fabrica_futuros": ["pelo", "engranajes"], "rumiacion_pelicula": ["mano_pelo"]}
ANCHO_ZONA = 640                                                             # tope de ancho por recorte, para el peso


def fuente(t):
    for f in ("DejaVuSans.ttf", r"C:\Windows\Fonts\arial.ttf"):
        try:
            return ImageFont.truetype(f, t)
        except OSError:
            pass
    return ImageFont.load_default()


def imagenes(k):
    """Las cinco columnas a 1800 px de ancho."""
    ref, caja, *_ = C.CELDAS[k]
    s = Image.open(ref).convert("RGB").crop(caja)
    b = Image.open(os.path.join(AQUI, "estudio_lapiz", VERS[1][1], f"{k}.png")).convert("RGB")
    cols = [("lámina (ampliada)", s.resize(b.size, Image.BICUBIC))]
    for nombre, carpeta in VERS:
        im = Image.open(os.path.join(AQUI, "estudio_lapiz", carpeta, f"{k}.png")).convert("RGB")
        if im.size != b.size:
            im = im.resize(b.size, Image.LANCZOS)
            nombre += " (900 px, ampliada)"
        cols.append((nombre, im))
    return cols


def recuadros(im, k, cajas900, escala, desplaz=(0, 0), solo=None):
    d = ImageDraw.Draw(im)
    for z in (solo or NO_RECUP.get(k, [])):
        x0, y0, x1, y1 = (v * escala for v in cajas900[z])
        x0, x1 = x0 - desplaz[0], x1 - desplaz[0]
        y0, y1 = y0 - desplaz[1], y1 - desplaz[1]
        for i in range(3):
            d.rectangle((x0 + i, y0 + i, x1 - i, y1 - i), outline=(230, 120, 0))
        d.text((x0 + 6, y0 + 4), "no recuperable desde la fuente", fill=(200, 90, 0), font=fuente(int(11 * escala)))


def fila(paneles, titulos, f, alto_titulo=30):
    w, h = paneles[0].size
    o = Image.new("RGB", (len(paneles) * (w + 10) - 10, h + alto_titulo), "white")
    d = ImageDraw.Draw(o)
    for i, (p, t) in enumerate(zip(paneles, titulos)):
        o.paste(p, (i * (w + 10), alto_titulo))
        d.text((i * (w + 10) + 4, 4), t, fill="black", font=f)
    return o


def main(ids):
    os.makedirs(OUT, exist_ok=True)
    roi = yaml.safe_load(open(os.path.join(AQUI, "revision", "control", "roi.yaml"), encoding="utf-8"))
    f = fuente(20)
    for k in ids:
        cajas = {z: v["caja"] for z, v in roi[k].items()}
        cajas.update({z: c for (kk, z), c in EXTRA.items() if kk == k})
        cols = imagenes(k)
        enteras = [im.resize((900, round(im.height / 2)), Image.LANCZOS) for _, im in cols]
        recuadros(enteras[0], k, cajas, 1)
        fila(enteras, [t for t, _ in cols], f).save(os.path.join(OUT, f"{k}.jpg"), quality=88, optimize=True)
        filas = []
        for z in ZONAS[k]:
            x0, y0, x1, y1 = (2 * v for v in cajas[z])
            pans = [im.crop((x0, y0, x1, y1)) for _, im in cols]
            if z in NO_RECUP.get(k, []):                  # la zona entera es no recuperable: se enmarca el panel
                recuadros(pans[0], k, {z: cajas[z]}, 2, (x0, y0), solo=[z])
            if pans[0].width > ANCHO_ZONA:
                pans = [p.resize((ANCHO_ZONA, round(p.height * ANCHO_ZONA / p.width)), Image.LANCZOS) for p in pans]
            filas.append(fila(pans, [f"{z}: {t}" if i == 0 else t for i, (t, _) in enumerate(cols)], f))
        W = max(r.width for r in filas)
        hoja = Image.new("RGB", (W, sum(r.height + 14 for r in filas)), "white")
        y = 0
        for r in filas:
            hoja.paste(r, (0, y)); y += r.height + 14
        hoja.save(os.path.join(OUT, f"{k}_zonas.jpg"), quality=90, optimize=True)
        print(k)


if __name__ == "__main__":
    main(sys.argv[1].split(","))
