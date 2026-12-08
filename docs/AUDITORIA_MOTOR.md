# Auditoría del motor actual (Issue #4)

Base auditada: `engine/legacy/` tal como entra en la PR #5 (rama `feature/integracion-motor` @ `afba3da`). Ningún archivo del motor se modificó para esta auditoría. Las mediciones salen de `tools/auditoria_medicion.py`.

Convención del documento: **[observado]** = medido o leído en el código; **[propuesta]** = lo que sugiero hacer.

## 1. Árbol y dependencias reales [observado]

```
engine/legacy/
├── lapiz.py            Hoja: papel + medios + trazos            numpy, scipy, Pillow (shapely solo en rayado)
├── trazo.py            lapiceras SVG y generadores de puntos     estándar
├── dibujos_salud.py    piezas iniciales + ovalo, lineas_de_flujo  lapiz, trazo, shapely
├── serie_salud.py      cerebros y rostro_frente                  lapiz, trazo, dibujos_salud, rasgos, shapely
├── rasgos.py           14 expresiones y 6 signos                 dibujos_salud
├── metaforas.py        arroyo, cielo y clima, radio, brújula     lapiz, trazo, dibujos_salud, serie_salud
├── hibrido.py          dibujo de una persona → trazos → lápiz    lapiz, scikit-image, opencv, svgelements
└── hoja_expresiones.py, acabados.py, muestras_lapiz.py   (scripts de hojas)
```

Versiones en `requirements.txt` (Python 3.12.10, Windows 11).

## 2. Cómo reproducir [observado]

```
python -m pip install -r requirements.txt
python -m unittest tests.test_regresion -v      # manifiesto + 3 renders con semilla fija
python tools/auditoria_medicion.py --render     # mediciones de esta auditoría + docs/auditoria/base_16x9.jpg
```

Renders de referencia, generados antes de cambiar el motor:
- `tests/referencias/cerebro_lateral.png`, `cerebro_hilo.png` y `rostro_preocupacion.png`. Los dos cerebros son idénticos píxel a píxel a las hojas del estudio original.
- `docs/auditoria/base_16x9.jpg`: lo máximo que permite la API actual en 1920×1080, un rostro y la metáfora del hilo. El cerebro queda arriba a la izquierda porque `cerebro_hilo(h, seed)` no acepta posición ni escala, y eso ya muestra la principal brecha de composición.

## 3. Mediciones [observado]

| Medición | Resultado | Implicancia |
|---|---|---|
| Crear `Hoja(1920, 1080)` | 5,2 s · 95 MB de lienzo + 63 MB de relieves | El papel es el **84 %** del costo de un cuadro, y es idéntico en todos los cuadros de una animación: se puede guardar en caché. |
| Escena 16:9 completa (rostro + `cerebro_hilo`) | 6,2 s por cuadro | 10 s de animación a 12 fps ≈ 12 min sin caché, ≈ 2 min con caché del papel. |
| Misma semilla, dos corridas | diferencia máxima 0 | Determinista, sirve para tests de regresión. |
| Agregar un trazo **antes** del resto | cambia el 0,5 % de los píxeles lejos de ese trazo | Los trazos sin `seed=` toman su azar de la secuencia de la `Hoja`: agregar o quitar un elemento altera otros. Para animar hace falta una semilla estable por elemento. |
| `guardar()` dos veces la misma `Hoja` | diferencia media 0,6/255 | Con el acabado `"lapiz"`, cada `guardar()` vuelve a esfumar (efecto secundario). Hay que guardar una sola vez o copiar antes. |

## 4. Interfaces actuales por área

| Área | Qué existe [observado] | Qué falta para A+C [observado → propuesta] |
|---|---|---|
| **Personajes** | `rostro_frente(h, cx, cy, s, expresion, pelo, seed, sombra, hombros, sin_craneo)`: solo de frente, cara y hombros. 14 expresiones definidas como datos en `rasgos.EXPR` (cejas, ojos, boca, extras, signo). 4 peinados. `dibujos_salud.perfil()` es una pieza fija, sin parámetros. | No hay cuerpo, poses, 3/4, perfil paramétrico ni turnaround. Las figuras de cuerpo entero del estilo H (`figuras.py`, vectoriales) no se importaron. Las expresiones sí están bien desacopladas: agregar una es agregar una línea de datos. |
| **Cámara / encuadre** | Ninguna abstracción. Todo usa coordenadas absolutas en píxeles. Algunas piezas aceptan posición y escala (`cerebro_lateral(h, ox, oy, k)`, `rostro_frente(cx, cy, s)`); otras no (`cerebro_hilo(h, seed)`; las de `metaforas` crean su propia `Hoja` de tamaño fijo). La luz es un global (`lapiz.LUZ`, arriba a la izquierda). | Falta una transformación de cámara (encuadre, escala, rotación), los tipos de plano, la zona segura para texto y móvil, y la luz por escena. |
| **Objetos / metáforas** | Componibles: `cerebro_lateral`, `cerebro_superior`, `hemisferio`, `metaforas.nube(h, ...)`, `metaforas.hojita(h, ...)`, los garabatos y ovillos de `trazo` (que devuelven puntos). No componibles: `hojas_arroyo()`, `cielo_clima()`, `radio()`, `brujula()`, `cerebro_hilo()`. | Que todas las piezas acepten `h` + transformación. Faltan objetos del repertorio C (puertas, escaleras, espejos, laberintos) y las transformaciones entre objetos (hilo → espiral → camino). Son el núcleo de la Issue #3 y no requieren personajes. |
| **Materiales** | `lapiz.MEDIOS`: `hb`, `blando`, `crayon`, `gris`, `tinta`, `linea`, `gris_ted`, cada uno con radio, diente, suavidad, opacidad, borde, grano y **color RGB**. Papel con tono configurable (`Hoja(tono=...)`) y grano fino/grueso. Acabados `"lapiz"` (esfumado) y `"ted"` (gris liso). | Hoy todos los medios son grises. La mezcla oscurece el papel hacia el color del medio, así que un medio de color funciona sin cambiar el algoritmo, pero un color claro sobre uno oscuro no se ve. Para gouache opaco hace falta otro modo de mezcla. Faltan la paleta de `ART_DIRECTION.md` y la sombra propia por color. |
| **Animación** | Nada. Cada `Hoja` es un cuadro raster: los trazos se mezclan al instante y no hay capas, lista de elementos ni geometría guardada. Sí existe una geometría intermedia en `hibrido` (`[(puntos, ancho)]` → `renderizar`). | Hace falta una **lista de operaciones** (qué se dibujó, con qué parámetros y qué semilla) que se pueda interpolar, guardar en JSON y volver a renderizar. Con papel fijo y semilla por trazo se controla el "hervor" de la línea entre cuadros. |

