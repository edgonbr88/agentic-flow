---
name: shared
description: >
  Base común de agentic-flow: cómo encontrar y validar la configuración del proyecto
  (.claude/agentic-flow.yaml), el protocolo de compuertas para preguntar al usuario (también
  desde subagentes con NEEDS_INPUT), el contrato de artefactos por historia y la regla de
  mantenimiento del archivo de conocimiento. La precargan todos los agentes de agentic-flow.
user-invocable: false
---

# agentic-flow — base común

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`. En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza la variable CLAUDE_PLUGIN_ROOT por esta ruta absoluta (no la uses como variable de shell).

Lee estos documentos antes de actuar en cualquier rol de agentic-flow:

1. **Configuración** — `${CLAUDE_PLUGIN_ROOT}/skills/shared/config.md`: dónde está la
   config, su esquema, cómo validarla y cómo tratar secretos.
2. **Compuertas** — `${CLAUDE_PLUGIN_ROOT}/skills/shared/gates.md`: cómo preguntar al
   usuario en sesión principal y cómo devolver `NEEDS_INPUT` desde un subagente.
3. **Artefactos** — `${CLAUDE_PLUGIN_ROOT}/skills/shared/artifacts.md`: qué archivos produce
   y consume cada rol y dónde viven.
4. **Conocimiento** — `${CLAUDE_PLUGIN_ROOT}/skills/shared/knowledge.md`: cómo usar y
   mantener el archivo de conocimiento del proyecto (registro selectivo, no bitácora).
5. **Credenciales** — `${CLAUDE_PLUGIN_ROOT}/skills/shared/credentials.md`: orden de trabajo (configurar primero, accesos después), archivo `.agentic-flow.env`, catálogo de variables y checklist de pendientes.

Los scripts auxiliares viven en `${CLAUDE_PLUGIN_ROOT}/scripts/` y se ejecutan con
`python3`. Las plantillas que se copian a los proyectos viven en
`${CLAUDE_PLUGIN_ROOT}/templates/`.

Reglas transversales:

- Nunca hagas merge ni cierres PRs/MRs.
- Nunca pidas ni muestres el valor de un token; solo el nombre de su variable de entorno.
- Escribe los artefactos en el idioma de `language` de la config.
- No inventes datos que no estén en el tracker, el código, el conocimiento o las respuestas
  del usuario; lo incierto se marca `[a confirmar]`.
