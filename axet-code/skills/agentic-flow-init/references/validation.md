# Validación de conexiones (solo lectura)

Se ejecutan solo cuando las credenciales de la integración están presentes (variables definidas, CLI autenticada o conector disponible). Si falta alguna, la integración queda **pendiente** y no se llama: un acceso sin preparar no es un fallo.

| Integración | Modo | Llamada de verificación | Éxito |
|---|---|---|---|
| GitLab | connector | `gitlab_repository_details` (tars-gitlab) o `get_project` (oficial) sobre el primer repo | devuelve el proyecto |
| GitLab | cli | `glab api user` y `glab api "projects/<id-url-encoded>"` | JSON del usuario y del proyecto |
| GitLab | api | `curl -sf -H "Authorization: Bearer $<VAR>" <host>/api/v4/user` | HTTP 200 |
| GitHub | connector | herramienta de lectura del repo (`get_me`, `search_repositories` o equivalente) | respuesta sin error |
| GitHub | cli | `gh api user` y `gh repo view <owner/repo>` | JSON |
| GitHub | api | `curl -sf -H "Authorization: Bearer $<VAR>" <api>/user` | HTTP 200 |
| Bitbucket | api | `python3 <PLUGIN_ROOT>/scripts/bitbucket.py ... pipelines --ref <rama o sha>` | exit 0 |
| Jira | connector | `jira_get_project_statuses` (tars-jira) o equivalente con `tracker.project` | lista de estados |
| Jira | api | `python3 <PLUGIN_ROOT>/scripts/jira.py --host <host> --deployment <cloud\|server> --auth-type <t> --token-env <VAR> [--user-env <VAR>] statuses --project <P>` | exit 0 |
| Trello | api | `python3 <PLUGIN_ROOT>/scripts/trello.py lists --board <board>` | exit 0 y nombres de listas |
| GitHub Issues | cli | `gh issue list --repo <o/r> --limit 1` | exit 0 |
| Linear | connector | herramienta de lectura de equipos/estados | respuesta sin error |
| Vulnerabilidades GitLab | api | `python3 <PLUGIN_ROOT>/scripts/gitlab_vulns.py --host <host> --token-env <VAR> --group <scope> --severity CRITICAL` | exit 0 |
| Vulnerabilidades GitHub | api | `python3 <PLUGIN_ROOT>/scripts/github_vulns.py --token-env <VAR> --org <scope> --severity critical` | exit 0 |
| Pruebas | — | existe `suite_path` (si se configuró) y la variable `base_url_env` está definida | — |
| Conocimiento | — | existe `knowledge.primary`; existen los `knowledge.docs`; si hay índice modular, existen los `<subdirectorio>/<module_file>` referenciados | — |
| Reglas | — | existe `knowledge.rules_dir` | — |

Interpretación de errores:

- Exit 2 de un script → variable de entorno faltante o argumento inválido (el mensaje la nombra).
- Exit 3 con 401 → token inválido o vencido; 403 → faltan scopes/permisos; 404 → proyecto, tablero o host incorrecto.
- Conector no listado o sin herramientas → no disponible: pide al administrador habilitarlo en aXet Agentic y asignarlo al agente (`connectors:`), o cambia a cli/api.
- Herramienta de conector inexistente → actualizar `connector_tools` con `%agentic-flow-init edit <sección>`.
