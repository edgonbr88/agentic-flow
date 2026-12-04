# Adaptador Bitbucket

`resolve_repo`: Cloud = `<workspace>/<repo>`; Data Center = `<PROJECT_KEY>/<repo>`. Desde un clon: `git remote get-url origin`.

Script: `python3 <PLUGIN_ROOT>/scripts/bitbucket.py --deployment <cloud|datacenter> [--host <url>] --auth-type <bearer|basic> --token-env <VAR> [--user-env <VAR>] --owner <workspace|PROJECT> --repo <repo> <comando>`

## Modo connector

No hay preset verificado. Si el usuario configuró un conector de Bitbucket, `agentic-flow-init` descubre sus herramientas y guarda el mapeo en `vcs.connector_tools`; las operaciones sin herramienta caen al modo api.

## Modo cli

No hay CLI oficial equivalente a `glab`/`gh`: usa el modo api (script).

## Modo api — `bitbucket.py`

| Operación | Comando |
|---|---|
| `list_branches` | git local (`git ls-remote --heads origin`) |
| `create_branch` | git local; o `bitbucket.py ... branch --name <b> --from <hash (cloud) / rama (dc)>` |
| `open_pr` | `bitbucket.py ... open-pr --source <b> --target <t> --title "<t>" --desc-file desc.md` |
| `get_pr` | `bitbucket.py ... get-pr --id <n>` |
| `get_pr_diff` | `bitbucket.py ... diff --id <n>` |
| `list_prs` | REST: Cloud `GET /2.0/repositories/<ws>/<r>/pullrequests?q=source.branch.name="<b>"`; DC `GET /rest/api/1.0/projects/<P>/repos/<r>/pull-requests?at=refs/heads/<b>&direction=OUTGOING` |
| `comment_pr` | REST: Cloud `POST /2.0/repositories/<ws>/<r>/pullrequests/<n>/comments` (`content.raw`); DC `POST /rest/api/1.0/projects/<P>/repos/<r>/pull-requests/<n>/comments` (`text`) |
| `pipeline_status` | `bitbucket.py ... pipelines --ref <rama (cloud) / SHA (dc)> [--limit 5]` (solo las ejecuciones más recientes) |
| `vuln_findings` | No nativo: usar `security.sources` `snyk-csv` o `local-scan` |

Autenticación:
- Cloud: access token de repo/workspace (`--auth-type bearer`) o usuario + API token/app password (`--auth-type basic --user-env BITBUCKET_USER`).
- Data Center: HTTP access token personal (`--auth-type bearer`).

## Self-hosted

Bitbucket Data Center/Server: `vcs.deployment: self-hosted` y `bitbucket.py --deployment datacenter --host <url>`. API base `<host>/rest/api/1.0`; ramas vía `<host>/rest/branch-utils/1.0`; CI vía build status del commit (`<host>/rest/build-status/1.0/commits/<sha>`).

## Merge commit

Para el backport: mergear con la estrategia **"Merge commit"** (Cloud) o **"Merge commit (--no-ff)"** (Data Center); nunca **"Squash"** ni **"Fast forward"**.
