# agentic-flow (Antigravity)

Plugin nativo de Google Antigravity con un flujo agéntico genérico para cualquier proyecto: refinar historias, planificar, implementar, revisar PRs, generar pruebas E2E, remediar vulnerabilidades y hacer backports.

- **Repositorio:** GitLab, GitHub o Bitbucket, cloud o self-hosted (GitLab self-managed, GitHub Enterprise Server, Bitbucket Data Center).
- **Tracker:** Jira (Cloud o Server/DC), Trello, GitHub Issues, Linear u otro, o ninguno.
- **Acceso a cada integración:** servidor MCP, CLI (`glab`, `gh`) o API con token.
- **Conocimiento del proyecto:** un archivo vivo con la tecnología, la arquitectura y el negocio. Lo genera `/agentic-flow-init` y los agentes lo mantienen al día.

Los **agentes** (`agents/agentic-flow-*.md`) contienen instrucciones de rol, entradas, salidas y compuertas con simetría de ejecución (`mainAgent: true` y `subagent: true`). El comportamiento vive en las **skills** (`skills/agentic-flow-*/SKILL.md`) y los contratos comunes en `core/` (`shared`, `vcs`, `tracker`).

## Requisitos

- Google Antigravity (CLI `agy`, Antigravity 2.0 o IDE).
- Python 3.10 o superior (solo la biblioteca estándar) para los scripts de API.
- git.
- Opcionales, según lo que elijas en el init:
  - `glab` (GitLab) o `gh` (GitHub) para el modo CLI.
  - El servidor MCP del proveedor en `~/.gemini/config/mcp_config.json` para el modo MCP.
  - Para las pruebas E2E generadas: Node.js (Playwright, Cypress, WebdriverIO), Python o Java (Selenium).
  - Para remediar vulnerabilidades: el JDK o Node que usen los repos, y `osv-scanner` si quieres escaneo local.

## Instalación

**a) Instalación global (todos tus proyectos en Antigravity):**

Copia o instala esta carpeta en `~/.gemini/config/plugins/agentic-flow/`:

```bash
rm -rf ~/.gemini/config/plugins/agentic-flow
cp -R /ruta/a/agentic-flow/antigravity ~/.gemini/config/plugins/agentic-flow
```

También puedes instalarlo con la CLI de Antigravity:

```bash
agy plugin validate /ruta/a/agentic-flow/antigravity
agy plugin install /ruta/a/agentic-flow/antigravity
```

> **Importante:** al crear o instalar un directorio de plugin nuevo, **reinicia Antigravity** para que descubra sus skills y agentes.

**b) Instalación por proyecto (versionada con el equipo):**

Copia la carpeta en `.agents/plugins/agentic-flow/` dentro del repositorio o regístrala en `.agents/plugins.json`.

**c) Verificar:** tras reiniciar Antigravity, escribe `/agentic-flow-` en el chat. Deben aparecer `agentic-flow-init`, `agentic-flow-discovery`, `agentic-flow-knowledge`, `agentic-flow-refine`, `agentic-flow-plan`, `agentic-flow-implement`, `agentic-flow-review`, `agentic-flow-test`, `agentic-flow-remediate` y `agentic-flow-backport`, además de los 7 agentes `agentic-flow-*`.

## Configuración

Todo se guarda en un solo archivo, `.agents/agentic-flow.yaml`, en la raíz del proyecto o workspace. Lo crea `/agentic-flow-init`. La referencia completa de claves está en `core/shared/config.md`.

