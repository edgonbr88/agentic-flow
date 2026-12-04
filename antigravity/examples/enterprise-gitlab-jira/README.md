# Ejemplo: Enterprise multi-repo (GitLab + Jira vía MCP)

Configuración y reglas de referencia para un workspace multi-repo con backend Java/Spring Boot, frontend Angular, API gateway y migraciones Liquibase.

## Cómo usarlo

Desde la raíz del workspace (la carpeta que contiene `acme-api`, `acme-web`, `acme-gateway`, …):

```bash
mkdir -p .agents/rules
cp <ruta-del-plugin>/examples/enterprise-gitlab-jira/agentic-flow.yaml .agents/agentic-flow.yaml
cp <ruta-del-plugin>/examples/enterprise-gitlab-jira/rules/*.md .agents/rules/
```

Edita los remotes, host de Jira y rutas de repos según tu organización, y luego ejecuta `/agentic-flow-init check` para validar las conexiones.

## Qué incluye

| Archivo | Contenido |
|---|---|
| `agentic-flow.yaml` | GitLab vía MCP, Jira Cloud vía MCP (proyecto `ACME`), 5 repos, ramas `dev`/`main`, Playwright en `acme-web/e2e`, Vulnerability Report de grupo, conocimiento en `PROJECT_KNOWLEDGE.md` |
| `rules/coding-rules.md` | Spotless, imports, proyecciones JPA, DTO wrapper para OpenAPI/gRPC gateway, helpers compartidos por interfaz `default`, sincronización con `openapi.yaml`, `catchError` en `switchMap`, código muerto, sin comentarios |
| `rules/review-rules.md` | R-G1, R-J1–R-J10, R-A1–R-A2, R-B1 con mapeo de capas y severidades |
| `rules/testing.md` | Suite Playwright existente, manejo de sesión y pruebas multi-rol |
| `rules/planning.md` | Regla de sincronización de gateway, cobertura de unit tests en backend, impacto por capas |

## Variables de entorno

- `GITLAB_VULN_API_TOKEN`: en `<workspace>/.env` (permisos `600`, fuera de git).
- Los servidores MCP de GitLab y Jira se configuran en `~/.gemini/config/mcp_config.json` o en el gestor de MCP Servers de Antigravity.
- Respaldo por API: `GITLAB_TOKEN`, `JIRA_API_TOKEN` + `JIRA_EMAIL`.
