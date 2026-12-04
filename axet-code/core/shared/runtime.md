# Ejecución en aXet.code

## Rutas y configuración

El paquete se instala con `install.py`, que copia las skills y los agentes a las carpetas
de aXet.code y el resto (`core/`, `scripts/`, `templates/`, `examples/`) a una raíz del
plugin. Al copiar sustituye los marcadores de ruta del paquete que aparecen en estos
documentos (raíz del plugin y carpeta de skills) por la ruta real: relativa a la raíz del
proyecto en instalaciones de proyecto y absoluta en las globales. No existe una variable
de entorno equivalente. Si una ruta del paquete no existe en disco, el paquete no está
instalado: detente con `NEEDS_INPUT` (`gate: installation`) e indica ejecutar
`install.py`. Las rutas relativas se resuelven contra la raíz del proyecto (la carpeta que
contiene `.axet-code/`), no contra el directorio actual. Cita las rutas con espacios al construir comandos.

La configuración funcional se lee exclusivamente de `.axet-code/agentic-flow.yaml`. Las
reglas de `.axet-code/rules/` son recursos del flujo: aXet.code no las carga solas, así que
cada skill lee las que necesita. `axet-code.json` pertenece al cliente y no sustituye el
YAML del flujo. Los archivos de las carpetas de skills se pueden leer sin pedir permiso.

## Herramientas y preguntas

Usa las herramientas integradas (`view`, `grep`, `glob`, `ls`, `edit`, `multiedit`,
`write`, `bash`, `fetch`, `todos`, `lsp_diagnostics`) y no invoques las que no aparezcan en
la sesión. Para búsquedas locales usa `grep` y `glob` antes que `bash`.

**Conectores.** Los conectores de aXet Agentic sustituyen al MCP y se gestionan en el
backend, no en archivos. Descubre las herramientas con `search_mcp_tools`, llámalas con
`call_mcp_tool` y usa `list_mcp_resources` / `read_mcp_resource` para recursos. Solo los
agentes con `connectors:` en su definición, o la sesión principal, ven los conectores
habilitados. Nunca inventes nombres de herramienta: verifica con `search_mcp_tools`.

**Preguntas.** Hazlas siempre con `ask_user` (una por llamada, 2 a 4 opciones, la
recomendada primero con "(Recomendada)"; el diálogo ofrece respuesta libre). Nunca las
escribas como texto plano. Una confirmación pendiente no se considera aprobada por el paso
del tiempo. Aplica [gates.md](./gates.md) y conserva las autorizaciones ya dadas.

Los permisos de la sesión (`permissions` de `axet-code.json`, `permission:` del agente y
las listas de denegación) prevalecen sobre estas instrucciones. Si algo está denegado, no
uses otro canal para eludirlo.

## Delegación

Los roles se instalan desde `agents/*.md` a `.axet-code/agents/` (proyecto) o a la carpeta
de agentes del usuario. Se invocan con la herramienta `agent` desde la sesión principal
(por ejemplo `agent` con `subagent_type: agentic-flow-planner`) o con `&agentic-flow-planner`.

- Solo la sesión principal puede delegar: **un subagente no recibe `agent` ni
  `switch_agent`**, así que no puede lanzar otros. Los roles no se delegan entre sí.
- Las skills `agentic-flow-knowledge` y `agentic-flow-remediate` piden delegar repos
  independientes cuando `agent` está disponible y permitido. Pasa siempre la ruta absoluta
  del `SKILL.md`, la raíz del proyecto, el repo asignado, los artefactos y el alcance
  aprobado en el prompt: el subagente no ve la conversación.
- Lanza varios subagentes en un mismo mensaje para paralelizar y asigna un solo escritor
  por repo. Si la delegación no está disponible, ejecuta el mismo procedimiento
  secuencialmente; la falta de agentes no bloquea las skills.
- Un subagente que necesita una decisión devuelve `NEEDS_INPUT`. La sesión principal
  pregunta con `ask_user` y, como los subagentes no se reanudan, lanza otro con el estado
  guardado (`state_file`) y la respuesta literal, o continúa ella misma. No lances otra
  tarea sobre ese repo hasta cerrar la anterior.
