---
name: tracker
description: >
  Contrato de operaciones del tracker de historias de agentic-flow (listar por estado, leer,
  crear, actualizar, mover, comentar, siguiente ID) y cómo ejecutarlas en Jira (Cloud o
  Server/DC), Trello, GitHub Issues, Linear u otro, según el modo de acceso configurado
  (MCP o conector, CLI o API). La usan refiner y planner.
user-invocable: false
---

# Operaciones del tracker

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`. En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza la variable CLAUDE_PLUGIN_ROOT por esta ruta absoluta (no la uses como variable de shell).

Lee `tracker` en la config (`${CLAUDE_PLUGIN_ROOT}/skills/shared/config.md`) y luego el
adaptador:

- Jira: `${CLAUDE_PLUGIN_ROOT}/skills/tracker/references/jira.md`
- Trello: `${CLAUDE_PLUGIN_ROOT}/skills/tracker/references/trello.md`
- GitHub Issues: `${CLAUDE_PLUGIN_ROOT}/skills/tracker/references/github-issues.md`
- Linear: `${CLAUDE_PLUGIN_ROOT}/skills/tracker/references/linear.md`
- Otro: `${CLAUDE_PLUGIN_ROOT}/skills/tracker/references/custom.md` (plantilla)

Si `tracker.provider: none`, el usuario entrega la historia como texto o archivo y no se
ejecutan operaciones remotas.

## Operaciones

| Operación | Entrada | Salida |
|---|---|---|
| `list(state)` | estado lógico, `assignee` opcional | ítems `{id, title, status, url}` |
| `get(id)` | id/clave | título, descripción (texto), estado, etiquetas, comentarios, URL |
| `create` | título, descripción, estado lógico inicial | id y URL |
| `update(id)` | título y/o descripción | ítem actualizado |
| `move(id, state)` | id, estado lógico | ítem en el nuevo estado |
| `comment(id, text)` | id, texto | comentario creado |
| `next_id` | `id_prefix` | siguiente ID secuencial (solo trackers sin claves nativas) |

## Estados lógicos

El kit trabaja con cinco estados lógicos que la config traduce a los nombres reales:

| Estado lógico | Significado | Quién lo usa |
|---|---|---|
| `to_refine` | pendiente de refinar | refiner (lee) |
| `ready` | refinado, listo para tomar | refiner (mueve aquí) |
| `in_progress` | en desarrollo | planner (lee) |
| `in_review` | en revisión | implementor (opcional, al abrir PR) |
| `done` | terminado | — |

`tracker.states.<estado>` puede ser un nombre o una lista de nombres (cualquiera vale para
leer; para mover se usa el primero). Si un estado necesario es `null`, detente y pide
configurarlo (`/agentic-flow:init edit tracker`).

Cómo se mueve un ítem según el tracker: columna/lista (Trello), transición de workflow
(Jira), etiqueta o columna de Projects (GitHub Issues), estado del workflow (Linear).

## Resolución

Mismo orden que en la skill `vcs`: `tracker.mcp_tools.<operación>` → preset del
`tracker.mcp_server` → modo `cli` → modo `api` (scripts de
`${CLAUDE_PLUGIN_ROOT}/scripts/`). Si ninguno aplica, error claro indicando qué configurar.
Nunca inventes nombres de herramientas: verifica que existen antes de llamarlas.

## IDs

- Trackers con claves nativas (Jira `ABC-123`, GitHub `#42`, Linear `ENG-7`): usa la clave
  nativa; `id_prefix` debe ser `null`.
- Trackers sin claves (Trello): el ID va en el título como `[<PREFIJO>-NN] Título`;
  `next_id` busca el mayor número existente con ese prefijo en todo el tablero y suma 1
  (`trello.py next-id --prefix <PREFIJO>`).
- `<KEY>` de los artefactos = clave nativa o el ID con prefijo.
