"""Pares fuente / calco v1 / v2 / v3 al MISMO tamaño (pedido (e) de la revisión de ChatGPT, PR #22).

Uso: python comparar.py id1,id2,...  → revision/control/<id>.jpg
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
import calco as C

AQUI = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento")
V2 = os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento_v2")
V3 = os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento_v3")
OUT = os.path.join(AQUI, "revision", "control")


def fuente(k, ancho):
    ref, caja, *_ = C.CELDAS[k]
    if ref.endswith(".svg"):
        return None
    im = Image.open(ref).convert("RGB").crop(caja)
    return im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)


def par(k, ancho=560):
    cols = [("lámina (ampliada)", fuente(k, ancho))]
    for nom, d in (("calco v1", V1), ("calco v2", V2), ("calco v3", V3)):
        p = os.path.join(d, f"{k}.png")
        if os.path.exists(p):
            im = Image.open(p).convert("RGB")
            cols.append((nom, im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)))
    cols = [c for c in cols if c[1] is not None]
    h = max(im.height for _, im in cols)
    hoja = Image.new("RGB", (ancho * len(cols) + 20 * (len(cols) - 1), h + 40), "white")
    d = ImageDraw.Draw(hoja)
    try:
        f = ImageFont.truetype("DejaVuSans.ttf", 22)
    except OSError:
        f = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 22)
    for i, (nom, im) in enumerate(cols):
        x = i * (ancho + 20)
        d.text((x + 6, 6), nom, fill="black", font=f)
        hoja.paste(im, (x, 40))
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, f"{k}.jpg")
    hoja.save(p, quality=88, optimize=True)
    return p


if __name__ == "__main__":
    for k in sys.argv[1].split(","):
        print(par(k))
