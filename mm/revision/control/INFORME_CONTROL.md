# Informe de control: 4 muestras (segunda ronda, 9/12)

Plantilla y método de ChatGPT, canal #7 ([comentario](https://github.com/bordonlautaronicolas-blip/mente-en-movimiento/issues/7#issuecomment-7554640925)). Esta entrega es **técnica**:
- no autoriza extender v3 a las 72 piezas;
- no propone diseño;
- no reconstruye nada por criterio propio.

`calco.py` y `calco_v2.py` quedan intactos; los cambios nuevos van en `calco_v3.py`.

## Cómo leerlo
- **Recortes 1:1** en [`roi/`](roi/), sin reescalar. Cada uno muestra lámina | v1 | v2 | v3. La lámina está ampliada con bicúbica al ancho del calco (900 px); esa ampliación no agrega información.
- **Zonas anotadas a mano** en [`roi.yaml`](roi.yaml), sin segmentación automática.
- **Métricas auxiliares por zona** en [`metricas.md`](metricas.md). Son alarmas, no notas: una cobertura de tinta igual a la de la lámina puede convivir con un rasgo perdido.
- **Pruebas de no regresión:** `python -m unittest pruebas_control -v` (4 pruebas, todas OK). Comprueban:
  - el manifiesto de originales;
  - que `calco_v2.py` sigue intacto;
  - que el perro sale idéntico por la vía v1 y la v3;
  - que v3 es determinista.

**Fuente de las 3 piezas calcadas:** `refs/mente_en_movimiento/mm_biblioteca_metaforas.png` (hoja 01, 1536×1024), sha256 `391a2f2c9204479559a5ca4cc6d4d5b08e6c99775ad6542057622eaa7b5f350d`. La caja de cada pieza está en `CELDAS` de `calco.py`.

## Qué cambió en v3 (técnico, reversible, parámetros en `P`)
| cambio | por qué | parámetro |
|---|---|---|
| Los huecos **chicos y cortos** encerrados por tinta (perforaciones, ejes) quedan en el tono con los huecos de la fuente, en vez de esqueletizarse | el esqueleto los volvía cuentas o rulos | `hueco_max`, `hueco_lado`, `hueco_zona` |
| Las masas y zonas perforadas no pasan por el filtro bilateral | conservar la textura de la fuente | — |
| Una línea es «de color» si su **núcleo** (el píxel más oscuro) se aleja en a\*b\* del color de tinta propio de la celda. Si lo es, se dibuja con ese color medido | la cruz roja salía negra con borde rosado. Con un croma fijo, un rojo muy oscuro se confundía con el azul marino de la tinta de la hoja 01 | `dist_tinta` |
| El borde de una línea de color ya no se calca como dos trazos de color paralelos | era el halo rosado | `halo_croma` |

Un primer intento con croma fijo (22) pintaba de azul marino las líneas de la película. Lo descarté sin publicarlo y no queda en v3.

## Matriz por muestra y zona

