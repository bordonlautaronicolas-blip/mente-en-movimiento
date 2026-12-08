# Propuesta: integrar el motor de ilustración existente

Estado: **PR 1 implementada** en la rama `feature/integracion-motor`: generación 3 importada sin cambios, sin las familias SVG y con PNG de referencia para los tests. Las PRs 2–5 siguen siendo una propuesta.

## 1. Qué hay hoy (evidencia observada)

El motor vive fuera de Git, en una carpeta local `ted-style/` (unos 70 módulos Python y unos 300 MB de capturas y renders). Tiene tres generaciones, cada una con su propio flujo:

| Generación | Módulos | Salida | Dependencias |
|---|---|---|---|
| **1. Vector SVG** (3/12) | `tedlib` (Scene, PAL), `body`, `heads`, `heads2`, `objects`, `furniture2`, `crayon`, `riso`, `paper`, `geom`, `figures`, `repertorio`, `scene_*.py` | `out_*.svg` → PNG con Playwright (`render.ps1`, `render_rep.py`) | Python estándar + Playwright |
| **2. Trazo vectorial, estilo H** (4/12) | `trazo` (16 lapiceras, garabatos, rayado), `figuras` (siluetas con shapely), `linea`, `minimal` (familia G), `escena_h_desenredar` | SVG con filtros → PNG | shapely, Playwright |
| **3. Lápiz raster** (8/12, dirección principal) | `lapiz.Hoja` (papel como relieve, depósito de grafito/cera), `dibujos_salud`, `serie_salud` (cerebros, rostros), `rasgos` (14 expresiones, 6 signos), `metaforas`, `hibrido` (dibujo humano → lápiz) | PNG directo | numpy, scipy, Pillow, shapely; `hibrido` suma scikit-image, opencv, svgelements |
| Validación | `analiza_trazo`, `banco_pruebas`, `banco_gestos`, `antes_despues` | métricas + hojas comparativas | opencv, scikit-image |
| Captura de referencias | `grab`, `shoot`, `framesink`, `palettes` | fotogramas y paletas de videos de terceros | Playwright, opencv |

Grafo de dependencias de la generación 3 (la que se quiere conservar):

```
lapiz  ← dibujos_salud ← serie_salud ← metaforas
  ↑            ↑   ↖ rasgos ↗   ↑
trazo ─────────┴────────────────┘      hibrido → lapiz
```

En las pruebas no aparecieron dependencias faltantes: Python 3.12 tiene instalados numpy, scipy, Pillow, shapely, scikit-image, opencv y Playwright.

### Puntos frágiles
- Todo es un espacio de nombres plano (`import lapiz`), y los scripts también funcionan como bibliotecas: `rasgos` y `serie_salud` importan `ovalo` y `lineas_de_flujo` desde `dibujos_salud`, que también es un script con `main()`.
- Las rutas de salida están fijas (`OUT = .../estudio_lapiz`) y el acabado es un global (`lapiz.ACABADO`).
- No hay tests, ni `requirements.txt`, ni versionado. A favor: todo usa `seed`, así que los renders son reproducibles y pueden servir como referencia de regresión.
- Hay nombres y comentarios que remiten a TED-Ed: el acabado `"ted"`, el medio `gris_ted` y las mediciones contra "v22".

## 2. Qué encaja con los modelos A y C
- **A (editorial):** `lapiz.Hoja` mezcla de forma multiplicativa y cada medio tiene su `color`. Agregar medios de color (grafito, crayón y gouache seco con la paleta de `ART_DIRECTION.md`) y el tono de papel `#F7F2E8` es una extensión natural, no una reescritura.
- **C (surreal psicológico):** `cerebro_hilo` (un pliegue que sale como hilo, se enreda y termina recto), `metaforas` (radio, brújula, clima) y los garabatos/ovillos de `trazo` ya son el vocabulario del piloto de rumiación.
- **Expresión:** `rasgos` ya separa cejas, ojos, boca y signos por parámetros, tal como pide la dirección de arte.
- **Formato:** `Hoja(1920, 1080)` ya funciona. Faltan helpers de encuadre (tipos de plano, zona segura para texto).
- **Riesgo:** la generación 3 es raster, y el repo pide assets editables. Propuesta a mediano plazo: separar la **geometría** (polilíneas/shapely, editable y animable) del **render** (`lapiz` raster o `trazo` SVG).

