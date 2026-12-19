---
name: init
description: >
  Configura agentic-flow en un proyecto sin exigir accesos previos: si el directorio está vacío
  activa el descubrimiento guiado de negocio, aspectos técnicos y riesgos para proyectos desde
  cero; detecta repositorio, ramas, comandos y stack; pregunta qué herramientas usas (GitLab,
  GitHub, Bitbucket; Jira, Trello, GitHub Issues, Linear u otra), el modo de acceso de cada una
  (MCP/conector, CLI o API con token), framework de pruebas y fuentes de vulnerabilidades; genera
  el archivo de conocimiento; escribe .claude/agentic-flow.yaml y .claude/rules/, deja
  .agentic-flow.env con variables vacías para pegar credenciales y entrega la lista de accesos
  pendientes. Úsala con /agentic-flow:init, /agentic-flow:init check (valida y completa
  pendientes) o /agentic-flow:init edit <sección>.
argument-hint: "[check|edit <sección>]"
---

# Configuración guiada de agentic-flow

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`. En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza la variable CLAUDE_PLUGIN_ROOT por esta ruta absoluta (no la uses como variable de shell).

## Cuándo usar

- Primera vez en un proyecto, **justo después de instalar el paquete**: `/agentic-flow:init` desde la raíz del proyecto (el repo, o la carpeta que contiene los repos en un workspace multi-repo). No necesitas tokens, CLIs ni conectores listos: el init pregunta qué herramientas usarás, deja la configuración completa y te entrega la lista de accesos pendientes.
- Después de preparar esos accesos: `/agentic-flow:init check` valida cada conexión y completa lo que quedó pendiente (estados del tracker, mapeo de herramientas).
- Cambiar una parte: `/agentic-flow:init edit <vcs|repos|branches|tracker|testing|security|knowledge|review>`.

## Procedimiento

Lee `${CLAUDE_PLUGIN_ROOT}/skills/shared/config.md` (esquema) antes de empezar.

**Modo según `$ARGUMENTS`:**

- `check` → solo la sección `## Validación` sobre la config existente; incluye completar los pendientes que dependían de un acceso.
- `edit <sección>` → repite solo los pasos de esa sección, muestra el diff de la config y
  escribe tras confirmación.
- vacío y existe `.claude/agentic-flow.yaml` → pregunta con `AskUserQuestion`: editar una
  sección / solo validar / reconfigurar todo.
- vacío y no existe → configuración completa (pasos 0–9).

**Cómo preguntar:** de a una, con `AskUserQuestion` cuando hay opciones (máximo 4, la
recomendada primero con "(Recomendada)" según lo detectado). Cada pregunta dice qué
detectaste ("Detecté `origin` en gitlab.com y `glab` autenticado"). Nunca pidas el valor de
un token.

### 0. Detección

Antes de preguntar, detecta todo lo posible siguiendo
`${CLAUDE_PLUGIN_ROOT}/skills/init/references/detection.md` y muestra un resumen corto de
lo encontrado. Los accesos presentes son solo informativos: que no haya CLI autenticada, variables ni conectores **no es un error ni detiene el init**; solo cambia qué propones como recomendado. Si algo solo puede resolverse con acceso (estados reales del tracker, herramientas de un conector, una validación), pregunta si el usuario lo sabe o déjalo `null`/`{}` como **pendiente** y complétalo en `/agentic-flow:init check`.

**Proyecto desde cero (directorio vacío):** si la detección no encuentra código fuente,
manifiestos ni repositorios con contenido (ignorando archivos vacíos o metadatos como
`.claude/` y `.git/` vacío):

1. Informa al usuario que el directorio está vacío y asume que va a empezar un proyecto
   desde cero. Confirma con `AskUserQuestion` (opciones: iniciar descubrimiento guiado de
   negocio y arquitectura "(Recomendada)" / omitir descubrimiento e ir directo a la
   configuración manual).
