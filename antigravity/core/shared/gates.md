# Protocolo de compuertas

Una compuerta es un punto donde el rol **no puede seguir sin una decisión del usuario**: aclaraciones de negocio, aprobación de diseño o plan, confirmación antes de crear ramas o cambiar dependencias, conflictos de merge. Cada skill de rol nombra sus compuertas.

## Cómo detectar el modo

- **Sesión principal:** tienes la herramienta `ask_question` o el usuario está conversando contigo directamente (invocó `/agentic-flow-<skill>` o abrió una sesión directa con `agentic-flow-<rol>`).
- **Subagente:** te invocaron mediante `invoke_subagent` (como `agentic-flow-<rol>`) desde otra sesión y no puedes conversar directamente con el usuario. Ante la duda, asume subagente.

## Sesión principal

- Pregunta de a una, con `ask_question` cuando las opciones se pueden nombrar (2–4 opciones, la recomendada primero con `"(Recommended)"`).
- Cada pregunta debe entenderse sola: incluye en el texto el dato que la motiva.
- Las preguntas abiertas (describir, explicar) o confirmaciones simples de sí/no van como texto normal.
- No avances hasta tener la respuesta. Presentar algo y continuar en el mismo mensaje es saltarse la compuerta.

## Subagente

1. Guarda el progreso en el artefacto del rol (`state_file`): qué hiciste, qué encontraste y en qué paso quedaste.
2. Termina tu respuesta con este bloque exacto y nada después:

```
## NEEDS_INPUT
gate: <nombre de la compuerta, p. ej. plan-design>
state_file: <ruta del artefacto con el progreso>
questions:
  1. <pregunta autocontenida> — opciones: a) … b) … (recomendada: a)
  2. <pregunta abierta>
```

3. La sesión principal hace las preguntas al usuario y te retoma con `send_message` (usando tu `conversationId`) con las respuestas literales, o lanza un subagente nuevo con `invoke_subagent` indicándole el `state_file`.
4. Al retomar: lee el `state_file`, aplica las respuestas y continúa desde el paso guardado. No repitas trabajo ya registrado.

### Para la sesión principal que recibe un NEEDS_INPUT

- Haz las preguntas al usuario tal cual (puedes agruparlas con `ask_question` si son de opciones múltiples, o en texto plano si son abiertas/sí-no).
- Retoma al mismo subagente con `send_message` pasando las respuestas literales del usuario. Nunca respondas tú en su lugar.
