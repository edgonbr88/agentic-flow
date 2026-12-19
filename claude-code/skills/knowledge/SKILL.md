---
name: knowledge
description: >
  Genera, divide en módulos, refresca o audita el conocimiento del proyecto (contexto global
  e índice en PROJECT_KNOWLEDGE.md más archivos KNOWLEDGE.md por subdirectorio/módulo para
  ahorrar contexto), analizando el código y entrevistando al usuario, y agrega al CLAUDE.md
  la regla para mantenerlo vivo. Úsala con /agentic-flow:knowledge generate | split |
  refresh | audit | claude-md; /agentic-flow:init la invoca.
argument-hint: "[generate|split|refresh|audit|claude-md]"
---

# Archivo de conocimiento del proyecto

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`. En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza la variable CLAUDE_PLUGIN_ROOT por esta ruta absoluta (no la uses como variable de shell).

## Cuándo usar

- `generate`: el proyecto no tiene archivo de conocimiento (lo invoca `init`).
- `split`: migrar un `knowledge.primary` monolítico existente al modo modular (principal como índice + `<subdirectorio>/<module_file>` por módulo/repo).
- `refresh [<ruta>]`: el archivo existe pero el proyecto cambió mucho (opcionalmente limitado a un subdirectorio).
- `audit [<ruta>]`: sospechas que el archivo principal o algún `KNOWLEDGE.md` local contradice al código o tiene enlaces rotos en el índice.
- `claude-md`: agregar o actualizar en `CLAUDE.md` la regla de uso, carga bajo demanda y mantenimiento.

Sin argumento: si `knowledge.primary` no existe → `generate`; si existe → pregunta cuál (`refresh`, `audit`, `split`, `claude-md`).

Antes de empezar lee `${CLAUDE_PLUGIN_ROOT}/skills/shared/config.md` (raíz del proyecto,
`knowledge.primary`, `knowledge.modular` y `knowledge.module_file`, default `KNOWLEDGE.md`)
y `${CLAUDE_PLUGIN_ROOT}/skills/shared/knowledge.md` (criterio de carga bajo demanda y
registro por nivel). Si aún no hay config (llamada desde `init` antes de escribirla), usa la
raíz actual y los valores que `init` te indique.

## Procedimiento

### generate

Si `knowledge.primary` ya existe, detente y ofrece `refresh` (o `split` si aún es monolítico y quieres modularizarlo). Si el directorio está vacío (proyecto desde cero sin código fuente ni manifiestos), ofrece ejecutar `/agentic-flow:discovery` (`${CLAUDE_PLUGIN_ROOT}/skills/discovery/SKILL.md`) para conducir el descubrimiento de negocio, aspectos técnicos y riesgos antes de redactar el conocimiento inicial. Sigue estas fases en orden:

1. **Preguntas iniciales** (antes de analizar). Pregunta, de a una y como texto abierto:
   - "Descríbeme el proyecto con tus palabras: qué es, para quién y qué problema resuelve."
   - "¿Hay documentos, enlaces o personas de referencia que deba considerar (specs, diseños,
     ADRs, wikis, backlog)?"
   Lee los documentos indicados durante el análisis y ofrece agregarlos a `knowledge.docs`.
2. **Análisis** del proyecto según
   `${CLAUDE_PLUGIN_ROOT}/skills/knowledge/references/analysis-checklist.md`.
   - Un solo repo: analízalo tú mismo.
   - Multi-repo: lanza **un subagente `Explore` por repo, todos en un solo mensaje**
     (en paralelo). Pide a cada uno un resumen estructurado por las secciones 2–10 de la
     plantilla, con rutas de archivo como evidencia y sin pegar código. Luego cruza los
     resúmenes para describir contratos y flujos entre repos.
3. **Estructura del conocimiento (único vs. modular).** Según `knowledge.modular` y lo
   detectado en la fase 2:
   - Si hay varios repos o subdirectorios/módulos con responsabilidad propia (`backend/`,
     `frontend/`, `services/<x>/`, `packages/<x>/`, evitando carpetas triviales como
     `utils/` o `assets/`) y `knowledge.modular` es `auto` o `true`: propone usar **modo
     modular** (`knowledge.primary` como contexto global e índice en sección 3 +
     `<subdirectorio>/<module_file>` por cada módulo) y confirma con `AskUserQuestion` la
     lista de subdirectorios que tendrán su propio archivo.
   - Si es un proyecto pequeño de un solo módulo o `knowledge.modular: false`, usa un único
     `knowledge.primary`.
4. **Entrevista de enriquecimiento** (antes de escribir). Presenta en 5–10 líneas lo que
   entendiste (stack, componentes, flujos principales) y luego pregunta por los vacíos
   siguiendo `${CLAUDE_PLUGIN_ROOT}/skills/knowledge/references/interview-guide.md`:
   - De a una, específicas a lo que encontraste, priorizadas por impacto.
   - Sin tope fijo. El usuario puede cortar en cualquier momento con "suficiente"; lo no
     cubierto queda `pendiente de validar`.
   - Si el usuario corrige algo del análisis, gana el usuario, salvo que el código diga
     otra cosa: en ese caso muestra la evidencia (archivo y línea) y pregunta.
5. **Confirmación del índice.** Muestra una línea por sección de `knowledge.primary` (y, en
   modo modular, la lista de `<subdirectorio>/<module_file>` a crear con su resumen) y pide
   aprobación antes de escribir.
6. **Escritura:**
   - En `knowledge.primary` usa `${CLAUDE_PLUGIN_ROOT}/templates/knowledge-base.md`:
     reemplaza los comentarios por contenido, omite secciones sin información, conserva la
     sección 12. En modo modular, mantén `knowledge.primary` ligero (contexto transversal +
     tabla índice en la sección 3 con ruta a cada `<module_file>` y cuándo cargarlo).
   - En modo modular, escribe cada `<subdirectorio>/<module_file>` usando
     `${CLAUDE_PLUGIN_ROOT}/templates/knowledge-module.md` con los detalles específicos de
     ese subdirectorio (sin duplicar lo global).
   - Reporta las rutas escritas y un resumen de una línea por archivo/sección.

### split

Divide un `knowledge.primary` existente y grande en contexto global + índice y archivos
`<subdirectorio>/<module_file>` por módulo/repo:

1. Lee `knowledge.primary` y detecta los repositorios o subdirectorios con responsabilidad
   propia del proyecto (criterio de `analysis-checklist.md`).
2. Propone al usuario el plan de división: lista de subdirectorios que recibirán
   `<module_file>`, qué contenido se mueve a cada uno y qué permanece en `knowledge.primary`
   (negocio, arquitectura global, contratos entre módulos y tabla índice en sección 3).
3. Tras confirmación explícita, crea cada `<subdirectorio>/<module_file>` usando
   `${CLAUDE_PLUGIN_ROOT}/templates/knowledge-module.md` (sin sobrescribir ninguno existente
   sin diff y aprobación) y actualiza `knowledge.primary`.
4. Si en `.claude/agentic-flow.yaml` `knowledge.modular` es `false`, ofrece actualizarlo a
   `true`.

### refresh

1. Si se indicó una `<ruta>` de subdirectorio, refresca solo ese
   `<subdirectorio>/<module_file>` y verifica que su entrada en el índice de
   `knowledge.primary` siga vigente.
2. Si no se indicó ruta, lee `knowledge.primary` y los `<subdirectorio>/<module_file>`
   existentes, vuelve a analizar el proyecto (fase 2 de `generate`) y detecta además módulos
   nuevos sin archivo/índice o módulos eliminados que sigan listados.
3. Presenta los cambios propuestos por archivo y sección: agregar, actualizar, eliminar
   (con motivo y evidencia).
4. Aplica solo lo que el usuario apruebe. Si surgen vacíos importantes, ofrece una
   entrevista corta (fase 4 de `generate`).

### audit

1. Extrae afirmaciones verificables de `knowledge.primary` y de los
   `<subdirectorio>/<module_file>` (o solo del subdirectorio indicado): stack y versiones,
   rutas, repos, endpoints, tablas, comandos, variables de entorno y enlaces de la tabla
   índice.
2. Contrástalas con el código y la configuración; verifica también si hay enlaces rotos en
   el índice, módulos importantes sin registrar o contenido duplicado entre el principal y
   los locales.
3. Reporta en una tabla: archivo | afirmación | evidencia en el código | estado (ok /
   contradice / no verificable / duplicado / enlace roto). No edites sin aprobación; ofrece
   aplicar las correcciones.

### claude-md

1. Toma `${CLAUDE_PLUGIN_ROOT}/templates/claude-md-block.md` y reemplaza
   `{{knowledge_primary}}` por la ruta de `knowledge.primary` relativa a la raíz.
2. Muestra el bloque y pide confirmación.
3. En `<raíz>/CLAUDE.md`: si no existe, créalo con el bloque; si existe y ya tiene los
   marcadores `<!-- agentic-flow:knowledge:start -->` … `end`, reemplaza solo lo que hay
   entre ellos; si existe sin marcadores, agrega el bloque al final. Nunca modifiques el
   resto del archivo.

## Reglas

- No inventes: todo lo que escribas sale del código, de los documentos o del usuario. Lo
  inferido se marca como inferido; lo no confirmado, `pendiente de validar`.
- Nunca escribas secretos (tokens, contraseñas, cadenas de conexión con credenciales):
  como mucho el nombre de la variable o dónde obtenerlos.
- No reescribas un archivo existente sin aprobación explícita.
- En modo modular, evita duplicar información entre `knowledge.primary` y los
  `<subdirectorio>/<module_file>`, y no crees archivos para carpetas triviales (`utils/`,
  `assets/`, etc.).
- Conciso y accionable: el archivo es contexto para decidir, no documentación exhaustiva.
  Prefiere tablas y listas; nada de código pegado salvo fragmentos imprescindibles.
- Escribe en el idioma de `language` de la config.
