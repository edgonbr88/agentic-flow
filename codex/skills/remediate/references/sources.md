# Fuentes de vulnerabilidades

Todas las salidas de los scripts tienen la misma forma:

```json
{"total": 12,
 "projects": {"grupo/repo": [{"id": "CVE-…", "title": "…", "severity": "HIGH",
                              "report_type": "DEPENDENCY_SCANNING", "package": "…",
                              "version": "…", "file": "build.gradle",
                              "ecosystem": "maven", "fix_version": "…"}]},
 "secrets": [{"project": "grupo/repo", "title": "…", "file": "…"}],
 "other": [{"project": "grupo/repo", "title": "…", "report_type": "SAST", "severity": "HIGH", "file": "…"}]}
```

(`ecosystem` y `fix_version` solo en GitHub; `"other"` solo en GitLab: hallazgos que no se
corrigen con un cambio de versión, como SAST o DAST.) Los hallazgos se deduplican por
(id, paquete, archivo): el mismo CVE en dos artefactos o dos manifiestos queda dos veces.

Exit 2 = falta configuración o variable de entorno; exit 3 = error de la API (revisar token y scopes).

## `gitlab-vuln-report`

`scripts/gitlab_vulns.py` consulta GraphQL (`<host>/api/graphql`) con filtro en origen de
severidad (`--severity CRITICAL HIGH`) y estado activo (`--state DETECTED CONFIRMED`),
paginado. Los hallazgos `SECRET_DETECTION` salen en `secrets`. Token con `read_api`
(variable `security.token_env`). Self-managed: `--host https://gitlab.miempresa.com`.

El reporte no trae versión fix: derívala del CVE/GHSA (NVD, GitHub Advisory Database) o de
la sección `solution` del hallazgo.

## `github-dependabot`

`scripts/github_vulns.py` consulta `/orgs/<org>/dependabot/alerts` o
`/repos/<owner>/<repo>/dependabot/alerts` (estado `open`, severidades en minúscula), con
paginación por `Link`. `--include-secrets` agrega las alertas de secret scanning en
`secrets`. Token con `security_events` (clásico) o permiso "Dependabot alerts: read" (fine
grained). GHES: `--host https://github.miempresa.com/api/v3`.

## `snyk-csv` (o cualquier CSV)

Mapeo flexible de columnas (sin distinguir mayúsculas):

| Dato | Columnas aceptadas |
|---|---|
| Paquete | `package`, `packages`, `artifact`, `dependency`, `name` |
| Versión actual | `version`, `package_version`, `current_version`, `installed` |
| Versión fix | `recommended`, `recommended_version`, `fix_version`, `target_version`, `upgrade_to` |
| Prioridad | `priority`, `severity`, `prioridad`, `remediation_priority` |
| CVE / ID | `cve`, `id`, `vuln_id`, `vulnerability_id` |

Normalización: quitar espacios y comillas; sufijo `.1` → versión base (ver
`known-cases.md`); versión actual vacía → inferirla del build; ignorar filas sin paquete o
sin versión fix; si un paquete se repite, quedarse con la versión fix **más alta**.

CSV exportado del Security Dashboard de GitLab: la columna `Location` es un hash con
`file`, `dependency.package.name` y `version`; filtrar `Status = detected` y
`Tool = dependency_scanning`; la versión fix se deriva de `Other Identifiers` (CVE/GHSA).
Filas con `Tool = secret_detection` → tipo SECRET, se reportan aparte.

## Imagen

Captura de Snyk u otra consola: extraer paquete, versión actual, versión recomendada y
prioridad; consolidar una entrada por paquete. Confirmar la tabla con el usuario si algo es
ilegible.

## `local-scan`

En el clon: `npm audit --json --audit-level=high` (npm), `osv-scanner --format json -r .`
(multi-ecosistema), `./gradlew dependencies` o `mvn dependency:tree` para ubicar el origen
de una transitiva.

## Versión del scan = snapshot

La versión que trae cualquier reporte es la que tenía el paquete **cuando corrió el
escaneo**; el repo pudo cambiar después. Confírmala siempre contra el build actual y, para
CVEs publicados hace pocos días, contra NVD/GHSA directamente (los escáneres pueden no
haberlos indexado todavía).