## 5. Distancia al objetivo A+C (resumen)

- **Lo que ya está cerca:** la calidad del trazo (presión según curvatura, puntas, repasos, grano de papel), la expresión paramétrica, el vocabulario de metáforas de salud mental y el determinismo.
- **Lo que falta:**
  - color y paleta;
  - composición 16:9 con cámara;
  - piezas componibles;
  - cuerpo y poses;
  - geometría editable y exportable (vector);
  - animación.
- **Riesgo de identidad:** hoy el resultado es lápiz en blanco y negro. `CLAUDE.md` dice que el lápiz es "un acabado posible, no la identidad". El color A tiene que sumarse sin perder la mano del trazo.

## 6. Propuesta incremental, ordenada por riesgo e impacto [propuesta]

Todas las extensiones se construyen **alrededor** de `engine/legacy/`, sin editarlo. Cada paso es una PR con tests y un render antes/después.

| # | Paso | Riesgo | Impacto | Cómo se verifica |
|---|---|---|---|---|
| 1 | **Paquete y nombres neutros** (PR 2 del plan): `engine/` importable, alias `"marcador"` para `"ted"`/`gris_ted`, guardar sin efectos secundarios | bajo | medio: habilita todo lo demás | los tests de `tests/referencias/` dan idéntico |
| 2 | **Cámara como envoltura**: una `Hoja` transformada que aplica traslación, escala y rotación a puntos, polígonos y anchos antes de delegar en `lapiz.Hoja`. Así `cerebro_hilo` y las metáforas se pueden ubicar sin tocar su código. Suma tipos de plano y zona segura 16:9 / 9:16 | bajo | alto | `base_16x9.jpg` recompuesto con encuadre; con la transformación identidad, los píxeles dan idéntico |
| 3 | **Caché del papel** por semilla y tamaño | bajo | alto para animación (~5×) | medición del tiempo por cuadro; píxeles idénticos |
| 4 | **Medios de color A+C**: registrar medios nuevos (grafito y crayón de color con la paleta de `ART_DIRECTION.md`, papel `#F7F2E8`) sin editar `MEDIOS` en el archivo original | medio: calibrar la mezcla | alto | hoja comparativa B/N vs color; revisión visual de ChatGPT |
| 5 | **Lista de operaciones**: registrar cada llamada con una semilla derivada del id del elemento; render = volver a ejecutar la lista; exportar a JSON | medio | muy alto: editable, reproducible y base para animar | agregar un elemento no cambia los demás (la medición del §3 baja de 0,5 % a 0 %) |
| 6 | **Animatic del piloto de rumiación**: interpolar la geometría de la lista, con papel fijo y hervor controlado | alto | alto | animatic reproducible con un comando |
| 7 | **Cuerpo y poses**: portar las ideas de `figuras.py` al motor raster o hacer un cuerpo paramétrico nuevo | alto | medio; la Issue #3 pide no depender siempre de personajes | hoja de poses y turnaround |
| 8 | **Exportación vectorial** desde la lista de operaciones (vía `trazo.py`) | medio | medio | SVG editable de un style frame |

Recomiendo hacer 1–3 juntos y después 4–5: con eso se pueden producir los style frames A+C de la Issue #3. Los pasos 6–8 dependen de las decisiones editoriales del piloto.

## 7. Controles visuales disponibles (para la Issue #3)

- **Ya disponibles:** grosor y presión de línea; medio (lápiz duro/blando, crayón, tinta, gris); trazo a mano con huecos y repasos; boceto debajo; rayado (suelto, cruzado, que sigue la forma); sombra gris; peso de línea según la luz; tono de papel; 14 expresiones y 6 signos gráficos; escala de cerebros y rostros.
- **Requieren módulos nuevos:** color y paleta, cámara y planos, luz por escena, objetos del repertorio C (puertas, escaleras, espejos, laberintos), transformaciones entre objetos, cuerpo y poses, texto integrado, animación y salida vertical 9:16.
