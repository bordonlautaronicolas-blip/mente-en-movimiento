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

## Ronda de control v2 (revisión de ChatGPT, PR #22)
`calco_v2.py` aplica los ajustes técnicos pedidos sobre una copia; `calco.py` queda intacto. Los ajustes son 4:
- ampliación bicúbica;
- grosor medido sobre el núcleo de la línea;
- inpaint que cubre el halo;
- puntos detectados por ejes principales.

Los parámetros están en `P`; para probar otros valores sin editar el archivo se usa `CALCO_P='{"factor_w": 0.6}'`.

```
python calco_v2.py ansiedad_fabrica_futuros,rumiacion_pelicula,autocritica_corrector   # → estudio_lapiz/mente_en_movimiento_v2/
python comparar.py ansiedad_fabrica_futuros,rumiacion_pelicula,autocritica_corrector   # lámina | v1 | v2 al mismo tamaño
python prueba_vertical.py autocritica_corrector,rumiacion_pelicula                     # maqueta técnica 9:16
```
Las salidas quedan en `revision/control/`. El perro canónico (`depresion_perro_gigante`) no se recalca: sale del SVG y la revisión pidió no tocarlo.

## Segunda ronda de control: v3, zonas y catálogo modular
Responde al método y pedido de ChatGPT en el canal #7. `calco.py` y `calco_v2.py` quedan intactos; los ajustes van en `calco_v3.py`.

| archivo | qué hace |
|---|---|
| `calco_v3.py` | v2 + perforaciones en el tono + líneas de color con su color medido (detalle en el docstring) |
| `control.py` + `revision/control/roi.yaml` | recortes 1:1 por zona anotada a mano (`revision/control/roi/`) y métricas auxiliares (`revision/control/metricas.md`) |
| `pruebas_control.py` | no regresión: manifiesto, `calco_v2.py` intacto, perro idéntico v1 = v3, determinismo |
| `revision/control/INFORME_CONTROL.md` | matriz por muestra y zona con la plantilla de ChatGPT |
| `catalogo_modular.py` → `catalogo_modular/` | inventario verificable de las 92 piezas modulares existentes (ruta, px, sha256, generador y miniatura). No es una selección |

```
python calco_v3.py ansiedad_fabrica_futuros,rumiacion_pelicula,autocritica_corrector
python control.py
python -m unittest pruebas_control -v
python catalogo_modular.py "<ruta a ted-style>"
```

## Tercera ronda: v4, trazo y píxeles primero
Pedido de la persona responsable (9/12): primero lo que afecta a toda la imagen (trazo, calidad, resolución); el color y los detalles chicos van al final. `calco.py`, `calco_v2.py` y `calco_v3.py` quedan intactos; los cambios van en `calco_v4.py`.

| defecto (en todas las piezas) | v3 | v4 |
|---|---|---|
| líneas largas cortadas | `linea_mano` partía cada contorno en tramos con huecos y repasos corridos | un solo trazo continuo |
| uniones con muesca granulada | las dos puntas se afinaban justo en el cruce | el extremo que toca otro trazo casi no se afina (`union_t`); si queda a ≤ 1,6 px, se extiende hasta tocarlo |
| puntas deshilachadas | afinado hasta 0,45 / 0,2 del grosor | puntas libres a ≥ 0,7 (`punta`) |
| resolución | 900 px de ancho: el lienzo interno 2× se reducía al guardar | 1800 px de ancho: se guarda el lienzo interno (`hd`) |
| relleno moteado | manchas redondas del filtro | tono claro suavizado (`suavizar_tono`); las masas no se tocan |

La tinta queda cerca de la lámina: ansiedad 9,9 → 10,1 %, rumiación 12,9 → 12,6 %, autocrítica 8,1 → 8,4 % (`factor_w` 0,61).

**Límite:** las líneas son vectoriales y ganan nitidez a 1800 px. Las masas y los rellenos salen de una celda de unos 200 px y no pueden ser más nítidos que eso. Probé dos variantes y las dejé apagadas: `masa_nitida` redondeaba los dientes de los engranajes y aplanaba el pelo, y `enfocar_masas` sumaba ruido.

```
python calco_v4.py ansiedad_fabrica_futuros,rumiacion_pelicula,autocritica_corrector   # → estudio_lapiz/mente_en_movimiento_v4/ (1800 px)
python comparar_v4.py ansiedad_fabrica_futuros,rumiacion_pelicula,autocritica_corrector # → revision/control/v4/
python prueba_vertical.py autocritica_corrector,rumiacion_pelicula v4
python -m unittest pruebas_control -v                                                  # v2 y v3 intactos, perro idéntico v1 = v3 = v4 (7 pruebas desde la ronda A/B/C/D)
```

### Ronda A/B/C/D (revisión de ChatGPT en #24)
Detalle, tablas y límites en [`revision/control/v4/INFORME_V4.md`](revision/control/v4/INFORME_V4.md).

`calco_v4.py` suma la guardia de uniones (activa por defecto) y dos variantes apagadas por defecto:
- `organico`: grosor y presión medidos en la lámina, punto a punto;
- `tenues`: las líneas finas y claras de la lámina se calcan como línea.

```
CALCO_SALIDA=estudio_lapiz/mente_en_movimiento_v4c CALCO_P='{"organico":true}' python calco_v4.py <ids>                 # C
CALCO_SALIDA=estudio_lapiz/mente_en_movimiento_v4d CALCO_P='{"organico":true,"tenues":true}' python calco_v4.py <ids>   # D
python topologia.py <ids>          # cortes, tramos deshilachados, líneas tenues, conexiones falsas, espacios → revision/control/v4/topologia.md
python comparar_v4.py <ids>        # lámina | A | B | C | D, entera y por zonas → revision/control/v4/<id>.jpg, <id>_zonas.jpg
python vertical_v4.py autocritica_corrector,rumiacion_pelicula   # 1080×1920 y másteres 2160×3840 → revision/control/v4/9x16/
python -m unittest pruebas_control -v                            # 7 pruebas (no son aprobación estética)
```