2. Si acepta, ejecuta el procedimiento completo de `/agentic-flow:discovery` (skill
   `discovery`, `${CLAUDE_PLUGIN_ROOT}/skills/discovery/SKILL.md`) **antes** de continuar
   con los pasos 1–9: indaga sobre aspectos de negocio, aspectos técnicos y gestión de
   riesgos, y escribe `PROJECT_KNOWLEDGE.md` (o la ruta elegida) como conocimiento inicial.
3. Usa las decisiones técnicas obtenidas en el descubrimiento (stack, estructura de
   repositorios prevista, pruebas, infraestructura, seguridad) como propuestas por defecto
   en los pasos 1–8.
4. Para integraciones que aún no existen (repositorio remoto sin crear, comandos todavía
   no definidos, tracker aún no elegido o seguridad pendiente), permite dejarlas como
   pendientes o `none`/`[]` para completarlas luego con `/agentic-flow:init edit <sección>`,
   y en `## Validación` repórtalas como pendientes/omitidas en vez de error.

### 1. Repositorio (`vcs`)

1. Herramienta: GitLab / GitHub / Bitbucket / otro (propón el detectado en el remote).
2. Cloud o self-hosted (propón según el host del remote) y `host`.
3. Modo de acceso. Ofrece los tres aunque todavía no estén preparados (lo que falte queda como pendiente en el paso 9) y propón uno según lo detectado: CLI si `glab`/`gh` está instalado, mcp / conector si ya hay uno disponible, API con token en otro caso. Explica cada uno en una línea:
   - **MCP / conector**: lista los servidores MCP conectados cuyo nombre o herramientas
     correspondan al proveedor (búsqueda de herramientas `+<servidor>`; los conectores de
     claude.ai aparecen igual que un MCP). Si el servidor tiene preset en
     `${CLAUDE_PLUGIN_ROOT}/skills/vcs/references/<proveedor>.md`, úsalo. Si no, lista sus
     herramientas, **propón el mapeo operación → herramienta** para las operaciones de la
     skill `vcs` y guárdalo en `vcs.mcp_tools` tras confirmación; las operaciones sin
     equivalente quedan para cli/api. Si aún no hay uno disponible, anota el nombre que indique el usuario (o `null`) y deja `mcp_tools: {}`: el mapeo se completa en `/agentic-flow:init check`.
   - **CLI**: `glab`/`gh`. Si no están instalados o autenticados, queda pendiente `glab auth login` / `gh auth login` (con `--hostname <host>` en self-hosted).
   - **API con token**: pide solo el **nombre** de la variable de entorno (propón `GITLAB_TOKEN`, `GITHUB_TOKEN`, `BITBUCKET_TOKEN`) y el tipo de auth. El valor lo pegará el usuario después en `.agentic-flow.env` (paso 9).

### 2. Repos y comandos (`vcs.repos`)

1. Un solo repo (el actual) o workspace multi-repo (lista las subcarpetas con `.git`
   detectadas y pregunta cuáles incluir).
2. Por repo: `remote` (del `origin`), `layer` (propón según el stack detectado) y
   `commands.format|test|build` (propón los detectados; el usuario confirma o corrige).

### 3. Ramas (`branches`)

Propón `integration` y `production` según las ramas remotas detectadas
(`dev`/`develop` y `main`/`master`) y los patrones por defecto de `feature`, `fix` y
`backport`.

### 4. Tracker (`tracker`)

1. Herramienta: Jira / Trello / GitHub Issues / Linear / otro / ninguno.
2. Cloud o self-hosted, `host`, modo de acceso (igual que en el paso 1; para Jira API: Cloud = `basic` con `JIRA_EMAIL` + `JIRA_API_TOKEN`, Server/DC = `bearer` con PAT; Trello = `key-token` con `TRELLO_API_KEY` + `TRELLO_TOKEN`).
3. `project`: project key, ID del tablero (Trello: pide la URL del tablero y toma el ID del tramo `/b/<id>/`; no requiere acceso), `owner/repo` o equipo.
4. **Estados:** si el acceso ya funciona, lee los reales (Trello `lists`, Jira `statuses` o el equivalente) y pide mapear cada estado lógico (`to_refine`, `ready`, `in_progress`, `in_review`, `done`), permitiendo "no aplica". Si no funciona todavía, pregunta si el usuario conoce los nombres de sus columnas o estados y mapea con ellos; si no los sabe, deja las claves en `null` como **pendiente**: `/agentic-flow:init check` las lee y completa cuando haya acceso.
5. `id_prefix` solo si el tracker no tiene claves nativas (propón uno a partir de títulos existentes con patrón `XX-NN`; si no hay acceso para verlos, pregúntalo).

