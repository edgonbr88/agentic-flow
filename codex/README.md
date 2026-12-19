# agentic-flow para Codex

Plugin con diez skills para configurar un proyecto (incluyendo descubrimiento guiado
para proyectos desde cero), refinar historias, planificar, implementar con TDD, revisar
PRs/MRs, generar pruebas E2E, remediar vulnerabilidades y preparar backports. Incluye
siete roles opcionales en el formato TOML de Codex.

La configuración del flujo es independiente: `.codex/agentic-flow.yaml` y
`.codex/rules/`. Conserva las integraciones GitLab, GitHub y Bitbucket, los trackers
Jira, Trello, GitHub Issues y Linear, y los modos MCP, CLI y API.

## Requisitos

- Codex local con soporte de plugins y marketplaces. Puedes comprobarlo con
  `codex plugin --help` y `codex plugin marketplace --help`. Los comandos de esta
  guía corresponden al CLI 0.172.0; actualiza tu cliente si no los reconoce.
- Python 3.10+ y git. Los scripts de API y el instalador de agentes usan solo la
  biblioteca estándar. Las dependencias del validador se instalan aparte.
- Según el proyecto: `gh` o `glab`, conexiones MCP, variables de entorno para API,
  y las herramientas de build/tests de cada repositorio.

El flujo requiere clones locales y ejecución de comandos. Está orientado a Codex
CLI y Codex en la app de escritorio; no presupone que un entorno web tenga esos
clones, variables o herramientas.

## Instalación

### 1. Instalar el plugin desde el marketplace local

Con este repositorio descargado, ejecuta en la terminal:

```bash
codex plugin marketplace add /ruta/a/agentic-flow/codex
codex plugin add agentic-flow@agentic-flow-codex-local
```

La carpeta `codex/` contiene su propio catálogo en
`.agents/plugins/marketplace.json`. Ese archivo registra el paquete; **la
configuración de tus proyectos se guarda en `.codex/`**.

También puedes instalarlo desde `/plugins` en Codex CLI después de registrar el
marketplace. En la app de escritorio, abre el directorio de plugins y elige la
fuente **Agentic Flow para Codex**. Reinicia la app si la fuente nueva no aparece.

Abre una sesión nueva después de instalar. Comprueba el plugin con:

```bash
codex plugin list --json
```

En el chat usa `/skills` o escribe `$` y selecciona **agentic-flow:init**. Deben
estar disponibles las diez skills de la tabla de uso. Codex añade el espacio de nombres `agentic-flow:` a los nombres internos
(`init`, `plan`, etc.); los ejemplos usan esos nombres completos. Las invocaciones con `$` se escriben en el
chat de Codex, no en la terminal del sistema.

Conserva el paquete completo: las skills necesitan sus carpetas hermanas `core/`,
`templates/` y `scripts/`. Instalar solo los archivos `SKILL.md` rompe esas rutas.

### 2. Instalar los agentes (opcional)

Codex descubre agentes en `.codex/agents/` o en `~/.codex/agents/`. El marketplace
instala las skills, pero no copia allí los siete roles. Para un proyecto:

```bash
python3 /ruta/a/agentic-flow/codex/scripts/install_agents.py --project /ruta/al/proyecto --dry-run
python3 /ruta/a/agentic-flow/codex/scripts/install_agents.py --project /ruta/al/proyecto
```

Para hacerlos personales, disponibles en todos tus proyectos, usa en su lugar:

```bash
python3 /ruta/a/agentic-flow/codex/scripts/install_agents.py --global
```

La instalación global respeta `CODEX_HOME` si lo tienes configurado. El instalador
no modifica `config.toml`, no impone modelos ni permisos y rechaza archivos
distintos existentes salvo que añadas `--overwrite` después de revisar el diff.
Una segunda ejecución con el mismo contenido no cambia los archivos.

Abre otra sesión para cargar los agentes. Para usarlos puedes pedir:
«Delega la planificación de PROJ-123 al agente agentic-flow-planner».
Las skills funcionan también sin estos agentes: cuando la delegación no está
disponible, procesan los repos secuencialmente.

