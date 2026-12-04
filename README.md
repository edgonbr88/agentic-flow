# agentic-flow

Flujo de desarrollo agéntico genérico para cualquier proyecto (refinar historias, planificar, implementar con TDD, revisar PRs/MRs, generar pruebas E2E, remediar vulnerabilidades y hacer backports), empaquetado como plugin nativo para **Google Antigravity** y **Claude Code**.

- **Repositorio (VCS):** GitLab, GitHub o Bitbucket (cloud o self-hosted: GitLab self-managed, GitHub Enterprise Server, Bitbucket Data Center).
- **Tracker:** Jira (Cloud o Server/DC), Trello, GitHub Issues, Linear, otro o ninguno.
- **Modos de acceso:** servidor MCP, CLI (`glab`, `gh`) o API con token (solo se guardan nombres de variables de entorno, nunca secretos).
- **Conocimiento vivo:** mantiene un documento base del proyecto (`PROJECT_KNOWLEDGE.md` o el que elijas) con registro selectivo.

## Estructura del repositorio

```text
agentic-flow/
├── README.md        # Esta guía general de instalación y configuración
├── antigravity/     # Plugin nativo para Google Antigravity
└── claude-code/     # Plugin nativo para Claude Code
```

| Aspecto | Google Antigravity (`antigravity/`) | Claude Code (`claude-code/`) |
|---|---|---|
| **Manifiesto** | `antigravity/plugin.json` | `claude-code/.claude-plugin/plugin.json` + `marketplace.json` |
| **Slash commands (skills)** | `/agentic-flow-<skill>` (ej. `/agentic-flow-init`, `/agentic-flow-plan`) | `/agentic-flow:<skill>` (ej. `/agentic-flow:init`, `/agentic-flow:plan`) |
| **Agentes** | `agentic-flow-<rol>` (`mainAgent: true`, `subagent: true`) | `agentic-flow:<rol>` |
| **Config en proyecto destino** | `.agents/agentic-flow.yaml` y `.agents/rules/` | `.claude/agentic-flow.yaml` y `.claude/rules/` |
| **Regla de conocimiento** | Bloque en `AGENTS.md` o `GEMINI.md` | Bloque en `CLAUDE.md` |
| **Documentación detallada** | [`antigravity/README.md`](./antigravity/README.md) | [`claude-code/README.md`](./claude-code/README.md) |

---

## Requisitos comunes

- **Python 3.10+** (solo biblioteca estándar) para los scripts de API (`scripts/*.py`).
- **git**.
- **Opcionales según tu proyecto:**
  - `glab` (GitLab) o `gh` (GitHub) si usas el modo CLI.
  - Servidor MCP del proveedor si usas el modo MCP.
  - Node.js (Playwright, Cypress, WebdriverIO), Python o Java (Selenium) para ejecutar las pruebas E2E generadas.
  - JDK / Node de tus repos y `osv-scanner` si usas remediación con escaneo local.

---

## 1. Preparar accesos (antes de ejecutar `init`)

Elige el modo de acceso que quieras usar para repositorio (`vcs`) y tracker (`tracker`):

| Modo | Qué preparar |
|---|---|
| **MCP** | **Antigravity:** agrega el servidor en `~/.gemini/config/mcp_config.json` o desde *Additional Options (...) > MCP Servers*. **Claude Code:** agrega con `claude mcp add …` o activa el conector en `claude.ai`. |
| **CLI** | Ejecuta `glab auth login` o `gh auth login` (con `--hostname <host>` si es self-hosted). |
| **API con token** | Exporta las variables de entorno antes de iniciar tu cliente. La configuración solo guarda el **nombre** de la variable, nunca el valor. |

Variables de entorno sugeridas para el modo API (puedes elegir otros nombres durante el `init`):

