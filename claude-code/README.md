# agentic-flow

Plugin de Claude Code con un flujo agéntico genérico para cualquier proyecto: refinar
historias, planificar, implementar, revisar PRs, generar pruebas E2E, remediar
vulnerabilidades y hacer backports.

- **Repositorio:** GitLab, GitHub o Bitbucket, cloud o self-hosted (GitLab self-managed,
  GitHub Enterprise Server, Bitbucket Data Center).
- **Tracker:** Jira (Cloud o Server/DC), Trello, GitHub Issues, Linear u otro, o ninguno.
- **Acceso a cada integración:** servidor MCP o conector, CLI (`glab`, `gh`) o API con token.
- **Conocimiento del proyecto:** un archivo vivo con la tecnología, la arquitectura y el
  negocio. Lo genera el init y los agentes lo mantienen al día.

Los **agentes** contienen solo instrucciones de acción (rol, entradas, salidas,
compuertas). El comportamiento está en las **skills**, que también puedes invocar
directamente como comandos.

## Requisitos

- Claude Code (probado con 2.1.336).
- Python 3.10 o superior (solo la biblioteca estándar) para los scripts de API.
- git.
- Opcionales, según lo que elijas en el init:
  - `glab` (GitLab) o `gh` (GitHub) para el modo CLI.
  - El servidor MCP o conector del proveedor para el modo MCP.
  - Para las pruebas E2E generadas: Node.js (Playwright, Cypress, WebdriverIO), Python o
    Java (Selenium).
  - Para remediar vulnerabilidades: el JDK o Node que usen los repos, y `osv-scanner` si
    quieres escaneo local.

## Instalación

**a) Desde una ruta local (marketplace local):**

```bash
claude plugin marketplace add /ruta/a/agentic-flow/claude-code
claude plugin install agentic-flow@agentic-flow-local
```

También puedes hacerlo dentro de una sesión con `/plugin` (pestaña de marketplaces).

**b) Probar sin instalar:**

```bash
claude --plugin-dir /ruta/a/agentic-flow/claude-code
```

**c) Verificar:** en una sesión escribe `/agentic-flow:`. El menú debe mostrar `init`,
`discovery`, `knowledge`, `refine`, `plan`, `implement`, `review`, `test`, `remediate` y
`backport`. `/agents` debe listar los agentes `agentic-flow:*`.

## Configuración

Todo se guarda en un solo archivo, `.claude/agentic-flow.yaml`, en la raíz del proyecto
o workspace. Lo crea `/agentic-flow:init`. La referencia completa de claves está en
`skills/shared/config.md`.

