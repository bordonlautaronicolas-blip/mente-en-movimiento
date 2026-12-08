# Creative brief 01 — Primeras tres pruebas visuales

**Dirección:** ChatGPT · revisión final: persona responsable · **Estado:** propuesta artística, NO aprobada · 2026-12-08

## Propósito

Encontrar una identidad original para videos psicoeducativos en redes. TED-Ed es referencia de **proceso de diseño narrativo** y colaboración entre pedagogía/arte/animación; no copiar personajes, láminas ni estéticas particulares de sus videos.

### Criterio de calidad previo a cualquier producción
- En 2 segundos: ¿se identifica el foco?
- Sin narración: ¿se comprende la relación entre elementos?
- La transformación visual, ¿añade una idea o solo decoración?
- ¿Puede reconstruirse con capas editables y movimientos claros?
- ¿Hay claridad y matiz psicológico, sin presentar una metáfora como hecho literal?
- ¿Resiste recorte a móvil vertical, o hay que recomponerlo?

**No utilizar como muestras aprobadas** las imágenes anteriores de persona con celular/nubes/notificaciones ni las escenas de puente, hilo y paisaje recargado. No imponer un personaje recurrente.

## Matriz de dirección visual

| Parámetro | Registro A: editorial | Registro C: surreal |
|---|---|---|
| Función | Explicar y humanizar | Transformar un concepto abstracto |
| Protagonista | objeto/figura con silueta legible | relación imposible pero coherente |
| Entorno | mínimo, funcional, aire visual | vacío, escala y perspectiva al servicio de la metáfora |
| Composición | 1 centro de interés + 1 apoyo | 1 transformación dominante |
| Color | 2 neutros + 1 acento, a validar | cambio de valor/temperatura intencional, a validar |
| Materialidad | tinta editorial, bordes vivos, textura leve | continuidad de superficie/material de una forma a otra |
| Animación | gestos pequeños con pausa | morph, intercambio de escala, transformación espacial |

**El acabado no se decide por una paleta preestablecida.** Primer test en monocromo funcional y una variante con un solo color de acento para comparar, no para fijar marca.

## PRUEBA A — “La radio de la mente”

**Concepto científico/pedagógico:** no todos los pensamientos necesitan orientar la acción. Metáfora de relación con el pensamiento, no de alucinaciones ni de enfermedad.

**Sujeto principal:** una radio analógica original, diseñada como objeto protagonista, sin rostro humano, ojos ni brazos. Evitar estilo cartoon infantil o retro ornamental.

**Composición:** 16:9; plano medio frontal levemente desde arriba; radio ocupa 30–40% del ancho y se ubica a la izquierda del centro; espacio negativo amplio a la derecha para desarrollar ondas.

**Diseño del objeto:** cuerpo trapezoidal simple; dial circular desplazado del eje; rejilla de parlante formada por 5–7 segmentos; antena delgada. Silueta legible a 240px de ancho. Máximo 3 pesos de trazo.

**Secuencia narrativa de 4 planos / 12–15 segundos:**
1. P1 (3s): radio quieta, emite una onda corta. Sonido/voz: “La mente comenta”.
2. P2 (3s): las ondas se transforman en frases gráficas abstractas, se superponen e invaden el espacio, sin texto legible.
3. P3 (3s): una perilla gira; las ondas **no desaparecen**, se reducen y se apartan del centro: cambia la relación con el contenido, no se promete eliminarlo.
4. P4 (3–6s): la radio continúa sonando suavemente mientras una trayectoria libre aparece en primer plano; cierre verbal prudente: “Podemos notar un pensamiento sin seguirlo siempre”.

**Arte requerido:** SVG por capas `radio_body`, `dial`, `knob`, `speaker`, `wave_1..n`, `ground_shadow`. Export de imagen estática y animatic. No añadir manos humanas salvo que se apruebe un plano posterior.

**Riesgo:** evitar prometer control total de los pensamientos o equivaler ruido a patología.