| Variable | Uso | Permisos mínimos |
|---|---|---|
| `GITLAB_TOKEN` | GitLab: ramas, MRs, pipelines | `api` (`read_api` si solo lees) |
| `GITLAB_VULN_API_TOKEN` | GitLab Vulnerability Report (`remediate`) | `read_api` con acceso al grupo |
| `GITHUB_TOKEN` | GitHub: PRs, checks, Dependabot, issues | Fine-grained: Contents RW, Pull requests RW, Checks/Actions R, Dependabot alerts R (Issues RW si es tracker) |
| `BITBUCKET_TOKEN` (+ `BITBUCKET_USER` con `basic`) | Bitbucket: ramas, PRs, pipelines | Cloud: repos RW, PRs RW, pipelines R; DC: HTTP access token con escritura |
| `JIRA_API_TOKEN` + `JIRA_EMAIL` | Jira Cloud (`basic`) | Permisos de tu usuario en el proyecto |
| `JIRA_API_TOKEN` (PAT) | Jira Server/DC (`bearer`) | Permisos de tu usuario en el proyecto |
| `TRELLO_API_KEY` + `TRELLO_TOKEN` | Trello (`key-token`) | Token con `read,write` sobre el tablero |
| `E2E_BASE_URL` | URL base del ambiente para pruebas E2E | — |

Dónde definirlas (nunca dentro de un repo git ni en el chat):
- En `~/.bashrc` o `~/.zshrc` (`export GITHUB_TOKEN=…`).
- O en un archivo `.env` **fuera de cualquier repo git** con permisos `600`, cargado antes de abrir Antigravity o Claude Code: `set -a; source /ruta/.env; set +a`.

---

## 2. Instalación y configuración en Google Antigravity

### Instalación

**a) Global (disponible en todos tus proyectos):**

Copia la carpeta `antigravity/` a `~/.gemini/config/plugins/agentic-flow/`:

```bash
rm -rf ~/.gemini/config/plugins/agentic-flow
cp -R /ruta/a/agentic-flow/antigravity ~/.gemini/config/plugins/agentic-flow
```

O instala mediante la CLI de Antigravity:

```bash
agy plugin validate /ruta/a/agentic-flow/antigravity
agy plugin install /ruta/a/agentic-flow/antigravity
```

> **Importante:** al crear o instalar un directorio de plugin nuevo, **reinicia Antigravity** para que descubra las skills y los agentes.

**b) Por proyecto (compartido con el equipo en git):**

Copia `antigravity/` en `.agents/plugins/agentic-flow/` dentro del repositorio o regístralo en `.agents/plugins.json`.

### Verificación y configuración de un proyecto

1. Tras reiniciar Antigravity, escribe `/agentic-flow-` en el chat: deben listarse las 9 skills (`agentic-flow-init`, `agentic-flow-knowledge`, `agentic-flow-refine`, `agentic-flow-plan`, `agentic-flow-implement`, `agentic-flow-review`, `agentic-flow-test`, `agentic-flow-remediate`, `agentic-flow-backport`) y los 7 agentes `agentic-flow-*`.
2. Abre la raíz del proyecto (o del workspace multi-repo) y ejecuta:
   ```text
   /agentic-flow-init
   ```
3. Responde el asistente interactivo. Generará:
   - `.agents/agentic-flow.yaml` (configuración del proyecto).
   - `.agents/rules/` (`coding-rules.md`, `review-rules.md`, `story-template.md`, `testing.md`, `planning.md`).
   - `PROJECT_KNOWLEDGE.md` (o el archivo existente que adoptes).
   - Opcionalmente, el bloque de mantenimiento de conocimiento en `AGENTS.md` o `GEMINI.md` (`/agentic-flow-knowledge agents-md`).
4. Valida las conexiones en modo solo lectura:
   ```text
   /agentic-flow-init check
   ```
   Para ajustar una sola sección más adelante: `/agentic-flow-init edit <vcs|repos|branches|tracker|testing|security|knowledge|review>`.

### Actualizar o desinstalar en Antigravity

- **Actualizar:** sincroniza de nuevo `antigravity/` hacia `~/.gemini/config/plugins/agentic-flow/` y reinicia Antigravity si cambiaste la lista de skills o agentes.
- **Desinstalar:** desde el gestor de plugins de Antigravity o con `agy plugin disable agentic-flow && agy plugin uninstall agentic-flow`.

Guía completa y solución de problemas: [`antigravity/README.md`](./antigravity/README.md) y [`antigravity/docs/getting-started.md`](./antigravity/docs/getting-started.md).

---

## 3. Instalación y configuración en Claude Code

### Instalación

**a) Desde marketplace local:**

```bash
claude plugin marketplace add /ruta/a/agentic-flow/claude-code
claude plugin install agentic-flow@agentic-flow-local
```

También puedes hacerlo dentro de una sesión con `/plugin` (pestaña de marketplaces).

**b) Probar sin instalar:**

```bash
claude --plugin-dir /ruta/a/agentic-flow/claude-code
```

