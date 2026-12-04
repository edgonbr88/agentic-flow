# Adaptador GitHub

`resolve_repo`: `owner/repo`. Desde un clon: `gh repo view --json nameWithOwner -q .nameWithOwner`.

## Modo connector — preset `github` (conector de GitHub — sin verificar)

El servidor oficial ha cambiado nombres entre versiones; verifica las herramientas del conector disponibles (`search_mcp_tools`) y, si difieren, deja el mapeo en `vcs.connector_tools`.

| Operación | Herramienta (versiones recientes / anteriores) |
|---|---|
| `list_branches` | `list_branches` |
| `create_branch` | `create_branch` |
| `open_pr` | `create_pull_request` |
| `get_pr` | `pull_request_read` (method `get`) / `get_pull_request` |
| `get_pr_diff` | `pull_request_read` (method `get_diff`) / `get_pull_request_diff` |
| `list_prs` | `list_pull_requests` |
| `comment_pr` | `add_issue_comment` (comentario general) / `add_comment_to_pending_review` |
| `pipeline_status` | `pull_request_read` (method `get_status`) / `get_pull_request_status` |
| `vuln_findings` | `list_dependabot_alerts` (si existe) o api |

## Modo cli — `gh`

| Operación | Comando |
|---|---|
| `list_branches` | `gh api repos/<owner>/<repo>/branches --paginate -q '.[].name'` |
| `create_branch` | git local (`git push -u origin <rama>`) |
| `open_pr` | `gh pr create --repo <owner>/<repo> --base <t> --head <b> --title "<t>" --body-file desc.md` |
| `get_pr` | `gh pr view <n> --repo <owner>/<repo> --json number,title,state,headRefName,baseRefName,author,url` |
| `get_pr_diff` | `gh pr diff <n> --repo <owner>/<repo>` |
| `list_prs` | `gh pr list --repo <owner>/<repo> --head <b> --json number,title,url` |
| `comment_pr` | `gh pr comment <n> --repo <owner>/<repo> --body-file comentario.md` |
| `pipeline_status` | `gh pr checks <n> --repo <owner>/<repo>`; `gh run list --repo <owner>/<repo> --branch <b>` |
| `vuln_findings` | api (abajo) |

Autenticación: `gh auth login` (verificar con `gh auth status`).

## Modo api — REST

Base `https://api.github.com`, headers `Authorization: Bearer <token>`, `Accept: application/vnd.github+json`, `X-GitHub-Api-Version: 2022-11-28`. Paginación con el header `Link: rel="next"`.

| Operación | Endpoint |
|---|---|
| `list_branches` | `GET /repos/<o>/<r>/branches` |
| `create_branch` | `POST /repos/<o>/<r>/git/refs` (`ref: refs/heads/<b>`, `sha`) |
| `open_pr` | `POST /repos/<o>/<r>/pulls` (`head`, `base`, `title`, `body`) |
| `get_pr` | `GET /repos/<o>/<r>/pulls/<n>` |
| `get_pr_diff` | `GET /repos/<o>/<r>/pulls/<n>` con `Accept: application/vnd.github.diff`; o `GET .../pulls/<n>/files` paginado |
| `list_prs` | `GET /repos/<o>/<r>/pulls?head=<o>:<b>` |
| `comment_pr` | `POST /repos/<o>/<r>/issues/<n>/comments` (`body`) |
| `pipeline_status` | `GET /repos/<o>/<r>/commits/<sha>/check-runs` |
| `vuln_findings` | `python3 <PLUGIN_ROOT>/scripts/github_vulns.py --token-env <VAR> --org <org>` (o `--repo <o>/<r>`, `--include-secrets`) |

## Self-hosted

GitHub Enterprise Server: `vcs.deployment: self-hosted`, `vcs.host: https://github.empresa.local`.
- cli: `gh auth login --hostname github.empresa.local`; `GH_HOST=github.empresa.local` para comandos fuera de un clon.
- api: base `<host>/api/v3` (`github_vulns.py --host https://github.empresa.local/api/v3`).

## Merge commit

Para el backport: el PR debe mergearse con **"Create a merge commit"**; nunca **"Squash and merge"** ni **"Rebase and merge"**. Si el repo solo permite squash, un administrador debe habilitar "Allow merge commits" en Settings → General.