Los accesos (tokens, CLI, conectores) **no hacen falta para ejecutar el init**: se preparan después, con la lista que el init te entrega (ver [Configurar accesos](#configurar-accesos-después-del-init)).

## Primer uso

En la raíz del proyecto (o del workspace con varios repos), abre Claude Code y ejecuta:

```
/agentic-flow:init
```

El init detecta lo que hay (remotes git, stack de cada repo y, si existen, CLIs, servidores MCP
y variables) y pregunta de a una cosa, con valores propuestos. Si el directorio está vacío,
asume que vas a empezar un proyecto desde cero y ofrece iniciar el descubrimiento guiado
(`/agentic-flow:discovery`) para indagar sobre negocio, aspectos técnicos y riesgos antes de
configurar las integraciones. Si algún acceso aún no está preparado no es un problema: queda
como pendiente.

1. **Repositorio:** qué herramienta usas (GitLab, GitHub, Bitbucket…), cloud o self-hosted, y qué modo de acceso usarás.
2. **Repos y comandos:** uno o varios, y los comandos de formato, test y build de cada uno.
3. **Ramas:** integración, producción y los patrones de rama de feature, fix y backport.
4. **Tracker:** proveedor, acceso, proyecto o tablero, y los estados reales mapeados a
   `to_refine`, `ready`, `in_progress`, `in_review` y `done`.
5. **Pruebas:** framework (Playwright, Selenium, Cypress, WebdriverIO u otro), lenguaje,
   suite existente y modo de login.
6. **Seguridad:** fuentes de vulnerabilidades, alcance y registro de artefactos.
7. **Conocimiento:** adopta un documento existente o genera uno nuevo (ver la sección
   siguiente).
8. **Idioma, carpeta de artefactos y revisión.**

Genera:

- `.claude/agentic-flow.yaml`: la configuración.
- `.claude/rules/`: `story-template.md`, `coding-rules.md`, `review-rules.md`,
  `testing.md` y `planning.md`, para que los ajustes al proyecto.
- `.agentic-flow.env`: variables vacías para que pegues tus credenciales (ignorado por git).
- El archivo de conocimiento (por defecto `PROJECT_KNOWLEDGE.md`).
- Opcionalmente, un bloque en `CLAUDE.md` que indica usar el archivo de conocimiento.
- `.agentic/` (o el `artifacts_dir` que elijas): artefactos por historia.

Genera la configuración sin pedirte accesos y, al final, te entrega la lista de accesos pendientes y deja `.agentic-flow.env` para pegar tus credenciales (ver abajo).

- `/agentic-flow:init check` (después de preparar los accesos) valida la config, prueba cada integración (solo lectura) y completa los pendientes.
- `/agentic-flow:init edit <sección>` cambia una sola sección (`vcs`, `repos`,
  `branches`, `tracker`, `testing`, `security`, `knowledge`, `review`).

El init nunca ejecuta operaciones git, nunca escribe tokens (solo crea `.agentic-flow.env` con
variables vacías) y nunca modifica la configuración MCP.

Hay ejemplos completos en `examples/`:

- `examples/enterprise-gitlab-jira`: GitLab y Jira vía MCP, cinco repos, Playwright.
- `examples/startup-github-trello`: GitHub vía CLI y Trello vía API.

## Configurar accesos (después del init)

El init termina con la configuración lista y te dice **qué accesos faltan** según las herramientas que elegiste (GitLab o GitHub, Jira o Trello, etc.). Para las que usan API con token, deja en la raíz del proyecto un archivo `.agentic-flow.env` con las variables **vacías** (permisos `600`, y antes lo agrega al `.gitignore`). Solo tienes que:

1. **Pegar los valores** en `.agentic-flow.env` (nunca en el chat). Contiene únicamente las variables de tu configuración.
2. **Cargarlo e iniciar Claude Code desde esa terminal:**

   ```bash
   cd /ruta/al/proyecto
   set -a; source .agentic-flow.env; set +a
   claude
   ```

   Las variables se leen al iniciar: si las pegas con Claude Code abierto, ciérralo y vuelve a abrirlo así. Inicia Claude Code desde esa misma terminal.
3. **Autenticar lo que no usa variables:** `glab auth login` / `gh auth login` para CLI (con `--hostname` en self-hosted) y el servidor MCP o conector si lo elegiste.
4. **Ejecutar `/agentic-flow:init check`.** Valida cada conexión en solo lectura, completa lo que dependía del acceso (estados del tracker, mapeo de herramientas) y marca con ⏳ lo que siga pendiente.

Si no quieres el archivo, el init te entrega la misma lista como checklist en el chat y puedes definir las variables en `~/.zshrc` o `~/.bashrc`. La referencia completa está en `skills/shared/credentials.md`.

| Modo | Qué preparar |
|---|---|
| MCP / conector | Agrega el servidor con `claude mcp add …` o activa el conector en claude.ai. El init lista los servidores conectados y te pide elegir uno. Si el servidor no tiene preset, el init propone el mapeo de sus herramientas y lo guarda en `mcp_tools`. |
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

Un documento con lo que un agente necesita saber del proyecto: propósito y negocio,
arquitectura, componentes, tecnologías, integraciones, reglas de negocio, convenciones,
ambientes y decisiones. Se configura en `knowledge.primary`.

- **Modo modular por subdirectorio** (`knowledge.modular: auto | true | false`,
  `knowledge.module_file: KNOWLEDGE.md`): en proyectos multi-repo o con varios módulos
  independientes, `PROJECT_KNOWLEDGE.md` funciona como contexto global e índice ligero, y
  cada subdirectorio con responsabilidad propia tiene su `KNOWLEDGE.md`. Los agentes solo
  cargan los módulos involucrados en la tarea para ahorrar contexto, y registran cada
  aprendizaje en su nivel (local o transversal).
- **Generación** (`/agentic-flow:knowledge generate`, también desde el init):
  1. Preguntas iniciales sobre el proyecto.
  2. Análisis de cada repo en paralelo.
  3. Elección de estructura (único vs. modular con `KNOWLEDGE.md` por subdirectorio).
  4. Una entrevista para enriquecer lo que el código no dice (negocio, decisiones,
     problemas conocidos). Respondes hasta que digas "suficiente".
  5. Confirmación del índice y escritura.
- **División** (`/agentic-flow:knowledge split`): migra un `PROJECT_KNOWLEDGE.md`
  monolítico existente al modo modular (índice global + `KNOWLEDGE.md` por módulo).
- **Mantenimiento:** cada rol, al terminar, agrega o actualiza el archivo correspondiente
  (módulo local o principal global) **solo** si encontró algo importante, duradero y que
  no esté ya escrito. No es una bitácora: no registra lo que se hizo, solo lo que conviene
  saber. Si algo contradice lo escrito, pregunta antes de cambiarlo. Los subagentes que
  corren en paralelo no editan archivos de conocimiento: devuelven `KNOWLEDGE_CANDIDATES`
  y la sesión principal los consolida.
- `/agentic-flow:knowledge refresh [<ruta>]` revisa el archivo principal y los módulos (o
  solo un subdirectorio) contra el estado actual del código.
- `/agentic-flow:knowledge audit [<ruta>]` busca contradicciones, enlaces rotos en el
  índice, duplicados entre principal y módulos, y secciones vacías.
- `/agentic-flow:knowledge claude-md` agrega o actualiza el bloque en `CLAUDE.md`.
- Para desactivar el mantenimiento automático: `knowledge.feedback: off`.

## Comandos

| Comando | Qué hace |
|---|---|
| `/agentic-flow:init [check \| edit <sección>]` | Configuración guiada (si el directorio está vacío, activa el descubrimiento desde cero) |
| `/agentic-flow:discovery [completar]` | Descubrimiento guiado de negocio, aspectos técnicos y riesgos para proyectos desde cero |
| `/agentic-flow:knowledge [generate \| split \| refresh \| audit \| claude-md]` | Archivo de conocimiento (índice global + `KNOWLEDGE.md` por módulo) |
| `/agentic-flow:refine [<id>]` | Refina un ítem del tracker con el usuario y lo deja listo |
| `/agentic-flow:plan [<KEY>]` | Genera `spec.md` y `plan.md` de una historia |
| `/agentic-flow:implement <KEY>` | Implementa el plan con TDD, abre un PR por repo y genera el plan de pruebas |
| `/agentic-flow:review <PR> [repo]` | Revisa un PR con las reglas del proyecto |
| `/agentic-flow:test <KEY>` | Genera los scripts E2E (no los ejecuta) |
| `/agentic-flow:test results <reporte> [<KEY>]` | Analiza el reporte que ejecutaste |
| `/agentic-flow:remediate [<repo>] [csv=… \| vulns=…]` | Remedia vulnerabilidades (automático o manual) |
| `/agentic-flow:backport [<repo>]` | Sincroniza producción hacia integración |

## Roles

| Agente | Skill | Entrada | Salida |
|---|---|---|---|
| `agentic-flow:refiner` | `refine` | ítem del tracker | `refinement.md`, ítem actualizado y movido a `ready` |
| `agentic-flow:planner` | `plan` | historia | `spec.md`, `plan.md` |
| `agentic-flow:implementor` | `implement` | `plan.md` | rama y PR por repo, `test-plan.md` |
| `agentic-flow:reviewer` | `review` | PR | revisión con severidades (no edita código) |
| `agentic-flow:tester` | `test` | `test-plan.md` / reporte | scripts E2E / `test-results.md`, `correction-plan.md` |
| `agentic-flow:vuln-remediator` | `remediate` | hallazgos de un repo | rama y PR de fix |
| `agentic-flow:backport` | `backport` | — | rama y PR de backport |

Flujo de una historia: **refiner → planner → implementor → reviewer → tester**. Los
artefactos quedan en `<artifacts_dir>/stories/<KEY>/`. Remediate y backport son
independientes.

**Compuertas:** antes de cada paso con efecto (crear ramas, mover tarjetas, tocar archivos
de build) el rol pide confirmación.

- En la sesión principal, pregunta directamente.
- Como subagente, no puede conversar: termina con un bloque `NEEDS_INPUT`, la sesión
  principal te hace las preguntas y lo retoma con tus respuestas.

Detalles en `docs/getting-started.md`.

Ningún rol hace merge de un PR.

## Actualizar

- Instalado desde marketplace local: edita los archivos del plugin y ejecuta
  `claude plugin marketplace update agentic-flow-local` y
  `claude plugin update agentic-flow@agentic-flow-local`. Dentro de una sesión,
  `/reload-plugins` recarga sin reiniciar.
- Con `--plugin-dir`: basta con reiniciar la sesión.
- Para validar después de editar: `python3 scripts/validate_plugin.py .`,
  `python3 -m unittest discover -s scripts/tests` y `claude plugin validate .`.

## Desinstalar

```bash
claude plugin uninstall agentic-flow@agentic-flow-local
claude plugin marketplace remove agentic-flow-local
```

Los archivos del proyecto quedan, por si los quieres conservar o borrar a mano:

- `.claude/agentic-flow.yaml`
- `.claude/rules/`
- el archivo de conocimiento
- el bloque entre `<!-- agentic-flow:knowledge:start -->` y `<!-- agentic-flow:knowledge:end -->` en `CLAUDE.md`
- `artifacts_dir`

## Solución de problemas

| Síntoma | Causa y solución |
|---|---|
| "No encuentro `.claude/agentic-flow.yaml`" | Ejecuta `/agentic-flow:init` en la raíz del proyecto. La config se busca subiendo desde el directorio actual. |
| El init dice ⏳ pendiente aunque ya pegué el valor | Claude Code lee las variables al iniciar. Ciérralo y ábrelo desde la terminal donde ejecutaste `set -a; source .agentic-flow.env; set +a`, y repite `/agentic-flow:init check`. |
| Un script termina con código 2 | Falta configuración o la variable de entorno no está definida en la sesión. Exporta la variable y reinicia Claude Code. |
| Un script termina con código 3, o error 401/403 | El token es inválido, expiró o le faltan permisos (ver [Configurar accesos](#configurar-accesos-después-del-init)). En self-hosted, revisa `host` y `deployment`. |
| El servidor MCP no aparece o no responde | Revisa `/mcp`. El servidor debe estar conectado y autenticado. Si no lo está, cambia ese acceso a cli o api con `/agentic-flow:init edit vcs` (o `tracker`). |
| "Herramienta MCP sin mapeo" | El servidor no tiene preset, o cambió los nombres de sus herramientas. Ejecuta `/agentic-flow:init edit vcs` (o `tracker`) para rehacer `mcp_tools`. |
| Un agente no sigue el procedimiento | Sus skills pueden no haberse precargado. Cada agente indica que invoque su skill con la herramienta Skill. También puedes ejecutar el comando de la skill directamente. |
| Las pruebas generadas no encuentran la URL | Define `E2E_BASE_URL` (o la variable de `testing.base_url_env`) antes de ejecutarlas. |
