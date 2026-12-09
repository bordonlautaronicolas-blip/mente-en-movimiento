"""v3 | v4 de cada pieza, entera y en recortes de trazo, a la resolución de v4 (1800 px de ancho).

v3 se guarda a 900 px: se amplía con LANCZOS a 1800 solo para compararlo al mismo tamaño (no gana información).
Uso: python comparar_v4.py id1,id2   → revision/control/v4/<id>.jpg y <id>_trazo.png
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, "revision", "control", "v4")
# recortes de trazo (px de v4), elegidos a mano: líneas largas, uniones y puntas
TRAZO = {"autocritica_corrector": [(560, 1000, 1240, 1640), (60, 560, 640, 1800)],
         "rumiacion_pelicula": [(100, 1000, 900, 1720), (800, 300, 1800, 900)],
         "ansiedad_fabrica_futuros": [(360, 1040, 1300, 1860), (0, 120, 900, 900)]}


def fuente(t):
    for f in ("DejaVuSans.ttf", r"C:\Windows\Fonts\arial.ttf"):
        try:
            return ImageFont.truetype(f, t)
        except OSError:
            pass
    return ImageFont.load_default()


def cargar(k):
    v4 = Image.open(os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento_v4", f"{k}.png")).convert("RGB")
    v3 = Image.open(os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento_v3", f"{k}.png")).convert("RGB")
    return v3.resize(v4.size, Image.LANCZOS), v4


def lado(a, b, ta, tb, f):
    o = Image.new("RGB", (a.width + b.width + 12, a.height + 34), "white")
    d = ImageDraw.Draw(o)
    o.paste(a, (0, 34)); o.paste(b, (a.width + 12, 34))
    d.text((6, 4), ta, fill="black", font=f); d.text((a.width + 18, 4), tb, fill="black", font=f)
    return o


def main(ids):
    os.makedirs(OUT, exist_ok=True)
    f = fuente(24)
    for k in ids:
        v3, v4 = cargar(k)
        lado(v3, v4, "v3 (900 px, ampliado)", "v4 (1800 px)", f).save(os.path.join(OUT, f"{k}.jpg"), quality=90, optimize=True)
        filas = [lado(v3.crop(c), v4.crop(c), f"v3 {c}", f"v4 {c}", f) for c in TRAZO.get(k, [])]
        if filas:
            W = max(r.width for r in filas)
            hoja = Image.new("RGB", (W, sum(r.height + 12 for r in filas)), "white")
            y = 0
            for r in filas:
                hoja.paste(r, (0, y)); y += r.height + 12
            hoja.save(os.path.join(OUT, f"{k}_trazo.png"), optimize=True)
        print(k)


if __name__ == "__main__":
    main(sys.argv[1].split(","))
