"""Prueba técnica 9:16 de v4 a tamaño de publicación (pedido de ChatGPT en #24). Maqueta neutra, NO diseño.

- 1080×1920: la pieza a 900 px de ancho (margen 90). A (v3) sale a 900 px: va tal cual, sin re-muestrear. B, C y D
  salen a 1800 px: se reducen 2× exacto.
- Máster 2160×3840 de C y D: la pieza de 1800 px tal cual, sin re-muestrear; todo lo demás al doble.
- Informa la altura del rostro (caja «rostro» de revision/control/roi.yaml) en px de cada salida y guarda los
  rostros 1:1 de las cuatro versiones a 1080×1920 lado a lado.
Uso: python vertical_v4.py autocritica_corrector,rumiacion_pelicula   → revision/control/v4/9x16/
"""
import os, sys
import numpy as np
import yaml
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from prueba_vertical import textos, fuente

OUT = os.path.join(AQUI, "revision", "control", "v4", "9x16")
VERS = [("A", "mente_en_movimiento_v3"), ("B", "mente_en_movimiento_v4"), ("C", "mente_en_movimiento_v4c"),
        ("D", "mente_en_movimiento_v4d")]
MASTER = ("C", "D")


def armar(k, pieza, f):
    """f = 1 → 1080×1920 (pieza de 900 px); f = 2 → 2160×3840 (pieza de 1800 px)."""
    W, H, M = 1080 * f, 1920 * f, 90 * f
    assert pieza.width == W - 2 * M, (pieza.size, f)
    a = np.asarray(pieza)
    papel = tuple(int(v) for v in np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0))
    lienzo = Image.new("RGB", (W, H), papel)
    y0 = (H - pieza.height) // 2 + 60 * f
    lienzo.paste(pieza, (M, y0))
    d = ImageDraw.Draw(lienzo)
    tit, fr = textos(k)
    d.text((M, 200 * f), tit, fill=(35, 35, 35), font=fuente("georgiab.ttf", 84 * f))
    d.text((M, 310 * f), fr, fill=(60, 60, 60), font=fuente("DejaVuSans.ttf", 44 * f))
    return lienzo, y0


def main(ids):
    os.makedirs(OUT, exist_ok=True)
    roi = yaml.safe_load(open(os.path.join(AQUI, "revision", "control", "roi.yaml"), encoding="utf-8"))
    lineas = ["| pieza | salida | ancho de la pieza | rostro (alto en px) | rostro / alto del cuadro |", "|---|---|---|---|---|"]
    for k in ids:
        x0, y0r, x1, y1r = roi[k]["rostro"]["caja"]
        rostros = []
        for letra, carpeta in VERS:
            im = Image.open(os.path.join(AQUI, "estudio_lapiz", carpeta, f"{k}.png")).convert("RGB")
            p900 = im if im.width == 900 else im.resize((900, round(im.height * 900 / im.width)), Image.BOX)
            v, ya = armar(k, p900, 1)
            v.save(os.path.join(OUT, f"{k}_{letra}_1080x1920.jpg"), quality=92, optimize=True)
            rostros.append(v.crop((90 + x0, ya + y0r, 90 + x1, ya + y1r)))
            lineas.append(f"| {k} | {letra} · 1080×1920 | 900 px | {y1r - y0r} | {100 * (y1r - y0r) / 1920:.1f} % |")
            if letra in MASTER:
                m, _ = armar(k, im, 2)
                m.save(os.path.join(OUT, f"{k}_{letra}_2160x3840.jpg"), quality=90, optimize=True)
                lineas.append(f"| {k} | {letra} · 2160×3840 (máster) | 1800 px | {2 * (y1r - y0r)} | {100 * (y1r - y0r) / 1920:.1f} % |")
        w, h = rostros[0].size
        hoja = Image.new("RGB", (4 * (w + 8) - 8, h + 26), "white")
        d = ImageDraw.Draw(hoja)
        for i, (r, (letra, _)) in enumerate(zip(rostros, VERS)):
            hoja.paste(r, (i * (w + 8), 26))
            d.text((i * (w + 8) + 4, 4), f"{letra} · rostro 1:1 a 1080×1920", fill="black", font=fuente("DejaVuSans.ttf", 16))
        hoja.save(os.path.join(OUT, f"{k}_rostro_1080.png"), optimize=True)
        print(k)
    with open(os.path.join(OUT, "tamanos.md"), "w", encoding="utf-8") as fo:
        fo.write("# 9:16: tamaño efectivo del rostro\n\nGenerado por `vertical_v4.py`. La caja «rostro» es la de "
                 "`revision/control/roi.yaml` (marcada a mano).\n\n" + "\n".join(lineas) + "\n")


if __name__ == "__main__":
    main(sys.argv[1].split(","))
