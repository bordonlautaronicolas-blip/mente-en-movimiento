"""Las mismas piezas en los dos acabados del motor: 'lapiz' (gris con grano + esfumado) y 'ted' (gris de marcador
liso, como el video v22). Uso: python acabados.py -> estudio_lapiz/acabados.png"""
import os
from PIL import Image, ImageDraw, ImageFont
import lapiz as Lz
from serie_salud import cerebro_lateral, rostro_frente, rostro_con_cerebro
import metaforas as M

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "estudio_lapiz")
PIEZAS = [
    ("rostro_calma", lambda: (lambda h: (rostro_frente(h, 450, 430, 1.0, "calma", "corto", seed=1), h)[1])(Lz.Hoja(900, 900, seed=41))),
    ("cerebro", lambda: (lambda h: (cerebro_lateral(h, 90, 110, 1.25, seed=3), h)[1])(Lz.Hoja(900, 760, seed=11))),
    ("rostro_cerebro", lambda: (lambda h: (rostro_con_cerebro(h, seed=9), h)[1])(Lz.Hoja(900, 900, seed=60))),
    ("cielo_clima", M.cielo_clima),
]


def main():
    f = ImageFont.truetype("arialbd.ttf", 26)
    filas = []
    for acab in ("lapiz", "ted"):
        Lz.ACABADO = acab
        ims = []
        for nombre, fn in PIEZAS:
            p = fn().guardar(os.path.join(OUT, f"acabado_{acab}_{nombre}.png"))
            im = Image.open(p).convert("RGB")
            im.thumbnail((480, 480))
            ims.append(im)
        fila = Image.new("RGB", (sum(i.width for i in ims) + 10 * (len(ims) - 1), 520), "#d8d4cc")
        x = 0
        for im in ims:
            fila.paste(im, (x, 40)); x += im.width + 10
        ImageDraw.Draw(fila).text((10, 6), f"acabado: {acab}", fill=(20, 20, 20), font=f)
        filas.append(fila)
    Lz.ACABADO = "lapiz"
    S = Image.new("RGB", (max(r.width for r in filas), sum(r.height for r in filas) + 10), "#d8d4cc")
    y = 0
    for r in filas:
        S.paste(r, (0, y)); y += r.height + 10
    S.save(os.path.join(OUT, "acabados.png"))
    print("acabados.png")


if __name__ == "__main__":
    main()
