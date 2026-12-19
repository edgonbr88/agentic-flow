# agentic-flow para aXet.code

Paquete con diez skills y siete agentes para configurar un proyecto (incluyendo
descubrimiento guiado para proyectos desde cero), refinar historias, planificar,
implementar con TDD, revisar PRs/MRs, generar pruebas E2E, remediar vulnerabilidades y
preparar backports.

aXet.code no tiene plugins ni marketplace local, así que el paquete se instala con
`install.py`: copia las skills y los agentes a sus carpetas nativas y deja `core/`,
`scripts/`, `templates/` y `examples/` en una carpeta `agentic-flow/` junto a ellas. La
configuración del flujo es independiente: `.axet-code/agentic-flow.yaml` y
`.axet-code/rules/`. Conserva las integraciones GitLab, GitHub y Bitbucket, los trackers
Jira, Trello, GitHub Issues y Linear, y los modos conector, CLI y API.

## Requisitos

- aXet.code con skills y agentes custom habilitados.
- Python 3.10+ y git. El instalador y los scripts de API usan solo la biblioteca estándar;
  el validador necesita las dependencias de `scripts/requirements-dev.txt`.
- Según el proyecto: `gh` o `glab`, conectores de aXet Agentic, variables de entorno para
  API y las herramientas de build/tests de cada repositorio.

El flujo requiere clones locales y ejecución de comandos.

## Instalación

### Por proyecto (recomendada, versionable con el equipo)

```bash
python3 /ruta/a/agentic-flow/axet-code/install.py --project /ruta/al/proyecto --dry-run
python3 /ruta/a/agentic-flow/axet-code/install.py --project /ruta/al/proyecto
```

Crea, dentro de `/ruta/al/proyecto/.axet-code/`:

| Ruta | Contenido |
|---|---|
| `skills/agentic-flow-<skill>/` | Las diez skills con sus `references/` |
| `agents/agentic-flow-<rol>.md` | Los siete agentes |
| `agentic-flow/` | `core/`, `scripts/`, `templates/` y `examples/` |

Las rutas del paquete dentro de los documentos quedan **relativas a la raíz del
proyecto** (por ejemplo `.axet-code/agentic-flow/core/shared/runtime.md`), así que la copia
se puede versionar y funciona en otros equipos. Si `.axet-code/agents/` cambia respecto a
git HEAD, aXet.code pide revisarlo al abrir el proyecto.

### Global (todos tus proyectos)

```bash
python3 /ruta/a/agentic-flow/axet-code/install.py --global
```

Respeta `AXET_CONFIG_DIR`, `AXET_SKILLS_DIR` y `AXET_AGENTS_DIR`; por defecto usa
`~/.config/axet-code/`. Las rutas del paquete quedan absolutas.

El instalador no modifica `axet-code.json`, `AGENTS.md` ni la configuración del flujo,
rechaza archivos distintos ya existentes salvo que añadas `--overwrite` tras revisar el
diff, no sigue enlaces simbólicos y no deja copias parciales si hay un conflicto. Repetirlo
con el mismo contenido no cambia nada.

Abre una sesión nueva: aXet.code descubre skills y agentes al arrancar.

## Configuración del proyecto

