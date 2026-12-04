# Adaptador Trello

Sin claves nativas: usa `tracker.id_prefix` (títulos `[TS-07] …`). `tracker.project` = ID del tablero. Estados = listas (columnas) del tablero.

## Modo api — `trello.py`

`python3 <PLUGIN_ROOT>/scripts/trello.py [--key-env TRELLO_API_KEY] [--token-env TRELLO_TOKEN] <comando>`

| Operación | Comando |
|---|---|
| listas del tablero | `lists --board <board>` |
| `list(state)` | `list --board <board> --list-name "<tracker.states.<estado>>"` |
| `get(id)` | `get --card <card_id>` (incluye `list_name` = estado actual y `comments` paginados, más recientes primero) |
| `create` | `create --board <board> --list-name "<lista>" --title "<t>" --desc-file desc.md` |
| `update(id)` | `update --card <card_id> [--title "<t>"] [--desc-file desc.md]` |
| `move(id, state)` | `move --card <card_id> --board <board> --list-name "<lista destino>"` |
| `comment(id, text)` | `comment --card <card_id> --text "<texto>"` |
| `next_id` | `next-id --board <board> --prefix <id_prefix>` → `{"next": "TS-20", "max": 19}` |

Los nombres de lista no distinguen mayúsculas; si no existe, el error lista las disponibles. El ID de la tarjeta (`card_id`) es el de Trello; la clave del kit (`<KEY>`) es el `[PREFIJO-NN]` del título.

Credenciales: API key y token de https://trello.com/power-ups/admin, en `TRELLO_API_KEY` y `TRELLO_TOKEN` (`tracker.auth.type: key-token`).

## Modo connector

No hay preset verificado. Si hay un conector de Trello disponible, `agentic-flow-init` mapea sus herramientas en `tracker.connector_tools`; `next_id` siempre usa el script.
