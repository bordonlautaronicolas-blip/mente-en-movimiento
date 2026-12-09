"""Prueba técnica 9:16 (1080×1920) con rostro legible (pedido (e) de la revisión de ChatGPT, PR #22).

Maqueta neutra, NO es una propuesta de diseño: papel liso del propio calco, la pieza al ancho útil y el título/frase
del YAML v5.  Uso: python prueba_vertical.py id1,id2 [v2|v3]   (v2 por defecto → <id>_9x16.jpg; v3 → <id>_9x16_v3.jpg)
"""
import os, sys
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento_v2")
OUT = os.path.join(AQUI, "revision", "control")
W, H, MARGEN = 1080, 1920, 72


def textos(k):
    spec = yaml.safe_load(open(os.path.join(AQUI, "mente_en_movimiento", "universo_mm.yaml"), encoding="utf-8"))
    def buscar(o):
        if isinstance(o, dict):
            if o.get("id") == k and ("titulo" in o or "frase_corta" in o):
                return o
            for v in o.values():
                r = buscar(v)
                if r: return r
        elif isinstance(o, list):
            for v in o:
                r = buscar(v)
                if r: return r
    m = buscar(spec) or {}
    return str(m.get("titulo", k)), str(m.get("frase_corta", ""))


def fuente(n, tam):
    for f in (n, os.path.join(r"C:\Windows\Fonts", n)):
        try:
            return ImageFont.truetype(f, tam)
        except OSError:
            pass
    return ImageFont.load_default()


def vertical(k, ver="v2"):
    carpeta = V2 if ver == "v2" else os.path.join(AQUI, "estudio_lapiz", f"mente_en_movimiento_{ver}")
    pieza = Image.open(os.path.join(carpeta, f"{k}.png")).convert("RGB")
    a = np.asarray(pieza)
    papel = tuple(int(v) for v in np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0))
    lienzo = Image.new("RGB", (W, H), papel)
    ancho = W - 2 * MARGEN
    esc = ancho / pieza.width
    pieza = pieza.resize((ancho, round(pieza.height * esc)), Image.LANCZOS)
    y0 = (H - pieza.height) // 2 + 60
    lienzo.paste(pieza, (MARGEN, y0))
    d = ImageDraw.Draw(lienzo)
    tit, fr = textos(k)
    d.text((MARGEN, 200), tit, fill=(35, 35, 35), font=fuente("georgiab.ttf", 84))
    d.text((MARGEN, 310), fr, fill=(60, 60, 60), font=fuente("DejaVuSans.ttf", 44))
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, f"{k}_9x16.jpg" if ver == "v2" else f"{k}_9x16_{ver}.jpg")
    lienzo.save(p, quality=90, optimize=True)
    return p, esc


if __name__ == "__main__":
    ver = sys.argv[2] if len(sys.argv) > 2 else "v2"
    for k in sys.argv[1].split(","):
        p, esc = vertical(k, ver)
        print(p, f"escala pieza a 9:16 = {esc:.2f}")
