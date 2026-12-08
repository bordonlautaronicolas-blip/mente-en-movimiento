# Lenguaje visual de salud mental — Dirección de arte 3.1

**Propuesta de ChatGPT; NO aprobada aún** · 2026-12-08

## 1. Investigación y límites de lo investigado

TED-Ed NO tiene un único estilo gráfico. Su producción reúne artistas diferentes; debemos estudiar procesos (guion → concepto visual → storyboard → diseño de personajes/objetos → pruebas de movimiento → animación). Referencias consultadas:
- Proceso de diseño y animación: https://ed.ted.com/lessons/making-a-ted-ed-lesson-concept-and-design y https://ed.ted.com/lessons/making-a-ted-ed-lesson-animation
- Entrevista de diseño de personajes (Tara Sunil Thomas): https://ed.ted.com/blog/2018/02/28/character-design-101-how-to-infuse-a-drawing-with-personality
- Emociones: https://ed.ted.com/lessons/how-to-manage-your-emotions
- Ataques de pánico: https://ed.ted.com/lessons/what-causes-panic-attacks-and-how-can-you-prevent-them-cindy-j-aaronson
- Procrastinación: https://ed.ted.com/lessons/why-you-procrastinate-even-when-it-feels-bad
- Depresión: https://ed.ted.com/lessons/what-is-depression-helen-m-farrell
Estas referencias documentan temas y metodología; **no se ha realizado todavía un análisis sistemático fotograma a fotograma** de cada video. Los rasgos propuestos abajo son **decisiones originales de nuestro proyecto**, no atribuciones formales a esos autores.

## 2. Universo semántico antes de objetos bonitos

Una ilustración solo entra a la biblioteca si puede responder: (1) ¿qué proceso psíquico permite explicar?, (2) ¿qué cambia narrativamente?, (3) ¿cómo evitar lectura diagnóstica/simplista?, (4) ¿cuáles son las capas editables?

Matriz de dominios:
- **Atención**: lente, foco móvil, periferia, ruido visual que interfiere; animación: foco se estrecha/abre y un elemento emerge sin cambiar su identidad.
- **Pensamiento/rumiación/preocupación**: cinta de trayecto, bucle, radio, eco; animación: vuelta/repetición, cambio de perspectiva; no afirmar que todo pensamiento repetido es patológico.
- **Emociones/regulación**: recipientes, ritmos, temperatura subjetiva, cambios de superficie, respiración; animación: intensidad y fluctuación, no “apagar” emociones.
- **Memoria**: tarjetas superpuestas, ventana parcial, hilos de recuerdo, proyección; animación: reconstrucción, cambio de énfasis, no recuerdos como copias exactas.
- **Evitación/acción**: puerta, obstáculo flexible, desvío, escalones; animación: aproximación/retroceso y alternativas, evitando “superación instantánea”.
- **Relaciones y apoyo**: distancias, dos sillas, espacio compartido, miradas y manos; animación: postura, pausa, reciprocidad.
- **Autoevaluación/autocrítica**: espejo, etiquetas removibles, regla elástica; animación: cambia marco interpretativo, no la identidad del personaje.
- **Estrés/carga**: bolsa contenedora, balanza simbólica, objetos acumulables; animación: distribución del peso y reorganización del entorno, no “más peso = trastorno”.

## 3. Elementos animables de la biblioteca

**Objetos protagonistas (al menos 12 originales, no como íconos decorativos):**
radio/dial; espejo; puerta/umbral; ventana; dos sillas; reloj no literal; recipiente flexible; cinta/hilo; libreta con páginas; lupa; llave/cerradura; mochila/bolsa; sombra; lámpara; escalera corta; laberinto en trazo plano. Cada uno necesita: silueta clara, partes articulables, estado neutro, estado transformado, función narrativa y 1–3 transiciones.

**Vocabulario gestual:**
mano abierta, mano que aprieta, mano que suelta, palma en pecho, dedos entrelazados, brazos cruzados, hombros elevados, hombros relajados, inclinación de cabeza, cambio de apoyo del peso, mirada desviada, mirada de escucha, paso vacilante, paso decidido. Los gestos no equivalen automáticamente a diagnósticos.

**Rostros y expresiones combinables:**
atención, sorpresa, duda, preocupación, alivio, curiosidad, cansancio, frustración, tristeza, alegría suave, serenidad, desconcierto. Cada expresión = vector de **cejas, párpados, dirección ocular, tensión de mejillas, boca, mandíbula, cuello y postura**, no un emoji. No repetir siempre el mismo protagonista; al menos tres siluetas de edades/apariencias diferentes antes de construir casting estable.

