# Dirección creativa y responsabilidades — Mente en Movimiento

Estado: propuesta para aprobación de la persona responsable · 2026-12-08

## Mandato de dirección

**La dirección creativa del proyecto corresponde a ChatGPT, bajo aprobación editorial final de la persona responsable.** Claude implementa y revisa viabilidad técnica, **no asesora sobre diseño, no elige estilos y no aprueba arte**.

En particular, Claude no debe:
- proponer estilos gráficos, paletas, modelos de personajes, metáforas, encuadres o expresiones como decisiones creativas;
- sustituir referencias visuales por dibujos inventados o genéricos del motor;
- tratar las salidas de las generaciones anteriores como identidad gráfica aprobada;
- avanzar con un cambio de estética por conveniencia técnica;
- interpretar un boceto técnico o un PNG de prueba como arte final.

Claude **sí** debe:
- preservar el código y los originales; mejorar tests, rendimiento y exportación;
- desarrollar sistemas técnicos neutros (cámara, capas, transformaciones, formatos, interpolación, renderizado, presets);
- reproducir **especificaciones visuales entregadas y aprobadas** sin reinterpretar su contenido;
- informar imposibilidades técnicas con evidencia y alternativas de implementación, sin convertir esas alternativas en propuestas estéticas;
- solicitar una especificación o aprobación cuando un elemento creativo no esté resuelto.

**Autoridad:** la persona responsable puede modificar prioridades y aprobar/rechazar diseños. ChatGPT propone y dirige el diseño; Claude ejecuta. Si hay ambigüedad de diseño, no completarla por intuición: marcar `REQUIERE DIRECCIÓN DE ARTE`.

## Objetivo del universo

Crear piezas psicoeducativas para redes sociales, con investigación conceptual rigurosa y diseño original inspirado en principios de animación editorial educativa (incluido TED-Ed como referente de narrativa, **no como estilo único para copiar**).

**Modelo A: editorial artística** = composición, proporción, textura controlada, expresividad y claridad.
**Modelo C: surrealismo psicológico** = objetos transformables, espacios conceptuales, relaciones metafóricas y narración sin dependencia de personajes.

Los dos modelos son **herramientas complementarias, no presets fijos ni un mandato de llenar cada plano de elementos**.

## Corrección de rumbo: lo que NO se aprobó

La serie reciente de imágenes con figura sentada mirando un celular, banda espiral, iconos de notificaciones, paisajes, puentes, luz dorada y múltiples elementos **no constituye referencia aprobada**. Tampoco se aprobaron como identidad final las hojas en lápiz, los renders automáticos ni la paleta histórica como obligación.

Los problemas detectados fueron:
- narración repetitiva con el mismo tipo de protagonista;
- imágenes recargadas y simbolismo decorativo;
- poca autonomía de los objetos;
- dificultad para reconstruir cada cuadro en capas editables;
- composición más cercana a una ilustración terminada que a un sistema de animación.

## Principios visuales obligatorios para los próximos prototipos

1. **Una idea por escena**: un objeto o relación central, no varios símbolos compitiendo.
2. **Composición primero**: plano, cámara, escala, posición, foco y espacio negativo definidos antes de texturas.
3. **Multiplicidad de protagonistas**: objeto cotidiano, forma abstracta, escenario imaginario, personaje humano o interacción entre ellos.
4. **Metáfora transformable**: mostrar inicio → cambio → resultado; la animación aporta significado.
5. **Lectura móvil**: reconocimiento rápido sin necesidad de audio; subtítulos y áreas seguras previstas.
6. **Gramática cinematográfica**: variar general/medio/detalle, perspectiva y ritmo cuando esté motivado.
7. **Expresión corporal contextual** si aparecen humanos: silueta, pose, mirada, manos, peso y cara coherentes.
8. **Control de ornamentación**: todo recurso debe tener función explicativa, dramática o espacial.
9. **Originalidad**: no replicar secuencias, personajes ni fotogramas distintivos de terceros.
10. **Rigor clínico**: distinguir metáfora pedagógica de descripción literal del proceso psicológico.

## Tres pruebas artísticas que definirá ChatGPT

**Prueba 1 — Objeto protagonista (sin humanos):** La radio de la mente. Una radio cambia su emisión de afirmación categórica a ruido; el foco está en la relación con el contenido mental. Evitar implicar que escuchar pensamientos equivale a oírlos como voces.

**Prueba 2 — Metáfora espacial (sin humanos):** Un camino que se convierte en bucle, para explicar repetición de pensamiento, sin equiparar cualquier reflexión con rumiación.

**Prueba 3 — Personaje + objeto:** Una interacción cotidiana donde una figura se relaciona con un objeto-metáfora; la emoción se expresa también en postura, manos y distancia.

Se harán **bocetos/frames separados y revisables**. No convertirlos en biblioteca ni motor visual hasta aprobación.

## Interfaz requerida a Claude para estas pruebas

- Escena editable con objetos y capas independientes.
- Cada entidad con id, tipo, posición, escala, rotación, z-index y parámetros de material.
- Cámara 16:9 y previsualización de recorte 9:16.
- Exportación de un render preliminar y un archivo estructurado (SVG o geometría serializada).
- Animación por parámetros (posición, escala, opacidad y morph cuando la geometría lo permita).
- Tests de no regresión sobre `engine/legacy/`.

**No elegir por su cuenta tipografías, colores, ilustraciones, expresiones ni metáforas.** Si la API necesita un parámetro no definido, usar un placeholder claramente rotulado como técnico.

## Flujo de aprobación

1. ChatGPT produce y documenta una propuesta visual específica.
2. La persona responsable aprueba o solicita cambios.
3. Claude recibe recursos aprobados y especificaciones inmutables de intención visual.
4. Claude implementa y entrega pruebas reproducibles sin reimaginar el diseño.
5. ChatGPT verifica fidelidad visual; la persona responsable aprueba integración.

## Estado de las PR técnicas existentes

PR #5: conservar importación del legado y pruebas; *no implica aprobación estética*.
PR #6: aprovechar diagnóstico y herramientas de cámara/caché; cualquier consejo artístico contenido en su plan requiere revisión de ChatGPT.
PR #1: protocolo de coordinación; complementar con este reparto explícito de autoridad.

No hacer merges sin aprobación de la persona responsable.