### 3. Configuración nativa de Codex por proyecto (opcional)

Puedes habilitar el plugin en un proyecto de confianza agregando esta sección a
su `.codex/config.toml` existente:

```toml
[plugins."agentic-flow@agentic-flow-codex-local"]
enabled = true
```

Si ya existe la sección, edítala en lugar de duplicarla. Hay un fragmento de
referencia en [templates/config.toml](./templates/config.toml). No reemplaces tu
configuración completa con esa plantilla. Las políticas administradas de Codex
siguen aplicándose.

## Configuración del proyecto

Los accesos (tokens, CLI, MCP) **no hacen falta para ejecutar el init**: se preparan después, con la lista que el init te entrega (ver [Configurar accesos](#configurar-accesos-después-del-init)).

Abre Codex en la raíz del proyecto o del workspace multi-repo y escribe:

```text
$agentic-flow:init
```

El asistente detecta repos, ramas y stack, y pregunta qué herramientas usarás (GitLab o
GitHub, Jira o Trello, etc.) y cómo accederás a ellas. Si el directorio está vacío, asume
que vas a empezar un proyecto desde cero y ofrece lanzar `$agentic-flow:discovery` para
guiarte sobre negocio, aspectos técnicos y riesgos antes de configurar las integraciones.
Si algún acceso aún no está preparado no es un problema: queda como pendiente. Tras revisar
el resultado, genera:

- `.codex/agentic-flow.yaml`: proveedores, repos, comandos, ramas, tracker,
  pruebas, seguridad y conocimiento.
- `.codex/rules/`: reglas de código, revisión, historias, pruebas y planificación.
  Cada skill lee explícitamente las reglas que necesita.
- `PROJECT_KNOWLEDGE.md` (contexto global e índice), o el documento existente que elijas
  adoptar, más `KNOWLEDGE.md` por subdirectorio/módulo en modo modular para ahorrar contexto.
- `.agentic/`, o el `artifacts_dir` configurado, para artefactos del flujo.
- `.agentic-flow.env`: variables vacías para que pegues tus credenciales (ignorado por git).
- Opcionalmente un bloque en `AGENTS.md`, delimitado por
  `agentic-flow:codex:knowledge:start` y `agentic-flow:codex:knowledge:end`.

El init conserva las reglas existentes y muestra los cambios antes de reemplazar
configuración o conocimiento. No importa automáticamente los YAML de otros
clientes ni modifica tus conexiones MCP. `PROJECT_KNOWLEDGE.md` y `.agentic/`
pueden compartirse entre clientes; configura otras rutas si quieres separarlos.

## Configurar accesos (después del init)

El init **no necesita accesos previos**. Termina con la configuración lista, te dice qué accesos faltan según las herramientas que elegiste (GitLab o GitHub, Jira o Trello, etc.) y deja en la raíz del proyecto un `.agentic-flow.env` con las variables **vacías** (permisos `600`; antes lo agrega al `.gitignore` y comprueba que git lo ignora). Solo tienes que:

1. **Pegar los valores** en `.agentic-flow.env` (nunca en el chat). Contiene únicamente las variables de tu configuración.
2. **Cargarlo e iniciar Codex desde esa terminal:**

   ```bash
   cd /ruta/al/proyecto
   set -a; source .agentic-flow.env; set +a
   codex
   ```

   Las variables se leen al iniciar: si las pegas con Codex abierto, ciérralo y ábrelo así. Una app de escritorio abierta desde el menú no hereda las variables de tu terminal.
3. **Autenticar lo que no usa variables:** `glab auth login` / `gh auth login` para CLI (con `--hostname` en self-hosted), y registra el servidor MCP si lo elegiste (`codex mcp add …`; OAuth: `codex mcp login <nombre>`).
4. **Ejecutar `$agentic-flow:init check`.** Valida cada conexión en solo lectura, completa lo que dependía del acceso (estados del tracker, mapeo de herramientas) y marca con ⏳ lo que siga pendiente.

Si prefieres no usar el archivo, el init te entrega la misma lista como checklist en el chat y puedes definir las variables en `~/.zshrc` o `~/.bashrc`. La referencia completa está en [core/shared/credentials.md](./core/shared/credentials.md).

| Modo | Preparación |
|---|---|
| MCP | Registra el servidor con `codex mcp add` o configura `[mcp_servers.<nombre>]` en la configuración nativa de Codex. Para OAuth, usa `codex mcp login <nombre>`. El init usa las herramientas realmente disponibles en la sesión. |
| CLI | Autentica `gh` o `glab`. Para self-hosted usa el host correspondiente. |
| API | Pega los valores en `.agentic-flow.env` y cárgalo antes de iniciar Codex; el YAML guarda únicamente sus nombres. |

Variables habituales: `GITHUB_TOKEN`, `GITLAB_TOKEN`, `GITLAB_VULN_API_TOKEN`,
`BITBUCKET_TOKEN`, `BITBUCKET_USER`, `JIRA_API_TOKEN`, `JIRA_EMAIL`,
`TRELLO_API_KEY`, `TRELLO_TOKEN` y `E2E_BASE_URL`, según las integraciones elegidas.

No pegues secretos en el chat ni los guardes en la configuración del flujo. Para permisos y métodos de autenticación consulta el adaptador del proveedor en `core/vcs/` o `core/tracker/`.

```text
$agentic-flow:init check
```

Para ajustar una sección:

```text
$agentic-flow:init edit tracker
```

Secciones: `vcs`, `repos`, `branches`, `tracker`, `testing`, `security`, `knowledge`
y `review`. El esquema completo está en [core/shared/config.md](./core/shared/config.md).

## Uso

| Skill en el chat | Resultado |
|---|---|
| `$agentic-flow:init [check \| edit <sección>]` | Configuración y validación (si el directorio está vacío, activa el descubrimiento desde cero) |
| `$agentic-flow:discovery [completar]` | Descubrimiento guiado de negocio, aspectos técnicos y riesgos para proyectos desde cero |
| `$agentic-flow:knowledge [generate \| split \| refresh \| audit \| agents-md]` | Conocimiento (índice global + `KNOWLEDGE.md` por módulo) y bloque de `AGENTS.md` |
| `$agentic-flow:refine [<id>]` | Historia refinada y criterios de aceptación |
| `$agentic-flow:plan [<KEY>]` | `spec.md` y `plan.md` |
| `$agentic-flow:implement <KEY>` | Implementación probada, PR por repo y `test-plan.md` |
| `$agentic-flow:review <PR> [repo]` | Hallazgos en el chat; no modifica archivos |
| `$agentic-flow:test <KEY>` | Scripts E2E y comando para ejecutarlos |
| `$agentic-flow:test results <reporte> [<KEY>]` | Resultados y plan de corrección |
| `$agentic-flow:remediate [<repo>] [csv=… \| vulns=…]` | Correcciones de dependencias y PRs |
| `$agentic-flow:backport [<repo>]` | PR de producción hacia integración |

Flujo: **refiner → planner → implementor → reviewer → tester**. Los agentes son
`agentic-flow-refiner`, `agentic-flow-planner`, `agentic-flow-implementor`,
`agentic-flow-reviewer`, `agentic-flow-tester`, `agentic-flow-vuln-remediator` y
`agentic-flow-backport`. Los roles heredan las capacidades de la sesión; el
contrato de solo lectura del reviewer es una instrucción, no un sandbox separado.

Las decisiones pendientes se preguntan al usuario y las aprobaciones ya dadas
se conservan. Un subagente devuelve `NEEDS_INPUT` cuando necesita una respuesta;
la sesión principal se la solicita. El conocimiento de tareas paralelas se
consolida mediante `KNOWLEDGE_CANDIDATES`. Ningún rol hace merge de PRs/MRs.

Ejemplos y recorrido completo:

- [Primeros pasos](./docs/getting-started.md).
- [GitLab + Jira vía MCP](./examples/enterprise-gitlab-jira/README.md).
- [GitHub vía CLI + Trello vía API](./examples/startup-github-trello/README.md).

## Actualizar y desinstalar

Después de actualizar los archivos fuente, refresca el catálogo y reinstala el
paquete para renovar su copia instalada:

```bash
codex plugin marketplace upgrade agentic-flow-codex-local
codex plugin remove agentic-flow@agentic-flow-codex-local
codex plugin add agentic-flow@agentic-flow-codex-local
```

Si instalaste agentes, vuelve a ejecutar `install_agents.py` con el mismo ámbito.
Para reemplazar roles modificados usa `--overwrite` después de revisar sus diffs.
Abre otra sesión; en escritorio, reinicia si sigue apareciendo la versión anterior.

Para desinstalar:

```bash
codex plugin remove agentic-flow@agentic-flow-codex-local
codex plugin marketplace remove agentic-flow-codex-local
```

Los siete archivos `agentic-flow-*.toml` instalados en el directorio de agentes
se retiran por separado. Conserva otros agentes y configuraciones. Si agregaste
la sección `[plugins."agentic-flow@agentic-flow-codex-local"]` al proyecto, retírala
también: dejarla habilitada puede volver a instalar el plugin al refrescar.
El YAML, las reglas, el conocimiento, su bloque en `AGENTS.md` y los artefactos
permanecen en el proyecto para que decidas si conservarlos.

## Validación del paquete

Desde `codex/`, en un entorno virtual de desarrollo:

```bash
python3 -m venv /tmp/agentic-flow-codex-dev
/tmp/agentic-flow-codex-dev/bin/python -m pip install -r scripts/requirements-dev.txt
/tmp/agentic-flow-codex-dev/bin/python scripts/validate_plugin.py .
/tmp/agentic-flow-codex-dev/bin/python -m unittest discover -s scripts/tests
```

El validador comprueba metadatos, agentes TOML, frontmatter YAML, referencias y
rutas independientes de otros clientes. Las pruebas de API usan respuestas
simuladas y no requieren credenciales. Estas comprobaciones no sustituyen la
verificación de descubrimiento en una sesión nueva de Codex ni `init check`
contra tus integraciones reales.

## Solución de problemas

| Síntoma | Qué revisar |
|---|---|
| `codex plugin` no existe | Actualiza el CLI a una versión que soporte marketplaces y plugins. |
| Las skills no aparecen | Comprueba que el plugin está instalado y habilitado en `/plugins`; abre otra sesión y selecciónalas con `$` o `/skills`. |
| Los agentes no aparecen | Ejecuta el instalador en el ámbito elegido y abre otra sesión. El plugin por sí solo no registra los agentes TOML. |
| No encuentra la configuración | Ejecuta `$agentic-flow:init` desde la raíz; el flujo busca exclusivamente `.codex/agentic-flow.yaml`. |
| No aplica las reglas | Revisa `knowledge.rules_dir` y que exista el archivo correspondiente; `.codex/rules/` se lee desde las skills. |
| El init dice ⏳ pendiente aunque ya pegué el valor | Codex lee las variables al iniciar. Ciérralo y ábrelo desde la terminal donde ejecutaste `set -a; source .agentic-flow.env; set +a`, y repite `$agentic-flow:init check`. |
| MCP configurado pero no disponible | Revisa el servidor habilitado, su autenticación y las herramientas de la sesión; el init puede usar CLI/API si están configurados. |
| API devuelve 401/403 | Revisa la variable, host y permisos del token sin imprimir su valor. |
| Un agente necesita una decisión | La sesión principal debe presentar `NEEDS_INPUT` al usuario y continuar con su respuesta literal. |
| No hay herramientas de subagentes | El flujo continúa secuencialmente. |

Formato e instalación basados en las guías oficiales de
[plugins](https://developers.openai.com/plugins/build/plugins),
[skills](https://learn.chatgpt.com/docs/build-skills) y
[agentes de Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents).
