# Detección previa al init

Todo es de solo lectura. Ejecuta desde la raíz del proyecto.

## Proyecto desde cero (directorio vacío)

| Qué | Cómo |
|---|---|
| ¿Hay proyecto existente? | Listar entradas de la raíz (`ls -A`) y revisar si existen archivos de código fuente, manifiestos (`package.json`, `pom.xml`, `build.gradle*`, `pyproject.toml`, `go.mod`, `Cargo.toml`, etc.), documentación con contenido o repos git con archivos/commits |
| Qué ignorar al evaluar si está vacío | Carpeta `.agents/` (p. ej. instalación de plugins del proyecto), `.git/` vacío (sin commits ni archivos rastreados), `.gitignore`, `.DS_Store`, `LICENSE` o un `README.md` vacío |
| Resultado | Si no hay archivos de proyecto ni repos con contenido → clasificar como **proyecto desde cero (directorio vacío)** para activar el descubrimiento guiado (`agentic-flow-discovery`) |

## Repositorio y repos

| Qué | Cómo |
|---|---|
| Es un repo o un workspace | `git rev-parse --is-inside-work-tree` en la raíz; si no, buscar subcarpetas con `.git` (`find . -maxdepth 2 -name .git -type d`) |
| Proveedor y host | `git -C <repo> remote get-url origin` → `gitlab.*` / `github.*` / `bitbucket.*` u otro host (self-hosted) |
| Path remoto | quitar `git@host:` o `https://host/` y `.git` del remote |
| Ramas | `git -C <repo> branch -r` → `origin/dev`, `origin/develop`, `origin/main`, `origin/master` |

## Acceso

| Qué | Cómo |
|---|---|
| Servidores MCP en Antigravity | revisar las herramientas MCP disponibles en la sesión (filtrando por `gitlab`, `github`, `bitbucket`, `jira`, `atlassian`, `trello`, `linear`), e inspeccionar las claves de `mcpServers` en `~/.gemini/config/mcp_config.json` (solo nombres, nunca imprimir secretos/tokens) y en `mcp_config.json` de plugins activos |
| CLI GitLab | `command -v glab` y `glab auth status` |
| CLI GitHub | `command -v gh` y `gh auth status` |
| Variables presentes | `for v in GITLAB_TOKEN GITHUB_TOKEN BITBUCKET_TOKEN BITBUCKET_USER JIRA_API_TOKEN JIRA_EMAIL JIRA_PAT TRELLO_API_KEY TRELLO_TOKEN GITLAB_VULN_API_TOKEN E2E_BASE_URL; do test -n "${!v}" && echo "$v definida"; done` (nunca imprimir valores) |

## Stack y comandos por repo

| Archivo | Comandos sugeridos |
|---|---|
| `build.gradle(.kts)` + `gradlew` | test `./gradlew test`, build `./gradlew clean build`; format `./gradlew spotlessApply` si hay plugin Spotless |
| `pom.xml` + `mvnw` | test `./mvnw test`, build `./mvnw clean verify`; format `./mvnw spotless:apply` si aplica |
| `package.json` | `scripts.test`, `scripts.build`, `scripts.format`/`scripts.lint` → `npm run <script>` (o `pnpm`/`yarn` según el lockfile) |
| `pyproject.toml` / `requirements*.txt` | test `pytest`; format `ruff format` / `black .` si están configurados |
| `go.mod` | test `go test ./...`, build `go build ./...`, format `gofmt -w .` |
| `Makefile` | targets `test`, `build`, `fmt`/`format` |

## Pruebas E2E

| Indicador | Framework / lenguaje |
|---|---|
| `playwright.config.ts`/`.js` | Playwright (TypeScript/JavaScript) |
| `pytest.ini`/`conftest.py` con `playwright` | Playwright (Python) |
| `cypress.config.*` | Cypress |
| `wdio.conf.*` | WebdriverIO |
| `pom.xml` con `selenium-java` | Selenium (Java) |
| `requirements*.txt`/`pyproject.toml` con `selenium` | Selenium (Python) |
| `package.json` con `selenium-webdriver` | Selenium (JavaScript) |

La carpeta que contiene la config del runner y los tests es candidata a `suite_path`.

## Tracker

- Claves en commits y ramas (`git log --oneline -50`, `git branch -r`): `ABC-123` sugiere Jira/Linear; `#123` sugiere GitHub Issues; `XX-NN` en títulos de tarjetas sugiere un prefijo de Trello.

## Conocimiento

- `ls *KNOWLEDGE*.md docs/*.md 2>/dev/null`, archivos `.md` grandes en la raíz, y rutas mencionadas en `AGENTS.md`/`GEMINI.md`.
