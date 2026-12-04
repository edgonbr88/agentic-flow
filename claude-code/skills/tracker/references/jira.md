# Adaptador Jira

Claves nativas (`ABC-123`); `tracker.project` = project key. Estados por transición de
workflow.

## Modo mcp — presets

### Preset `tars-jira` (verificado 2026-12-04)

Soporta Cloud y on-prem; el backend se elige con el header `x-jira-backend`
(`cloud` | `server` | `auto`) y el token correspondiente (`x-jira-cloud-token` o
`x-jira-server-token`) en la configuración del servidor MCP.

| Operación | Herramienta |
|---|---|
| `list(state)` | `jira_list_user_tickets` (`project_key`, `assignee_email`, `status_filters` = nombres de `tracker.states.<estado>`; si vuelve vacío, repetir sin filtro y filtrar) |
| `get(id)` | `jira_get_ticket_info` (`issue_key`) |
| `create` | `jira_create_ticket` |
| `update(id)` | `jira_modify_ticket` |
| `move(id, state)` | `jira_issue_transitions` (ver transiciones) + `jira_transition_issue` |
| `comment(id, text)` | `jira_modify_ticket` (comentario) |
| estados del proyecto | `jira_get_project_statuses` |

`assignee_email` para `assignee: me`: pídelo una vez al usuario si la herramienta lo exige
y sugiere guardarlo como variable de entorno (no en la config).

### Preset `atlassian` (MCP remoto de Atlassian — sin verificar)

| Operación | Herramienta |
|---|---|
| `list(state)` | `searchJiraIssuesUsingJql` |
| `get(id)` | `getJiraIssue` |
| `create` | `createJiraIssue` |
| `update(id)` | `editJiraIssue` |
| `move(id, state)` | `getTransitionsForJiraIssue` + `transitionJiraIssue` |
| `comment(id, text)` | `addCommentToJiraIssue` |

## Modo api — `jira.py`

`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/jira.py --host <tracker.host> --deployment <cloud|server> --auth-type <basic|bearer> --token-env <VAR> [--user-env <VAR>] <comando>`

| Operación | Comando |
|---|---|
| `list(state)` | `list --project <P> --status "<nombre1>" "<nombre2>" --assignee me` (o `--jql "<JQL>"`) |
| `get(id)` | `get --key <K>` |
| `update(id)` | `update --key <K> [--title "<t>"] [--desc-file desc.md]` |
| `move(id, state)` | `transition --key <K> --to "<nombre del estado destino>"` (si no existe, el error lista las disponibles) |
| `comment(id, text)` | `comment --key <K> --text "<texto>"` |
| estados del proyecto | `statuses --project <P>` |
| `create` | REST: `POST <host>/rest/api/<3|2>/issue` |

El script convierte descripciones y comentarios a ADF en Cloud y usa texto en Server/DC;
siempre devuelve texto plano.

Credenciales:
- **Cloud:** `--auth-type basic --user-env JIRA_EMAIL --token-env JIRA_API_TOKEN` (API token
  de id.atlassian.com).
- **Server/DC:** `--auth-type bearer --token-env JIRA_PAT` (Personal Access Token).

## Self-hosted

Jira Server / Data Center: `tracker.deployment: self-hosted`, `tracker.host: https://jira.empresa.local`,
`jira.py --deployment server` (REST v2, paginación con `startAt`). Jira Cloud usa REST v3 y
`/search/jql` con `nextPageToken`.
