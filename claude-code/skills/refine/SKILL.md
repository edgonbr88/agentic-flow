---
name: refine
description: >
  Refina ítems crudos del tracker (estado "por refinar"): los analiza contra el archivo de
  conocimiento y los documentos del proyecto, entrevista al usuario para resolver
  ambigüedades, redacta la historia con contexto de negocio, especificación técnica,
  criterios de aceptación y dependencias, asigna el ID y la mueve a "lista". Úsala con
  /agentic-flow:refine [<id>] o "refina las historias pendientes".
argument-hint: "[<id del ítem>]"
---

# Refinamiento de historias

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`. En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza la variable CLAUDE_PLUGIN_ROOT por esta ruta absoluta (no la uses como variable de shell).

## Cuándo usar

Hay ítems en el estado lógico `to_refine` del tracker, o el usuario pide refinar uno
concreto (`$ARGUMENTS` = id). Requiere en la config: `tracker.*` (incluidos
`states.to_refine` y `states.ready`), `knowledge.primary`, `knowledge.rules_dir`.

Lee antes: `${CLAUDE_PLUGIN_ROOT}/skills/shared/SKILL.md` y la skill `tracker`
(`${CLAUDE_PLUGIN_ROOT}/skills/tracker/SKILL.md` + el adaptador del proveedor).

## Procedimiento

1. **Obtener ítems.** `tracker.list(to_refine)`.
   - Vacío: informa "No hay ítems pendientes de refinar" y termina.
   - Varios y sin `$ARGUMENTS`: muéstralos (id, título, URL) y pregunta cuál refinar
     (propón el primero o el de mayor prioridad).
   - Con `$ARGUMENTS`: `tracker.get(id)`.
2. **Analizar.** Lee el título, la descripción y los comentarios del ítem. Cruza con
   `knowledge.primary` (y el `knowledge.module_file` solo de los subdirectorios/módulos
   involucrados según su índice), `knowledge.docs` y el código si hace falta. Usa las dimensiones de
   `<rules_dir>/story-template.md`; si no existe, las de
   `${CLAUDE_PLUGIN_ROOT}/templates/rules/story-template.md` (negocio, datos sensibles y
   regulación, arquitectura, seguridad y roles). Identifica vacíos, ambigüedades,
   alternativas técnicas y dependencias con otros ítems.
3. **Compuerta `refine-clarify`.** Antes de redactar, pregunta lo que falte: preguntas
   directas, de a una, con opciones y una recomendada cuando se pueda (ver
   `${CLAUDE_PLUGIN_ROOT}/skills/shared/gates.md`). **Nunca asumas decisiones de negocio o
   de diseño.** Si no hay dudas reales, dilo y pide confirmación para continuar.
4. **ID.** Si el tracker tiene claves nativas, usa la del ítem. Si no (`id_prefix`
   definido), obtén `tracker.next_id` (Trello: `trello.py next-id --prefix <id_prefix>`).
5. **Redactar** título y descripción con el formato de `story-template.md`. Muestra el
   borrador completo y pide aprobación (puede ajustar texto).
6. **Actualizar el tracker:** `tracker.update` (título y descripción), `tracker.move(ready)`
   y `tracker.comment` con un resumen: "Refinado con agentic-flow: <aclaraciones clave>".
7. **Artefacto:** escribe `<artifacts_dir>/stories/<KEY>/refinement.md` con: ítem (id, URL),
   aclaraciones acordadas (pregunta → respuesta), decisiones y supuestos, dependencias.
8. **Reporte:** ID y título final, enlace, resumen de las aclaraciones y confirmación del
   paso a `ready`. Ofrece seguir con el siguiente ítem o planificar este
   (`/agentic-flow:plan <KEY>`).

## Reglas

- No muevas el ítem a `ready` sin la aprobación del borrador.
- No inventes requisitos: lo que no esté en el ítem, el conocimiento o las respuestas del
  usuario se pregunta o queda como supuesto explícito.
- Criterios de aceptación medibles y verificables, uno por línea.
- Respeta el formato y las etiquetas del proyecto (`story-template.md`).
- Si el tracker no permite una operación (p. ej. comentar), repórtalo y continúa con el
  resto.

## Conocimiento

Al terminar aplica `${CLAUDE_PLUGIN_ROOT}/skills/shared/knowledge.md`. Para este rol suele
calificar: reglas de negocio aclaradas por el usuario que no estaban documentadas,
definiciones del dominio, restricciones regulatorias nuevas.