### Verificación y configuración de un proyecto

1. En una sesión de Claude Code escribe `/agentic-flow:`: deben aparecer `init`, `knowledge`, `refine`, `plan`, `implement`, `review`, `test`, `remediate` y `backport`. `/agents` debe listar los 7 agentes `agentic-flow:*`.
2. Abre Claude Code en la raíz del proyecto (o workspace multi-repo) y ejecuta:
   ```text
   /agentic-flow:init
   ```
3. Responde el asistente. Generará:
   - `.claude/agentic-flow.yaml` (configuración del proyecto).
   - `.claude/rules/` (`coding-rules.md`, `review-rules.md`, `story-template.md`, `testing.md`, `planning.md`).
   - `PROJECT_KNOWLEDGE.md` (o el archivo existente que adoptes).
   - Opcionalmente, el bloque de mantenimiento de conocimiento en `CLAUDE.md` (`/agentic-flow:knowledge claude-md`).
4. Valida las conexiones en modo solo lectura:
   ```text
   /agentic-flow:init check
   ```
   Para ajustar una sola sección: `/agentic-flow:init edit <vcs|repos|branches|tracker|testing|security|knowledge|review>`.

### Actualizar o desinstalar en Claude Code

- **Actualizar (marketplace local):**
  ```bash
  claude plugin marketplace update agentic-flow-local
  claude plugin update agentic-flow@agentic-flow-local
  ```
  Dentro de una sesión, `/reload-plugins` recarga sin reiniciar.
- **Desinstalar:**
  ```bash
  claude plugin uninstall agentic-flow@agentic-flow-local
  claude plugin marketplace remove agentic-flow-local
  ```

Guía completa y solución de problemas: [`claude-code/README.md`](./claude-code/README.md) y [`claude-code/docs/getting-started.md`](./claude-code/docs/getting-started.md).

---

## 4. Comandos y flujo de trabajo

Flujo de una historia: **refiner → planner → implementor → reviewer → tester** (los artefactos se guardan en `<artifacts_dir>/stories/<KEY>/`). `remediate` y `backport` son independientes. Ningún rol hace merge de un PR/MR.

| Acción | Antigravity | Claude Code |
|---|---|---|
| Configuración guiada | `/agentic-flow-init [check \| edit <sección>]` | `/agentic-flow:init [check \| edit <sección>]` |
| Base de conocimiento | `/agentic-flow-knowledge [generate \| refresh \| audit \| agents-md]` | `/agentic-flow:knowledge [generate \| refresh \| audit \| claude-md]` |
| Refinar ítem del tracker | `/agentic-flow-refine [<id>]` | `/agentic-flow:refine [<id>]` |
| Planificar historia (`spec.md`, `plan.md`) | `/agentic-flow-plan [<KEY>]` | `/agentic-flow:plan [<KEY>]` |
| Implementar plan con TDD y abrir PR | `/agentic-flow-implement <KEY>` | `/agentic-flow:implement <KEY>` |
| Revisar PR/MR (solo lectura) | `/agentic-flow-review <PR> [repo]` | `/agentic-flow:review <PR> [repo]` |
| Generar scripts E2E (sin ejecutar) | `/agentic-flow-test <KEY>` | `/agentic-flow:test <KEY>` |
| Analizar reporte E2E | `/agentic-flow-test results <reporte> [<KEY>]` | `/agentic-flow:test results <reporte> [<KEY>]` |
| Remediación de vulnerabilidades | `/agentic-flow-remediate [<repo>] [csv=… \| vulns=…]` | `/agentic-flow:remediate [<repo>] [csv=… \| vulns=…]` |
| Backport producción → integración | `/agentic-flow-backport [<repo>]` | `/agentic-flow:backport [<repo>]` |

También puedes iniciar desde ejemplos prearmados en `antigravity/examples/` o `claude-code/examples/` (`enterprise-gitlab-jira` para GitLab + Jira vía MCP, y `startup-github-trello` para GitHub vía CLI + Trello vía API).

---

## 5. Validar y probar los plugins (desarrollo)

**Antigravity:**

```bash
cd antigravity
python3 scripts/validate_plugin.py .
python3 -m unittest discover -s scripts/tests
agy plugin validate .
```

**Claude Code:**

```bash
cd claude-code
python3 scripts/validate_plugin.py .
python3 -m unittest discover -s scripts/tests
claude plugin validate .
```
