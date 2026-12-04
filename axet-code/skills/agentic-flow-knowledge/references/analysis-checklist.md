# Checklist de análisis del proyecto

Qué leer para cada sección del archivo de conocimiento. Anota siempre la ruta que respalda
cada afirmación.

| Sección | Fuentes |
|---|---|
| 1. Visión y dominio | `README*`, `docs/`, documentos indicados por el usuario, nombres de entidades y casos de uso, textos de la UI (i18n) |
| 2. Arquitectura y stack | manifiestos: `build.gradle*`, `pom.xml`, `package.json`, `pyproject.toml`/`requirements*.txt`, `go.mod`, `Cargo.toml`, `*.csproj`; versiones de lenguaje y framework; `Dockerfile`, `docker-compose*` |
| 3. Repositorios y componentes | estructura de carpetas y módulos, `settings.gradle`, workspaces de npm, puntos de entrada (`main`, `Application`, `app.module`), clientes HTTP entre repos |
| 4. Flujos end-to-end | rutas/controladores (`@RestController`, `router`, `urls.py`), servicios que orquestan, rutas del frontend, gateways (`GatewayRoutes`, `openapi.yaml`), colas/eventos |
| 5. Modelo de datos | migraciones y DDL (`migrations/`, Liquibase, Flyway, dbmate, Alembic, Prisma), entidades ORM, enums |
| 6. Integraciones y entornos | URLs y clientes externos, variables de entorno (`.env.example`, `application-*.yml`), CI (`.gitlab-ci.yml`, `.github/workflows/`, `bitbucket-pipelines.yml`, `Jenkinsfile`), IaC (Terraform, Helm, k8s), ambientes |
| 7. Seguridad y regulación | configuración de auth (Spring Security, guards, middlewares), roles/permisos, manejo de datos sensibles, documentos legales |
| 8. Convenciones | linters y formatters (`.editorconfig`, Spotless, ESLint, Prettier, Ruff), `CONTRIBUTING*`, plantillas de PR, `AGENTS.md`/`GEMINI.md`/`CLAUDE.md`, estilo de commits (`git log --oneline -30`), estrategia de ramas |
| 9. Decisiones | ADRs (`docs/adr`, `decisions/`), comentarios de diseño en docs, historial de commits relevantes |
| 10. Riesgos y trampas | `TODO`/`FIXME`/`HACK` relevantes, tests deshabilitados, dependencias desactualizadas o vulnerables, issues abiertos conocidos |
| 11. Onboarding | cómo levantar el entorno (`README`, `Makefile`, scripts), comandos de test y build, datos de prueba |

Cómo trabajar:

- Empieza por lo barato: README, manifiestos y árbol de carpetas (2–3 niveles).
- No leas archivos generados ni dependencias (`node_modules/`, `target/`, `build/`, `dist/`).
- Para repos grandes, muestrea: un controlador, un servicio y una entidad por módulo.
- Registra los vacíos (lo que el código no responde) como insumo de la entrevista.
