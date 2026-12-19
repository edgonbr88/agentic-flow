---
name: remediate
description: >
  Remedia vulnerabilidades de dependencias (Gradle, Maven, npm) en los repos del proyecto.
  Modo automático: obtiene los hallazgos de las fuentes configuradas (GitLab Vulnerability
  Report, GitHub Dependabot, CSV de Snyk, escaneo local), pide una sola aprobación y abre un
  PR por repo en paralelo. Modo manual: un repo con hallazgos de un CSV, una captura o
  texto. Úsala con /agentic-flow:remediate, /agentic-flow:remediate <repo> o
  /agentic-flow:remediate <repo> csv=<ruta> | vulns="<dep>:<actual>-><nueva>, …".
argument-hint: "[<repo>] [csv=<ruta> | vulns=\"dep:actual->nueva, …\"]"
---

# Remediación de vulnerabilidades

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`. En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza la variable CLAUDE_PLUGIN_ROOT por esta ruta absoluta (no la uses como variable de shell).

## Cuándo usar

Hay hallazgos Critical/High de dependencias en uno o varios repos y el usuario quiere PRs
que los corrijan. Requiere en la config: `vcs.*` (proveedor, acceso, `repos[]`),
`branches.integration`, `branches.fix`, `security.*`.

Lee antes: `${CLAUDE_PLUGIN_ROOT}/skills/shared/SKILL.md`, la skill `vcs`
(`${CLAUDE_PLUGIN_ROOT}/skills/vcs/SKILL.md` + adaptador) y
`${CLAUDE_PLUGIN_ROOT}/skills/remediate/references/sources.md`.

**Elegir el modo con `$ARGUMENTS`:**
- Vacío, `all` o `scope=<grupo|org>` → **modo automático** (todo el alcance de
  `security.scope`). Si nombra un solo repo sin `csv=`/`vulns=` → modo automático limitado
  a ese repo (mismo fetch, sin abanico paralelo).
- Repo + `csv=`, `vulns=` o una imagen adjunta → **modo manual**.
- Sin datos suficientes → pregunta (compuerta) qué repo y qué fuente.

## Procedimiento

## Modo automático

Se ejecuta en la sesión principal (orquesta y lanza subagentes).

1. **Obtener hallazgos** de cada fuente de `security.sources` (detalles en `sources.md`):
   - `gitlab-vuln-report`: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/gitlab_vulns.py --host <vcs.host> --token-env <security.token_env> --group <security.scope> --severity <security.severities>`
     (o `--project <path>` para un repo).
   - `github-dependabot`: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/github_vulns.py --host <api> --token-env <security.token_env> --org <security.scope> --severity <severidades en minúscula> --include-secrets`
     (o `--repo owner/repo`).
   - `snyk-csv`: pide la ruta del CSV si no vino en los argumentos.
   - `local-scan`: en cada repo clonado, `npm audit --json` / `osv-scanner --format json -r .`.
   - Si el MCP del proveedor expone hallazgos (`vcs.vuln_findings`), puedes usarlo en vez
     del script. Filtra **siempre** en origen por severidad y estado activo.
   - Si falta la variable de `security.token_env`, detente y explica cómo definirla (nunca
     pidas que peguen el token en el chat ni imprimas su valor).
2. **Separar secretos.** Todo hallazgo de tipo `SECRET` (`SECRET_DETECTION`, secret
   scanning) se excluye de la remediación: son credenciales reales. Repórtalos aparte como
   **urgentes** (rotar o revocar la credencial y purgarla del historial) y nunca los toques
   ni los cuentes como remediados.
3. **Agrupar por repo** y deduplicar por (id, paquete, archivo), quedándote con la
   severidad más alta: un mismo CVE en dos artefactos o dos manifiestos son dos cambios.
   Los hallazgos que no se corrigen con un cambio de versión (SAST, DAST y similares; en
   la salida de los scripts, `other`) no entran a la remediación: se listan aparte como
   "no remediables aquí". Recuerda que la versión del scan es un snapshot.
4. **Resolver repos.** Cada proyecto con hallazgos se asocia a `vcs.repos[]` por `remote`
   (o por nombre). Si `security.skip_uncloned` es `true` (por defecto), un repo que no está
   en `vcs.repos` o cuyo `path` no tiene clon local se **omite y se reporta**. Solo si el
   usuario lo pide explícitamente se clona y se agrega a la config antes de remediarlo.
   Nunca se remedia con commits vía API.
5. **Compuerta única `remediate-start`.** Presenta y espera aprobación:
   ```
   | Repo | Ecosistema | Hallazgos (C/H) | Cambios propuestos (resumen) |
   | ...  | gradle     | 2/5             | spring-boot 3.5.7→3.5.14, jackson-databind… |
   Omitidos: <repo> — sin clon local | fuera de vcs.repos
   Secretos (urgente, no se tocan): <repo>: <título> en <archivo>
   No remediables aquí (SAST/DAST…): <repo>: <cantidad> — <tipos>
   Rama: <branches.fix> → PR a <branches.integration>
   ```
   El usuario puede quitar repos de la lista. Tras aprobar, **no hay más pausas** salvo
   algo genuinamente ambiguo (paquete no resoluble, build roto sin causa clara): la
   revisión humana siguiente es el PR.
6. **Lanzar un agente `agentic-flow:vuln-remediator` por repo, todos en un solo mensaje**
   (varias llamadas a Agent en la misma respuesta = paralelo real). Pasa a cada uno: ruta
   del repo, lista de hallazgos de ese repo (paquete, versión del scan, CVE, severidad,
   fix sugerido si lo hay), la indicación de que la aprobación ya se dio, que ejecute el
   **Ciclo por repo** completo hasta el PR y el bucle post-PR, que no incluya secretos y:
   *"no edites archivos de conocimiento (`knowledge.primary` ni `<module_file>`); devuelve `KNOWLEDGE_CANDIDATES` indicando el destino"*.
7. **Consolidar** cuando todos terminen: PRs creados (URL), repos sin cambios necesarios
   (todo ya estaba remediado en integración), omitidos y bloqueados (con motivo), secretos
   pendientes de rotación y hallazgos sin fix disponible. Aplica
   `${CLAUDE_PLUGIN_ROOT}/skills/shared/knowledge.md` **una sola vez** con la unión de los
   `KNOWLEDGE_CANDIDATES`.

## Modo manual

Un solo repo, en la sesión principal o como subagente.

1. **Repo:** ruta o nombre de `vcs.repos`; si falta, pregúntalo.
2. **Hallazgos** (combina y deduplica si hay varias fuentes):
   - CSV (`csv=` o argumento que termina en `.csv`): mapeo flexible de columnas de
     `sources.md`; si falta paquete o versión fix, muestra las 3 primeras filas y pregunta.
   - Imagen adjunta (captura de Snyk u otra consola): extrae paquete, versión actual,
     versión recomendada y prioridad.
   - Texto `vulns="dep:actual->nueva, …"`.
   - Sin fuente: pregunta.
   Muestra la tabla de paquetes cargados.
3. Ejecuta el **Ciclo por repo** con la compuerta **`remediate-plan`** en el paso 3: la
   tabla de cambios se aprueba antes de tocar archivos.

## Ciclo por repo

Lo ejecuta el agente `vuln-remediator` (o la sesión en modo manual).

1. **Detectar ecosistema:** `package.json` → `npm.md`; `build.gradle(.kts)` → `gradle.md`;
   `pom.xml` → `maven.md` (playbooks en `${CLAUDE_PLUGIN_ROOT}/skills/remediate/references/`).
   Si hay varios (monorepo), procesa cada uno en secuencia. Lee también
   `known-cases.md` y `security.registry_notes`.
2. **Explorar y mapear:** confirma la versión real en el build actual (no la del scan),
   y por cada hallazgo decide: directa, transitiva (BOM/constraint/override) o sin fix
   disponible. Preferir el fix conservador dentro de la misma rama minor.
3. **Plan de cambios** (tabla `dependencia | actual | nueva | tipo | mecanismo | archivo`
   y lo que no se puede corregir con su motivo). En modo manual: compuerta
   `remediate-plan`. En modo automático ya está aprobado por `remediate-start`.
4. **Rama:** `git fetch origin` y `git checkout -b <branches.fix con {slug}=security-remediation-<fecha>> origin/<branches.integration>`.
   Si la rama de integración no existe, detente y pregunta.
5. **Aplicar** según el playbook.
6. **Build y tests antes del commit** (regla de oro): `commands.build` / `commands.test`
   del repo o los del playbook. Si fallan, corrige; nunca commitees en rojo.
7. **Commit** solo de los archivos de build modificados (nunca `git add .`), mensaje
   `fix: remediación de vulnerabilidades — <repo>` con la lista `dep: antes -> después` y
   los CVEs. Push.
8. **PR** con `vcs.open_pr` a `branches.integration`; descripción: cambios (tabla),
   tipo de dependencia, estrategia, sin fix disponible, verificación realizada.
   Si no hubo ningún cambio real (ya estaba remediado), no crees rama ni PR vacío: repórtalo.
9. **Bucle post-PR:** espera el pipeline (`vcs.pipeline_status`) y consulta los hallazgos
   del pipeline o del repo (`vcs.vuln_findings`). Critical/High con fix → aplica en la misma
   rama, build, commit, push y repite. Sin fix → documéntalo en el PR. SAST y secretos
   quedan fuera. Termina cuando no queden Critical/High con fix disponible. Si el proveedor
   no expone hallazgos por pipeline, usa el escaneo local (`npm audit`, `osv-scanner`).
10. **Reporte:** URL del PR, cambios, pendientes sin fix, secretos detectados y, en modo
    subagente, el bloque `KNOWLEDGE_CANDIDATES`.

## Reglas

- Nunca toques ni "remedies" secretos detectados; solo se reportan.
- Nunca commitees sin build y tests en verde.
- Nunca bajes una versión ni propongas una igual a la actual.
- Sin tokens en archivos, commits, PRs ni reportes; credenciales del registro de
  artefactos (`gradle.properties`, `settings.xml`, `.npmrc`) nunca se commitean.
- Nunca hagas merge del PR.
- Si el sandbox bloquea `git push`, informa y pide indicación; no remedies por API.

## Conocimiento

Al iniciar lee `knowledge.primary` y, si existe, el `knowledge.module_file` solo del
repo/subdirectorio asignado (versiones de lenguaje, registro, particularidades locales; no
cargues otros módulos). Al terminar aplica `${CLAUDE_PLUGIN_ROOT}/skills/shared/knowledge.md` (en modo
subagente: devuelve `KNOWLEDGE_CANDIDATES`). Para este rol suele calificar: casos de
versiones con trampas (artefactos renombrados, fixes por rama minor), versiones que no
existen en el registro, peers que el CI rechaza; si el caso es genérico, sugiere agregarlo
a `known-cases.md`.
