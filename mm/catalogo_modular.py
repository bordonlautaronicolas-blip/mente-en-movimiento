"""Catálogo verificable de los recursos modulares que ya existen (pedido de ChatGPT, canal #7, 9/12).

Recorre la carpeta del estudio (ted-style) y, sin elegir ni reconstruir nada, escribe en catalogo_modular/:
- catalogo.yaml               : id, grupo, ruta en el estudio, px, sha256, generador y miniatura de cada recurso;
- miniaturas/<grupo>/<id>.jpg : vista previa (lado mayor 360 px);
- hoja_<grupo>.jpg            : hoja de contacto por grupo, con el id debajo de cada pieza.
Todos los recursos son salidas del motor propio (universo.py, hibrido.py); ninguno es material de terceros.

Uso: python catalogo_modular.py "<ruta a ted-style>"
"""
import hashlib, os, sys
import yaml
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, "catalogo_modular")
PEINADOS = ["corto", "rodete", "desordenado", "largo", "rizado", "ninguno"]
GRUPOS = [  # (grupo, carpeta relativa al estudio, generador)
    ("rostros", "estudio_lapiz/universo/rostros", "universo.py hacer_rostros → serie_salud.rostro_frente (28 expresiones)"),
    ("peinados", "estudio_lapiz/universo/peinados", "universo.py hacer_peinados → rostro_frente('serenidad', peinado)"),
    ("cuerpos", "estudio_lapiz/universo/cuerpos", "universo.py hacer_cuerpos → hibrido.renderizar(plantilla SVG, 1200 px)"),
    ("gestos", "estudio_lapiz/universo/gestos", "universo.py hacer_gestos → elementos.GESTOS"),
    ("elementos", "estudio_lapiz/universo/elementos", "universo.py hacer_elementos → elementos.CATALOGO"),
    ("cerebros", "estudio_lapiz/universo/cerebros", "universo.py hacer_cerebros → elementos.CEREBROS"),
    ("hibrido_salida", "estudio_lapiz/hibrido/salida", "hibrido.py → render de las plantillas SVG (otra semilla y tamaño que cuerpos/)"),
]


def peinado_de_rostros():
    """Qué peinado usó universo.py para cada expresión (mismo orden de iteración que hacer_rostros)."""
    import rasgos
    out, i = {}, 0
    for _, exprs in rasgos.GRUPOS.items():
        for e in exprs:
            out[e] = PEINADOS[i % len(PEINADOS)]
            i += 1
    return out


def fuente(tam):
    for f in ("DejaVuSans.ttf", r"C:\Windows\Fonts\arial.ttf"):
        try:
            return ImageFont.truetype(f, tam)
        except OSError:
            pass
    return ImageFont.load_default()


def hoja_contacto(items, salida, titulo, cols=6, celda=240):
    filas = (len(items) + cols - 1) // cols
    et, top = 26, 50
    S = Image.new("RGB", (cols * (celda + 10) + 10, top + filas * (celda + et + 10) + 10), "white")
    d = ImageDraw.Draw(S)
    d.text((12, 12), titulo, fill="black", font=fuente(24))
    f = fuente(15)
    for n, (ident, im) in enumerate(items):
        r, c = divmod(n, cols)
        t = im.copy()
        t.thumbnail((celda, celda))
        x = 10 + c * (celda + 10)
        y = top + r * (celda + et + 10)
        S.paste(t, (x + (celda - t.width) // 2, y + (celda - t.height) // 2))
        d.rectangle((x, y, x + celda, y + celda), outline=(200, 200, 200))
        d.text((x + 2, y + celda + 4), ident, fill="black", font=f)
    S.save(salida, quality=85, optimize=True)


def main(estudio):
    peinados = peinado_de_rostros()
    registros = []
    for grupo, rel, gen in GRUPOS:
        carpeta = os.path.join(estudio, *rel.split("/"))
        os.makedirs(os.path.join(OUT, "miniaturas", grupo), exist_ok=True)
        items = []
        for nombre in sorted(os.listdir(carpeta)):
            if not nombre.endswith(".png"):
                continue
            p = os.path.join(carpeta, nombre)
            with open(p, "rb") as fh:
                h = hashlib.sha256(fh.read()).hexdigest()
            im = Image.open(p).convert("RGB")
            ident = f"{grupo}/{nombre[:-4]}"
            mini = f"miniaturas/{grupo}/{nombre[:-4]}.jpg"
            t = im.copy()
            t.thumbnail((360, 360))
            t.save(os.path.join(OUT, *mini.split("/")), quality=85, optimize=True)
            reg = dict(id=ident, grupo=grupo, ruta_estudio=f"{rel}/{nombre}", px=list(im.size), sha256=h,
                       generador=gen, miniatura=mini, en_repo=False)
            if grupo == "rostros":
                reg["peinado"] = peinados.get(nombre[:-4])
            if grupo in ("cuerpos", "hibrido_salida"):
                svg = f"estudio_lapiz/hibrido/plantillas/{nombre[:-4]}.svg"
                if os.path.exists(os.path.join(AQUI, *svg.split("/"))):
                    reg["plantilla_svg_en_repo"] = f"mm/{svg}"
            registros.append(reg)
            items.append((ident, im))
        hoja_contacto(items, os.path.join(OUT, f"hoja_{grupo}.jpg"), f"{grupo} · {len(items)} piezas · {rel}")
    doc = dict(
        nota=("Inventario de lo que EXISTE. No es una selección: ninguna pieza está autorizada como fuente de reconstrucción "
              "hasta que dirección de arte (ChatGPT) la elija y la persona responsable la apruebe. Los PNG completos están en "
              "el estudio local (ted-style), no en el repo (en_repo: false); se suben solo los que se elijan."),
        total=len(registros), recursos=registros)
    with open(os.path.join(OUT, "catalogo.yaml"), "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(doc, fh, allow_unicode=True, sort_keys=False, width=120)
    print(len(registros), "recursos")


if __name__ == "__main__":
    main(sys.argv[1])
