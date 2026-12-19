# Configuración del proyecto

## Ubicación

- Archivo único: `.axet-code/agentic-flow.yaml` en la **raíz del proyecto**. En un proyecto de un solo repo la raíz es el repo; en un workspace multi-repo es la carpeta que contiene los repos.
- Para encontrarla, sube desde el directorio actual hasta hallar `.axet-code/agentic-flow.yaml` (por ejemplo: `d=$PWD; while [ "$d" != / ] && [ ! -f "$d/.axet-code/agentic-flow.yaml" ]; do d=$(dirname "$d"); done; echo "$d"`).
- La **raíz del proyecto** es la carpeta que contiene ese `.axet-code/`. Todas las rutas relativas de la config (`repos[].path`, `knowledge.primary`, `knowledge.docs`, `rules_dir`, `artifacts_dir`, `testing.suite_path`) se resuelven contra la raíz.
- Si no existe: detente y responde "No encontré `.axet-code/agentic-flow.yaml` — ejecuta `%agentic-flow-init` en la raíz del proyecto".

## Esquema

Lee la config con las herramientas de lectura disponibles o un comando de solo lectura (es YAML legible). No importes automáticamente configuraciones de otros clientes. `axet-code.json` configura aXet.code; `.axet-code/agentic-flow.yaml` configura este flujo. Las reglas de `knowledge.rules_dir` se leen explícitamente en cada skill.

| Clave | Tipo / valores | Default | Uso |
|---|---|---|---|
| `version` | `1` | `1` | versión del esquema |
| `language` | código de idioma (`es`, `en`, `pt`…) | `es` | idioma de artefactos, commits y PRs |
| `vcs.provider` | `gitlab` \| `github` \| `bitbucket` \| `custom` | — | proveedor del repositorio |
| `vcs.access` | `connector` \| `cli` \| `api` | — | cómo se ejecutan las operaciones (ver `core/vcs/overview.md`) |
| `vcs.deployment` | `cloud` \| `self-hosted` | `cloud` | GitLab self-managed, GitHub Enterprise Server, Bitbucket Data Center |
| `vcs.host` | URL | según proveedor | p. ej. `https://gitlab.com` |
| `vcs.connector_name` | nombre del conector de aXet Agentic | `null` | si `access: connector` |
| `vcs.connector_tools` | mapa operación → nombre de herramienta del conector | `{}` | sobrescribe el preset del servidor |
| `vcs.auth.type` | `bearer` \| `basic` \| `none` | `bearer` | si `access: api` |
| `vcs.auth.token_env` | nombre de variable de entorno | — | token |
| `vcs.auth.user_env` | nombre de variable de entorno | `null` | usuario/email (solo `basic`) |
| `vcs.repos[]` | lista | — | repos del proyecto |
| `vcs.repos[].name` / `.path` / `.remote` | texto | — | nombre, ruta del clon local relativa a la raíz, path remoto (`grupo/repo`, `owner/repo`) |
| `vcs.repos[].layer` | texto | `null` | capa o responsabilidad (ayuda a revisar y planificar) |
| `vcs.repos[].commands.format` / `.test` / `.build` | comando o `null` | `null` | comandos que corren implementor y remediator |
| `branches.integration` | rama | `develop` | destino de PRs de features y fixes |
| `branches.production` | rama | `main` | rama productiva (origen del backport) |
| `branches.feature` | patrón con `{key}` | `feature/{key}` | rama del implementor |
| `branches.fix` | patrón con `{slug}` | `fix/{slug}` | rama del remediator |
| `branches.backport` | patrón con `{production}`, `{integration}`, `{date}` | `backport/{production}-to-{integration}-{date}` | rama del backport |
| `tracker.provider` | `jira` \| `trello` \| `github-issues` \| `linear` \| `custom` \| `none` | — | tracker de historias |
| `tracker.access` / `.deployment` / `.host` / `.connector_name` / `.connector_tools` | igual que en `vcs` | — | Jira Server/DC = `self-hosted` |
| `tracker.auth.type` | `bearer` \| `basic` \| `key-token` \| `none` | — | Jira Cloud: `basic` (email + API token); Jira Server/DC: `bearer` (PAT); Trello: `key-token` |
| `tracker.auth.token_env` / `.user_env` / `.key_env` | nombres de variables | — | `key_env` solo para `key-token` |
| `tracker.project` | texto | — | Jira: project key; Trello: board id; GitHub Issues: `owner/repo` |
| `tracker.assignee` | `me` \| id \| `null` | `me` | filtro de "mis historias" |
| `tracker.states.<estado>` | nombre o lista de nombres reales | — | estados lógicos: `to_refine`, `ready`, `in_progress`, `in_review`, `done` |
| `tracker.id_prefix` | texto o `null` | `null` | solo trackers sin claves nativas (Trello): `TS` → `TS-07` |
| `knowledge.primary` | ruta | `PROJECT_KNOWLEDGE.md` | archivo de conocimiento vivo (contexto global e índice) |
| `knowledge.modular` | `auto` \| `true` \| `false` | `auto` | activa conocimiento por subdirectorio/módulo (`auto` lo propone en multi-repo o proyectos con varios módulos) |
| `knowledge.module_file` | nombre de archivo | `KNOWLEDGE.md` | archivo de conocimiento local dentro de cada subdirectorio/módulo con responsabilidad propia |
| `knowledge.docs` | lista de rutas | `[]` | documentos adicionales de solo lectura |
| `knowledge.rules_dir` | ruta | `.axet-code/rules` | `coding-rules.md`, `review-rules.md`, `story-template.md`, `testing.md`, `planning.md` |
| `knowledge.feedback` | `selective` \| `off` | `selective` | mantenimiento del archivo de conocimiento |
| `testing.framework` | `playwright` \| `selenium` \| `cypress` \| `webdriverio` \| `custom` | — | framework E2E |
| `testing.language` | `typescript` \| `javascript` \| `python` \| `java` | — | lenguaje de los tests |
| `testing.suite_path` | ruta o `null` | `null` | suite E2E existente; `null` = scripts standalone |
| `testing.base_url_env` | nombre de variable | `E2E_BASE_URL` | URL del ambiente |
| `testing.auth` | `manual` \| `storage-state` \| `env-credentials` | `manual` | cómo inician sesión los tests |
| `testing.report` | `junit` \| `json` | `junit` | formato que el usuario entrega de vuelta |
| `security.sources` | lista: `gitlab-vuln-report` \| `github-dependabot` \| `snyk-csv` \| `local-scan` | `[]` | fuentes de vulnerabilidades |
| `security.scope` | grupo (GitLab) u org (GitHub) | `null` | alcance del modo automático |
| `security.token_env` | nombre de variable | — | token para leer vulnerabilidades |
| `security.auto_gate` | `start` | `start` | compuerta única al inicio del modo automático |
| `security.skip_uncloned` | bool | `true` | repos sin clon local se omiten y se reportan |
| `security.severities` | lista | `[CRITICAL, HIGH]` | severidades a remediar |
| `security.registry_notes` | texto | `null` | notas del registro de artefactos (Artifactory, Nexus…) |
| `security.java_home` | ruta o `null` | `null` | JDK a usar; `null` = detectar |
| `review.post_comments` | bool | `false` | el reviewer publica comentarios en el PR |
| `artifacts_dir` | ruta | `.agentic` | artefactos por historia en `<artifacts_dir>/stories/<KEY>/` |