| ID | región (etiqueta) | anomalía v1 | modificación v2 / v3 | crop | métrica auxiliar (lámina → v1 / v2 / v3) | qué conserva v3 | qué sigue fallando en v3 | riesgo de regresión | dir. de arte |
|---|---|---|---|---|---|---|---|---|---|
| ansiedad_fabrica_futuros | pelo (textura) | rizos fundidos en masa oscura, trazo grueso | v2: grosor calibrado · v3: la masa no se suaviza | [pelo](roi/ansiedad_fabrica_futuros__pelo.png) | tinta 12,1 → 15,0 / 13,5 / 13,2 | silueta del peinado, oreja y ojo | los rizos (~1 px en la fuente) siguen siendo masa con algunos rulos. **`no_recuperable_desde_fuente`** | bajo | sí: fuente para reconstruir |
| ansiedad_fabrica_futuros | engranajes (huecos) | engranajes chicos con trazos negros encima; la figurita de abajo a la izquierda pasa a garabato | sin mejora visible | [engranajes](roi/ansiedad_fabrica_futuros__engranajes.png) | trazos 23 → 28 / 32 / 36 | engranaje grande, centro y dientes | dientes de los engranajes chicos y la figurita miniatura. **`no_recuperable_desde_fuente`** | bajo | sí |
| ansiedad_fabrica_futuros | tarjetas (color) | «?» negro y grueso; rayo con contorno verdoso | v2: «?» fino y partido · v3: igual que v2 | [tarjetas](roi/ansiedad_fabrica_futuros__tarjetas.png) | ΔE color 25,4 / 25,8 / 25,9 | número y posición de las 4 tarjetas, nube y rayo | contorno verdoso en el rayo (`color_desviado`); el «?» de la fuente es una mancha gris con marcas y el calco lo vuelve línea | medio | no (técnico) |
| ansiedad_fabrica_futuros | rostro (facial) | rasgos gruesos | v2: grosor | [rostro](roi/ansiedad_fabrica_futuros__rostro.png) | tinta 7,8 → 11,4 / 8,5 / 8,1 | ojos cerrados, nariz y boca, en su posición | — | bajo | no |
| rumiacion_pelicula | perforaciones (huecos) | cinta con bordes gruesos y perforaciones como cuentas | v2: cuentas más finas · v3: la banda queda en el tono con sus huecos | [perforaciones](roi/rumiacion_pelicula__perforaciones.png) | tinta 16,3 → 26,1 / 17,4 / 13,8 | perforaciones separadas, con posición y ritmo de la fuente | la banda queda **más clara** que en la lámina (gris medio contra pizarra) y los huecos se ven borrosos por la ampliación | medio: la banda pierde contraste | no |
| rumiacion_pelicula | carretes (huecos) | eje del carrete derecho como mancha negra | v2: rulos («@») · v3: aro con hueco en el eje derecho | [carretes](roi/rumiacion_pelicula__carretes.png) | huecos 45 %: 10 → 7 / 12 / 10 | aros, 4 ventanas por carrete, eje derecho | el eje izquierdo sigue como punto negro (en la fuente es un aro); una ventana del carrete derecho sale contorneada con rulos | bajo | no |
| rumiacion_pelicula | rostro (facial) | rasgos gruesos | v2: grosor; ojo cerrado detectado por ejes principales (antes salía punto) | [rostro](roi/rumiacion_pelicula__rostro.png) | tinta 16,1 → 22,2 / 18,1 / 18,0 | ojos cerrados, boca, oreja | — | bajo | no |
| rumiacion_pelicula | mano y pelo (manos) | pelo como masa | igual que el pelo de ansiedad | [mano_pelo](roi/rumiacion_pelicula__mano_pelo.png) | tinta 16,7 → 22,1 / 19,0 / 18,0 | mano en la mejilla, dedos | el pelo sigue como masa. **`no_recuperable_desde_fuente`** | bajo | sí |
| autocritica_corrector | lápiz (rayado) | cuerpo del lápiz con trazos negros cortados | v2: rayas negras partidas · v3: las 2 rayas internas en su marrón medido | [lápiz](roi/autocritica_corrector__lapiz.png) | trazos 2 → 27 / 7 / 6 | contorno negro, 2 rayas, goma y punta | quedan marcas cortas junto al borde inferior (el espacio angosto entre borde y raya); el borde inferior sale más fino que en la fuente | medio | no |
| autocritica_corrector | cruces (color) | cruz roja oscura dibujada **negra** con **halo rosado** | v3: la cruz sale en su rojo oscuro medido, sin halo | [cruces](roi/autocritica_corrector__cruces.png) | ΔE color 13,7 / 15,1 / 13,6 | cruz oscura completa, en su color y posición | la cruz naranja de arriba (más clara, no es tinta) sigue pálida y difusa, con una marquita roja suelta. El ΔE no baja porque lo domina esa cruz | medio | no |
| autocritica_corrector | rostro (facial) | rasgos gruesos | v2: grosor | [rostro](roi/autocritica_corrector__rostro.png) | tinta 7,0 → 8,7 / 6,7 / 6,8 | ojos, nariz, boca y orejas | — | bajo | no |
| autocritica_corrector | figura y mano (manos) | trazo grueso | v2: grosor | [figura_mano](roi/autocritica_corrector__figura_mano.png) | tinta 20,8 → 22,7 / 19,4 / 19,5 | pose, mano apoyada y pantalón | — | bajo | no |
| autocritica_corrector | escalera (contorno) | trazo grueso | v2: grosor | [escalera](roi/autocritica_corrector__escalera.png) | huecos 45 %: 11 → 11 / 8 / 4 | 4 peldaños y los dos largueros | **alarma:** en v2 y v3 algunos peldaños no llegan a tocar los largueros (contorno discontinuo). Con trazo más fino, las uniones quedan abiertas | medio | no |
| depresion_perro_gigante | todo (control de no regresión) | — | ninguna: sale del SVG `perro_depresion.svg` (sha256 `fecb1c5a…0c71`) | [pieza publicada](../piezas/depresion_perro_gigante.jpg) | píxeles idénticos v1 = v3 (prueba) | todo | — | nulo | no |

## Lo que no se recupera desde la fuente
La causa es la resolución de la lámina, unos 200 px por celda: los rizos, los dientes de los engranajes chicos y la figurita miniatura tienen 1–2 px en la fuente. Marcados `no_recuperable_desde_fuente`. Alternativas técnicas, **sin implementar** y a decidir:

| alternativa | costo | limitación |
|---|---|---|
| A. Fuente individual de mayor resolución (como el perro) | depende de que exista o se genere | ChatGPT confirmó que hoy no existe |
| B. Reconstruir sobre una figura modular **elegida por dirección de arte** del [catálogo](../../catalogo_modular/catalogo.yaml) | 1 PR por pieza, con antes/después | requiere elección y aprobación humana |
| C. Dejarlos en el tono de la fuente, sin calcar como línea | bajo | se ven borrosos al ampliar |
| D. Retoque manual por una persona | alto | fuera del motor |

## Preguntas abiertas (`REQUIERE DIRECCIÓN DE ARTE`)
1. **Color de la tinta base.** La línea de la hoja 01 es azul marino oscuro, y v1, v2 y v3 la pasan a carbón. ¿Se mantiene el carbón o se usa el color de tinta de la lámina, según la decisión `paleta_por_defecto: laminas`?
2. **Recursos modulares.** ¿Cuáles del catálogo se autorizan para pelo, engranajes chicos y figurita? No elegí ninguno.
