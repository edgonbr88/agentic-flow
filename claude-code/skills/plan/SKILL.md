---
name: plan
description: >
  Prepara el plan de implementación de una historia del tracker: la obtiene (por id o las
  que están en desarrollo del usuario), usa el conocimiento del proyecto para decidir el
  enfoque, la clasifica (Bounded o Architectural), acuerda el diseño con el usuario y deja
  un plan.md por tareas con TDD, listo para que el implementor lo ejecute sin ambigüedades.
  Úsala con /agentic-flow:plan [<KEY>] o "prepara la historia <KEY>".
argument-hint: "[<KEY>]"
---

# Planificación de historias

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`. En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza la variable CLAUDE_PLUGIN_ROOT por esta ruta absoluta (no la uses como variable de shell).

## Cuándo usar

Una historia está lista para desarrollarse y necesita un plan ejecutable. Requiere en la
config: `tracker.*` (con `states.in_progress` si no se da un KEY), `vcs.repos` (rutas y
`commands`), `knowledge.*`, `artifacts_dir`.

Lee antes: `${CLAUDE_PLUGIN_ROOT}/skills/shared/SKILL.md`, la skill `tracker` y
`${CLAUDE_PLUGIN_ROOT}/skills/plan/references/plan-format.md`.

## Procedimiento

1. **Obtener la historia.**
   - Con `$ARGUMENTS` = KEY: `tracker.get(KEY)`.
   - Sin KEY: `tracker.list(in_progress)` filtrado por `tracker.assignee`; si hay varias,
     el usuario elige.
   - Si existe `<artifacts_dir>/stories/<KEY>/refinement.md`, léelo: contiene las
     aclaraciones ya acordadas.
   - Usa el resultado completo (título, descripción, criterios, comentarios) como fuente de
     verdad.
2. **Contexto técnico (solo para decidir).** Lee `knowledge.primary` (contexto global e
   índice), el `knowledge.module_file` **solo** de los subdirectorios/módulos afectados
   (agregando otros bajo demanda si la exploración los involucra), los `knowledge.docs`
   relevantes y `<rules_dir>/planning.md` y `<rules_dir>/coding-rules.md` si existen.
   Identifica capas y repos afectados, convenciones y trampas conocidas. **No vuelques ese
   contenido en el plan.**
3. **Clasificar** y anunciarlo antes de continuar:
   - **Bounded**: cambio acotado a flujos que ya existen y se pueden leer hoy en el código
     (un flag, un endpoint sobre base existente, una corrección de lógica). Si no existe
     flujo previo, no es Bounded.
   - **Architectural**: feature nueva, subsistema nuevo, cambios que reestructuran cómo
     encajan los componentes o alteran interfaces que otros consumen.
   - Ante la duda, la más pesada. Una vez elegida, no la degrades a mitad del proceso.
4. **Ruta Bounded.**
   1. Explora los archivos que vas a tocar.
   2. Pregunta solo lo que cambie el diseño, de a una.
   3. **Compuerta `plan-design`:** presenta el diseño corto (enfoque, archivos, cómo
      probar) y espera aprobación explícita.
5. **Ruta Architectural.**
   1. Explora el contexto: archivos clave, patrones existentes, contratos entre repos.
   2. Preguntas de a una sobre propósito, restricciones y criterios de éxito.
   3. Propón 2–3 enfoques con trade-offs y tu recomendación.
   4. **Compuerta `plan-design`:** presenta el diseño por secciones (arquitectura,
      componentes, flujo de datos, manejo de errores, testing) y pide aprobación al final de
      cada una.
   5. Escribe `<artifacts_dir>/stories/<KEY>/spec.md`; autorrevisión (placeholders,
      contradicciones, ambigüedades) y corrige.
   6. **Compuerta `plan-spec`:** pide al usuario revisar el spec; aplica cambios hasta su
      aprobación.
6. **Escribir el plan** en `<artifacts_dir>/stories/<KEY>/plan.md` con el formato de
   `plan-format.md`: tareas TDD con código real, comandos exactos tomados de
   `vcs.repos[].commands` (o del proyecto), rutas exactas por repo, `Estado: LISTO`.
   Aplica las tareas obligatorias de `planning.md` (p. ej. sincronizaciones entre capas).
7. **Autorrevisión** del plan (ver `plan-format.md`) y corrección inline.
8. **Reporte:** ruta del plan, resumen de una línea y opciones de ejecución:
   "1) `agentic-flow:implementor` en un agente dedicado, 2) ejecución en esta sesión con
   `/agentic-flow:implement <KEY>`".

Si `superpowers` está instalado puedes apoyarte en sus skills de brainstorming y
writing-plans para las rutas de diseño, respetando este formato de plan; no es requisito.

## Reglas

- **Compuerta dura:** nunca escribas el plan sin aprobación explícita del diseño. Presentar
  y empezar a escribir en el mismo mensaje es saltarse la compuerta.
- El plan contiene solo la implementación de esa historia: nada de arquitectura general,
  resúmenes del conocimiento ni contexto de otras historias.
- Las preguntas van al chat (o `NEEDS_INPUT`), nunca dentro del plan.
- No inventes detalles técnicos que no estén en la historia, el código, el conocimiento o
  las respuestas; lo incierto va como `[a confirmar con el equipo]` y entonces el plan
  queda `Estado: PRELIMINAR`.
- Si las reglas del proyecto exigen tests por método, el plan los incluye; si no aplica,
  documenta por qué.

## Conocimiento

Al terminar aplica `${CLAUDE_PLUGIN_ROOT}/skills/shared/knowledge.md`. Para este rol suele
calificar: decisiones de arquitectura y sus motivos, contratos entre capas descubiertos,
trampas encontradas al explorar.
