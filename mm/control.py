"""Control por zonas (método de ChatGPT, canal #7): recortes 1:1 y métricas auxiliares por región.

Para cada pieza y zona de revision/control/roi.yaml:
- revision/control/roi/<id>__<zona>.png : lámina (bicúbica al ancho del calco) | v1 | v2 | v3, recorte SIN reescalar;
- revision/control/metricas.md          : métricas auxiliares por zona y versión.
Las métricas son ALARMAS, no notas de calidad: no miden si un rasgo significativo se conserva. No hay umbrales
fijados: la tolerancia por zona la define la revisión visual.

Uso: python control.py
"""
import os
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from skimage.color import rgb2lab
import calco as C

AQUI = os.path.dirname(os.path.abspath(__file__))
CTRL = os.path.join(AQUI, "revision", "control")
VERS = [("v1", "mente_en_movimiento"), ("v2", "mente_en_movimiento_v2"), ("v3", "mente_en_movimiento_v3")]


def lamina(k, ancho):
    ref, caja, *_ = C.CELDAS[k]
    im = Image.open(ref).convert("RGB").crop(caja)
    return im.resize((ancho, round(im.height * ancho / im.width)), Image.BICUBIC)


def metricas(im):
    """tinta %: píxeles < 45 % del papel (p90). trazos: componentes de tinta ≥ 6 px. huecos: zonas claras de 6–600 px
    encerradas por tinta (perforaciones, ejes, peldaños); se cuentan con dos umbrales, 45 % y 75 % del papel, porque
    una banda gris media (la cinta) no llega a «tinta» con el primero. croma: croma medio de los píxeles de color (C* > 15) en Lab."""
    a = np.asarray(im.convert("RGB"), np.float32) / 255.0
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    tinta = lum < 0.45 * np.percentile(lum, 90)
    lab, n = ndi.label(tinta)
    tam = np.bincount(lab.ravel())[1:]
    trazos = int((tam >= 6).sum())
    def contar_huecos(m):
        lh, _ = ndi.label(ndi.binary_fill_holes(m) & ~m)
        th = np.bincount(lh.ravel())[1:]
        return int(((th >= 6) & (th <= 600)).sum())
    huecos = contar_huecos(tinta)
    huecos75 = contar_huecos(lum < 0.75 * np.percentile(lum, 90))
    L = rgb2lab(a)
    cr = np.hypot(L[..., 1], L[..., 2])
    col = cr > 15
    return dict(tinta=float(tinta.mean() * 100), trazos=trazos, huecos=huecos, huecos75=huecos75,
                color_px=float(col.mean() * 100), croma=float(cr[col].mean()) if col.any() else 0.0,
                lab=L[col].mean(0) if col.any() else None)


def fuente(tam):
    for f in ("DejaVuSans.ttf", r"C:\Windows\Fonts\arial.ttf"):
        try:
            return ImageFont.truetype(f, tam)
        except OSError:
            pass
    return ImageFont.load_default()


def main():
    roi = yaml.safe_load(open(os.path.join(CTRL, "roi.yaml"), encoding="utf-8"))
    os.makedirs(os.path.join(CTRL, "roi"), exist_ok=True)
    f = fuente(16)
    filas = ["| pieza | zona | etiqueta | versión | tinta % | trazos | huecos 45 % | huecos 75 % | px color % | croma | ΔE color vs lámina |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, zonas in roi.items():
        ims = {"lámina": lamina(k, 900)}
        for v, d in VERS:
            p = os.path.join(AQUI, "estudio_lapiz", d, f"{k}.png")
            if os.path.exists(p):
                im = Image.open(p).convert("RGB")
                assert im.width == 900, (p, im.size)
                ims[v] = im
        for z, cfg in zonas.items():
            x0, y0, x1, y1 = cfg["caja"]
            w, h = x1 - x0, y1 - y0
            hoja = Image.new("RGB", (len(ims) * (w + 8) - 8, h + 24), "white")
            d = ImageDraw.Draw(hoja)
            base = None
            for i, (nom, im) in enumerate(ims.items()):
                rec = im.crop((x0, y0, x1, y1))
                hoja.paste(rec, (i * (w + 8), 24))
                d.text((i * (w + 8) + 4, 3), nom, fill="black", font=f)
                m = metricas(rec)
                if nom == "lámina":
                    base = m
                de = "—"
                if m["lab"] is not None and base["lab"] is not None:
                    de = f"{float(np.linalg.norm(m['lab'] - base['lab'])):.1f}"
                filas.append(f"| {k} | {z} | {cfg['etiqueta']} | {nom} | {m['tinta']:.1f} | {m['trazos']} | {m['huecos']} | {m['huecos75']} | "
                             f"{m['color_px']:.1f} | {m['croma']:.1f} | {de} |")
            hoja.save(os.path.join(CTRL, "roi", f"{k}__{z}.png"), optimize=True)
    txt = ("# Métricas auxiliares por zona (generado por control.py)\n\n"
           "Son alarmas, no jueces artísticos (método de ChatGPT, canal #7). No miden si un rasgo significativo se conserva.\n"
           "Recortes 1:1 en `roi/`. Definiciones en el docstring de `metricas()` de `control.py`.\n\n" + "\n".join(filas) + "\n")
    open(os.path.join(CTRL, "metricas.md"), "w", encoding="utf-8", newline="\n").write(txt)
    print(len(filas) - 2, "filas")


if __name__ == "__main__":
    main()
