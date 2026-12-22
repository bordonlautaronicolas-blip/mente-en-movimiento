# Instrucciones compartidas para asistentes

Este archivo define las reglas comunes para ChatGPT, Claude Desktop y cualquier agente que trabaje en el repositorio.

## Contexto

Proyecto: Mente en Movimiento. Videos educativos horizontales (1920×1080, 16:9) para público general sobre salud mental. Inspiración metodológica: divulgación animada basada en metáforas y dirección de arte; **no copiar el estilo específico de un artista, fotogramas ni diseños de TED-Ed**.

## Prioridades

1. Fidelidad científica y claridad pedagógica.
2. Excelencia artística de los modelos A (editorial) y C (surreal psicológico).
3. Lenguaje visual coherente entre escenas: personajes, proporciones, perspectiva, luz, textura y paleta.
4. Activos editables, parametrizables y animables.
5. Código testeable, documentado y reproducible.

## Antes de cambiar código

- Revisar archivos existentes, dependencias, renderizados de prueba y tests.
- No sustituir un módulo funcional sin primero ejecutar pruebas y conservar una referencia.
- Proponer cambios pequeños mediante ramas/PR y describir qué cambia y cómo evaluarlo.
- Registrar decisiones arquitectónicas en `docs/DECISIONS.md`.
- Distinguir evidencia observada de propuestas artísticas e hipótesis.

## Reglas visuales

- Cada escena tiene una idea dominante y una metáfora legible.
- Los encuadres (general, entero, medio, primer plano, detalle, cenital) tienen intención narrativa.
- Expresión = cara + postura + acción + contexto; evitar expresiones genéricas intercambiables.
- Color, iluminación, textura, escala y perspectiva deben mantener continuidad.
- Probar legibilidad a tamaño de celular; respetar espacio seguro para textos.
- No confundir una emoción expresada con un diagnóstico clínico.

## Cuando dos reglas chocan

Orden de prioridad:

1. Seguridad y rigor: cuidado clínico, privacidad, originalidad y aprobación de la persona responsable.
2. Lo último que pidió la persona responsable.
3. Calidad del resultado final: formas, líneas, movimiento y expresión.
4. Fidelidad a las láminas y notas anteriores.

Criterios concretos:

- **Láminas:** conservar idea, pose, composición y silueta reconocible. Lo que la lámina no define bien (manos, pelo, caras, líneas cortadas) se redibuja limpio; no se calca el defecto.
- **Acabado:** grafito en blanco y negro (línea, rayado y masas) en todas las piezas y videos, salvo pedido expreso. El color es secundario.
- **Defectos de dibujo o movimiento** (manchas, líneas cortadas, restos, subtítulos tapados, movimiento rígido): los corrige quien los encuentra, sin esperar aprobación, y lo informa.
- **Decisiones creativas** (elenco, metáforas, cambios de estilo): las propone cualquiera de los dos agentes, las dirige ChatGPT y las aprueba la persona responsable.
- **Detalles:** primero lo general, pero nada que se vea mal al tamaño final sale en una entrega.
- **Versiones:** los originales y lo aprobado no se tocan. Los borradores propios se corrigen sobre el mismo archivo; el historial lo guarda Git.

## Salud mental

- Redactar sin prometer curas ni patologizar emociones cotidianas.
- Distinguir hechos científicos, metáforas y simplificaciones narrativas.
- Documentar fuentes de cada afirmación clínica relevante.
- En contenido sensible, priorizar respeto, contexto y acceso a ayuda adecuada.

## Entregables por cambio visual

- Objetivo psicológico.
- Referencias conceptuales y decisiones originales.
- Storyboard o descripción de planos.
- Assets fuente editables.
- Render de muestra y explicación de controles.
- Limitaciones conocidas y forma de verificarlo.

## Coordinación

`main` es la base estable. Trabajar preferentemente en ramas `feature/...`, `design/...` o `fix/...` y solicitar revisión vía PR. No asumir que los archivos de otro asistente están sincronizados hasta que se hayan subido al repositorio.
