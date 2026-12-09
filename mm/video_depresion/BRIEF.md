# Brief de video · «La depresión: un peso que se puede compartir» (prueba de movimiento)

**Proyecto:** Mente en Movimiento · **Estado:** prueba técnica pedida por la persona responsable, para ver cómo se mueve lo que ya tenemos. **No** es la pieza final.
**Plantilla:** los bloques siguen el «Brief de video» del canvas compartido (bloques 1 a 6). El bloque 0 de esa plantilla describe la identidad de Kirón y **no se aplica**: este video usa la identidad de Mente en Movimiento (papel y grafito del motor de lápiz). Ver `docs/PRODUCTION_PIPELINE_NARRATIVE_V1.md` (PR #20): no se mezclan identidades por inferencia.
**Referencia de método:** la lección de TED-Ed sobre la depresión (metáfora que se transforma, pocas poses bien elegidas, cámara quieta, la voz lleva el ritmo). Se toma el **método**, no el estilo, los fotogramas ni los diseños (AGENTS.md).

Marcas: `REQUIERE DIRECCIÓN DE ARTE` (decide ChatGPT), `REQUIERE REVISIÓN CLÍNICA`, `ASSET_NO_DISPONIBLE` (falta un dibujo aprobado; no se improvisa).

---

## 1. La idea en general

| Campo | Propuesta |
|---|---|
| Mensaje en una frase | La depresión es un peso real que no se va con fuerza de voluntad; hablarlo permite repartirlo. |
| Objetivo | Que quien lo vea la reconozca como algo más que tristeza, deje de leerla como debilidad y piense en hablar con alguien de confianza o con un profesional. |
| Público | Adolescentes y adultos jóvenes hispanohablantes (16–30) y sus familias, sin conocimientos previos. `REQUIERE DIRECCIÓN DE ARTE` (confirmar). |
| Dónde y formato | Prueba en 16:9, 1920×1080, 24 fps (regla del repo). La versión 9:16 queda para después (G8 pide master 9:16). |
| Duración | 29,6 s; 63 palabras de locución (≈ 2,1 por segundo). |
| Tono | Empieza quieto y pesado; termina con alivio, sin prometer curación. |

## 2. Personajes, lugares y objetos

Solo elenco que ya existe en la biblioteca (PR #20: prohibido inventar personajes u objetos).

| Personaje | Cómo es | Personalidad y forma de moverse | Expresiones y poses que necesita | Archivo |
|---|---|---|---|---|
| El perro de la depresión (`depresion_perro_gigante`, canónica) | Perro negro enorme, masas de grafito con rayado cruzado denso, patas redondeadas, ojo blanco con pupila. No agresivo. | Lento y pesado. Respira hondo; la cabeza baja hacia la persona; la oreja llega tarde y rebota. | Crecer desde el fondo, aterrizar (aplastar), bajar la cabeza, apoyarse, parpadear, cerrar los ojos. | `mm/estudio_lapiz/hibrido/plantillas/perro_depresion.svg` (capas: masas, ojo) |
| La persona retraída | Figura de línea, rellena de papel, pelo negro; sentada abrazando las rodillas, de perfil. | Mínima y encogida. Respira corto; se sobresalta; intenta levantar la cabeza y vuelve a bajarla. | Sobresalto, encogerse, intento de levantarse, hundirse, levantar apenas la cabeza. | El mismo SVG (grupo de la persona) |
| Las tres personas de la roca (`apoyo_compartido`) | Figuras de línea con los brazos arriba, debajo de una roca grande. | Colaboran: entran en ola, de izquierda a derecha, y empujan juntas con el ritmo de la respiración. | Entrar, apoyar la roca, sostenerla, levantarla un poco. | Calco v4 de `mm/refs/mente_en_movimiento/mm_banco_metaforas.png`, caja `(1334, 622, 1530, 776)` |

- **Lugares:** papel neutro, sin escenario; solo la línea de suelo rayada del SVG.
- **Objetos y metáforas:**
  - El perro es la depresión como peso que acompaña (YAML: «El peso que acompaña»).
  - El perro que crece desde el fondo es cómo ocupa el espacio (YAML `animacion: expandir_contraer`, 2,6 s, ease-in-out, ya decidido).
  - La roca sostenida entre tres es el apoyo social (YAML: «Repartir el peso»).
  - La metamorfosis perro → roca dice que es el mismo peso, ahora compartido.

## 3. Escena por escena

| Escena y duración | Plano | Qué pasa, en orden | Metáfora visual | Evolución | Texto y locución | Cómo pasa a la siguiente |
|---|---|---|---|---|---|---|
| 1 · 0,0–7,5 s | General; la cámara se acerca apenas (zoom 1,20 → 1,30). | Empieza: la línea del suelo se dibuja. La persona sola respira y levanta un poco la cabeza. Después una mancha oscura aparece al fondo y crece hasta ser el perro, que aterriza a su lado. Termina: la persona se sobresalta, el perro gira la cabeza hacia ella. | El perro que se instala | El perro pasa de 22 % a 100 % de su tamaño; al aterrizar se aplasta y rebota; la oreja cae y rebota; la cámara tiembla 0,4 s. | L1 «La depresión no es solo estar triste.» · L2 «A veces se siente como un perro enorme que se instala a tu lado.» | Corte a plano corto con la acción en curso (la cabeza sigue bajando). |
| 2 · 7,5–13,9 s | Plano corto: persona, pata y cabeza del perro (zoom 2,05 → 2,20). | Empieza: el perro baja la cabeza despacio sobre la persona (−26°). Después la persona se encoge. Termina: en «todo cueste más» la persona intenta levantar la cabeza y la deja caer. | El peso encima | La respiración del perro se vuelve más honda y la de la persona más lenta; el perro parpadea dos veces. | L3 «Pesa. Quita energía, sueño y ganas, y hace que todo cueste más.» | Corte a general. |
| 3 · 13,9–20,6 s | General (zoom 1,30 → 1,34). | Empieza: la persona se agacha (anticipación) y se estira, como queriendo levantarse. Después el perro se inclina más y la persona se hunde. Termina: en «tiene tratamiento» la persona levanta apenas la cabeza. | El intento que no alcanza solo | Primera vez que la persona se estira; vuelve a hundirse; queda un gesto pequeño de alivio. | L4 «No es debilidad ni falta de voluntad. Es un problema de salud, y tiene tratamiento.» | El perro cierra los ojos y empieza la metamorfosis. |
| 4 · 20,6–26,6 s | General que sube un poco (zoom 1,34 → 1,40). | Empieza: la silueta del perro se transforma en una roca y el rayado pasa de masa negra a gris. Después las tres personas entran en ola desde abajo y la apoyan. Termina: la sostienen respirando juntas y en «repartir el peso» la levantan un poco. | El mismo peso, compartido | La masa se aclara 20 %; la roca baja al apoyarse y se aplasta un poco; los brazos se estiran con cada empuje. | L5 «Hablarlo con alguien de confianza, o con un profesional, ayuda a repartir el peso.» | La cámara sube al papel vacío. |
| Cierre · 26,6–29,6 s | Papel. | Primero aparece el título; 0,4 s después, la nota. | — | — | «Pedir ayuda también es un paso.» · «Si estás en crisis o pensás en hacerte daño, buscá ayuda urgente en tu zona.» | Fin |

## 4. La evolución de punta a punta

- **Cómo empieza:** una persona sola y quieta, con mucho papel vacío alrededor.
- **Qué lo cambia:** el peso llega, ocupa el espacio y se apoya encima; querer no alcanza.
- **Cómo termina:** el mismo peso, sostenido entre varios; la persona ya no está sola.
- **Cómo se nota el cambio:**
  - el negro denso del perro se vuelve el gris de la roca;
  - la respiración pasa de pesada a un ritmo compartido;
  - la cámara pasa de acercarse a abrirse hacia arriba.

## 5. Texto, sonido y estilo

| Campo | Propuesta |
|---|---|
| Textos en pantalla | Subtítulos de la locución, máximo 9 palabras por pantalla, más el cierre. Tipografía provisional Segoe UI. `REQUIERE DIRECCIÓN DE ARTE` |
| Locución | Voz guía provisional (síntesis de Windows, es-ES) solo para medir tiempos; la final será una voz rioplatense cálida. El guion está en `guion.yaml`. |
| Música y efectos | Sin música en la prueba (no hay pista con licencia). Propuesta: un golpe sordo grave cuando aterriza el perro y un respiro al apoyar la roca. `REQUIERE DIRECCIÓN DE ARTE` |
| Dosis de la referencia | Método TED-Ed: metáfora que se transforma, poses claras, cámara contenida. Sin copiar su estilo. |
| Qué evitar | Perro agresivo o monstruoso; frases de «salí adelante» o de curación; diagnosticar; culpa; colores que contradigan la ratificación pendiente de paleta. |
| Cierre y llamado | «Pedir ayuda también es un paso.» más la nota de crisis. `REQUIERE REVISIÓN CLÍNICA` (agregar el recurso local que corresponda). |

## 6. Archivos

- **Personajes:**
  - SVG del perro en capas (separadas por `capas.py`, sin tocar el original);
  - calco v4 de `apoyo_compartido`.
- **Logotipo:** no hay uno ratificado para Mente en Movimiento (`ASSET_NO_DISPONIBLE`).
- **Locución:** guía en `cache/voz/` (no versionada).
- **Entregables de la prueba:**
  - `mm/revision/video/depresion_prueba_v1.mp4`;
  - hoja de cuadros clave.

---

## Guion técnico (G2) por plano

```yaml
- shot_id: MM_DEP_01
  time_in_s: 0.0
  time_out_s: 7.5
  voiceover: [L1, L2]
  character_assets: [depresion_perro_gigante]
  source_paths: [mm/estudio_lapiz/hibrido/plantillas/perro_depresion.svg]
  character_action: "respira; levanta la cabeza +5°; sobresalto al aterrizar el perro (−3 % de alto, 0,1 s)"
  visual_transformation: "expandir: perro 0,22 → 1,0 en 2,6 s ease-in-out, desde el fondo (705, 650) a su lugar (565, 770)"
  camera: {framing: wide, movement: "push 1.20→1.30", shake: "3 px, 0,4 s al aterrizar"}
  animation_layers: [suelo, perro, ojo, persona]
- shot_id: MM_DEP_02
  time_in_s: 7.5
  time_out_s: 13.9
  voiceover: [L3]
  character_action: "perro baja la cabeza a −26° (2,2 s); persona se encoge (torso −4°, cabeza −9°); intento y caída en 'cueste más'"
  camera: {framing: medium-close, movement: "push 2.05→2.20"}
- shot_id: MM_DEP_03
  time_in_s: 13.9
  time_out_s: 20.6
  voiceover: [L4]
  character_action: "anticipación (−1,5°) y estiramiento (+2,5° torso, +8° cabeza); el perro presiona a −31°; la persona se hunde; leve alza en 'tiene tratamiento'"
  camera: {framing: wide, movement: hold}
- shot_id: MM_DEP_04
  time_in_s: 20.6
  time_out_s: 26.6
  voiceover: [L5]
  object_assets: [apoyo_compartido]
  source_paths: [mm/refs/mente_en_movimiento/mm_banco_metaforas.png]
  visual_transformation: "metamorfosis por distancia con signo: silueta del perro → silueta de la roca (1,25 s); rayado denso → gris"
  character_action: "entrada en ola (izq. → der., 0,22 s de desfase, con rebote); apoyo con aplastamiento 3,5 %; empuje cada 1,8 s; alza de 10 u en 'repartir el peso'"
  camera: {framing: wide, movement: "tilt up + push 1.34→1.40"}
- shot_id: MM_DEP_05
  time_in_s: 26.6
  time_out_s: 29.6
  camera: {movement: "pan up al papel vacío"}
```

## Decisiones abiertas

- `REQUIERE DIRECCIÓN DE ARTE`:
  - **Identidad:** la persona retraída no tiene dibujo de pie ni de frente (`ASSET_NO_DISPONIBLE`). En la prueba, el paso a la roca es un cambio de metáfora y no la misma persona levantándose.
  - **Estilo:** el calco de `apoyo_compartido` conserva el tono raster en pelo, pantalón y sombra. El tono de la roca se reemplazó por rayado del motor para que la metamorfosis sea continua. Hay que decidir si el pelo también pasa a masa de grafito, como el de la persona retraída.
  - **Tipografía y subtítulos:** la tipografía es provisional, y queda por definir si los subtítulos van en la pieza final.
  - **Versión vertical:** hay que decidir el encuadre de la versión 9:16.
- `REQUIERE REVISIÓN CLÍNICA`:
  - **Locución:** revisar el texto completo.
  - **Nota de crisis:** revisar la nota del cierre y agregar el recurso local.
