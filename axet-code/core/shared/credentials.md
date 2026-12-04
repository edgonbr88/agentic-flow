# Credenciales y accesos

Orden de trabajo: **instalar el paquete → `%agentic-flow-init` → preparar accesos → `%agentic-flow-init check`**. El init no
exige accesos previos: pregunta qué herramientas usarás, deja `.axet-code/agentic-flow.yaml` completo y entrega
la lista de credenciales pendientes. `check` valida cada conexión y completa lo que dependía de un acceso
(estados del tracker, mapeo de herramientas). Este documento es la referencia que usan ambos.

## Reglas

- La config guarda **nombres** de variables de entorno, nunca valores.
- Los valores viven solo en el entorno del proceso de aXet.code. Nunca pidas ni recibas un valor en el chat.
- Tras crear `.agentic-flow.env` (sin valores) no lo leas, imprimas ni edites: es solo para que el usuario
  pegue sus credenciales.
- Para comprobar una variable usa `test -n "$NOMBRE" && echo definida || echo falta`; nunca `echo $NOMBRE`.

## Archivo de credenciales (`.agentic-flow.env`)

Lo crea el init en la raíz del proyecto con una variable **vacía** por cada nombre de entorno de la
config. Procedimiento:

1. **Ignorado por git antes de crearlo.** Si la raíz es un repo git, agrega la línea `.agentic-flow.env`
   al `.gitignore` de la raíz (solo edita ese archivo; nunca operaciones git; muestra el diff) y comprueba
   con `git check-ignore -q .agentic-flow.env`. Si la comprobación falla, **no crees el archivo** y entrega solo
   la checklist. Si la raíz es un workspace que no es un repo, no hay `.gitignore` que tocar; no modifiques los
   de los repos hijos.
2. Si el archivo ya existe, no lo leas ni lo toques: entrega solo la checklist.
3. Créalo con una variable por línea, agrupadas por integración con un comentario (para qué y permisos
   mínimos), y aplica `chmod 600`.
4. Si no puedes garantizar los pasos anteriores, no lo crees.

Ejemplo (Jira Cloud por API, GitHub por CLI, Trello descartado):

```text
# agentic-flow — pega aquí tus credenciales. Este archivo está ignorado por git. No lo compartas.
# Jira Cloud (basic): permisos de tu usuario en el proyecto
JIRA_EMAIL=
JIRA_API_TOKEN=
# Pruebas E2E: URL base del ambiente (no es un secreto)
E2E_BASE_URL=
```

Cargarlo e iniciar aXet.code:

```bash
cd <raíz del proyecto>
set -a; source .agentic-flow.env; set +a
axet-code
```

Las variables se leen **al iniciar** el cliente: si las pegas con aXet.code ya abierto, ciérralo y vuelve a
iniciarlo desde esa terminal. Una app de escritorio abierta desde el menú no hereda las variables de tu
terminal. Alternativa persistente: `export NOMBRE=…` en `~/.zshrc` o `~/.bashrc`.

## Catálogo de variables

El init propone estos nombres; el usuario puede elegir otros.

| Variable | Para qué | Permisos mínimos |
|---|---|---|
| `GITLAB_TOKEN` | GitLab: ramas, MRs, pipelines | `api` (`read_api` si solo lees) |
| `GITLAB_VULN_API_TOKEN` | GitLab Vulnerability Report (`remediate`) | `read_api` con acceso al grupo |
| `GITHUB_TOKEN` | GitHub: PRs, checks, Dependabot, issues | fine-grained: Contents RW, Pull requests RW, Checks/Actions R, Dependabot alerts R, Issues RW si es tu tracker (clásico: `repo`, `security_events`) |
| `BITBUCKET_TOKEN` (+ `BITBUCKET_USER` con auth basic) | Bitbucket: ramas, PRs, pipelines | Cloud: repositorios RW, pull requests RW, pipelines R. DC: HTTP access token con escritura en el repo |
| `JIRA_API_TOKEN` + `JIRA_EMAIL` | Jira Cloud (auth basic) | los permisos de tu usuario en el proyecto |
| `JIRA_API_TOKEN` (solo PAT) | Jira Server/DC (auth bearer) | los permisos de tu usuario en el proyecto |
| `TRELLO_API_KEY` + `TRELLO_TOKEN` | Trello (auth key-token) | token con `read,write` sobre el tablero |
| `E2E_BASE_URL` | URL del ambiente para las pruebas generadas | — |

## Sin variables: CLI y conector

| Modo | Qué hacer |
|---|---|
| CLI | `glab auth login` / `gh auth login`; en self-hosted añade `--hostname <host>`. No hay variables que pegar. |
| conector | Los conectores de aXet Agentic se habilitan en el backend (no en archivos) y se asignan al agente con `connectors:` en su definición. Comprueba que el agente los ve con `search_mcp_tools`. No hay variables que pegar; el mapeo de herramientas lo completa `%agentic-flow-init check` si el servidor no tiene preset. |

## Checklist de pendientes

El init (y `check` mientras falte algo) la entrega al usuario con este formato, solo con lo que su config
necesita:

```text
Configuración lista en .axet-code/agentic-flow.yaml. Faltan estos accesos:

| Integración | Qué hacer | Permisos mínimos |
|---|---|---|
| tracker · jira (api) | pega JIRA_EMAIL y JIRA_API_TOKEN en .agentic-flow.env | permisos de tu usuario en el proyecto |
| vcs · github (cli) | ejecuta `gh auth login` | acceso al repo |

Siguiente:
1. Abre .agentic-flow.env y pega los valores (nunca en el chat).
2. set -a; source .agentic-flow.env; set +a   y reinicia aXet.code desde esa terminal.
3. Ejecuta %agentic-flow-init check.
```

Cada línea de la tabla es una integración **pendiente**, no un error.
