# Protocolo de producción audiovisual narrativa — V1

**Proyecto:** Mente en Movimiento · **Estado:** propuesta de proceso para aprobación humana · **Fecha:** 2026-12-08
**Regla fundamental:** el arte **aprobado** controla la tecnología. Un inventario de recursos, un YAML, una vectorización automática y un video renderizado NO equivalen a un personaje animable ni a una pieza de calidad.

## 1. Fallas que corregimos

- Videos que presentaban figuras/objetos aislados sin acciones, contexto ni continuidad narrativa.
- Sustitución de dibujos originales por geometría técnica o nuevas reinterpretaciones generadas.
- Movimientos mecánicos (pan/zoom/opacidad) sin actuación de ojos, manos, postura y relaciones.
- Creación de MP4 antes de aprobar guion, escenas, dibujos clave y animatic con audio.
- Composiciones con demasiados símbolos del inventario en vez de los necesarios.
- Vectorización automática de la silueta completa sin capas articulables ni curvas limpias.

## 2. Arte disponible y límites

- **Inventario atómico V4:** 347 registros, de distintas clases (no 347 assets validados/animables).
- **YAML V5:** personajes, 70 metáforas, 28 expresiones y reglas de estilo; especificación, NO assets terminados.
- **Biblioteca actual:** láminas modulares de rostros, peinados, expresiones, cuerpos y objetos; perro gigante; tableros narrativos.
- **Prohibido:** inventar personajes, peinados, objetos, ropa, fondos y metáforas ajenos a la biblioteca sin autorización explícita.
- **Pendiente:** colores de marca: el manual existente es de Kirón y solo se aplica a Mente en Movimiento si la persona responsable lo ratifica; evitar mezclar identidades por inferencia.
- **Si un guion exige algo ausente:** marcar `ASSET_NO_DISPONIBLE`; no improvisar sustitutos.

## 3. Flujo de producción con gates

### G0 — Sinopsis y objetivo psicológico
Entregar: concepto central en una oración; fuente científica; audiencia; idea errónea a evitar; duración objetivo.
Aprobación: relevancia y precisión clínica.

### G1 — Guion de locución
Entregar: locución final con tiempos realistas, pausas, ritmo, acciones narrativas, comentario de rigor.
Aprobación: guion comprensible sin etiquetas diagnósticas indebidas ni soluciones mágicas.

### G2 — Guion técnico plano por plano
Para cada plano: tiempo inicio/fin; locución sincronizada; acción visible; actuación del personaje; contexto; escala/ángulo/cámara; recurso(s) del inventario por ID y **ruta exacta**; transformación; sonido; subtítulos; restricciones 9:16/16:9; fuente psicológica.
Aprobación: cada segundo tiene función narrativa; ninguna escena depende de recursos no disponibles.

### G3 — Storyboard ilustrado
Entregar: fotogramas clave con **la misma identidad de personaje**, aspecto reconocido, trazo orgánico y sombreado; sin reilustrar personajes arbitrariamente.
Aprobación: la secuencia funciona sin audio y conserva proporciones, ropa, escala y espacio.

### G4 — Animatic con locución temporal
Entregar: storyboard montado con voz provisional, duración real y pausas; transición planificada, aún sin movimiento final.
Aprobación: claridad y ritmo; si falla, corregir el montaje ANTES de riggear/animar.

### G5 — Preparación de assets de producción
Entregar: asset master limpio por personaje/objeto, SVG separado en capas semánticas o fuente editable; pivotes, posiciones, nombres, máscaras de sombreado, estados de expresión y pruebas de integridad.
Aprobación: dibujos iguales al referente aprobado; nunca presentar autotrace como rig final.

### G6 — Prueba de actuación y movimiento
Entregar: **escena piloto 6–10 s** con 2–3 planos conectados; al menos una actuación corporal, una transición de metáfora justificada y un cambio de encuadre o mirada.
Aprobación: calidad estética, continuidad y timing; detener producción si no cumple.

### G7 — Animación final
Entregar: todos los planos basados en la escena piloto aprobada; compositing 2.5D, parallax leve, hatching asociado a formas en movimiento, easing/holds y timing de actuación.
Aprobación: revisión plano a plano con comparación lado-a-lado al storyboard.

### G8 — Audio, subtítulos y distribución
Entregar: master 9:16 y adaptable 16:9, subtítulos, voz final, edición, mezcla, archivos fuente y crédito; sin usar música comercial sin licencia.
Aprobación final de la persona responsable antes de publicar.

**No producir G7/G8 antes de aprobar G3/G4/G6.**

## 4. Esquema técnico mínimo por plano

```yaml
shot_id: MM_RUM_01
time_in_s: 0.0
time_out_s: 4.0
objective: "Un pensamiento vuelve durante una actividad concreta"
voiceover: "..."
scene: "Solo escenarios aprobados por el inventario"
character_assets: ["ID_EXACTO_DEL_INVENTARIO"]
object_assets: ["ID_EXACTO_DEL_INVENTARIO"]
source_paths: ["ruta/real/al/archivo.webp"]
character_action: "cambios precisos de mirada/postura/gesto"
visual_transformation: "repetición o morph si está motivado por la narración"
camera: {framing: medium, movement: hold}
animation_layers: ["character_head", "eyes", "brows", "mouth", "body", "arms", "shadow"]
audio: {narration: "...", effects: []}
approval: {storyboard: pending, animatic: pending, rig: pending, motion: pending}
```

