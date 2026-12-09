"""HOJA MENTE EN MOVIMIENTO · arma una hoja tipo «banco_grilla» con el formato del YAML (formato_hoja).

- Lienzo de 1536 px de ancho. Márgenes: 24 lateral, 20 arriba, 24 abajo.
- Columna de sección a la izquierda, con píldora de marcador del color de la sección (opacidad 0.65), y 7 celdas
  por fila.
- Celda: título en DejaVu Sans Bold 20 sobre una píldora del color de la sección, frase en 14, ilustración
  centrada (ocupa 58–72 % del alto).
- Separadores continuos #A5A4A0 de 1 px.
- Logo: «Mente en Movimiento» en Georgia Bold 43, con el trazo de doble bucle que termina en flecha (el YAML lo
  marca como propuesta exploratoria, no como identidad registrada).

Los textos salen del YAML (titulo, frase_corta) y las ilustraciones de estudio_lapiz/mente_en_movimiento/<id>.png.
Uso: python hoja_mm.py
"""
import math, os, random
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon
import mente as M

AQUI = os.path.dirname(os.path.abspath(__file__))
PIEZAS = os.path.join(AQUI, "estudio_lapiz", "mente_en_movimiento")
FUENTES = {"sans": "DejaVuSans.ttf", "sans_b": "DejaVuSans-Bold.ttf", "logo": "georgiab.ttf"}
SEP = (0xA5, 0xA4, 0xA0)
SECCIONES = {
    "experiencias_y_dificultades": ("Experiencias\ny dificultades", "dificultades"),
    "en_el_trabajo": ("En el\ntrabajo", "trabajo"),
    "como_lo_ven_los_demas": ("Cómo lo ven\nlos demás", "entorno"),
    "tratamiento_y_cambio": ("Tratamiento\ny cambio", "tratamiento"),
    "habilidades": ("Habilidades\npara la vida", "habilidades"),
}


def fuente(clave, px):
    for f in (FUENTES[clave], os.path.join(r"C:\Windows\Fonts", FUENTES[clave])):
        try:
            return ImageFont.truetype(f, px)
        except OSError:
            pass
    return ImageFont.truetype("arial.ttf", px)


def spec():
    return yaml.safe_load(open(M.SPEC, encoding="utf-8"))


def pildora(L, x0, y0, x1, y1, color, rng):
    """Óvalo horizontal irregular de marcador, bordes redondos (YAML: pildoras)."""
    h = y1 - y0
    pts = []
    for i in range(36):
        t = 2 * math.pi * i / 36
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, h / 2
        # superelipse (lados rectos, puntas redondas) con un temblor leve
        c, s = math.cos(t), math.sin(t)
        k = 0.35
        x = cx + rx * math.copysign(abs(c) ** k, c) * (1 + rng.uniform(-0.01, 0.01))
        y = cy + ry * math.copysign(abs(s) ** k, s) * (1 + rng.uniform(-0.04, 0.04))
        pts.append((x, y))
    L.lavado(Polygon(pts).buffer(0), color, opac=0.65, borde=0.1, corrimiento=0, moteado=0.25)


def logo_bucle(L, x, y, s=1.0):
    """Trazo de doble bucle que termina en flecha."""
    pts = []
    for i in range(120):
        t = i / 119
        a = t * 4 * math.pi
        pts.append((x + s * (t * 70 + 14 * math.sin(a)), y + s * (-12 * math.cos(a) + 6 - t * 4)))
    pts += [(x + s * (84 + 30 * k / 10), y + s * (-2 - 22 * (k / 10) ** 1.6)) for k in range(1, 11)]
    L.h.trazo(pts, "mm_contorno", w=2.6, presion=1.0, seed=3, temblor=0.4)
    fx, fy = pts[-1]
    L.h.trazo([(fx - 12, fy + 1), (fx, fy), (fx - 3, fy + 12)], "mm_contorno", w=2.6, presion=1.0, seed=4)


def pegar(hoja, pieza, x0, y0, w, h):
    """Pega una ilustración multiplicando sobre el papel (sin recuadro): se ajusta a w×h, centrada."""
    im = Image.open(pieza).convert("RGB")
    a0 = np.asarray(im).astype(np.float32) / 255.0                # recortar el papel sobrante alrededor
    p0 = np.median(np.concatenate([a0[:4].reshape(-1, 3), a0[-4:].reshape(-1, 3)]), 0)
    tinta = np.abs(a0 - p0).sum(2) > 0.12
    ys, xs = np.nonzero(tinta)
    if len(xs):
        pad = int(0.04 * max(im.size))
        im = im.crop((max(0, xs.min() - pad), max(0, ys.min() - pad), min(im.width, xs.max() + pad), min(im.height, ys.max() + pad)))
    k = min(w / im.width, h / im.height)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    borde = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    papel = np.median(borde, 0)
    rel = np.clip(a / papel, 0, 1)
    px, py = int(x0 + (w - im.width) / 2), int(y0 + (h - im.height) / 2)
    reg = hoja[py:py + im.height, px:px + im.width]
    hoja[py:py + im.height, px:px + im.width] = reg * rel[:reg.shape[0], :reg.shape[1]]


