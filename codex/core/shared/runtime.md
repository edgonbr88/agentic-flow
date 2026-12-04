# Ejecución en Codex

## Rutas y configuración

Resuelve la ruta real del `SKILL.md` que Codex expone en su catálogo (incluidos
enlaces simbólicos). Sube dos directorios desde la carpeta de la skill para obtener `<PLUGIN_ROOT>`. El paquete completo
contiene `core/`, `scripts/` y `templates/`; no copies una skill aislada sin esos
recursos. Sustituye `<PLUGIN_ROOT>` por la ruta absoluta y cita las rutas con
espacios al construir comandos. No supongas que existe una variable de entorno
con ese nombre.

La configuración funcional se lee exclusivamente de `.codex/agentic-flow.yaml`.
Las reglas de `.codex/rules/` son recursos del flujo: cada skill debe leer las
que necesita, porque Codex no carga automáticamente todos esos Markdown.
`config.toml` pertenece al cliente Codex y no sustituye el YAML del flujo.

## Herramientas y preguntas

Usa las herramientas disponibles en la sesión: lectura/búsqueda de archivos,
edición y ejecución de comandos, además de los conectores MCP configurados.
Los nombres pueden variar entre CLI, app e IDE; no invoques herramientas que no
aparezcan en el catálogo. Para búsquedas locales usa `rg` cuando esté disponible.

Para preguntas usa `request_user_input_async` si existe; `request_user_input`
solo cuando esté disponible en el modo actual (habitualmente Plan). Si ninguna
se puede usar, pregunta en el chat y espera la respuesta. Una confirmación
pendiente no se considera aprobada por el paso del tiempo. Aplica
[gates.md](./gates.md) y conserva las autorizaciones ya dadas por el usuario.

Los permisos y restricciones de la sesión prevalecen sobre estas instrucciones.
Si una operación autorizada requiere aprobación del entorno, usa su mecanismo
de aprobación; no cambies permisos ni uses otro canal para eludir el bloqueo.

## Delegación

Los roles se instalan desde `agents/*.toml` a `.codex/agents/` en el proyecto o a
`~/.codex/agents/` (o el `CODEX_HOME` configurado). Instalar el plugin no registra
esos archivos como agentes automáticamente. Todos heredan modelo, permisos y
MCP de la sesión principal.

Las skills `knowledge` y `remediate` solicitan delegación para repos independientes
cuando esté disponible y permitida. Usa las herramientas de creación, mensajes y
espera que exponga el cliente (por ejemplo, `spawn_agent`, `send_message` y
`wait`, o sus equivalentes de colaboración). Si permiten seleccionar un rol,
selecciona el agente instalado correspondiente; si solo aceptan instrucciones,
lee su TOML y pasa `developer_instructions` como instrucciones de la tarea, sin
afirmar que cambiaste sus permisos. Pasa siempre la ruta absoluta del `SKILL.md`,
la raíz del proyecto, el repo asignado, los artefactos y el alcance aprobado.

Respeta el límite de concurrencia disponible y asigna un solo escritor por repo.
Si no hay delegación o está deshabilitada, ejecuta el mismo procedimiento
secuencialmente en la sesión principal. La falta de agentes no bloquea las skills.

Un subagente que necesita una decisión devuelve `NEEDS_INPUT`. La sesión principal
pregunta al usuario y transmite la respuesta literal. Usa la operación que
reactive al agente si ya terminó; enviar un mensaje a uno inactivo no siempre lo
reactiva. Si no puede reanudarse, crea otro con el estado guardado o continúa
secuencialmente. No lances otra tarea hasta cerrar la anterior sobre ese repo.
