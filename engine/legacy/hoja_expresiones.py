"""Hoja de prueba del sistema de expresiones (rasgos.py) con la calidad actual del motor.
Uso: python hoja_expresiones.py -> estudio_lapiz/hoja_expresiones.png"""
import os
from PIL import Image, ImageDraw, ImageFont
import lapiz as Lz
import rasgos
from serie_salud import rostro_frente

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "estudio_lapiz")
PELOS = ["corto", "ninguno", "rodete", "desordenado"]


def main():
    nombres = list(rasgos.EXPR)
    f = ImageFont.truetype("arialbd.ttf", 18)
    t = 300
    cols = 7
    rows = (len(nombres) + cols - 1) // cols
    S = Image.new("RGB", (cols * (t + 6), rows * (t + 28)), "#d8d4cc")
    d = ImageDraw.Draw(S)
    for i, n in enumerate(nombres):
        h = Lz.Hoja(700, 700, seed=100 + i)
        rostro_frente(h, 350, 330, 0.95, n, PELOS[i % len(PELOS)], seed=i * 7 + 1)
        p = h.guardar(os.path.join(OUT, f"expr_{n}.png"))
        im = Image.open(p).convert("RGB").resize((t, t), Image.LANCZOS)
        x, y = (i % cols) * (t + 6), (i // cols) * (t + 28)
        S.paste(im, (x, y + 26))
        d.text((x + 6, y + 4), n, fill=(20, 20, 20), font=f)
    S.save(os.path.join(OUT, "hoja_expresiones.png"))
    print("hoja_expresiones.png")


if __name__ == "__main__":
    main()
