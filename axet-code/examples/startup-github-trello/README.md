# Ejemplo: Startup multi-repo (GitHub + Trello vía API)

Configuración de referencia para un proyecto con repos en GitHub (acceso vía CLI `gh`) y tablero Kanban en Trello (acceso vía API con `scripts/trello.py`).

## Cómo usarlo

Desde la raíz del proyecto (la carpeta que contiene `app-be`, `app-fe` y `app-migrations`):

```bash
mkdir -p .axet-code/rules
cp <ruta-del-plugin>/examples/startup-github-trello/agentic-flow.yaml .axet-code/agentic-flow.yaml
cp <ruta-del-plugin>/examples/startup-github-trello/rules/story-template.md .axet-code/rules/
```

Define las variables `TRELLO_API_KEY` y `TRELLO_TOKEN` (ver README principal), reemplaza `<TRELLO_BOARD_ID>` por el ID de tu tablero y ejecuta `%agentic-flow-init check`. Puedes verificar los nombres exactos de las columnas con:

```bash
python3 <ruta-del-plugin>/scripts/trello.py lists --board <TRELLO_BOARD_ID>
```

## Buenas prácticas de seguridad

Nunca escribas `TRELLO_API_KEY` ni `TRELLO_TOKEN` dentro del código ni de `agentic-flow.yaml`. En `agentic-flow` las credenciales siempre se leen desde variables de entorno.

## Qué incluye

| Archivo | Contenido |
|---|---|
| `agentic-flow.yaml` | GitHub vía `gh`, Trello vía API (`scripts/trello.py`), prefijo `APP`, columnas `To Refine` → `To Do`, conocimiento en `PROJECT_KNOWLEDGE.md` |
| `rules/story-template.md` | Formato `[APP-XX]`, dimensiones de análisis (negocio, privacidad/cumplimiento, DDL dbmate, Spring Boot 3, Angular 18+) |
