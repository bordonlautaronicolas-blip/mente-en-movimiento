# Registro de decisiones

## 2026-12-08 — Inicialización de colaboración
- El repositorio compartido será la fuente de verdad para ChatGPT y Claude Desktop.
- Dirección A + C; assets editables; 16:9.
- No reemplazar el motor anterior antes de analizarlo.
- Las mejoras se proponen en PR para revisión.
- Siguiente decisión pendiente: tecnología y dependencias reales tras importar el proyecto existente.

## 2026-12-08 — Importación del motor de lápiz (PR 1)
- Se importa solo la generación raster (`lapiz` y sus dependencias) a `engine/legacy/`, sin modificar ningún archivo; un manifiesto SHA-256 lo verifica.
- Stack: Python 3.12 con numpy, scipy, Pillow y shapely (`hibrido` suma scikit-image, opencv y svgelements). Versiones fijadas en `requirements.txt`.
- Quedan fuera del repo: capturas y paletas de videos de terceros, imágenes de referencia de terceros, herramientas de captura y las familias SVG A–F que imitan estilos concretos.
- La regresión se controla con PNG de referencia y semilla fija (`tests/test_regresion.py`).
- Plan siguiente: PR 2 reorganiza el código en paquete sin cambiar píxeles; PR 3 agrega medios de color A+C.