### 5. Pruebas (`testing`)

Framework y lenguaje (propón los detectados), `suite_path` si hay una suite E2E existente,
variable de la URL base (`E2E_BASE_URL`), modo de login (`manual` si hay SSO/Google,
`storage-state` o `env-credentials`) y formato de reporte (`junit` por defecto).

### 6. Seguridad (`security`)

Fuentes de vulnerabilidades (propón `gitlab-vuln-report` o `github-dependabot` según el
proveedor; `snyk-csv` y `local-scan` siempre disponibles), `scope` (grupo/org), variable del
token, `registry_notes` (pregunta si usan Artifactory/Nexus u otro registro privado).

### 7. Conocimiento (`knowledge`)

1. Pregunta el modo de conocimiento (`knowledge.modular`: `auto` / `true` / `false` y
   `knowledge.module_file`, por defecto `KNOWLEDGE.md`). Propón `true` (o `auto`) si hay
   varios repos o módulos con responsabilidad propia (o planeados en el descubrimiento)
   para mantener `knowledge.primary` como contexto global e índice ligero y ahorrar
   contexto; en proyectos chicos de un solo módulo puede quedar `false` o `auto`.
2. Si en el paso 0 ejecutaste `/agentic-flow:discovery` (proyecto desde cero), adopta el
   archivo generado (`PROJECT_KNOWLEDGE.md` o la ruta elegida) como `knowledge.primary`
   sin repetir `knowledge generate`, confirma `knowledge.docs` y pasa al punto 6.
3. En proyectos existentes, busca candidatos: archivos `*KNOWLEDGE*.md`, documentos grandes
   en la raíz o en `docs/`, y archivos referenciados por `CLAUDE.md`/`AGENTS.md`.
4. Si hay uno adecuado, ofrece **adoptarlo** como `knowledge.primary` (y, opcionalmente,
   completar secciones faltantes con `/agentic-flow:knowledge refresh` o dividirlo por
   subdirectorio/módulo con `/agentic-flow:knowledge split`).
5. Si no, propone `PROJECT_KNOWLEDGE.md` en la raíz y ejecuta el procedimiento de
   `/agentic-flow:knowledge generate` (skill `knowledge`): preguntas iniciales, análisis,
   estructura único vs. modular, entrevista, confirmación y escritura.
6. Otros documentos de referencia → `knowledge.docs`, y ofrece
   `/agentic-flow:knowledge claude-md` para agregar al `CLAUDE.md` la regla de uso, carga
   bajo demanda y mantenimiento del conocimiento en cualquier sesión.

### 8. Idioma, artefactos y revisión

`language` (propón el del usuario), `artifacts_dir` (default `.agentic`) y si debe ir al
`.gitignore` (solo editar el archivo `.gitignore`; nunca operaciones git), y
`review.post_comments` (default `false`).

### 9. Escritura

