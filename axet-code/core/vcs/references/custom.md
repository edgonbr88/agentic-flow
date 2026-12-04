# Plantilla: adaptador de un proveedor nuevo

Copia este archivo como `references/<proveedor>.md` y completa la tabla. Para un proveedor que solo se usa en un proyecto, basta con mapear las herramientas en `vcs.connector_tools` de la config (`%agentic-flow-init edit vcs`).

`resolve_repo`: <cómo se identifica un repo y cómo obtenerlo desde un clon>

| Operación | connector (herramienta) | cli (comando) | api (endpoint o script) |
|---|---|---|---|
| `resolve_repo` | | | |
| `list_branches` | | | |
| `create_branch` | | | |
| `open_pr` | | | |
| `get_pr` | | | |
| `get_pr_diff` | | | |
| `list_prs` | | | |
| `comment_pr` | | | |
| `pipeline_status` | | | |
| `vuln_findings` | | | |

Autenticación: <tipo de token, scopes mínimos, variable de entorno sugerida>

Self-hosted: <diferencias de URL base o API>

Merge commit: <nombre exacto de la opción de merge que conserva ambos padres>
