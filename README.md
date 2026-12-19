# agentic-flow

Flujo de desarrollo agéntico genérico para cualquier proyecto (refinar historias, planificar, implementar con TDD, revisar PRs/MRs, generar pruebas E2E, remediar vulnerabilidades y hacer backports), empaquetado como plugin nativo para **Google Antigravity**, **Claude Code** y **Codex**, y como paquete instalable para **aXet.code**.

- **Repositorio (VCS):** GitLab, GitHub o Bitbucket (cloud o self-hosted: GitLab self-managed, GitHub Enterprise Server, Bitbucket Data Center).
- **Tracker:** Jira (Cloud o Server/DC), Trello, GitHub Issues, Linear, otro o ninguno.
- **Modos de acceso:** servidor MCP o conector, CLI (`glab`, `gh`) o API con token. Se preparan **después** del `init` (solo se guardan nombres de variables de entorno, nunca secretos).
- **Conocimiento vivo (modular por subdirectorio):** mantiene un documento principal (`PROJECT_KNOWLEDGE.md` o el que elijas) como contexto global e índice, y archivos `KNOWLEDGE.md` por módulo/subdirectorio que se cargan bajo demanda solo cuando la tarea los involucra.

## Estructura del repositorio

```text
agentic-flow/
├── README.md        # Esta guía general de instalación y configuración
├── antigravity/     # Plugin nativo para Google Antigravity
├── claude-code/     # Plugin nativo para Claude Code
├── codex/           # Plugin y agentes TOML para Codex
└── axet-code/       # Skills y agentes instalables para aXet.code (install.py)
```

| Aspecto | Google Antigravity (`antigravity/`) | Claude Code (`claude-code/`) | Codex (`codex/`) | aXet.code (`axet-code/`) |
|---|---|---|---|---|
| **Manifiesto** | `plugin.json` | `.claude-plugin/plugin.json` + `marketplace.json` | `plugin.json` + `.agents/plugins/marketplace.json` | Sin manifiesto (no hay plugins): `install.py` |
| **Skills** | `/agentic-flow-<skill>` | `/agentic-flow:<skill>` | `$agentic-flow:<skill>` (seleccionar desde `$` o `/skills`) | `%agentic-flow-<skill>` |
| **Agentes** | `agentic-flow-<rol>` (`mainAgent`, `subagent`) | `agentic-flow:<rol>` | `agentic-flow-<rol>` en archivos TOML; instalación separada | `agentic-flow-<rol>` en Markdown (`&agentic-flow-<rol>`); los instala `install.py` |
| **Config en proyecto destino** | `.agents/agentic-flow.yaml` y `.agents/rules/` | `.claude/agentic-flow.yaml` y `.claude/rules/` | `.codex/agentic-flow.yaml` y `.codex/rules/` | `.axet-code/agentic-flow.yaml` y `.axet-code/rules/` |
| **Regla de conocimiento** | Bloque en `AGENTS.md` o `GEMINI.md` | Bloque en `CLAUDE.md` | Bloque propio en `AGENTS.md` | Bloque propio en `AGENTS.md` |
| **Documentación detallada** | [Antigravity](./antigravity/README.md) | [Claude Code](./claude-code/README.md) | [Codex](./codex/README.md) | [aXet.code](./axet-code/README.md) |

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

## Orden de trabajo

1. **Instalar** el plugin de tu cliente (secciones 1 a 4).
2. **Ejecutar `init`** en la raíz del proyecto: responde qué herramientas usas; no necesitas tokens todavía.
3. **Configurar accesos** con la lista que entrega el `init` (sección 5).
4. **Ejecutar `init check`** para validar y completar lo pendiente.

---

## 1. Instalación y configuración en Google Antigravity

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

1. Tras reiniciar Antigravity, escribe `/agentic-flow-` en el chat: deben listarse las 10 skills (`agentic-flow-init`, `agentic-flow-discovery`, `agentic-flow-knowledge`, `agentic-flow-refine`, `agentic-flow-plan`, `agentic-flow-implement`, `agentic-flow-review`, `agentic-flow-test`, `agentic-flow-remediate`, `agentic-flow-backport`) y los 7 agentes `agentic-flow-*`.
2. Abre la raíz del proyecto (o del workspace multi-repo) y ejecuta:
   ```text
   /agentic-flow-init
   ```
3. Responde el asistente interactivo (qué herramientas usas, repos, ramas…; no necesita accesos). Generará:
   - `.agents/agentic-flow.yaml` (configuración del proyecto).
   - `.agents/rules/` (`coding-rules.md`, `review-rules.md`, `story-template.md`, `testing.md`, `planning.md`).
   - `PROJECT_KNOWLEDGE.md` (o el archivo existente que adoptes).
   - `.agentic-flow.env` (variables vacías para pegar tus credenciales; ignorado por git).
   - Opcionalmente, el bloque de mantenimiento de conocimiento en `AGENTS.md` o `GEMINI.md` (`/agentic-flow-knowledge agents-md`).
