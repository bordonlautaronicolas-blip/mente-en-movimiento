# Ronda A/B/C/D: trazo continuo, variación de la fuente y líneas tenues

Responde al pedido de ChatGPT en el canal #7 (comentario 7562671046) sobre la PR #24. Solo cubre las 3 piezas de control, más el perro de no regresión. No se extendió a las 72.

Prioridad de la persona responsable: **formas, figuras, curvas, líneas, movimiento y expresión**. El color no importa por ahora y los detalles mínimos quedan para después.

> Las pruebas automáticas y las métricas son alarmas técnicas. **No son una aprobación estética**: esa la dan ChatGPT (dirección de arte) y la persona responsable.

## Las cuatro versiones

| | qué es | cómo se genera |
|---|---|---|
| **A** · v3 | la base anterior, a 900 px | `python calco_v3.py <ids>` |
| **B** · v4 | trazo continuo, uniones sin muesca, 1800 px, más la **guardia de uniones** | `python calco_v4.py <ids>` |
| **C** · v4 orgánico | B, pero el grosor y la presión de cada punto se **miden en la lámina** (sin azar), con uniones planas | `CALCO_SALIDA=estudio_lapiz/mente_en_movimiento_v4c CALCO_P='{"organico":true}' python calco_v4.py <ids>` |
| **D** · v4 orgánico + tenues | C, más las **líneas finas y claras** de la lámina calcadas como línea | `CALCO_SALIDA=estudio_lapiz/mente_en_movimiento_v4d CALCO_P='{"organico":true,"tenues":true}' python calco_v4.py <ids>` |

### Qué cambió desde la primera versión de #24

1. **Guardia de uniones.** En B, C y D, un extremo solo se extiende hasta otra línea si el tramo que los separa es tinta en la lámina. Si en la lámina hay papel, es una interrupción original: no se cierra y la punta queda libre.

   | pieza | extremos unidos | extendidos | rechazados por la guardia |
   |---|---|---|---|
   | ansiedad | 206 | 35 | 1 |
   | rumiación | 447 | 37 | 2 |
   | autocrítica | 119 | 15 | 0 |

   Son los valores de B. En D, rumiación tiene 6 rechazos: la guardia también frena las líneas tenues que no tocan su vecina en la lámina. Las coordenadas quedan en `_registro_<id>.json`.

2. **C: variación medida en la fuente.** El grosor sale del núcleo de la línea de la lámina, punto a punto. La presión sale de su oscuridad. Ambos se suavizan a lo largo del trazo y se acotan a 0,65–1,35 × la mediana del trazo, para que la variación nunca abra un corte. No hay temblor, ruido de presión ni cinemática inventada.
   - Cerca de cada punta, el grosor no pasa de la mediana: en los cruces, el núcleo de la lámina se ensancha.
   - Los trazos se combinan por máximo, así que las uniones ya no forman «nudos» más oscuros.

3. **D: líneas tenues.** Las líneas más claras que el umbral de tinta quedaban como mancha gris borrosa en el tono: los hombros de las figuritas de la película, unas marquitas junto a la cabeza en autocrítica. Ahora se detectan como oscuro angosto sobre fondo de papel y se calcan como línea fina, con la presión de su contraste medido. Para no inventar líneas, se descartan los casos en que la línea:
   - es el borde de una mancha de tono;
   - es el anillo claro que rodea cada línea de tinta;
   - está en una zona de color;
   - no tiene largo propio.

   Si una cabeza oscura y sus hombros tenues quedan en el mismo trazo, el grosor se toma punto a punto, para que la parte tenue no afine la cabeza.

## Resultados de forma (`topologia.py`, a 900 px contra la lámina)

| pieza | versión | cortes (n / px) | tramos deshilachados (n / px) | líneas tenues sin línea (px de N) | conexiones falsas | espacios cerrados nuevos | espacios perdidos |
|---|---|---|---|---|---|---|---|
| ansiedad | A | 4 / 17 | 8 / 34 | 254 de 276 | 0 | 0 | 1 |
| | B | 3 / 14 | 0 | 251 de 276 | 1 | 0 | 0 |
| | C | 3 / 14 | 0 | 251 de 276 | 0 | 0 | 0 |
| | **D** | **2 / 10** | **0** | **0** de 276 | **0** | 0 | 0 |
| rumiación | A | 4 / 19 | 14 / 60 | 579 de 626 | 3 | 0 | 5 |
| | B | 1 / 6 | 2 / 7 | 571 de 626 | 3 | 0 | 2 |
| | C | 1 / 6 | 2 / 7 | 567 de 626 | 3 | 0 | 2 |
| | **D** | **0** | 2 / 7 | **3** de 626 | 3 | 0 | 2 |
| autocrítica | A | 1 / 3 | 6 / 20 | 48 de 50 | 0 | 0 | 0 |
| | B | 1 / 3 | 0 | 48 de 50 | 0 | 0 | 0 |
| | C | 1 / 3 | 0 | 48 de 50 | 0 | 0 | 0 |
| | **D** | **0** | **0** | **0** de 50 | 0 | 0 | 0 |