## PRUEBA C — “La vuelta” (rumiación)

**Concepto:** repetición mental de contenido negativo y dificultad de salir del mismo patrón. No todo pensar repetido es rumiación.

**Protagonista:** un camino abstracto que se transforma; **sin humano, sin laberinto de piedra, sin escaleras monumentales** (evitar volver al cliché pictórico anterior).

**Composición:** plano cenital casi gráfico. Fondo neutro amplio; único trazo ancho de camino con 2 o 3 curvas. Un pequeño objeto neutro móvil (punto) recorre el trayecto; no darle ojos.

**Secuencia 4 planos / 12–16s:**
1. P1 (2s): un camino sencillo avanza de izquierda a derecha.
2. P2 (4s): sin corte, la curvatura aumenta y conecta el final con el comienzo.
3. P3 (4s): el punto recorre la vuelta y pasa por la misma marca tres veces; pausa intencional en la tercera.
4. P4 (2–6s): la cámara se eleva; se revela el circuito completo y un espacio exterior todavía no explorado. No mostrar “cura” mágica.

**Elementos:** `path_centerline`, `path_outline`, `marker`, `camera`, `floor`. Ancho y curva editables; trayectoria reutilizable, no raster de una sola pieza.

**Decisión dramática:** el momento de comprensión ocurre con el cambio de encuadre, NO añadiendo múltiples objetos psicológicos.

## PRUEBA A+C — “El peso de lo que no se ve”

**Concepto:** carga subjetiva, agotamiento y contexto; metáfora, no equivalencia diagnóstica.

**Protagonista:** una figura humana adulta estilizada y un único objeto desproporcionado (una bolsa translúcida que aumenta de volumen a partir de obligaciones representadas por formas pequeñas). **No usar la protagonista de las imágenes anteriores**.

**Composición:** plano entero de perfil, figura a la izquierda (25% del cuadro), superficie de apoyo horizontal y volumen de la bolsa a la derecha; sin escenario ornamental.

**Animatic 4 planos / 15s:**
1. Persona camina de perfil con postura neutral.
2. La bolsa se llena gradualmente de formas pequeñas, sin mensajes ni iconos genéricos.
3. El paso se acorta y los hombros cambian de posición; primer plano breve de mano tensada sujetando el objeto.
4. Plano general muestra un banco cercano y una segunda figura abstracta sentada: posibilidad de detenerse o pedir apoyo, sin imponer un final único.

**Parámetros expresivos requeridos:** centro de gravedad, ángulo de cuello, hombros, posición de mano, paso; los rasgos faciales son secundarios.

**Elementos:** `character_body`, `head`, `arm_L/R`, `hand_L/R`, `leg_L/R`, `bag`, `contents`, `ground`, `bench`. No permitir que Claude invente anatomía de estilo final: el motor puede usar placeholders hasta que se apruebe la hoja de personaje.

## Orden de exploración y validación

1. Producir una lámina con **tres composiciones en blanco y negro**, una por prueba, sin detalles de materialidad. Validar foco y silueta.
2. Desarrollar solo **una** de esas escenas a color/texture tras feedback.
3. Evaluar fotogramas inicial, cambio central y final; storyboard antes de multiplicar assets.
4. Recién entonces construir biblioteca del objeto/figura y motion.

**Criterios de aceptación inicial:** el usuario elige cuál composición funciona. Ningún SVG técnico o render automático cuenta como dirección visual aprobada sin esa decisión.

## Responsabilidades

- ChatGPT: referencias, bocetos visuales, composición, arte, expresividad, guion visual, dirección final de metáforas.
- Claude: motor neutro, import/export SVG, cámara, capas, timeline, determinismo, tests y performance. NO consultar ni decidir estética.
- Persona responsable: aprobación creativa y merge.

**Implementación pedida a Claude:** preparar infraestructura general de los Issues #9–11; no renderizar ni expandir las escenas de este brief como diseños nuevos hasta contar con assets definitivos.
