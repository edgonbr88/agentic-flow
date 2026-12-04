---
name: agentic-flow-knowledge
description: >-
  Genera, refresca o audita el archivo de conocimiento del proyecto (tecnologías,
  arquitectura, componentes, flujos, modelo de datos, lógica de negocio, integraciones,
  convenciones, decisiones y trampas), analizando el código y entrevistando al usuario, y
  agrega a AGENTS.md o GEMINI.md la regla para mantenerlo vivo. Úsala con
  /agentic-flow-knowledge generate | refresh | audit | agents-md; /agentic-flow-init la
  invoca.
---

# Archivo de conocimiento del proyecto

Raíz del plugin (`<PLUGIN_ROOT>`): dos niveles arriba de este archivo `SKILL.md` (`../..`). En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza `<PLUGIN_ROOT>` por esa ruta absoluta del plugin (no la uses como variable de shell).

## Cuándo usar

- `generate`: el proyecto no tiene archivo de conocimiento (lo invoca `agentic-flow-init`).
- `refresh`: el archivo existe pero el proyecto cambió mucho.
- `audit`: sospechas que el archivo contradice al código.
- `agents-md`: agregar o actualizar en `AGENTS.md` (o `GEMINI.md`) la regla de uso y mantenimiento.

Sin argumento: si `knowledge.primary` no existe → `generate`; si existe → pregunta cuál.

Antes de empezar lee `<PLUGIN_ROOT>/core/shared/config.md` (raíz del proyecto y `knowledge.primary`) y `<PLUGIN_ROOT>/core/shared/knowledge.md` (criterio de registro). Si aún no hay config (llamada desde `agentic-flow-init` antes de escribirla), usa la raíz actual y el archivo que `agentic-flow-init` te indique.

## Procedimiento

### generate

Si `knowledge.primary` ya existe, detente y ofrece `refresh`. Sigue estas fases en orden:

1. **Preguntas iniciales** (antes de analizar). Pregunta, de a una y como texto abierto:
   - "Descríbeme el proyecto con tus palabras: qué es, para quién y qué problema resuelve."
   - "¿Hay documentos, enlaces o personas de referencia que deba considerar (specs, diseños, ADRs, wikis, backlog)?"
   Lee los documentos indicados durante el análisis y ofrece agregarlos a `knowledge.docs`.
2. **Análisis** del proyecto según [references/analysis-checklist.md](./references/analysis-checklist.md) (`<PLUGIN_ROOT>/skills/agentic-flow-knowledge/references/analysis-checklist.md`).
   - Un solo repo: analízalo tú mismo.
   - Multi-repo: lanza **un subagente `research` por repo con `invoke_subagent`, todos en un solo turno** (en paralelo). Pide a cada uno un resumen estructurado por las secciones 2–10 de la plantilla, con rutas de archivo como evidencia y sin pegar código. Luego cruza los resúmenes para describir contratos y flujos entre repos.
3. **Entrevista de enriquecimiento** (antes de escribir). Presenta en 5–10 líneas lo que entendiste (stack, componentes, flujos principales) y luego pregunta por los vacíos siguiendo [references/interview-guide.md](./references/interview-guide.md) (`<PLUGIN_ROOT>/skills/agentic-flow-knowledge/references/interview-guide.md`):
   - De a una, específicas a lo que encontraste, priorizadas por impacto.
   - Sin tope fijo. El usuario puede cortar en cualquier momento con "suficiente"; lo no cubierto queda `pendiente de validar`.
   - Si el usuario corrige algo del análisis, gana el usuario, salvo que el código diga otra cosa: en ese caso muestra la evidencia (archivo y línea) y pregunta.
4. **Confirmación del índice.** Muestra una línea por sección con lo que contendrá y pide aprobación antes de escribir.
5. **Escritura** en `knowledge.primary` usando `<PLUGIN_ROOT>/templates/knowledge-base.md`: reemplaza los comentarios por contenido, omite secciones sin información, conserva la sección 12. Reporta la ruta y un resumen de una línea por sección.

### refresh

1. Lee el archivo actual y vuelve a analizar el proyecto (fase 2 de `generate`).
2. Presenta los cambios propuestos por sección: agregar, actualizar, eliminar (con motivo y evidencia).
3. Aplica solo lo que el usuario apruebe. Si surgen vacíos importantes, ofrece una entrevista corta (fase 3).

### audit

1. Extrae del archivo las afirmaciones verificables: stack y versiones, rutas, repos, endpoints, tablas, comandos, variables de entorno.
2. Contrástalas con el código y la configuración.
3. Reporta en una tabla: afirmación | evidencia en el código | estado (ok / contradice / no verificable). No edites sin aprobación; ofrece aplicar las correcciones.

### agents-md

1. Elige el archivo destino en `<raíz>`: `AGENTS.md` (por defecto) o `GEMINI.md` si el proyecto ya usa `GEMINI.md` o el usuario lo solicita (pregunta con `ask_question` si ambos o ninguno existen y hay duda).
2. Toma `<PLUGIN_ROOT>/templates/agents-md-block.md` y reemplaza `{{knowledge_primary}}` por la ruta de `knowledge.primary` relativa a la raíz.
3. Muestra el bloque y pide confirmación.
4. En `<raíz>/<AGENTS.md|GEMINI.md>`: si no existe, créalo con el bloque; si existe y ya tiene los marcadores `<!-- agentic-flow:knowledge:start -->` … `end`, reemplaza solo lo que hay entre ellos; si existe sin marcadores, agrega el bloque al final. Nunca modifiques el resto del archivo.

## Reglas

- No inventes: todo lo que escribas sale del código, de los documentos o del usuario. Lo inferido se marca como inferido; lo no confirmado, `pendiente de validar`.
- Nunca escribas secretos (tokens, contraseñas, cadenas de conexión con credenciales): como mucho el nombre de la variable o dónde obtenerlos.
- No reescribas un archivo existente sin aprobación explícita.
- Conciso y accionable: el archivo es contexto para decidir, no documentación exhaustiva. Prefiere tablas y listas; nada de código pegado salvo fragmentos imprescindibles.
- Escribe en el idioma de `language` de la config.