4. Cuando hayas preparado los accesos pendientes ([sección 5](#5-configurar-accesos-después-del-init)), valida las conexiones en modo solo lectura:
   ```text
   /agentic-flow-init check
   ```
   Para ajustar una sola sección más adelante: `/agentic-flow-init edit <vcs|repos|branches|tracker|testing|security|knowledge|review>`.

### Actualizar o desinstalar en Antigravity

- **Actualizar:** sincroniza de nuevo `antigravity/` hacia `~/.gemini/config/plugins/agentic-flow/` y reinicia Antigravity si cambiaste la lista de skills o agentes.
- **Desinstalar:** desde el gestor de plugins de Antigravity o con `agy plugin disable agentic-flow && agy plugin uninstall agentic-flow`.

Guía completa y solución de problemas: [`antigravity/README.md`](./antigravity/README.md) y [`antigravity/docs/getting-started.md`](./antigravity/docs/getting-started.md).

---

## 2. Instalación y configuración en Claude Code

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

1. En una sesión de Claude Code escribe `/agentic-flow:`: deben aparecer `init`, `discovery`, `knowledge`, `refine`, `plan`, `implement`, `review`, `test`, `remediate` y `backport`. `/agents` debe listar los 7 agentes `agentic-flow:*`.
2. Abre Claude Code en la raíz del proyecto (o workspace multi-repo) y ejecuta:
   ```text
   /agentic-flow:init
   ```
3. Responde el asistente (qué herramientas usas, repos, ramas…; no necesita accesos). Generará:
   - `.claude/agentic-flow.yaml` (configuración del proyecto).
   - `.claude/rules/` (`coding-rules.md`, `review-rules.md`, `story-template.md`, `testing.md`, `planning.md`).
   - `PROJECT_KNOWLEDGE.md` (o el archivo existente que adoptes).
   - `.agentic-flow.env` (variables vacías para pegar tus credenciales; ignorado por git).
   - Opcionalmente, el bloque de mantenimiento de conocimiento en `CLAUDE.md` (`/agentic-flow:knowledge claude-md`).
4. Cuando hayas preparado los accesos pendientes ([sección 5](#5-configurar-accesos-después-del-init)), valida las conexiones en modo solo lectura:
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

## 3. Instalación y configuración en Codex

### Instalar el plugin

Requiere un Codex local que admita `codex plugin` y marketplaces (comandos
verificados en CLI 0.172.0). Desde la terminal:

```bash
codex plugin marketplace add /ruta/a/agentic-flow/codex
codex plugin add agentic-flow@agentic-flow-codex-local
```

También puedes usar `/plugins` después de registrar el marketplace. Abre una sesión
nueva; en la app de escritorio, reinicia si la fuente nueva no aparece. Usa `/skills`
o escribe `$` en el chat y selecciona `agentic-flow:init`. Deben aparecer las diez
skills con el prefijo `agentic-flow:` agregado por Codex.

### Instalar los siete agentes (opcional)

El plugin distribuye las skills. Los agentes se registran por separado en el
proyecto:

```bash
python3 /ruta/a/agentic-flow/codex/scripts/install_agents.py --project /ruta/al/proyecto --dry-run
python3 /ruta/a/agentic-flow/codex/scripts/install_agents.py --project /ruta/al/proyecto
```

Para instalarlos globalmente, usa `--global` en lugar de `--project`. El instalador
preserva archivos distintos existentes y no modifica modelos, permisos ni MCP.
Abre otra sesión tras instalarlos. Si no hay delegación disponible, las skills
pueden trabajar secuencialmente.

### Configurar un proyecto

Desde la raíz del proyecto o workspace, escribe en el **chat de Codex**:

```text
$agentic-flow:init
```

No necesitas accesos para ejecutarlo. Cuando hayas preparado los pendientes ([sección 5](#5-configurar-accesos-después-del-init)), valida con `$agentic-flow:init check`.

El asistente genera `.codex/agentic-flow.yaml`, `.codex/rules/` y `.agentic-flow.env` (variables vacías), independientes de
las configuraciones de Claude Code y Antigravity. Cada skill lee sus reglas
explícitamente. También crea o adopta el conocimiento del proyecto y puede agregar
su bloque a `AGENTS.md` con `$agentic-flow:knowledge agents-md`.

Para editar una sección: `$agentic-flow:init edit tracker` (también `vcs`, `repos`,
`branches`, `testing`, `security`, `knowledge` o `review`). El YAML configura el
flujo; `.codex/config.toml` sigue siendo la configuración nativa de Codex.

### Actualizar o desinstalar

Tras actualizar los archivos fuente, refresca el catálogo y reinstala su copia:

```bash
codex plugin marketplace upgrade agentic-flow-codex-local
codex plugin remove agentic-flow@agentic-flow-codex-local
codex plugin add agentic-flow@agentic-flow-codex-local
```

Actualiza los agentes con el mismo instalador; usa `--overwrite` solo después de
revisar las diferencias. Para desinstalar, ejecuta `codex plugin remove` con el
identificador anterior y `codex plugin marketplace remove agentic-flow-codex-local`.
Los agentes y archivos del proyecto se conservan para retirarlos por separado.

Guía completa, configuración nativa opcional y solución de problemas:
[codex/README.md](./codex/README.md) y
[codex/docs/getting-started.md](./codex/docs/getting-started.md).

---

## 4. Instalación y configuración en aXet.code

aXet.code no tiene plugins ni marketplace local: `install.py` copia las skills y los agentes a `.axet-code/` (o a la carpeta global) y deja `core/`, `scripts/` y `templates/` en `.axet-code/agentic-flow/`, con las rutas ya resueltas.

```bash
python3 /ruta/a/agentic-flow/axet-code/install.py --project /ruta/al/proyecto --dry-run
python3 /ruta/a/agentic-flow/axet-code/install.py --project /ruta/al/proyecto   # o --global
```

Abre una sesión nueva y ejecuta `%agentic-flow-init` en la raíz del proyecto; no necesitas accesos para ello. Cuando hayas preparado los pendientes ([sección 5](#5-configurar-accesos-después-del-init)), valida con `%agentic-flow-init check`. Los conectores se habilitan en aXet Agentic; CLI y API funcionan igual que en los demás clientes.

Guía completa y solución de problemas: [`axet-code/README.md`](./axet-code/README.md) y [`axet-code/docs/getting-started.md`](./axet-code/docs/getting-started.md).

---

## 5. Configurar accesos (después del `init`)

El `init` **no necesita accesos previos**. Primero instalas el plugin y ejecutas el `init`: detecta tu proyecto, te pregunta qué herramientas usas (GitLab o GitHub, Jira o Trello, etc.) y cómo accederás a ellas, y deja `agentic-flow.yaml` listo. Al terminar te entrega la lista de accesos pendientes y, en la raíz del proyecto, un `.agentic-flow.env` con las variables **vacías** (permisos `600`; antes lo agrega al `.gitignore` y comprueba que git lo ignora). Solo tienes que:

1. **Pegar los valores** en `.agentic-flow.env` (nunca en el chat ni en la configuración). Contiene solo las variables de tu configuración.
2. **Cargarlo e iniciar tu cliente desde esa terminal** (las variables se leen al iniciar; una app abierta desde el menú no las hereda):
   ```bash
   cd /ruta/al/proyecto
   set -a; source .agentic-flow.env; set +a
   claude   # o codex, axet-code; en Antigravity, ábrelo desde esta terminal
   ```
3. **Autenticar lo que no usa variables:** CLI con `glab auth login` / `gh auth login` (con `--hostname <host>` si es self-hosted) y, si elegiste MCP o conector, habilitarlo.
4. **Ejecutar `init check`.** Valida cada conexión en solo lectura, completa lo que dependía del acceso (estados del tracker, mapeo de herramientas) y marca con ⏳ lo que siga pendiente.

Si prefieres no crear el archivo, el `init` te entrega la misma lista como checklist y puedes definir las variables en `~/.bashrc` o `~/.zshrc`.

| Modo | Qué preparar |
|---|---|
| **MCP / conector** | **Antigravity:** agrega el servidor en `~/.gemini/config/mcp_config.json` o desde *Additional Options (...) > MCP Servers*. **Claude Code:** agrega con `claude mcp add …` o activa el conector en `claude.ai`. **Codex:** registra el servidor con `codex mcp add` o en `[mcp_servers.<nombre>]` de su `config.toml`. **aXet.code:** el conector se habilita en aXet Agentic y se asigna al agente (`connectors:`). |
| **CLI** | Ejecuta `glab auth login` o `gh auth login` (con `--hostname <host>` si es self-hosted). |
| **API con token** | Pega el valor en `.agentic-flow.env`. La configuración solo guarda el **nombre** de la variable, nunca el valor. |

Variables que el `init` puede pedirte (propone estos nombres; puedes elegir otros):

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

Protección extra: en aXet.code el `init` añade `.agentic-flow.env` a `.axetcode-denylist`; en Claude Code puedes bloquear su lectura con `permissions.deny: ["Read(./.agentic-flow.env)"]` en `.claude/settings.json`. Referencia completa: `core/shared/credentials.md` (`skills/shared/credentials.md` en Claude Code).

---

## 6. Comandos y flujo de trabajo

Flujo de una historia: **refiner → planner → implementor → reviewer → tester** (los artefactos se guardan en `<artifacts_dir>/stories/<KEY>/`). `remediate` y `backport` son independientes. Ningún rol hace merge de un PR/MR.

| Acción | Antigravity | Claude Code | Codex | aXet.code |
|---|---|---|---|---|
| Configuración guiada (si el directorio está vacío, activa el descubrimiento desde cero) | `/agentic-flow-init [check \| edit <sección>]` | `/agentic-flow:init [check \| edit <sección>]` | `$agentic-flow:init [check \| edit <sección>]` | `%agentic-flow-init [check \| edit <sección>]` |
| Descubrimiento de proyecto desde cero (negocio, técnico y riesgos) | `/agentic-flow-discovery [completar]` | `/agentic-flow:discovery [completar]` | `$agentic-flow:discovery [completar]` | `%agentic-flow-discovery [completar]` |
| Base de conocimiento (índice global + `KNOWLEDGE.md` por módulo) | `/agentic-flow-knowledge [generate \| split \| refresh \| audit \| agents-md]` | `/agentic-flow:knowledge [generate \| split \| refresh \| audit \| claude-md]` | `$agentic-flow:knowledge [generate \| split \| refresh \| audit \| agents-md]` | `%agentic-flow-knowledge [generate \| split \| refresh \| audit \| agents-md]` |
| Refinar ítem del tracker | `/agentic-flow-refine [<id>]` | `/agentic-flow:refine [<id>]` | `$agentic-flow:refine [<id>]` | `%agentic-flow-refine [<id>]` |
| Planificar historia (`spec.md`, `plan.md`) | `/agentic-flow-plan [<KEY>]` | `/agentic-flow:plan [<KEY>]` | `$agentic-flow:plan [<KEY>]` | `%agentic-flow-plan [<KEY>]` |
| Implementar plan con TDD y abrir PR | `/agentic-flow-implement <KEY>` | `/agentic-flow:implement <KEY>` | `$agentic-flow:implement <KEY>` | `%agentic-flow-implement <KEY>` |
| Revisar PR/MR (solo lectura) | `/agentic-flow-review <PR> [repo]` | `/agentic-flow:review <PR> [repo]` | `$agentic-flow:review <PR> [repo]` | `%agentic-flow-review <PR> [repo]` |
| Generar scripts E2E (sin ejecutar) | `/agentic-flow-test <KEY>` | `/agentic-flow:test <KEY>` | `$agentic-flow:test <KEY>` | `%agentic-flow-test <KEY>` |
| Analizar reporte E2E | `/agentic-flow-test results <reporte> [<KEY>]` | `/agentic-flow:test results <reporte> [<KEY>]` | `$agentic-flow:test results <reporte> [<KEY>]` | `%agentic-flow-test results <reporte> [<KEY>]` |
| Remediación de vulnerabilidades | `/agentic-flow-remediate [<repo>] [csv=… \| vulns=…]` | `/agentic-flow:remediate [<repo>] [csv=… \| vulns=…]` | `$agentic-flow:remediate [<repo>] [csv=… \| vulns=…]` | `%agentic-flow-remediate [<repo>] [csv=… \| vulns=…]` |
| Backport producción → integración | `/agentic-flow-backport [<repo>]` | `/agentic-flow:backport [<repo>]` | `$agentic-flow:backport [<repo>]` | `%agentic-flow-backport [<repo>]` |

También puedes iniciar desde ejemplos prearmados en `antigravity/examples/`, `claude-code/examples/`, `codex/examples/` o `axet-code/examples/` (`enterprise-gitlab-jira` para GitLab + Jira vía MCP, y `startup-github-trello` para GitHub vía CLI + Trello vía API).

---

## 7. Validar y probar los plugins (desarrollo)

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

**Codex:**

```bash
cd codex
python3 -m venv /tmp/agentic-flow-codex-dev
/tmp/agentic-flow-codex-dev/bin/python -m pip install -r scripts/requirements-dev.txt
/tmp/agentic-flow-codex-dev/bin/python scripts/validate_plugin.py .
/tmp/agentic-flow-codex-dev/bin/python -m unittest discover -s scripts/tests
```

**aXet.code:**

```bash
cd axet-code
python3 -m venv /tmp/agentic-flow-axet-dev
/tmp/agentic-flow-axet-dev/bin/python -m pip install -r scripts/requirements-dev.txt
/tmp/agentic-flow-axet-dev/bin/python scripts/validate_plugin.py .
/tmp/agentic-flow-axet-dev/bin/python -m unittest discover -s scripts/tests
```

Las dependencias adicionales de Codex y aXet.code son solo para validar YAML/TOML durante el
desarrollo; sus scripts de API y el instalador usan la biblioteca estándar.
