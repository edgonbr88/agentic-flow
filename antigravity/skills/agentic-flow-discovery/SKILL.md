---
name: agentic-flow-discovery
description: >-
  Guía el descubrimiento de un proyecto desde cero mediante preguntas estructuradas sobre
  negocio (problema, KPIs, MVP, presupuesto, retorno, gobernanza), aspectos técnicos
  (escala, build vs. buy, stack, integraciones, seguridad, infraestructura, costos) y
  gestión de riesgos (supuestos críticos y dependencias externas), y plasma el contexto
  inicial en el archivo de conocimiento. /agentic-flow-init la invoca automáticamente
  cuando el directorio está vacío; también puede usarse directamente con
  /agentic-flow-discovery [completar].
---

# Descubrimiento de proyecto desde cero

Raíz del plugin (`<PLUGIN_ROOT>`): dos niveles arriba de este archivo `SKILL.md` (`../..`). En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza `<PLUGIN_ROOT>` por esa ruta absoluta del plugin (no la uses como variable de shell).

## Cuándo usar

- Automáticamente desde `/agentic-flow-init` cuando el directorio de trabajo está vacío (sin código fuente, manifiestos ni repositorios con contenido).
- Directamente con `/agentic-flow-discovery` para estructurar un proyecto nuevo antes de escribir código.
- Con `/agentic-flow-discovery completar` para retomar y completar los puntos que quedaron `pendiente de validar` en el archivo de conocimiento.

Antes de empezar lee `<PLUGIN_ROOT>/core/shared/knowledge.md` (criterio de registro) y [references/discovery-guide.md](./references/discovery-guide.md) (`<PLUGIN_ROOT>/skills/agentic-flow-discovery/references/discovery-guide.md`). Si ya existe `.agents/agentic-flow.yaml`, lee `<PLUGIN_ROOT>/core/shared/config.md` para conocer `knowledge.primary` y `language`; si aún no existe (llamada desde `agentic-flow-init` antes de escribirla), usa la raíz actual, `PROJECT_KNOWLEDGE.md` (o la ruta que `agentic-flow-init` indique) y el idioma del usuario.

## Procedimiento

### 1. Contexto inicial

1. Si se invocó con `completar` y ya existe `knowledge.primary`, léelo primero, identifica qué temas de `discovery-guide.md` faltan o están marcados `pendiente de validar`, muéstralos y enfoca la entrevista solo en esos vacíos.
2. Si es un descubrimiento nuevo, comienza con una pregunta abierta:
   - "Cuéntame con tus palabras qué proyecto o negocio quieres desarrollar y si ya tienes algún documento, nota o referencia inicial que deba leer."
3. Si el usuario aporta documentos o rutas, léelos antes de preguntar para evitar preguntas ya respondidas y ofrece incluirlos en `knowledge.docs`.

### 2. Entrevista guiada por bloques

Recorre los tres bloques de [references/discovery-guide.md](./references/discovery-guide.md) (`<PLUGIN_ROOT>/skills/agentic-flow-discovery/references/discovery-guide.md`) en orden:

1. **Aspectos de Negocio (El "Por qué" y el "Qué"):** problema y propuesta de valor, métricas de éxito (KPIs), alcance y MVP (incluyendo qué queda explícitamente fuera), restricciones de tiempo y presupuesto, modelo de retorno, gobernanza y stakeholders.
2. **Aspectos Técnicos (El "Cómo"):** escala y rendimiento (día 1 vs. 12 meses y picos), construir vs. comprar (Build vs. Buy), stack y capacidades del equipo, integraciones y datos iniciales, seguridad y cumplimiento legal, infraestructura y operación, mantenimiento y costos recurrentes.
3. **Alineación y Gestión de Riesgos:** supuestos críticos (hipótesis más arriesgada y cómo validarla rápido y barato) y dependencias externas.

**Cómo preguntar:**

- De a un tema por turno, adaptando la pregunta al contexto que ya compartió el usuario (omite lo que ya respondió).
- Cuando existan alternativas claras, usa `ask_question` (máximo 4 opciones, la recomendada primero con `"(Recommended)"`); para definiciones de negocio, métricas, alcance o hipótesis, usa texto abierto.
- Al cerrar cada bloque, resume brevemente lo acordado y anuncia el siguiente bloque.
- Respeta siempre las respuestas especiales (`no sé` → `pendiente de validar`, `saltar bloque`, `suficiente`).

### 3. Síntesis y detección de tensiones

Antes de escribir, presenta:

1. Un resumen conciso (5–10 líneas) del negocio, enfoque técnico y riesgos acordados.
2. Las tensiones o riesgos críticos detectados (p. ej. plazos vs. curva de aprendizaje del stack, datos sensibles vs. alcance del MVP) y la lista de puntos `pendiente de validar`.
3. Una línea por sección del índice propuesto para `knowledge.primary` y pide aprobación antes de escribir.

### 4. Escritura del conocimiento inicial

1. Usa `<PLUGIN_ROOT>/templates/knowledge-base.md` mapeando cada respuesta a su sección destino (según `discovery-guide.md`), reemplaza los comentarios por contenido concreto, omite secciones sin información y conserva la sección 12. Si la arquitectura prevista ya contempla varios módulos o repositorios independientes, deja la sección 3 estructurada como tabla índice con sus futuros `<subdirectorio>/KNOWLEDGE.md` (marcados como `por crear al inicializar el módulo`, o créalos desde `<PLUGIN_ROOT>/templates/knowledge-module.md` si esas carpetas ya existen).
2. Si `knowledge.primary` ya existe, muestra el diff propuesto y aplica solo tras confirmación explícita.
3. Reporta la ruta escrita y un resumen de una línea por sección.
4. Si fuiste invocada desde `/agentic-flow-init`, entrega al flujo del `init` los insumos técnicos detectados (stack, estructura de repositorios prevista, framework de pruebas, infra/VCS/tracker y seguridad) para usarlos como propuestas en los pasos siguientes.

## Reglas

- Haz una pregunta/tema a la vez; nunca vuelques los 15 temas en un solo mensaje.
- No inventes: todo sale del usuario o de documentos aportados. Lo inferido se marca como inferido; lo no definido, `pendiente de validar`.
- Nunca pidas ni escribas secretos (tokens, contraseñas, claves de API).
- No sobrescribas un archivo de conocimiento existente sin confirmación explícita y diff previo.
- Conciso y accionable: tablas y listas cortas pensadas para orientar futuras decisiones de refinamiento, arquitectura e implementación.
- Escribe en el idioma de `language` de la config (o el idioma del usuario si aún no existe config).