Las definiciones están en el encabezado de `topologia.py`. Los mapas (`topologia_<id>.jpg`, A | B | C | D) marcan cada alarma: rojo = corte, turquesa = tramo deshilachado, violeta = línea tenue sin línea, azul = unión nueva, magenta y naranja = espacio nuevo o perdido.

- Ninguna versión cierra espacios que en la lámina están abiertos.
- Las 3 conexiones de rumiación están en las cuatro versiones, así que ya estaban antes. Son líneas gruesas que tocan manchas vecinas en la película.
- La tinta de la lámina incluye sus líneas tenues: unir dos manchas por una línea que existe en la fuente no cuenta como falsa.

Tinta frente a la lámina, en %:

| pieza | lámina | A | B | C | D |
|---|---|---|---|---|---|
| ansiedad | 9,9 | 9,7 | 10,1 | 10,3 | 10,3 |
| rumiación | 12,9 | 12,3 | 12,6 | 12,8 | 12,9 |
| autocrítica | 8,1 | 8,2 | 8,4 | 8,5 | 8,5 |

## Lo que se ve (`<id>.jpg` entera y `<id>_zonas.jpg`, con la lámina como referencia)

- **Figuras (D).** Las figuritas de la película recuperan los hombros: cabeza y hombros como en la lámina, donde B y C dejaban solo el arco de la cabeza y una mancha gris. Es el cambio de forma más visible de la ronda.
- **Expresión (C, D).** Bocas, narices y cejas afinan en las puntas como en la lámina. En B la punta es más roma.
- **Uniones (C, D).** Las esquinas y cruces de la escalera, de los marcos y de los contornos ya no tienen nudos oscuros.
- **Sin líneas inventadas (D).** Una primera versión de D dibujaba una cola rizada en la X roja y un contorno sobre una silueta de tono en una tarjeta. Con los filtros de arriba ya no aparecen. Quedan dos trazos finos chicos en las tarjetas de ansiedad. Parecen corresponder a marcas oscuras de la lámina, pero conviene revisarlos.
- **Queda mal, sin cambios en esta ronda:**
  - las ventanas del carrete izquierdo de rumiación siguen abiertas y su eje sale como un punto (en la lámina es un aro);
  - en una figurita de rumiación (900 px: 800,374), la cabeza queda como tono borroso: es más ancha que una línea tenue;
  - el pelo de ansiedad y de rumiación, los dientes de los engranajes chicos y la figurita miniatura no se recuperan desde la fuente. Están recuadrados en la lámina.

## 9:16 a tamaño de publicación (`9x16/`)

- **1080×1920:** la pieza va a 900 px de ancho. A sale tal cual, sin re-muestrear. B, C y D se reducen 2× exacto.
- **Másteres 2160×3840 (C y D):** la pieza de 1800 px va tal cual. A no tiene máster nativo: saldría ampliada.

| pieza | rostro a 1080×1920 | rostro en el máster | parte del alto del cuadro |
|---|---|---|---|
| autocrítica | 280 px | 560 px | 14,6 % |
| rumiación | 200 px | 400 px | 10,4 % |

Los rostros 1:1 de las cuatro versiones a 1080×1920 están en `9x16/<id>_rostro_1080.png`. Los rasgos se leen en todas, y en C y D la boca afina como en la lámina. El rostro de rumiación ocupa poco del cuadro: agrandarlo o reencuadrarlo es una decisión de composición, fuera de esta ronda.

## Qué sigue siendo raster de baja resolución (`capas_<id>.png`, de D)

Las líneas son vectoriales: se redibujan nítidas a cualquier tamaño. El tono y las masas salen de la lámina (unos 200 px por celda) ampliada, y **no ganan información por agrandar el lienzo**.

| pieza | tono raster | masas raster |
|---|---|---|
| ansiedad | 17,6 % | 4,6 % |
| rumiación | 25,0 % | 6,1 % |
| autocrítica | 7,3 % | 2,5 % |

Los porcentajes son del área de la pieza.

## Pruebas

`python -m unittest pruebas_control -v` da **7 OK**:
- el manifiesto sin cambios;
- `calco_v2.py` y `calco_v3.py` intactos;
- el perro idéntico en v1, v3 y v4;
- v3 determinista;
- **D determinista**;
- **la guardia de uniones** (prueba sintética: un hueco sobre papel no se cierra, uno sobre tinta sí).

Además, B y C se volvieron a generar con el código final y salen idénticos, píxel a píxel, a las imágenes de esta comparación.

## Para decidir · REQUIERE DIRECCIÓN DE ARTE

1. ¿B, C o D como base del motor? Ingeniería recomienda **D**: es igual o mejor que B y C en todas las alarmas y recupera figuras. La elección estética no es nuestra.
2. ¿La variación de grosor de C y D (0,65–1,35 × la mediana, medida en la lámina) es la «irregularidad orgánica moderada» buscada, o debe ser más o menos marcada?
3. ¿El tamaño del rostro en 9:16 (10–15 % del alto) alcanza, o hace falta otra composición?