**Escenarios funcionales:**
habitación cotidiana simplificada; pasillo/umbral; escritorio; sala de espera abstracta; espacio vacío; plano topográfico; habitación que cambia de escala. Los escenarios se eligen por narración, no por ornamentalidad.

## 4. Sistema de forma y materialidad (hipótesis para validar)

- Lenguaje híbrido A+C: editorial artístico legible, con surrealismo solo cuando el concepto necesita transformarse.
- Figuras basadas en silueta y gesto, no “cabezas bonitas”. Evitar anatomía hiperrealista, estética 3D lujosa y exceso de detalle.
- Objetos tratados como protagonistas, no como relleno.
- Predominio de formas grandes y 1 foco principal; relación de masas y espacio negativo antes de textura.
- Textura leve, consciente de que PNG no equivale a vector editable; mantener geometría SVG como fuente principal.
- Paleta inicial **exploratoria**, no identidad cerrada: papel claro, tinta azul muy oscuro, terracota, petróleo y un acento cálido. Cada pieza no necesita usar todos los tonos.
- Variaciones de acabados A más seco/editorial y C más abstracto/gráfico; nunca mezclar 4 texturas distintas por escena.
- **Evitar** el cliché repetitivo de persona angustiada mirando celular, nubes oscuras, puentes salvadores, lluvia de íconos y espirales omnipresentes.

## 5. Diseño de animación

Cada asset debe admitir:
- states: neutral, activated, tension, release (nombres técnicos, no categorías clínicas);
- vector groups: base, articulación, sombra, señal, máscara, textura;
- transform: posición, escala, rotación, opacidad, pivot y z-index;
- timing: anticipación, acción, pausa de lectura, recuperación; easing configurable;
- export: SVG editable + PNG previo + secuencia de referencia; diferenciar prototipo raster de versión final vectorial.

**Ejemplos de transición con contenido:**
- Rumiación: camino abierto → vuelta → cambio de vista (no desaparición mágica).
- Autocrítica: regla rígida → regla flexible; el objeto evaluado no cambia.
- Regulación emocional: ondas de ritmo abrupto → ritmos variables y más espaciados, sin anular el movimiento.
- Apoyo: manos que no se tocan → cercanía negociada y pausa, sin imposición de abrazo.

## 6. Matriz de storyboard por concepto

**Prueba R — Radio / pensamientos:** 4 planos: plano medio de radio; detalle de dial; ondas que se superponen; plano más amplio que muestra coexistencia de ondas y acción posible.

**Prueba G — Gestos y emociones:** 6 viñetas con un mismo personaje en pose continua: alerta / pausa / escucha / incertidumbre / pedir apoyo / reposo. En cada viñeta cambian 3+ articulaciones/rasgos; no solo boca.

**Prueba O — Objetos / relaciones:** dos sillas; una al principio aislada, la segunda entra lentamente, distancia se modifica; manos y miradas solo si es estrictamente necesario.

**Prueba M — Metáforas abstractas:** cinta que gira y vuelve al punto de inicio; pausa; cámara revela camino alternativo sin convertirlo en una cura ilustrada.

## 7. Quality gates para aprobación

1. ¿Puede identificarse el sujeto visual a 240 px de ancho?
2. ¿Se entiende el cambio de una escena sin palabras impresas?
3. ¿El gesto es legible aun si se oculta el rostro?
4. ¿Cada objeto tiene relación psicológica documentada en el guion?
5. ¿El proceso se representa con matiz y no como etiqueta diagnóstica?
6. ¿La geometría es editable y puede articularse sin cortar la imagen a mano?
7. ¿La escena evita recursos repetitivos y supera la calidad visual de un set de íconos genéricos?
8. ¿El diseñador eligió plano/ángulo/iluminación con función narrativa?
9. ¿Se adapta a 1920x1080 y a 1080x1920 por recomposición, no solo recorte?
10. ¿El usuario aprobó la imagen y el movimiento? Solo entonces asset de biblioteca principal.

## 8. Responsabilidades

**ChatGPT:** diseño y dibujo de assets originales, referencias, personajes, poses, expresiones, metáforas, dirección de arte, composición y revisión visual.

**Claude:** implementación técnica *a partir de assets aprobados*: estructura de capas y pivotes, cámara, render, keyframes, interpolación, pruebas, export, optimización. Claude NO asesora sobre diseño y NO elige iconografía, personajes, escenas, paletas ni estilo.

**Persona responsable:** aprobación de estilo, piezas y merge. Ninguna de las pruebas generadas automáticamente se considera aprobada sin su visto bueno.

**Estado de trabajo:** matriz semántica y brief documentados; hoja exploratoria de expresiones, gestos y objetos generada por ChatGPT como referencia conceptual, NO como asset editable ni aprobado.