**IDs son referencias de ejemplo**, no autorizan crear assets; reemplazarlos por IDs existentes y comprobar rutas antes de producir.

## 5. Arquitectura técnica recomendada (sin delegar dirección artística)

**Arte master:** SVGs limpios en capas, archivos originales sin modificar, hoja/model sheet por personaje; cada objeto tiene variantes de apariencia y sombra.

**Animación de actuación:** software con rig/transformación de formas e interpolación (p. ej., Rive para rigs vectoriales; Blender Grease Pencil para trazos expresivos y redibujo por keyframe). Elegir por **prueba de calidad visual con nuestros assets**, no por popularidad ni por prometer automatización total.

**Python:** indexación de biblioteca, validación de IDs/rutas, creación de hojas de control, pipeline reproducible de exportación, compositing/sincronización/QA. No usar primitivas Python como sustituto de la actuación ni del dibujo aprobado.

**Composición:** capas separadas por primer plano/personaje/fondo; evitar escalado ciego de recortes de los boards; grano/sombras coherentes al moverse con su figura.

## 6. Regla de identidad y trazabilidad

Cada shot usa solo assets con `asset_id`, `source_sheet`, `crop_bbox`, `approved_visual`, `vector_status`, `rig_status`, `version`. Variantes alternativas de una misma metáfora se conservan pero se señala explícitamente la canónica elegida para el episodio.

**Estados distintos:** `catalogado` / `fuente_raster` / `autotrace_no_limpio` / `vector_limpio` / `rig_listo` / `aprobado_para_animar`. Ninguno se promueve automáticamente.

## 7. Criterios de aceptación verificables

- 100% de recursos visuales con **ID y origen real comprobado**.
- 0 sustituciones inventadas y 0 reilustraciones automáticas sin autorización.
- El **mismo personaje** mantiene peinado, silueta, proporciones, grosor de línea y volumen entre planos.
- Al menos un gesto expresivo/actuación de personaje por escena narrativa que lo demande.
- Ningún recurso se mueve por obligación: un hold o mirada puede resolver un plano.
- La metáfora nace de una acción y evoluciona; no se presenta como un ícono decorativo.
- Comprensible sin locución en revisión de storyboard (lo visual comunica acción/relación; la voz añade profundidad).
- Pausas y ritmos derivados de locución temporizada; no comprimir sin revisar claridad.
- Contraste, textos y subtítulos legibles en móvil; paleta oficial condicionada a aprobación.
- Revisión clínica del guion, sin tratar metáforas como síntomas diagnósticos universales.

## 8. Propuesta inmediata — prueba de continuidad, no otro reel completo

Duración: **8–10 segundos**; tema: rumiación; solo personajes y elementos ya existentes en biblioteca (p. ej., `preocupacion`, `bucle`, `ovillo`, `retraido`), a elegir por dirección artística y aprobación humana.

Tres planos relacionados: un personaje en una acción observable, pensamiento que regresa con forma aprobada, cambio pequeño de actuación. **No introducir nombres, biografías, oficinas nuevas, objetos abstractos nuevos ni nuevos escenarios**. La prueba debe demostrar actuación, continuidad y calidad de línea; si falla, no se exporta un video de 60 segundos.

## 9. Responsabilidades

**Persona responsable:** aprueba arte, guion, color aplicado, animatic, prueba de animación y publicación/merge.

**ChatGPT:** dirección creativa exclusiva, investigación de contenidos, casting de assets existentes, guion técnico, composición, storyboard y QA visual/clínica.

**Claude Desktop:** ingeniería de herramientas, SVG limpio por capas a partir de arte aprobado, rigging, timeline, exportación, tests de rendimiento y validación de rutas; ninguna decisión de estilo/personajes/objetos por iniciativa propia.

## Referencias útiles para justificar el flujo

- TED-Ed, Making a TED-Ed Lesson — Creative process: https://ed.ted.com/lessons/making-a-ted-ed-lesson-creative-process
- TED-Ed, Making a TED-Ed Lesson — Synesthesia and playing cards (storyboard/animatic): https://ed.ted.com/lessons/making-a-ted-ed-lesson-synesthesia-and-playing-cards
- TED-Ed, Character design 101: https://ed.ted.com/blog/2018/02/28/character-design-101-how-to-infuse-a-drawing-with-personality
- Blender Grease Pencil animation: https://docs.blender.org/manual/en/latest/grease_pencil/animation/introduction.html
- Rive, preparing illustrations for animation: https://www.rive.app/blog/prepping-illustrations-before-animating-in-rive

**Aprobación pendiente; este documento no es autorización para ejecutar arte nuevo ni fusionar PR.**