## Validación

Antes de actuar, cada rol verifica **solo las claves que necesita** (ver la tabla de cada skill de rol). Si falta una clave o tiene un valor no permitido:

- Detente sin hacer cambios.
- Responde: "Falta `<clave>` en `.axet-code/agentic-flow.yaml` (o su valor `<valor>` no es válido). Ejecuta `%agentic-flow-init check` o `%agentic-flow-init edit <sección>`."
- Si estás en modo subagente, devuélvelo como `NEEDS_INPUT` con `gate: config`.

Verifica también que las rutas que vas a usar existen (`repos[].path`, `knowledge.primary`, `rules_dir`); una ruta inexistente se reporta igual que una clave faltante.

## Secretos

- La config guarda **nombres** de variables de entorno, nunca valores.
- Nunca pidas al usuario que pegue un token en el chat. El init crea `.agentic-flow.env` en la raíz con las variables **vacías** (ignorado por git, permisos `600`) para que él las rellene; no lo leas ni lo edites. Si falta una variable, indica cuál definir y remite a `credentials.md`. Alternativa: `~/.bashrc`/`~/.zshrc`. Se carga con `set -a; source .agentic-flow.env; set +a` antes de iniciar el cliente.
- Para comprobar si una variable está definida usa `test -n "$NOMBRE" && echo definida`; nunca `echo $NOMBRE`.
- No incluyas tokens en commits, artefactos, descripciones de PR ni en el archivo de conocimiento.
- Los scripts de `<PLUGIN_ROOT>/scripts/` reciben el **nombre** de la variable (`--token-env`, `--user-env`, `--key-env`) y salen con código 2 si no está definida.