1. Construye la config a partir de `${CLAUDE_PLUGIN_ROOT}/templates/agentic-flow.yaml` con las respuestas; muestra el resultado y confirma.
2. Escribe `.claude/agentic-flow.yaml`. Los valores que dependen de un acceso aún no disponible quedan `null`/`{}` (pendientes); todos los nombres de variables de entorno quedan escritos.
3. Copia a `knowledge.rules_dir` (por defecto `.claude/rules`) las plantillas de `${CLAUDE_PLUGIN_ROOT}/templates/rules/` que no existan (`coding-rules.md`, `review-rules.md`, `story-template.md`, `testing.md`, `planning.md`). Nunca sobrescribas reglas existentes.
4. Crea `artifacts_dir` si no existe.
5. **Archivo de credenciales.** Sigue la sección "Archivo de credenciales" de [credentials.md](../shared/credentials.md) (`${CLAUDE_PLUGIN_ROOT}/skills/shared/credentials.md`): asegura que git ignora `.agentic-flow.env` y crea `<raíz>/.agentic-flow.env` con una variable **vacía** por cada nombre de entorno de la config, con permisos `600`. Si no puedes garantizar que git lo ignora, o el archivo ya existe, no lo crees ni lo leas: entrega solo la checklist. Sugiere al usuario bloquear su lectura con `permissions.deny: ["Read(./.agentic-flow.env)"]` en `.claude/settings.json` (no lo modifiques tú).
6. **Entrega la checklist de accesos pendientes** con el formato de `credentials.md`: por integración, qué falta (variables, `gh auth login`/`glab auth login`, conector) con sus permisos mínimos, y los tres pasos: pegar los valores en `.agentic-flow.env`, cargarlo (`set -a; source .agentic-flow.env; set +a`) e iniciar Claude Code desde esa terminal, y ejecutar `/agentic-flow:init check`.
7. Ejecuta el modo "cierre" de la `## Validación`: estado de cada integración, sin llamadas a servicios cuyas credenciales falten.

## Validación

Siempre de solo lectura y sin imprimir valores. Se ejecuta en dos momentos: al **cerrar el init** (solo estado) y con `/agentic-flow:init check` (estado, pruebas reales y pendientes de config).

Para cada integración configurada:

1. Comprueba lo que necesita: variables con `test -n "$NOMBRE" && echo definida || echo falta`, CLI con `glab auth status` / `gh auth status`, conector con las herramientas disponibles en la sesión.
2. Si falta algo, la integración queda **⏳ pendiente** (no es un error): indica qué definir y no hagas la llamada.
3. Si todo está presente, ejecuta la llamada de solo lectura de `${CLAUDE_PLUGIN_ROOT}/skills/init/references/validation.md`. Un fallo real (401 token inválido, 403 scopes, 404 host o proyecto incorrecto, conector sin la herramienta) es **✗** con su causa y el siguiente paso.
4. Solo en `check`, con una integración en ✓, completa sus pendientes de config: estados `null` de `tracker.states` y `mcp_tools` vacío sin preset. Léelos con el acceso ya operativo, propón el mapeo, muestra el diff y escribe tras confirmación.

```
vcs (gitlab · api) ........................ ✓
tracker (jira · api cloud) ................ ⏳ pendiente: JIRA_EMAIL, JIRA_API_TOKEN → pégalas en .agentic-flow.env, cárgalo, reinicia Claude Code y ejecuta /agentic-flow:init check
testing (playwright · suite fe/e2e) ....... ✓
security (gitlab-vuln-report) ............. ⏳ pendiente: GITLAB_VULN_API_TOKEN
knowledge (PROJECT_KNOWLEDGE.md) .......... ✓
```

Si el usuario dice que ya pegó los valores pero la variable sigue sin definirse, es casi siempre porque Claude Code se inició antes de cargarlos: pídele reiniciarlo desde la terminal donde hizo `source`.

## Reglas

- No sobrescribas `.claude/agentic-flow.yaml`, reglas ni conocimiento existentes sin
  confirmación explícita; muestra el diff antes.
- Nunca pidas, muestres ni escribas el valor de un token; solo nombres de variables.
- Nunca ejecutes operaciones git (init, commit, push, remotes): solo lectura (`git remote`,
  `git branch -r`).
- No modifiques la configuración de MCP del usuario: si falta un servidor, explica cómo
  agregarlo (`claude mcp add …` o conectores de claude.ai) y continúa con otro modo.
- Nunca leas, imprimas ni edites `.agentic-flow.env` después de crearlo, y créalo solo con variables vacías, permisos `600` y git ignorándolo.
- Respeta las respuestas del usuario aunque difieran de lo detectado.
