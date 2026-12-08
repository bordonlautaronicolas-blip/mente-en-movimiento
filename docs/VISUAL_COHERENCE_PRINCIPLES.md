# Identidad compartida — Principios de coherencia visual (propuesta)

Fecha: 2026-12-08 | Dirección artística: ChatGPT | Aprobación: persona responsable
**Estado: hipótesis, no style guide aprobado ni autorización para que Claude decida estilos.**

## Intención

Todos los objetos, gestos, personajes, escenarios y escenas —de emociones, TCC, mindfulness, relaciones, hobbies y tratamientos— deben sentirse parte de un mismo mundo. La cohesión no exige que cada fotograma use idéntico color ni idéntica textura.

## Invariantes del sistema

1. **Silueta primero**: un foco por escena, formas reconocibles al reducirlas.
2. **Familia de dibujo consistente**: contorno principal, línea secundaria y línea expresiva; no alternar estilos de línea arbitrariamente.
3. **Construcción de volumen compartida**: masas gráficas legibles, sombras simplificadas; evitar cambiar entre render 3D, gouache hipertexturado y cartoon sin razón narrativa.
4. **Textura controlada**: elegir un acabado base por escena; la textura no sustituye a la geometría editable.
5. **Proporción y acting**: personajes de siluetas diversas, pero con parámetros de cuerpo, manos, cabeza y expresiones compatibles.
6. **Movimiento con intención**: timing, pausas, transformaciones continuas, anticipación y descanso visual.
7. **Gramática de encuadres**: planos/ángulos elegidos por función explicativa y zonas seguras horizontal/vertical.
8. **Lenguaje simbólico coherente**: objetos reconocibles con un comportamiento animado estable, reutilizables en contextos distintos.

## Color: tokens exploratorios, no definitivos

- Fondo neutro cálido para dar espacio a los sujetos.
- Tinta oscura con contraste suficiente frente al fondo.
- Un par cromático complementario frío/cálido y uno o dos acentos.
- En cada cuadro: neutros + uno o dos acentos según jerarquía.
- Variaciones tonales por episodio, sin volver patología = gris/negro, calma = verde u otros códigos rígidos.
- Legibilidad de formas en escala de grises; contraste de rótulos probado.
- Registrar futuro inventario como tokens semánticos (surface, ink, support, accent, warning/attention cuando sea narrativamente apropiado) y **no** colores ligados a diagnósticos.

**Paleta candidata exclusivamente para pruebas A/B:** fondo `#F5F0E6`, tinta `#203041`, acento cálido `#C96A4A`, acento frío `#3E8586`, apoyo `#D8B88A`. No convertirla en obligación antes de comparar con variantes y recibir aprobación.

## Familia de arte — controles a diseñar

| Elemento | Controles compartidos |
|---|---|
| Líneas | grosor en relación al plano, curva, irregularidad, extremos |
| Sombras | dirección, opacidad y bordes, planos de contacto |
| Formas | redondeo, ángulos, proporciones internas, relación figura/fondo |
| Rostros | rango estilizado de ojos/cejas/boca y expresividad corporal |
| Material | grado de grano/pincel seco, superposición y límites de textura |
| Movimiento | easing, pausas, pulsos, velocidad y repetición |
| Objetos | piezas separables, pivotes, estados y morphs |
| Pantalla | escalas 16:9 / 9:16, composición responsive, espacio para subtítulos |

## Método de validación visual

Comparar cuatro mini-escenas **en una misma lámina** para detectar incoherencia:
A. dos personas conversando en contexto terapéutico;
B. radio como objeto protagonista de pensamiento;
C. persona disfrutando un hobby en entorno cotidiano;
D. figura abstracta que ilustra un circuito de preocupación.

Para cada una generar versión simple monocroma y versión con la paleta candidata. Evaluar al mismo tamaño miniatura:
- ¿Se leen como capítulos del mismo universo?
- ¿Las sombras, líneas y proporciones muestran parentesco?
- ¿Los acentos mantienen una jerarquía común?
- ¿Es posible animar con piezas separadas?
- ¿Hay margen de variación narrativa sin repetir fórmulas?

**Gate de aprobación:** la persona responsable elige/ajusta tras comparación. Recién luego se fijan valores exactos y plantillas para Claude.

## Restricciones de trabajo compartido

**ChatGPT diseña. Claude no asesora diseño ni selecciona colores, símbolos o materiales.** Claude solo debe implementar soporte técnico para tokens/estilos seleccionados por ChatGPT y aprobados por la persona responsable, y registrar limitaciones objetivas (contraste, exportabilidad, rendimiento). No hacer merges automáticos.
