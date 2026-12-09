# Mente en Movimiento: calcos de las láminas (modelo MM)

Las 70 metáforas canónicas de `mente_en_movimiento/universo_mm.yaml` (v5), más dos alternativas, redibujadas con el motor de lápiz. Las formas, poses y composiciones se toman **tal cual** de las láminas del proyecto. Solo cambia la factura: línea a mano, papel con grano y lápiz de color.

## Qué hay acá

| Ruta | Qué es |
|---|---|
| `revision/hoja_*.png` | 6 hojas por sección: experiencias 1/2 y 2/2, trabajo, cómo lo ven, tratamiento, habilidades |
| `revision/piezas/<id>.jpg` | las 72 piezas sueltas (copias JPG de revisión; los PNG originales se regeneran) |
| `revision/comparacion_lamina_vs_calco_fila1.jpg` | primera fila de la hoja 01: lámina (izquierda) vs calco (derecha) de cada par |
| `revision/revision_chatgpt.yaml` | **planilla para completar**: fidelidad, problemas y prioridad por pieza |
| `refs/mente_en_movimiento/` | las 6 láminas fuente (hoja 01 «Biblioteca de metáforas», banco, hoja laboral, guías A, B y C) |
| `mente_en_movimiento/universo_mm.yaml` | especificación v5 (ChatGPT): títulos, frases, paleta, grosores, formatos |
| `calco.py` | calca una celda (caja de la ilustración) y la redibuja: esqueleto de líneas + tono continuo en la paleta |
| `mente.py` | lienzo MM: paleta y opacidades del YAML, `PALETA_KIRON` alternativa, caras para escala chica |
| `hoja_mm.py` | arma las hojas por sección con el formato del YAML |
| `lapiz.py`, `trazo.py`, `dibujos_salud.py`, `serie_salud.py`, `rasgos.py`, `hibrido.py` | motor en su versión **actual** (9/12). `serie_salud`, `rasgos` e `hibrido` cambiaron desde la copia de `engine/legacy/` (PR #5), que queda intacta |
| `estudio_lapiz/hibrido/plantillas/*.svg` | plantillas propias (el perro canónico de la depresión sale de `perro_depresion.svg`) |

Todo lo copiado está verificado byte a byte contra el original (`MANIFEST.sha256`).

## Cómo regenerar

```
python -m pip install -r requirements.txt pyyaml   # requirements.txt de la PR #5
cd mm
python calco.py                       # las 72 piezas → estudio_lapiz/mente_en_movimiento/<id>.png
python calco.py rumiacion_pelicula    # una sola
python hoja_mm.py                     # las 6 hojas (usa DejaVu Sans y Georgia)
```

## Problemas conocidos [observado]
- **Resolución de la fuente:** las láminas miden 1536×1024 y cada celda queda en ~200 px. Al ampliar aparecen ruido de línea y manchas, por ejemplo en la textura de la bola de la depresión.
- **Color:** cuando la paleta es más gris que la lámina, los azules muy saturados salen algo apagados (por ejemplo, el cielo de la ventana del trauma).
- **YAML vs. hoja 01:** no coinciden en todo. Cada id se calca de la lámina que muestra la versión del YAML: el burnout es la vela de la hoja laboral y las máscaras salen de la guía B.
- **Formatos:** todavía no hay micro-escenas animadas ni salidas 16:9, 9:16, 4:5 y 1:1.
