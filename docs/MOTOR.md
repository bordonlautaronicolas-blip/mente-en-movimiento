# Motor de lápiz (`engine/legacy/`)

Copia **byte a byte** de la generación raster del motor anterior (proyecto local `ted-style/`, 8/12/2026). Esta PR no modifica nada del código. `engine/legacy/MANIFEST.sha256` guarda el hash de cada original, y un test verifica que siguen intactos. La reorganización del código va en la PR 2 (ver `docs/PROPUESTA_INTEGRACION_MOTOR.md`).

## Módulos

| Módulo | Qué hace | Entrada → salida |
|---|---|---|
| `lapiz.py` | `Hoja(W, H, ss=2, seed, tono, acabado)`: papel con relieve (fino y grueso) donde el grafito o la cera se depositan según la presión menos el grano. Medios: `hb`, `blando`, `crayon`, `gris`, `tinta`, `linea`. Métodos: `trazo`, `linea_mano`, `sombreado`, `rayado`, `rayado_forma`, `sombra_gris`, `esfumar`, `guardar` | polilíneas en px → PNG RGB |
| `trazo.py` | Lapiceras vectoriales y gestos (garabatos, ovillo, rayado) que devuelven SVG. Acá se usa sobre todo por sus generadores de puntos | puntos → SVG/puntos |
| `dibujos_salud.py` | Primeras piezas (cerebro, perfil, garabato, ojos cerrados) y utilidades `ovalo` y `lineas_de_flujo` | script + biblioteca |
| `serie_salud.py` | `cerebro_lateral`, `cerebro_superior`, `hemisferio`, `cerebro_hilo` (metáfora del pliegue que se vuelve hilo), `rostro_frente(expresion, pelo)`, `rostro_con_cerebro` y `hoja` (arma una hoja de contacto) | dibuja sobre una `Hoja` |
| `rasgos.py` | 14 expresiones por parámetros (`EXPR`) y 6 signos gráficos (`SIGNOS`) | dibuja sobre una `Hoja` |
| `metaforas.py` | Hojas en el arroyo, cielo y clima, radio de la mente, brújula | `Hoja` |
| `hibrido.py` | Pasa a lápiz un dibujo hecho por una persona (PNG o SVG): esqueleto → trazos → `lapiz` | imagen → PNG |
| `hoja_expresiones.py`, `acabados.py`, `muestras_lapiz.py` | Scripts que arman hojas comparativas | PNG |

Dependencias internas: `lapiz` ← `dibujos_salud` ← `serie_salud` ← `metaforas`; `rasgos` usa `dibujos_salud.ovalo`; `trazo` lo usan `dibujos_salud`, `serie_salud`, `metaforas` y `muestras_lapiz`; `hibrido` solo usa `lapiz`.

## Instalar y ejecutar

```powershell
python -m pip install -r requirements.txt
cd engine\legacy
python serie_salud.py        # → engine\legacy\estudio_lapiz\hoja_cerebros.png, hoja_rostros.png
python metaforas.py          # → estudio_lapiz\hoja_metaforas.png
python hoja_expresiones.py   # → estudio_lapiz\hoja_expresiones.png (usa la fuente arialbd.ttf de Windows)
python hibrido.py dibujo.png salida.png --acabado lapiz
```

Los scripts escriben en `engine/legacy/estudio_lapiz/` (está en `.gitignore`). Se ejecutan desde esa carpeta porque los módulos se importan por nombre plano.

## Tests

```powershell
python -m unittest tests.test_regresion -v
```

- `TestManifiesto`: los originales no cambiaron.
- `TestRegresion`: `cerebro_lateral`, `cerebro_hilo` y `rostro_preocupacion`, renderizados con semilla fija, coinciden con `tests/referencias/` (diferencia media ≤ 0,25 y p99,9 ≤ 3 sobre 255).
- Regenerar las referencias solo cuando un cambio visual sea intencional y esté revisado: `python tests/test_regresion.py --regenerar`.

Verificación hecha al importar: `cerebro_lateral` y `cerebro_hilo` dan exactamente los mismos píxeles que las hojas del estudio original (diferencia 0). `rostro_preocupacion` difiere apenas (media 0,13), porque el PNG original se generó a las 11:55, antes del último cambio de `rasgos.py` (12:32). La referencia nueva refleja el código actual.

## Limitaciones conocidas
- Es solo raster. La geometría editable y la exportación vectorial quedan para PRs siguientes.
- El acabado `"ted"` y el medio `gris_ted` conservan su nombre original. Se renombran en la PR 2, con alias para no romper nada.
- Solo blanco y negro. Los medios de color A+C van en la PR 3.
- Lo que no se importó, y por qué, está en `docs/PROPUESTA_INTEGRACION_MOTOR.md` §3.
