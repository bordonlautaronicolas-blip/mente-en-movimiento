# Mente en Movimiento

Universo visual original de divulgación sobre psicología y salud mental, diseñado para ilustraciones y videos animados horizontales 16:9.

## Objetivo

Construir un motor modular de ilustración, puesta en escena y animación con rigor conceptual, identidad editorial y posibilidades surrealistas. **No es una réplica de TED-Ed**: se estudian principios de narrativa audiovisual sin copiar recursos protegidos o identidades ajenas.

## Dirección artística

- **Modelo A: Editorial artística.** Figuras expresivas, jerarquía, color, materialidad y composición.
- **Modelo C: Surrealismo psicológico.** Metáforas, espacios mentales, objetos que se transforman y continuidad visual.
- El sistema geométrico modular es una herramienta de construcción, no una estética que deba imponerse al resultado.
- Público general. Lenguaje accesible, no estigmatizante y científicamente cuidadoso.

## Flujo de producción

Investigación psicológica → guion → metáfora → storyboard → style frames → animatic → animación → revisión de contenido y calidad.

## Colaboración ChatGPT + Claude Desktop

- Ambos trabajan sobre este repositorio con Git; no comparten una conversación en tiempo real.
- Leer `AGENTS.md`, `CLAUDE.md` y `docs/ART_DIRECTION.md` antes de proponer cambios.
- Crear ramas por tarea y abrir pull requests para revisión; no sobrescribir trabajo ajeno.
- Si el motor existente está en otra carpeta, incorporarlo preservando su historial y sus interfaces antes de refactorizar.
- No subir contraseñas, tokens, archivos locales privados ni datos personales sensibles.

## Estado

Repositorio inicial. Aún **no contiene el motor Python existente**, ni la biblioteca SVG de versiones anteriores. La arquitectura de `engine/` es provisional hasta revisar ese código.

## Primer objetivo

Importar el código existente y generar una escena piloto 1920×1080 sobre rumiación, con storyboard, assets editables y animatic reproducible.
