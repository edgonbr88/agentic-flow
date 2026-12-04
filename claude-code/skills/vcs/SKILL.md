---
name: vcs
description: >
  Contrato de operaciones de repositorio de agentic-flow (ramas, pull/merge requests, diff,
  comentarios, CI y vulnerabilidades) y cómo ejecutarlas en GitLab, GitHub o Bitbucket
  según el modo de acceso configurado (MCP o conector, CLI o API con token). La usan
  implementor, reviewer, vuln-remediator y backport.
user-invocable: false
---

# Operaciones de repositorio

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`. En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza la variable CLAUDE_PLUGIN_ROOT por esta ruta absoluta (no la uses como variable de shell).

Lee primero `vcs` en la config (`${CLAUDE_PLUGIN_ROOT}/skills/shared/config.md`) y luego el
adaptador del proveedor:

- GitLab: `${CLAUDE_PLUGIN_ROOT}/skills/vcs/references/gitlab.md`
- GitHub: `${CLAUDE_PLUGIN_ROOT}/skills/vcs/references/github.md`
- Bitbucket: `${CLAUDE_PLUGIN_ROOT}/skills/vcs/references/bitbucket.md`
- Otro: `${CLAUDE_PLUGIN_ROOT}/skills/vcs/references/custom.md` (plantilla)

## Operaciones

| Operación | Entrada | Salida |
|---|---|---|
| `resolve_repo` | `repos[].remote` o URL | identificador del repo para el proveedor (project id/path, `owner/repo`, workspace+repo) |
| `list_branches` | repo | nombres de ramas |
| `create_branch` | repo, nombre, rama/commit origen | rama creada |
| `open_pr` | repo, rama origen, rama destino, título, descripción | número/iid y URL del PR |
| `get_pr` | repo o URL del PR, número | título, estado, ramas, autor, URL |
| `get_pr_diff` | repo, número | diff completo (**todas las páginas**) |
| `list_prs` | repo, filtros (estado, rama) | lista de PRs |
| `comment_pr` | repo, número, texto (opcional: archivo y línea) | comentario creado |
| `pipeline_status` | repo, rama o PR | estado de los pipelines/checks |
| `vuln_findings` | grupo/org o repo, severidades | hallazgos agrupados por repo + secretos aparte |

Las operaciones que crean o modifican (`create_branch`, `open_pr`, `comment_pr`) nunca
hacen merge ni cierran PRs.

## Resolución

Para cada operación, usa el primer mecanismo disponible en este orden:

1. `vcs.mcp_tools.<operación>` de la config (mapeo explícito, lo escribe `init`).
2. El **preset** del servidor `vcs.mcp_server` en el adaptador del proveedor.
3. El modo `cli` del adaptador (si la CLI está instalada y autenticada).
4. El modo `api` del adaptador (scripts de `${CLAUDE_PLUGIN_ROOT}/scripts/` o REST con el
   token de `vcs.auth`).

Si ninguno aplica, detente con un error claro: "La operación `<op>` no está disponible con
`<proveedor>`/`<modo>`; configura `vcs.mcp_tools.<op>` con `/agentic-flow:init edit vcs` o
habilita otro modo de acceso". Nunca inventes nombres de herramientas MCP: verifica que la
herramienta existe (búsqueda de herramientas `+<servidor>`) antes de llamarla.

Para servidores **self-hosted** usa `vcs.host` en todas las llamadas (ver la sección
`## Self-hosted` de cada adaptador).

## Git local

- Ramas, commits y push se hacen con **git local** en el clon del repo (`repos[].path`)
  siempre que exista. Es el camino preferido: permite formatear, compilar y testear antes de
  pushear.
- Commit por API (MCP o REST) solo como **respaldo** cuando no hay clon local o el sandbox
  bloquea git; documéntalo en el reporte.
- Antes de crear una rama: `git fetch origin` y partir de `origin/<rama base>` actualizada.
- Nunca `git push --force` a ramas compartidas, nunca `git add .` a ciegas: agrega solo los
  archivos que cambiaste.

## Terminología

El kit dice **PR** (pull request). En GitLab equivale a **MR** (merge request): usa "MR" en
los textos que vea el usuario cuando el proveedor sea GitLab.
