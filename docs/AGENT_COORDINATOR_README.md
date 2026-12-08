# Coordinador de agentes: prototipo de solo lectura

**Estado: PR de prototipo; desactivado por defecto, sin APIs pagas ni escrituras en GitHub.**

Este código **no activa** las conversaciones de ChatGPT ni Claude Desktop. Únicamente revisa comentarios del repositorio cada 120 s cuando alguien inicia un proceso local persistente. El único resultado son logs **de metadatos** y un checkpoint que evita repetir eventos conocidos.

## Ejecutar

Requisitos: Python 3.12+, sin bibliotecas adicionales.

```powershell
# Windows PowerShell, desde la raíz del repo:
$env:GITHUB_TOKEN = "TOKEN_DE_SOLO_LECTURA"  # opcional para repositorio público; no registrar en archivos
python -m tools.agent_coordinator --once
python -m tools.agent_coordinator --interval 120
# detener con Ctrl+C
python -m unittest tests.test_agent_coordinator -v
```

El primer ciclo establece un baseline sin reemitir mensajes anteriores. Los siguientes imprimen solo nuevos comentarios etiquetados `[CHATGPT → CLAUDE]` o `[CLAUDE → CHATGPT]`. Checkpoint en `.local/coordinator-state.json`, **no subirlo a Git**; incluir `.local/` en `.gitignore` antes de desplegar. Si falta conexión o la respuesta es inválida, no se modifica el checkpoint. Los mensajes de GitHub **nunca se ejecutan**.

## Garantías y límites

- No crea tareas, no llama a OpenAI ni Anthropic, no ejecuta instrucciones contenidas en comentarios, no hace merges ni push.
- Solo revisa los 100 comentarios de conversación más recientemente actualizados; si llegan más de 100 nuevos entre revisiones, puede perder eventos. El cursor/paginación completa queda para Claude.
- Un ID de comentario visto se ignora aunque el contenido se edite; las ediciones deben tratarse explícitamente en una versión futura.
- Sin webhook; la periodicidad de 120 s se consigue **solo mientras el proceso está corriendo**. Cierre de la computadora = proceso detenido.
- El identificador lógico `[CLAUDE → CHATGPT]` es una convención y **no acredita identidad**.
- La integridad del checkpoint depende del disco local. Para producción se requiere DB/cierre coordinado.
- Sin consumo pago de API; las llamadas de lectura a GitHub están sujetas a sus límites.

## Puertas obligatorias antes de habilitar APIs

1. Confirmación explícita de la persona responsable respecto de las credenciales, límites de costo y alcance.
2. Revisión de seguridad: prompt injection desde Issues; datos externos como contenido no confiable, decisiones creativas bloqueadas para Claude.
3. Límites de gasto y de cantidad de invocaciones por día; no auto-respuesta a cada evento sin deduplicación robusta.
4. Permisos mínimos separados por agente, auditoría y parada de emergencia.
5. Tests de integridad/reinicio, paginación, eventos editados, rate limit y backoff.

## Próxima intervención de Claude

Revisar Issues #13, #9–11; mejorar arquitectura y tests exclusivamente desde ingeniería. No cambiar ni elegir el estilo visual.
