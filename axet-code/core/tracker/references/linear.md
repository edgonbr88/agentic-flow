# Adaptador Linear

Claves nativas (`ENG-7`). Solo vía conector (el de Linear de aXet Agentic). Preset sin
verificar: `init` confirma los nombres reales y los guarda en `tracker.connector_tools`.

| Operación | Herramienta (preset sin verificar) |
|---|---|
| `list(state)` | `list_issues` (filtro por estado/equipo/asignado) |
| `get(id)` | `get_issue` |
| `create` | `create_issue` |
| `update(id)` | `update_issue` |
| `move(id, state)` | `update_issue` con el estado destino (`list_issue_statuses` para los nombres) |
| `comment(id, text)` | `create_comment` |

`tracker.project` = clave del equipo (`ENG`). Estados = estados del workflow del equipo.