Los accesos (tokens, CLI, conectores) **no hacen falta para ejecutar el init**: se preparan después, con la lista que el init te entrega (ver [Configurar accesos](#configurar-accesos-después-del-init)).

## Primer uso

En la raíz del proyecto (o del workspace con varios repos), abre Antigravity y ejecuta:

```
/agentic-flow-init
```

El init detecta lo que hay (remotes git, stack de cada repo y, si existen, CLIs, servidores MCP y variables) y pregunta de a una cosa, con valores propuestos. Si el directorio está vacío, asume que vas a empezar un proyecto desde cero y te ofrece iniciar el descubrimiento guiado (`/agentic-flow-discovery`) para indagar sobre negocio, aspectos técnicos y riesgos antes de configurar las integraciones. Si algún acceso aún no está preparado no es un problema: queda como pendiente.

1. **Repositorio:** qué herramienta usas (GitLab, GitHub, Bitbucket…), cloud o self-hosted, y qué modo de acceso usarás.
2. **Repos y comandos:** uno o varios, y los comandos de formato, test y build de cada uno.
3. **Ramas:** integración, producción y los patrones de rama de feature, fix y backport.
4. **Tracker:** proveedor, acceso, proyecto o tablero, y los estados reales mapeados a `to_refine`, `ready`, `in_progress`, `in_review` y `done`.
5. **Pruebas:** framework (Playwright, Selenium, Cypress, WebdriverIO u otro), lenguaje, suite existente y modo de login.
6. **Seguridad:** fuentes de vulnerabilidades, alcance y registro de artefactos.
7. **Conocimiento:** adopta un documento existente o genera uno nuevo.
8. **Idioma, carpeta de artefactos y revisión.**

Genera:

- `.agents/agentic-flow.yaml`: la configuración.
- `.agents/rules/`: `story-template.md`, `coding-rules.md`, `review-rules.md`, `testing.md` y `planning.md`, para que los ajustes al proyecto.
- `.agentic-flow.env`: variables vacías para que pegues tus credenciales (ignorado por git).
- El archivo de conocimiento (por defecto `PROJECT_KNOWLEDGE.md`).
- Opcionalmente, un bloque en `AGENTS.md` (o `GEMINI.md`) que indica usar y mantener el archivo de conocimiento.
- `.agentic/` (o el `artifacts_dir` que elijas): artefactos por historia.

Genera la configuración sin pedirte accesos y, al final, te entrega la lista de accesos pendientes y deja `.agentic-flow.env` para pegar tus credenciales (ver abajo).

- `/agentic-flow-init check` (después de preparar los accesos) valida la config, prueba cada integración (solo lectura) y completa los pendientes.
- `/agentic-flow-init edit <sección>` cambia una sola sección (`vcs`, `repos`, `branches`, `tracker`, `testing`, `security`, `knowledge`, `review`).

El init nunca ejecuta operaciones git, nunca escribe tokens (solo crea `.agentic-flow.env` con variables vacías) y nunca modifica la configuración MCP.

Hay ejemplos completos en `examples/`:

- `examples/enterprise-gitlab-jira`: GitLab y Jira vía MCP, cinco repos, Playwright.
- `examples/startup-github-trello`: GitHub vía CLI y Trello vía API.

## Configurar accesos (después del init)

El init termina con la configuración lista y te dice **qué accesos faltan** según las herramientas que elegiste (GitLab o GitHub, Jira o Trello, etc.). Para las que usan API con token, deja en la raíz del proyecto un archivo `.agentic-flow.env` con las variables **vacías** (permisos `600`, y antes lo agrega al `.gitignore`). Solo tienes que:

1. **Pegar los valores** en `.agentic-flow.env` (nunca en el chat). Contiene únicamente las variables de tu configuración.
2. **Cargarlo e iniciar Antigravity desde esa terminal:**

   ```bash
   cd /ruta/al/proyecto
   set -a; source .agentic-flow.env; set +a
   Antigravity
   ```

   Las variables se leen al iniciar: si las pegas con Antigravity abierto, ciérralo y vuelve a abrirlo así. Inicia Antigravity desde esa misma terminal (una app abierta desde el menú no hereda las variables).
3. **Autenticar lo que no usa variables:** `glab auth login` / `gh auth login` para CLI (con `--hostname` en self-hosted) y el servidor MCP o conector si lo elegiste.
4. **Ejecutar `/agentic-flow-init check`.** Valida cada conexión en solo lectura, completa lo que dependía del acceso (estados del tracker, mapeo de herramientas) y marca con ⏳ lo que siga pendiente.

Si no quieres el archivo, el init te entrega la misma lista como checklist en el chat y puedes definir las variables en `~/.zshrc` o `~/.bashrc`. La referencia completa está en `core/shared/credentials.md`.

| Modo | Qué preparar |
|---|---|
| MCP | Configura el servidor en `~/.gemini/config/mcp_config.json` (o desde *Additional Options (...) > MCP Servers*). El init lista los servidores activos y te pide elegir uno. Si el servidor no tiene preset, el init propone el mapeo de sus herramientas y lo guarda en `mcp_tools`. |
| CLI | `glab auth login` / `gh auth login`. Para self-hosted: `glab auth login --hostname gitlab.miempresa.com`, `gh auth login --hostname github.miempresa.com`. |
| API con token | Define las variables de entorno. La config solo guarda el **nombre** de la variable, nunca el valor. |

Variables que el init puede pedirte (eligió nombres propuestos; puedes cambiarlos):

| Variable | Para qué | Permisos mínimos |
|---|---|---|
| `GITLAB_TOKEN` | GitLab: ramas, MRs, pipelines | `api` (`read_api` si solo lees) |
| `GITLAB_VULN_API_TOKEN` | GitLab Vulnerability Report (remediate) | `read_api` con acceso al grupo |
| `GITHUB_TOKEN` | GitHub: PRs, checks, Dependabot, issues | fine-grained: Contents RW, Pull requests RW, Checks/Actions R, Dependabot alerts R, Issues RW si es tu tracker (clásico: `repo`, `security_events`) |
| `BITBUCKET_TOKEN` (+ `BITBUCKET_USER` con auth basic) | Bitbucket: ramas, PRs, pipelines | Cloud: repositorios RW, pull requests RW, pipelines R. DC: HTTP access token con escritura en el repo |
| `JIRA_API_TOKEN` + `JIRA_EMAIL` | Jira Cloud (auth basic) | los permisos de tu usuario en el proyecto |
| `JIRA_API_TOKEN` (solo PAT) | Jira Server/DC (auth bearer) | los permisos de tu usuario en el proyecto |
| `TRELLO_API_KEY` + `TRELLO_TOKEN` | Trello | token con `read,write` sobre el tablero |
| `E2E_BASE_URL` | URL del ambiente para las pruebas generadas | — |

Nunca commitees tokens ni los pegues en el chat. Los scripts los leen del entorno y los ocultan en sus mensajes de error.

## Archivo de conocimiento

Un documento con lo que un agente necesita saber del proyecto: propósito y negocio, arquitectura, componentes, tecnologías, integraciones, reglas de negocio, convenciones, ambientes y decisiones. Se configura en `knowledge.primary`.

- **Modo modular por subdirectorio** (`knowledge.modular: auto | true | false`, `knowledge.module_file: KNOWLEDGE.md`): en proyectos multi-repo o con varios módulos independientes, `PROJECT_KNOWLEDGE.md` funciona como contexto global e índice ligero, y cada subdirectorio con responsabilidad propia tiene su `KNOWLEDGE.md`. Los agentes solo cargan los módulos involucrados en la tarea para ahorrar contexto, y registran cada aprendizaje en su nivel (local o transversal).
- **Generación** (`/agentic-flow-knowledge generate`, también desde el init):
  1. Preguntas iniciales sobre el proyecto.
  2. Análisis de cada repo en paralelo (subagentes `research`).
  3. Elección de estructura (único vs. modular con `KNOWLEDGE.md` por subdirectorio).
  4. Una entrevista para enriquecer lo que el código no dice (negocio, decisiones, problemas conocidos). Respondes hasta que digas "suficiente".
  5. Confirmación del índice y escritura.
- **División** (`/agentic-flow-knowledge split`): migra un `PROJECT_KNOWLEDGE.md` monolítico existente al modo modular (índice global + `KNOWLEDGE.md` por módulo).
- **Mantenimiento:** cada rol, al terminar, agrega o actualiza el archivo correspondiente (módulo local o principal global) **solo** si encontró algo importante, duradero y que no esté ya escrito. No es una bitácora: no registra lo que se hizo, solo lo que conviene saber. Los subagentes en paralelo no editan archivos de conocimiento: devuelven `KNOWLEDGE_CANDIDATES` y la sesión principal los consolida.
- `/agentic-flow-knowledge refresh [<ruta>]` revisa el archivo principal y los módulos (o solo un subdirectorio) contra el estado actual del código.
- `/agentic-flow-knowledge audit [<ruta>]` busca contradicciones, enlaces rotos en el índice, duplicados entre principal y módulos, y secciones vacías.
- `/agentic-flow-knowledge agents-md` agrega o actualiza el bloque en `AGENTS.md` (o `GEMINI.md`).
- Para desactivar el mantenimiento automático: `knowledge.feedback: off`.

## Comandos (Skills)

| Comando | Qué hace |
|---|---|
| `/agentic-flow-init [check \| edit <sección>]` | Configuración guiada (si el directorio está vacío, activa el descubrimiento desde cero) |
| `/agentic-flow-discovery [completar]` | Descubrimiento guiado de negocio, aspectos técnicos y riesgos para proyectos desde cero |
| `/agentic-flow-knowledge [generate \| split \| refresh \| audit \| agents-md]` | Archivo de conocimiento (índice global + `KNOWLEDGE.md` por módulo) |
| `/agentic-flow-refine [<id>]` | Refina un ítem del tracker con el usuario y lo deja listo |
| `/agentic-flow-plan [<KEY>]` | Genera `spec.md` y `plan.md` de una historia |
| `/agentic-flow-implement <KEY>` | Implementa el plan con TDD, abre un PR por repo y genera el plan de pruebas |
| `/agentic-flow-review <PR> [repo]` | Revisa un PR con las reglas del proyecto |
| `/agentic-flow-test <KEY>` | Genera los scripts E2E (no los ejecuta) |
| `/agentic-flow-test results <reporte> [<KEY>]` | Analiza el reporte que ejecutaste |
| `/agentic-flow-remediate [<repo>] [csv=… \| vulns=…]` | Remedia vulnerabilidades (automático o manual) |
| `/agentic-flow-backport [<repo>]` | Sincroniza producción hacia integración |

## Roles (Agentes)

| Agente | Skill | Entrada | Salida |
|---|---|---|---|
| `agentic-flow-refiner` | `agentic-flow-refine` | ítem del tracker | `refinement.md`, ítem actualizado y movido a `ready` |
| `agentic-flow-planner` | `agentic-flow-plan` | historia | `spec.md`, `plan.md` |
| `agentic-flow-implementor` | `agentic-flow-implement` | `plan.md` | rama y PR por repo, `test-plan.md` |
| `agentic-flow-reviewer` | `agentic-flow-review` | PR | revisión con severidades (no edita código) |
| `agentic-flow-tester` | `agentic-flow-test` | `test-plan.md` / reporte | scripts E2E / `test-results.md`, `correction-plan.md` |
| `agentic-flow-vuln-remediator` | `agentic-flow-remediate` | hallazgos de un repo | rama y PR de fix |
| `agentic-flow-backport` | `agentic-flow-backport` | — | rama y PR de backport |

Flujo de una historia: **refiner → planner → implementor → reviewer → tester**. Los artefactos quedan en `<artifacts_dir>/stories/<KEY>/`. Remediate y backport son independientes.

**Compuertas:** antes de cada paso con efecto (crear ramas, mover tarjetas, tocar archivos de build) el rol pide confirmación.

- En la sesión principal, pregunta directamente (`ask_question` o texto).
- Como subagente (`invoke_subagent`), termina con un bloque `NEEDS_INPUT`, la sesión principal te hace las preguntas y lo retoma con `send_message`.

Detalles en `docs/getting-started.md`.

Ningún rol hace merge de un PR.

## Actualizar y validar

- Edita los archivos en la carpeta fuente, valida y sincroniza hacia `~/.gemini/config/plugins/agentic-flow/`:
  ```bash
  python3 scripts/validate_plugin.py .
  python3 -m unittest discover -s scripts/tests
  agy plugin validate .
  ```
- Si cambias la lista de skills o agentes, reinicia Antigravity.

## Desinstalar

Desde el gestor de plugins de Antigravity (deshabilitar o eliminar) o con CLI:

```bash
agy plugin disable agentic-flow
agy plugin uninstall agentic-flow
```

Los archivos del proyecto quedan, por si los quieres conservar o borrar a mano:

- `.agents/agentic-flow.yaml`
- `.agents/rules/`
- el archivo de conocimiento
- el bloque entre `<!-- agentic-flow:knowledge:start -->` y `<!-- agentic-flow:knowledge:end -->` en `AGENTS.md` / `GEMINI.md`
- `artifacts_dir`

## Solución de problemas

| Síntoma | Causa y solución |
|---|---|
| "No encontré `.agents/agentic-flow.yaml`" | Ejecuta `/agentic-flow-init` en la raíz del proyecto. La config se busca subiendo desde el directorio actual. |
| Las skills o agentes no aparecen tras instalar | Reinicia Antigravity (un directorio de plugin nuevo solo se descubre al arrancar). |
| El init dice ⏳ pendiente aunque ya pegué el valor | Antigravity lee las variables al iniciar. Ciérralo y ábrelo desde la terminal donde ejecutaste `set -a; source .agentic-flow.env; set +a`, y repite `/agentic-flow-init check`. |
| Un script termina con código 2 | Falta configuración o la variable de entorno no está definida en la sesión. Exporta la variable y reinicia Antigravity. |
| Un script termina con código 3, o error 401/403 | El token es inválido, expiró o le faltan permisos (ver [Configurar accesos](#configurar-accesos-después-del-init)). En self-hosted, revisa `host` y `deployment`. |
| El servidor MCP no aparece o no responde | Revisa `~/.gemini/config/mcp_config.json` o *Additional Options (...) > MCP Servers*. Si no está disponible, cambia ese acceso a cli o api con `/agentic-flow-init edit vcs` (o `tracker`). |
| "Herramienta MCP sin mapeo" | El servidor no tiene preset, o cambió los nombres de sus herramientas. Ejecuta `/agentic-flow-init edit vcs` (o `tracker`) para rehacer `mcp_tools`. |
| Las pruebas generadas no encuentran la URL | Define `E2E_BASE_URL` (o la variable de `testing.base_url_env`) antes de ejecutarlas. |
