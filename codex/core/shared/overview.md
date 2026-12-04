# agentic-flow — base común

Raíz del plugin (`<PLUGIN_ROOT>`): dos directorios arriba de la carpeta que contiene este archivo (`core/shared/../..`), igual que desde la carpeta de cada skill (`skills/<skill>/../..`). En todos los comandos y referencias que leas, resuelve `<PLUGIN_ROOT>` a esa ruta absoluta del plugin (no la uses como variable de shell).

Lee primero [`runtime.md`](./runtime.md) para las capacidades de Codex y luego los contratos comunes:

1. **Configuración** — [`config.md`](./config.md) (`<PLUGIN_ROOT>/core/shared/config.md`): dónde está la config (`.codex/agentic-flow.yaml`), su esquema, cómo validarla y cómo tratar secretos.
2. **Compuertas** — [`gates.md`](./gates.md) (`<PLUGIN_ROOT>/core/shared/gates.md`): cómo preguntar al usuario en sesión principal (herramienta disponible o chat) y cómo devolver `NEEDS_INPUT` desde un subagente.
3. **Artefactos** — [`artifacts.md`](./artifacts.md) (`<PLUGIN_ROOT>/core/shared/artifacts.md`): qué archivos produce y consume cada rol y dónde viven.
4. **Conocimiento** — [`knowledge.md`](./knowledge.md) (`<PLUGIN_ROOT>/core/shared/knowledge.md`): cómo usar y mantener el archivo de conocimiento del proyecto (registro selectivo, no bitácora).
5. **Credenciales** — [`credentials.md`](./credentials.md) (`<PLUGIN_ROOT>/core/shared/credentials.md`): orden de trabajo (configurar primero, accesos después), archivo `.agentic-flow.env`, catálogo de variables y checklist de pendientes.

Los scripts auxiliares viven en `<PLUGIN_ROOT>/scripts/` y se ejecutan con `python3`. Las plantillas que se copian a los proyectos viven en `<PLUGIN_ROOT>/templates/`.

Reglas transversales:

- Nunca hagas merge ni cierres PRs/MRs.
- Nunca pidas ni muestres el valor de un token; solo el nombre de su variable de entorno.
- Escribe los artefactos en el idioma de `language` de la config.
- No inventes datos que no estén en el tracker, el código, el conocimiento o las respuestas del usuario; lo incierto se marca `[a confirmar]`.