Los accesos (tokens, CLI, conectores) **no hacen falta para ejecutar el init**: se preparan después, con la lista que el init te entrega (ver [Configurar accesos](#configurar-accesos-después-del-init)).

Abre aXet.code en la raíz del proyecto o del workspace multi-repo y escribe:

```text
%agentic-flow-init
```

El asistente detecta repos, ramas y stack, y pregunta con `ask_user` qué herramientas usarás
(GitLab o GitHub, Jira o Trello, etc.) y cómo accederás a ellas. Si el directorio está vacío,
asume que vas a empezar un proyecto desde cero y ofrece lanzar `%agentic-flow-discovery` para
guiarte sobre negocio, aspectos técnicos y riesgos antes de configurar las integraciones. Si
algún acceso aún no está preparado no es un problema: queda como pendiente. Tras revisar el
resultado, genera:

- `.axet-code/agentic-flow.yaml`: proveedores, repos, comandos, ramas, tracker, pruebas,
  seguridad y conocimiento.
- `.axet-code/rules/`: reglas de código, revisión, historias, pruebas y planificación.
  Cada skill lee explícitamente las que necesita.
- `PROJECT_KNOWLEDGE.md` (contexto global e índice), o el documento existente que elijas
  adoptar, más `KNOWLEDGE.md` por subdirectorio/módulo en modo modular para ahorrar contexto.
- `.agentic/`, o el `artifacts_dir` configurado, para artefactos del flujo.
- `.agentic-flow.env`: variables vacías para que pegues tus credenciales (ignorado por git y añadido a `.axetcode-denylist` para que el agente no pueda leerlo).
- Opcionalmente un bloque en `AGENTS.md`, delimitado por
  `agentic-flow:axet-code:knowledge:start` y `agentic-flow:axet-code:knowledge:end`.

`.axet-code/` también guarda sesiones y logs de aXet.code: versiona solo `skills/`,
`agents/`, `agentic-flow/`, `agentic-flow.yaml` y `rules/`, e ignora el resto en
`.gitignore`.

## Configurar accesos (después del init)

El init **no necesita accesos previos**. Termina con la configuración lista, te dice qué accesos faltan según las herramientas que elegiste (GitLab o GitHub, Jira o Trello, etc.) y deja en la raíz del proyecto un `.agentic-flow.env` con las variables **vacías** (permisos `600`; antes lo agrega al `.gitignore` y comprueba que git lo ignora). Solo tienes que:

1. **Pegar los valores** en `.agentic-flow.env` (nunca en el chat). Contiene únicamente las variables de tu configuración.
2. **Cargarlo e iniciar aXet.code desde esa terminal:**

   ```bash
   cd /ruta/al/proyecto
   set -a; source .agentic-flow.env; set +a
   axet-code
   ```

   Las variables se leen al iniciar: si las pegas con aXet.code abierto, ciérralo y ábrelo así. Una app de escritorio abierta desde el menú no hereda las variables de tu terminal.
3. **Autenticar lo que no usa variables:** `glab auth login` / `gh auth login` para CLI (con `--hostname` en self-hosted), y habilita en aXet Agentic el conector que elegiste y asígnalo al agente (`connectors:`).
4. **Ejecutar `%agentic-flow-init check`.** Valida cada conexión en solo lectura, completa lo que dependía del acceso (estados del tracker, mapeo de herramientas) y marca con ⏳ lo que siga pendiente.

Si prefieres no usar el archivo, el init te entrega la misma lista como checklist en el chat y puedes definir las variables en `~/.zshrc` o `~/.bashrc`. La referencia completa está en [core/shared/credentials.md](./core/shared/credentials.md).

| Modo | Preparación |
|---|---|
| Conector | Los conectores de aXet Agentic se habilitan en el backend, no en archivos. El agente los ve con `search_mcp_tools` y los usa con `call_mcp_tool`. Si un agente no los ve, pide al administrador que se los asigne (`connectors:` en su definición). |
| CLI | Autentica `gh` o `glab`. Para self-hosted usa el host correspondiente. |
| API | Pega los valores en `.agentic-flow.env` y cárgalo antes de iniciar aXet.code; el YAML guarda únicamente sus nombres. |

Variables habituales: `GITHUB_TOKEN`, `GITLAB_TOKEN`, `GITLAB_VULN_API_TOKEN`,
`BITBUCKET_TOKEN`, `BITBUCKET_USER`, `JIRA_API_TOKEN`, `JIRA_EMAIL`, `TRELLO_API_KEY`,
`TRELLO_TOKEN` y `E2E_BASE_URL`, según las integraciones elegidas.

No pegues secretos en el chat ni los guardes en la configuración del flujo. Para permisos y métodos de autenticación consulta el adaptador del proveedor en `core/vcs/` o `core/tracker/`.

```text
%agentic-flow-init check
```

Para ajustar una sección:

```text
%agentic-flow-init edit tracker
```

Secciones: `vcs`, `repos`, `branches`, `tracker`, `testing`, `security`, `knowledge`
y `review`. El esquema completo está en [core/shared/config.md](./core/shared/config.md).

## Uso

| Skill en el chat | Resultado |
|---|---|
| `%agentic-flow-init [check \| edit <sección>]` | Configuración y validación (si el directorio está vacío, activa el descubrimiento desde cero) |
| `%agentic-flow-discovery [completar]` | Descubrimiento guiado de negocio, aspectos técnicos y riesgos para proyectos desde cero |
| `%agentic-flow-knowledge [generate \| split \| refresh \| audit \| agents-md]` | Conocimiento (índice global + `KNOWLEDGE.md` por módulo) y bloque de `AGENTS.md` |
| `%agentic-flow-refine [<id>]` | Historia refinada y criterios de aceptación |
| `%agentic-flow-plan [<KEY>]` | `spec.md` y `plan.md` |
| `%agentic-flow-implement <KEY>` | Implementación probada, PR por repo y `test-plan.md` |
| `%agentic-flow-review <PR> [repo]` | Hallazgos en el chat; no modifica archivos |
| `%agentic-flow-test <KEY>` | Scripts E2E y comando para ejecutarlos |
| `%agentic-flow-test results <reporte> [<KEY>]` | Resultados y plan de corrección |
| `%agentic-flow-remediate [<repo>] [csv=… \| vulns=…]` | Correcciones de dependencias y PRs |
| `%agentic-flow-backport [<repo>]` | PR de producción hacia integración |

Flujo: **refiner → planner → implementor → reviewer → tester**. Los agentes
(`agentic-flow-refiner`, `-planner`, `-implementor`, `-reviewer`, `-tester`,
`-vuln-remediator` y `-backport`) se invocan con `&agentic-flow-planner`, con la
herramienta `agent` o con `--agent <nombre>`. Cada uno carga su skill; el reviewer no tiene
herramientas de escritura.

**Delegación.** Solo la sesión principal delega: en aXet.code un subagente no puede lanzar
otros, por lo que los roles no se llaman entre sí. `knowledge` y `remediate` delegan repos
independientes desde la sesión principal o, si no es posible, trabajan en secuencia.
Un subagente que necesita una decisión devuelve `NEEDS_INPUT`; la sesión principal la
presenta con `ask_user` y lanza otro con el estado guardado. El conocimiento de tareas
paralelas se consolida mediante `KNOWLEDGE_CANDIDATES`. Ningún rol hace merge de PRs/MRs.

Ejemplos y recorrido completo:

- [Primeros pasos](./docs/getting-started.md).
- [GitLab + Jira vía conector](./examples/enterprise-gitlab-jira/README.md).
- [GitHub vía CLI + Trello vía API](./examples/startup-github-trello/README.md).

## Actualizar y desinstalar

Tras actualizar el repositorio, repite el mismo comando de instalación con `--overwrite`
después de revisar los diffs con `--dry-run`, y abre una sesión nueva.

Para desinstalar, borra `skills/agentic-flow-*`, `agents/agentic-flow-*.md` y
`agentic-flow/` de la carpeta `.axet-code/` del proyecto (o de la carpeta de configuración
global). El YAML, las reglas, el conocimiento, su bloque en `AGENTS.md` y los artefactos
permanecen para que decidas si conservarlos.

## Validación del paquete

Desde `axet-code/`, en un entorno virtual de desarrollo:

```bash
python3 -m venv /tmp/agentic-flow-axet-dev
/tmp/agentic-flow-axet-dev/bin/python -m pip install -r scripts/requirements-dev.txt
/tmp/agentic-flow-axet-dev/bin/python scripts/validate_plugin.py .
/tmp/agentic-flow-axet-dev/bin/python -m unittest discover -s scripts/tests
```

El validador comprueba frontmatter de skills y agentes, herramientas, referencias,
marcadores de ruta y rutas de otros clientes. Las pruebas de API usan respuestas simuladas
y no requieren credenciales. No sustituyen verificar el descubrimiento en una sesión nueva
ni `%agentic-flow-init check` contra tus integraciones reales.

## Solución de problemas

| Síntoma | Qué revisar |
|---|---|
| Las skills o agentes no aparecen | Abre una sesión nueva; comprueba que existen en `.axet-code/skills/` y `.axet-code/agents/` (o en la carpeta global) y que el árbol coincide con git HEAD o aceptas el diálogo de confianza. |
| Una skill dice que el paquete no está instalado | Falta `agentic-flow/` o no se ejecutó `install.py`; reinstálalo y comprueba que se ejecuta desde la raíz del proyecto. |
| No encuentra la configuración | Ejecuta `%agentic-flow-init` desde la raíz; el flujo busca exclusivamente `.axet-code/agentic-flow.yaml`. |
| No aplica las reglas | Revisa `knowledge.rules_dir` y que exista el archivo; `.axet-code/rules/` se lee desde las skills. |
| El init dice ⏳ pendiente aunque ya pegué el valor | aXet.code lee las variables al iniciar. Ciérralo y ábrelo desde la terminal donde ejecutaste `set -a; source .agentic-flow.env; set +a`, y repite `%agentic-flow-init check`. |
| Conector configurado pero no disponible | Comprueba con `search_mcp_tools` que el agente lo ve y que está asignado al agente; el init puede usar CLI/API si están configurados. |
| API devuelve 401/403 | Revisa la variable, host y permisos del token sin imprimir su valor. |
| Un agente necesita una decisión | La sesión principal debe presentar `NEEDS_INPUT` con `ask_user` y continuar con la respuesta literal. |
| `bash` pide permiso en cada comando | Añade reglas `permission.bash` (p. ej. `"python3 *": allow`) en el agente o en `permissions` de `axet-code.json`. |
