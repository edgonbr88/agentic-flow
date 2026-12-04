# Plantilla: adaptador de un tracker nuevo

Copia este archivo como `references/<tracker>.md` y complétalo, o mapea las herramientas directamente en `tracker.connector_tools` (`%agentic-flow-init edit tracker`).

Identificador del ítem: <clave nativa o ID con `id_prefix`>
`tracker.project` significa: <tablero, proyecto, equipo…>
Cómo se representa un estado: <columna, estado de workflow, etiqueta…>

| Operación | connector (herramienta) | cli (comando) | api (endpoint o script) |
|---|---|---|---|
| `list(state)` | | | |
| `get(id)` | | | |
| `create` | | | |
| `update(id)` | | | |
| `move(id, state)` | | | |
| `comment(id, text)` | | | |
| `next_id` | | | |

Autenticación: <tipo de credencial, variables de entorno sugeridas>

Self-hosted: <diferencias si aplica>
