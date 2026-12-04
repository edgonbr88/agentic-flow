# Adaptador GitHub Issues

Claves nativas `#N` (la clave del kit es `N`). `tracker.project` = `owner/repo`. Estados por
**etiquetas** (`tracker.states.<estado>` = nombre de la etiqueta); si se usa un tablero de
GitHub Projects, ver la nota al final.

## Modo cli — `gh issue`

| Operación | Comando |
|---|---|
| `list(state)` | `gh issue list --repo <o/r> --label "<etiqueta>" [--assignee @me] --json number,title,url,labels` |
| `get(id)` | `gh issue view <n> --repo <o/r> --json number,title,body,labels,comments,url` |
| `create` | `gh issue create --repo <o/r> --title "<t>" --body-file desc.md --label "<etiqueta>"` |
| `update(id)` | `gh issue edit <n> --repo <o/r> [--title "<t>"] [--body-file desc.md]` |
| `move(id, state)` | `gh issue edit <n> --repo <o/r> --remove-label "<etiqueta actual>" --add-label "<etiqueta destino>"` |
| `comment(id, text)` | `gh issue comment <n> --repo <o/r> --body-file comentario.md` |

## Modo connector (conector de GitHub — sin verificar)

| Operación | Herramienta |
|---|---|
| `list(state)` | `list_issues` (filtro `labels`) |
| `get(id)` | `issue_read` / `get_issue` |
| `create` | `create_issue` |
| `update(id)` / `move` | `update_issue` (labels) |
| `comment(id, text)` | `add_issue_comment` |

## Modo api — REST

`GET/POST/PATCH /repos/<o>/<r>/issues[/<n>]`, comentarios en `/issues/<n>/comments`; mismos
headers que el adaptador VCS de GitHub.

## GitHub Projects

Si el equipo mueve tarjetas en un tablero de Projects (v2), `move` se hace con
`gh project item-edit --id <item> --project-id <id> --field-id <Status> --single-select-option-id <opción>`;
guarda los IDs del campo `Status` y sus opciones en `tracker.connector_tools` como notas durante `init`.
