---
name: init
description: "Configura agentic-flow en Codex: detecta repos, accesos MCP/CLI/API, tracker y pruebas; crea o valida .codex/agentic-flow.yaml y reglas independientes del proyecto."
---

# Configuración guiada de agentic-flow

Raíz del plugin (`<PLUGIN_ROOT>`): resuelve la ruta real de este `SKILL.md` y sube dos directorios desde la carpeta que lo contiene (`skills/<nombre>/../..`). Lee `<PLUGIN_ROOT>/core/shared/runtime.md` antes de actuar. Sustituye `<PLUGIN_ROOT>` por esa ruta absoluta en referencias y comandos; cita las rutas con espacios y no la uses como variable de shell.

## Cuándo usar

- Primera vez en un proyecto: `$agentic-flow:init` desde la raíz del proyecto (el repo, o la carpeta que contiene los repos en un workspace multi-repo).
- Validar conexiones (tokens vencidos, MCP caído): `$agentic-flow:init check`.
- Cambiar una parte: `$agentic-flow:init edit <vcs|repos|branches|tracker|testing|security|knowledge|review>`.

## Procedimiento

Lee `<PLUGIN_ROOT>/core/shared/config.md` (esquema) antes de empezar.

**Modo según los argumentos del usuario:**

- `check` → solo la sección `## Validación` sobre la config existente.
- `edit <sección>` → repite solo los pasos de esa sección, muestra el diff de la config y escribe tras confirmación.
- vacío y existe `.codex/agentic-flow.yaml` → pregunta según `core/shared/runtime.md`: editar una sección / solo validar / reconfigurar todo.
- vacío y no existe → configuración completa (pasos 0–9).

**Cómo preguntar:** de a una, con la herramienta disponible o en el chat, según `<PLUGIN_ROOT>/core/shared/runtime.md` (pocas opciones y la recomendada primero). Cada pregunta dice qué detectaste ("Detecté `origin` en gitlab.com y `glab` autenticado"). Nunca pidas el valor de un token.

### 0. Detección

Antes de preguntar, detecta todo lo posible siguiendo [references/detection.md](./references/detection.md) (`<PLUGIN_ROOT>/skills/init/references/detection.md`) y muestra un resumen corto de lo encontrado.

### 1. Repositorio (`vcs`)

1. Proveedor: GitLab / GitHub / Bitbucket / otro (propón el detectado en el remote).
2. Cloud o self-hosted (propón según el host del remote) y `host`.
3. Modo de acceso. Ofrece solo los disponibles y explica cada uno en una línea:
   - **MCP**: lista los servidores MCP disponibles en Codex (herramientas expuestas en la sesión y servidores habilitados en `~/.codex/config.toml` o `.codex/config.toml`; respeta `CODEX_HOME` si está definido) cuyo nombre o herramientas correspondan al proveedor. Si el servidor tiene preset en `<PLUGIN_ROOT>/core/vcs/references/<proveedor>.md`, úsalo. Si no, lista sus herramientas, **propón el mapeo operación → herramienta** para las operaciones de `<PLUGIN_ROOT>/core/vcs/overview.md` y guárdalo en `vcs.mcp_tools` tras confirmación; las operaciones sin equivalente quedan para cli/api.
   - **CLI**: `glab`/`gh` instalados y autenticados.
   - **API con token**: pide el **nombre** de la variable de entorno (propón `GITLAB_TOKEN`, `GITHUB_TOKEN`, `BITBUCKET_TOKEN`) y el tipo de auth.

### 2. Repos y comandos (`vcs.repos`)

1. Un solo repo (el actual) o workspace multi-repo (lista las subcarpetas con `.git` detectadas y pregunta cuáles incluir).
2. Por repo: `remote` (del `origin`), `layer` (propón según el stack detectado) y `commands.format|test|build` (propón los detectados; el usuario confirma o corrige).

### 3. Ramas (`branches`)

Propón `integration` y `production` según las ramas remotas detectadas (`dev`/`develop` y `main`/`master`) y los patrones por defecto de `feature`, `fix` y `backport`.

### 4. Tracker (`tracker`)

1. Proveedor: Jira / Trello / GitHub Issues / Linear / otro / ninguno.
2. Cloud o self-hosted, `host`, modo de acceso (igual que en el paso 1; para Jira API: Cloud = `basic` con `JIRA_EMAIL` + `JIRA_API_TOKEN`, Server/DC = `bearer` con PAT; Trello = `key-token` con `TRELLO_API_KEY` + `TRELLO_TOKEN`).
3. `project`: project key, ID del tablero (Trello: pide la URL del tablero y extrae el ID con `trello.py`), `owner/repo` o equipo.
4. **Estados:** lee las columnas o estados reales (Trello `lists`, Jira `statuses` o el equivalente MCP) y pide mapear cada estado lógico (`to_refine`, `ready`, `in_progress`, `in_review`, `done`), permitiendo "no aplica".
5. `id_prefix` solo si el tracker no tiene claves nativas (propón uno a partir de títulos existentes con patrón `XX-NN`).