## 3. Qué NO entra al repo (es público)
- `frames/` y las hojas de contacto: capturas de videos de TED-Ed. `palettes.json` sale de esas capturas.
- `refs/`: imágenes de terceros (NYT y otras). `estudio_lapiz/externo/`: material de origen externo.
- `grab.py`, `shoot.py`, `framesink.py`, `palettes.py`: herramientas de captura de terceros.
- La familia A "Mind Matters" y las otras familias SVG que imitan estilos concretos (A–F), hasta decidir qué partes son genéricas. `ART_DIRECTION.md` prohíbe replicar diseños de TED-Ed.
- Renders pesados: solo entran unas pocas imágenes de referencia livianas, en `assets/referencia/`.

## 4. Plan en PRs chicas

**PR 1 · `feature/integracion-motor` — importar sin cambiar el comportamiento**
- Copiar byte a byte a `engine/legacy/` la generación 3 y lo que necesita: `lapiz`, `trazo`, `dibujos_salud`, `serie_salud`, `rasgos`, `metaforas`, `hibrido`, más los scripts de hojas (`hoja_expresiones`, `acabados`, `muestras_lapiz`). Opcional: `figuras` y `escena_h_desenredar`.
- `engine/legacy/MANIFEST.sha256` con el hash de cada original, para probar que no se tocaron.
- `requirements.txt` con versiones fijas.
- `tests/test_regresion.py`: se renderizan con semilla fija cerebro, rostro y metáfora, y se comparan con PNG de referencia (diferencia ≤ 1 nivel por píxel).
- `docs/MOTOR.md`: entradas, salidas, parámetros y cómo regenerar.
- Única edición permitida: que la carpeta de salida se pueda configurar por variable de entorno (por defecto `out/`, que va en `.gitignore`).

**PR 2 · `refactor/paquete-engine` — ordenar sin cambiar píxeles**
- Paquete `engine/` con `papel_medios` (Hoja), `geometria` (`ovalo`, `lineas_de_flujo`, `remuestrear`), `rostro`, `cerebro`, `metaforas` e `hibrido`. Los scripts pasan a `scripts/`.
- Renombrar el acabado `"ted"` → `"marcador"` y `gris_ted` → `gris_marcador`, con alias que avisan del cambio.
- Los tests de la PR 1 tienen que dar idéntico.

**PR 3 · `design/medios-color-AC` — extender hacia A + C**
- Medios con color de la paleta (tinta `#24243A`, papel `#F7F2E8`, etc.), con una luz por escena y sombra propia por color.
- `encuadre.py`: lienzo 16:9, tipos de plano y zona segura.
- Hojas comparativas: B/N actual vs. color A.

**PR 4 · `design/piloto-rumiacion` — escena piloto**
- Storyboard (5 planos según `ART_DIRECTION.md`), style frames 1920×1080 y fuentes editables (geometría en JSON/SVG).

**PR 5 · animatic** (a decidir): interpolar geometría con semilla estable por trazo, para que el grano no "hierva" entre cuadros.

## 5. Decisiones que necesito
1. ¿La PR 1 incluye solo la generación 3 (lápiz) o también `figuras`/estilo H?
2. ¿Las familias SVG A–F quedan fuera del repo (recomendado) o se importan como referencia privada?
3. ¿Se suben PNG de referencia para los tests (unos 3 MB) o se usan hashes?
4. Identidad de Git y autenticación para hacer push y abrir la PR (no se cargan credenciales desde el asistente).