def hoja_banco(filas, salida, titulo="Biblioteca de metáforas",
               bajada="Ilustraciones para hablar de salud mental,\ntrabajo y crecimiento personal."):
    """filas: [(seccion, [id, ...]), ...] con hasta 7 ids por fila."""
    S = spec()
    F = S["formato_hoja"]
    mets = {m["id"]: m for m in S["metaforas"]}
    col_pil = F["pildoras"]["colores_por_seccion"]
    W = F["lienzo"][0]
    ml, mt, mb = F["margen"]["lateral_px"], F["margen"]["superior_px"], F["margen"]["inferior_px"]
    cab, col_sec = 168, 190
    n_col = min(F["columnas"]["banco_grilla"], max(len(ids) for _, ids in filas))   # sin columnas vacías
    alto_fila = 250
    H = mt + cab + alto_fila * len(filas) + mb
    L = M.Lienzo(W, H, seed=11)
    rng = random.Random(5)
    ancho_celda = (W - 2 * ml - col_sec) / n_col
    # --- píldoras (debajo del texto)
    titulos = []
    tf, ff = fuente("sans_b", 20), fuente("sans", 14)
    medir = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    ancho_tit = medir.textlength(titulo, font=tf)
    pildora(L, ml + 4, mt + 120, ml + 30 + ancho_tit, mt + 154, col_pil["entorno"], rng)   # título de la hoja
    # filas seguidas de una misma sección forman un bloque: una sola píldora, centrada en el bloque
    bloques = []
    for r, (sec, _) in enumerate(filas):
        if bloques and bloques[-1][0] == sec:
            bloques[-1][2] = r
        else:
            bloques.append([sec, r, r])
    for sec, r0, r1 in bloques:
        yc = mt + cab + (r0 + r1 + 1) * alto_fila / 2
        pildora(L, ml, yc - 34, ml + col_sec - 22, yc + 34, col_pil[SECCIONES[sec][1]], rng)
    for r, (sec, ids) in enumerate(filas):
        y = mt + cab + r * alto_fila
        nombre, clave = SECCIONES[sec]
        for c, mid in enumerate(ids[:n_col]):
            x = ml + col_sec + c * ancho_celda
            t = mets[mid]["titulo"] if mid in mets else mid
            px = 20
            while px > 15 and medir.textlength(t, font=fuente("sans_b", px)) > ancho_celda - 34:
                px -= 1
            tw = medir.textlength(t, font=fuente("sans_b", px))
            if tw > ancho_celda - 34:                       # no entra ni a 15 px: dos líneas
                p = t.split(" ")
                mitad = max(1, len(p) // 2)
                t = " ".join(p[:mitad]) + "\n" + " ".join(p[mitad:])
                tw = max(medir.textlength(l, font=fuente("sans_b", px)) for l in t.split("\n"))
            alto_t = 30 if "\n" not in t else 50
            pildora(L, x + 10, y + 12, x + 26 + tw, y + 12 + alto_t, col_pil[clave], rng)
            titulos.append((x, y, mid, t, px))
    logo_bucle(L, ml + 6, mt + 18, s=0.85)
    L.guardar(salida)
    # --- ilustraciones (multiplicadas) y texto
    hoja = np.asarray(Image.open(salida).convert("RGB")).astype(np.float32) / 255.0
    for x, y, mid, t, px in titulos:
        p = os.path.join(PIEZAS, f"{mid}.png")
        if os.path.exists(p):
            y_ilus = y + (112 if "\n" in t else 84)
            pegar(hoja, p, x + 8, y_ilus, ancho_celda - 16, y + alto_fila - 10 - y_ilus)
    im = Image.fromarray((np.clip(hoja, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    tinta = M.hex2rgb(F["tipografias"]["titulo"]["color"])
    d.text((ml + 4, mt + 30), "Mente en\nMovimiento", font=fuente("logo", F["tipografias"]["logo"]["px"]), fill=tinta,
           spacing=-2)
    d.text((ml + 16, mt + 124), titulo, font=fuente("sans_b", 20), fill=tinta)
    x_baj = max(ml + 330, ml + 30 + ancho_tit + 26)                    # la bajada arranca después de la píldora
    d.text((x_baj, mt + 128), bajada.replace("\n", " "), font=fuente("sans", 14), fill=tinta)
    for sec, r0, r1 in bloques:
        yc = mt + cab + (r0 + r1 + 1) * alto_fila / 2
        d.multiline_text((ml + 14, yc - 26), SECCIONES[sec][0], font=fuente("sans_b", F["tipografias"]["seccion"]["px"]),
                         fill=tinta, spacing=4)
    inicios = {r0 for _, r0, _ in bloques}
    for r, (sec, ids) in enumerate(filas):
        y = mt + cab + r * alto_fila
        d.line([(ml if r in inicios else ml + col_sec, y), (W - ml, y)], fill=SEP, width=1)
        for c in range(1, n_col):
            x = ml + col_sec + c * ancho_celda
            d.line([(x, y + 12), (x, y + alto_fila - 12)], fill=SEP, width=1)
    for x, y, mid, t, px in titulos:
        d.multiline_text((x + 18, y + 14 + (20 - px) / 2), t, font=fuente("sans_b", px), fill=tinta, spacing=2)
        frase = mets[mid]["frase_corta"] if mid in mets else ""
        palabras, lineas, actual = frase.split(), [], ""
        for p in palabras:                         # partir la frase al ancho de la celda
            prueba = (actual + " " + p).strip()
            if medir.textlength(prueba, font=ff) > ancho_celda - 24 and actual:
                lineas.append(actual); actual = p
            else:
                actual = prueba
        lineas.append(actual)
        y_fr = y + (68 if "\n" in t else 48)                 # título en dos líneas: la frase baja
        d.multiline_text((x + 12, y_fr), "\n".join(lineas[:2]), font=ff, fill=tinta, spacing=2)
    im.save(salida)
    return salida


# hojas por sección (máx. 3 filas de 7 por hoja, como la lámina 1536 px de ancho)
HOJAS = {
    "experiencias_1": ("Experiencias y dificultades (1/2)", [
        ("experiencias_y_dificultades", ["depresion_perro_gigante", "tristeza_nube", "duelo_habitacion", "ansiedad_fabrica_futuros",
                                         "panico_alarma", "preocupacion_nube", "miedo_sombra"]),
        ("experiencias_y_dificultades", ["pensamiento_catastrofico_hilo", "rumiacion_pelicula", "obsesiones_disco",
                                         "pensamientos_intrusivos_radio", "toc_sello", "control_campana", "perfeccionismo_cinta"])]),
    "experiencias_2": ("Experiencias y dificultades (2/2)", [
        ("experiencias_y_dificultades", ["autocritica_corrector", "agotamiento_bateria", "estres_rocas", "sobrecarga_emocional_ola",
                                         "incertidumbre_mapa", "indecision_laberinto", "aislamiento_jaula"]),
        ("experiencias_y_dificultades", ["evitacion_caparazon", "dependencia_hilos", "autoestima_espejo", "atencion_linterna",
                                         "procrastinacion_reloj", "trauma_ventana", "emociones_mascaras"])]),
    "trabajo": ("En el trabajo", [
        ("en_el_trabajo", ["burnout_vela", "sobrecarga_mochila", "exigencias_cinta", "falta_apoyo_orquesta", "mala_comunicacion_telefono"]),
        ("en_el_trabajo", ["presion_megafono", "desconexion_automatico", "depresion_trabajo", "tristeza_trabajo", "ansiedad_trabajo"])]),
    "como_lo_ven": ("Cómo lo ven los demás", [
        ("como_lo_ven_los_demas", ["comparaciones_podio", "prejuicios_campana", "costo_silencio_domo", "invisibilidad_mascara",
                                   "lo_que_se_ve", "lo_que_no_se_ve", "estereotipos"])]),
    "tratamiento": ("Tratamiento y cambio", [
        ("tratamiento_y_cambio", ["terapia_mapa", "psicoeducacion_linterna", "habilidades_caja", "exposicion_territorio", "mindfulness_asiento"]),
        ("tratamiento_y_cambio", ["apoyo_compartido", "tratamiento_integral", "registro_reflexion", "proceso_altibajos"])]),
    "habilidades": ("Habilidades para la vida", [
        ("habilidades", ["flexibilidad_plan", "flexibilidad_lentes", "tolerancia_incertidumbre_diente", "adaptacion_camaleon",
                         "resiliencia_maceta", "recuperacion_brote"]),
        ("habilidades", ["regulacion_brujula", "aceptacion_frasco", "autocompasion_taza", "autocompasion_abrazo", "regulacion_termostato"]),
        ("habilidades", ["limites_cerco", "valores_brujula", "crecimiento_jardin", "cambio_escalones", "esperanza_horizonte"])]),
}


if __name__ == "__main__":
    import sys
    pedidas = sys.argv[1].split(",") if len(sys.argv) > 1 else list(HOJAS)
    for k in pedidas:
        titulo, filas = HOJAS[k]
        print(hoja_banco(filas, os.path.join(PIEZAS, f"hoja_{k}.png"), titulo=titulo))