### 5. Pruebas (`testing`)

Framework y lenguaje (propón los detectados), `suite_path` si hay una suite E2E existente, variable de la URL base (`E2E_BASE_URL`), modo de login (`manual` si hay SSO/Google, `storage-state` o `env-credentials`) y formato de reporte (`junit` por defecto).

### 6. Seguridad (`security`)

Fuentes de vulnerabilidades (propón `gitlab-vuln-report` o `github-dependabot` según el proveedor; `snyk-csv` y `local-scan` siempre disponibles), `scope` (grupo/org), variable del token, `registry_notes` (pregunta si usan Artifactory/Nexus u otro registro privado).

### 7. Conocimiento (`knowledge`)

1. Busca candidatos existentes: archivos `*KNOWLEDGE*.md`, documentos grandes en la raíz o en `docs/`, y archivos referenciados por `AGENTS.md`.
2. Si hay uno adecuado, ofrece **adoptarlo** como `knowledge.primary` (y, opcionalmente, completar secciones faltantes con `$agentic-flow:knowledge refresh`).
3. Si no, propone `PROJECT_KNOWLEDGE.md` en la raíz y ejecuta el procedimiento de `$agentic-flow:knowledge generate` (skill `agentic-flow:knowledge`): preguntas iniciales, análisis, entrevista, confirmación y escritura.
4. Otros documentos de referencia → `knowledge.docs`.
5. Ofrece `$agentic-flow:knowledge agents-md` para agregar a `AGENTS.md` la regla de uso y mantenimiento del conocimiento en cualquier sesión.

### 8. Idioma, artefactos y revisión

`language` (propón el del usuario), `artifacts_dir` (default `.agentic`) y si debe ir al `.gitignore` (solo editar el archivo `.gitignore`; nunca operaciones git), y `review.post_comments` (default `false`).

### 9. Escritura

1. Construye la config a partir de `<PLUGIN_ROOT>/templates/agentic-flow.yaml` con las respuestas; muestra el resultado y confirma.
2. Escribe `.codex/agentic-flow.yaml`.
3. Copia a `knowledge.rules_dir` (por defecto `.codex/rules`) las plantillas de `<PLUGIN_ROOT>/templates/rules/` que no existan (`coding-rules.md`, `review-rules.md`, `story-template.md`, `testing.md`, `planning.md`). Nunca sobrescribas reglas existentes.
4. Crea `artifacts_dir` si no existe.
5. Lista las variables de entorno que el usuario debe definir (nombre, para qué, scopes mínimos y dónde: `~/.bashrc`/`~/.zshrc` o un `.env` fuera de git cargado con `set -a; source <archivo>; set +a`).
6. Ejecuta la `## Validación`.

## Validación

Para cada integración configurada, ejecuta una llamada **de solo lectura** según [references/validation.md](./references/validation.md) (`<PLUGIN_ROOT>/skills/init/references/validation.md`) y reporta:

```
vcs (gitlab · mcp tars-gitlab) ............ ✓
tracker (jira · api cloud) ................ ✗ JIRA_API_TOKEN no definida → defínela y ejecuta $agentic-flow:init check
testing (playwright · suite fe/e2e) ....... ✓
security (gitlab-vuln-report) ............. ✓
knowledge (PROJECT_KNOWLEDGE.md) .......... ✓
```

Cada ✗ trae la causa (variable faltante, 401/403 = token o scopes, servidor MCP no conectado, herramienta sin mapeo) y el siguiente paso concreto.

## Reglas

- No sobrescribas `.codex/agentic-flow.yaml`, reglas ni conocimiento existentes sin confirmación explícita; muestra el diff antes.
- Nunca pidas, muestres ni escribas el valor de un token; solo nombres de variables.
- Nunca ejecutes operaciones git (init, commit, push, remotes): solo lectura (`git remote`, `git branch -r`).
- No modifiques la configuración de MCP del usuario: si falta un servidor, explica cómo agregarlo con `codex mcp add` o en `[mcp_servers.<nombre>]` de la configuración de Codex, y continúa con otro modo.
- Respeta las respuestas del usuario aunque difieran de lo detectado.
