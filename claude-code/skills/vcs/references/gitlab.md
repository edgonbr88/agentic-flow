# Adaptador GitLab

`resolve_repo`: el project id puede ser el path URL-encoded (`grupo%2Fsub%2Frepo`). Desde un
clon: `git remote get-url origin | sed -E 's#^(git@[^:]+:|https?://[^/]+/)##; s#\.git$##'`.

## Modo mcp — presets

### Preset `tars-gitlab` (verificado 2026-12-04)

Requiere el header `x-gitlab-token` configurado en el servidor MCP.

| Operación | Herramienta |
|---|---|
| `resolve_repo` | `gitlab_extract_project_id`, `gitlab_repository_details` |
| `list_branches` | `gitlab_list_repository_branches` |
| `create_branch` | `gitlab_create_feature_branch` |
| `open_pr` | `gitlab_create_merge_request` (entre ramas existentes) |
| `get_pr` | `gitlab_get_merge_request` |
| `get_pr_diff` | `gitlab_compare_repository_refs` / `compare_branches` (origen vs destino del MR) |
| `list_prs` | `gitlab_list_merge_requests` |
| `comment_pr` | — (no disponible: usar cli/api) |
| `pipeline_status` | `gitlab_get_mr_job_status`, `gitlab_check_mr_status` |
| `vuln_findings` | — (usar api) |

Lectura puntual de archivos: `gitlab_get_file_content`. Búsqueda: `gitlab_search_repository`.

### Preset `GitLab` (MCP oficial de GitLab — sin verificar)

| Operación | Herramienta |
|---|---|
| `resolve_repo` | `get_project`, `list_projects` (`search`) |
| `list_branches` | `list_branches` |
| `create_branch` | `add_branch` (`branch`, `ref`) |
| `open_pr` | `create_merge_request` o `save_merge_request` sin `merge_request_iid` |
| `get_pr` / `get_pr_diff` | `get_merge_request` con `include: ["diffs"]`, `detail: "full_patch"`; paginar con `diffs_after` mientras `pageInfo.hasNextPage` |
| `list_prs` | `list_merge_requests` |
| `comment_pr` | `create_merge_request_note` (si existe) |
| commit por API (respaldo) | `add_commit` (`branch`, `start_branch`, `actions[]`) |

Archivos: `get_repository_file`. Búsqueda: `search` (scope `blobs`).

## Modo cli — `glab`

| Operación | Comando |
|---|---|
| `list_branches` | `glab api "projects/<id>/repository/branches?per_page=100" --paginate` |
| `create_branch` | git local; o `glab api -X POST "projects/<id>/repository/branches?branch=<b>&ref=<base>"` |
| `open_pr` | `glab mr create --source-branch <b> --target-branch <t> --title "<t>" --description "$(cat desc.md)" --repo <grupo/repo> --yes` |
| `get_pr` | `glab mr view <iid> --repo <grupo/repo> --output json` |
| `get_pr_diff` | `glab mr diff <iid> --repo <grupo/repo>` |
| `list_prs` | `glab mr list --repo <grupo/repo> --source-branch <b>` |
| `comment_pr` | `glab mr note <iid> --repo <grupo/repo> -m "<texto>"` |
| `pipeline_status` | `glab api "projects/<id>/merge_requests/<iid>/pipelines"`; `glab ci status --branch <b>` |
| `vuln_findings` | api (abajo) |

Autenticación: `glab auth login` (y `glab auth status` para verificar).

## Modo api — REST v4 / GraphQL

Base: `<host>/api/v4`, header `Authorization: Bearer <token de vcs.auth.token_env>` (usar
`curl -H "Authorization: Bearer $GITLAB_TOKEN"` sin imprimir la variable).

| Operación | Endpoint |
|---|---|
| `list_branches` | `GET /projects/<id>/repository/branches` (paginado `page`/`per_page`, header `X-Next-Page`) |
| `create_branch` | `POST /projects/<id>/repository/branches?branch=<b>&ref=<base>` |
| `open_pr` | `POST /projects/<id>/merge_requests` (`source_branch`, `target_branch`, `title`, `description`) |
| `get_pr` | `GET /projects/<id>/merge_requests/<iid>` |
| `get_pr_diff` | `GET /projects/<id>/merge_requests/<iid>/diffs?per_page=100` (paginado) |
| `list_prs` | `GET /projects/<id>/merge_requests?state=opened&source_branch=<b>` |
| `comment_pr` | `POST /projects/<id>/merge_requests/<iid>/notes` (`body`) |
| `pipeline_status` | `GET /projects/<id>/merge_requests/<iid>/pipelines` |
| `vuln_findings` | `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/gitlab_vulns.py --host <host> --token-env <VAR> --group <grupo>` (o `--project <grupo/repo>`) |

`vuln_findings` del **pipeline de un MR** (antes de mergear, para el bucle de remediación):
`GET /projects/<id>/vulnerability_findings?pipeline_id=<pid>&per_page=100` (si la versión
de GitLab lo soporta) o GraphQL
`project(fullPath){ pipeline(iid: "<iid>"){ securityReportFindings(severity: [CRITICAL, HIGH]){ nodes { name severity location { ... } } } } }`.

## Self-hosted

GitLab self-managed: `vcs.deployment: self-hosted`, `vcs.host: https://gitlab.empresa.local`.
- cli: `glab auth login --hostname gitlab.empresa.local`; los comandos usan el host del remote.
- api: base `<host>/api/v4` y GraphQL `<host>/api/graphql` (`gitlab_vulns.py --host <host>`).

## Merge commit

Cuando el texto para el usuario deba indicar cómo mergear (backport): en el MR, el método de
merge debe ser **"Merge commit"**; nunca **"Squash commits"** ni **"Fast-forward merge"**.
Si el proyecto tiene squash activado por defecto, desmarcar "Squash commits when merge
request is accepted" antes de mergear.
