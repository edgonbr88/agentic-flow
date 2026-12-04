# Reglas de revisión — Ejemplo Enterprise

Solo se evalúan líneas añadidas (`+`).

## Mapeo de capas

| Ruta (glob) | Capa | Reglas |
|---|---|---|
| `acme-api/src/main/java/**`, `**/src/main/java/**` | Java (API) | R-G1, R-J1–R-J10 |
| `acme-web/src/app/**` | Angular/TypeScript (Web) | R-G1, R-A1–R-A2 |
| `acme-gateway/deploy/endpoints/openapi.yaml` | Gateway endpoints | R-B1 |
| cualquier otra | General | R-G1 |

Si el diff tiene más de 50 archivos, procesa primero API Java, luego Web TypeScript, luego Gateway yaml.

## General

- **R-G1 — Sin comentarios innecesarios de código.** Evita comentarios redundantes en líneas añadidas.

## Java — `acme-api` (Spotless / Google Java Format)

- **R-J1 — Indentación de 2 espacios.** Línea `+` que empieza con `\t`.
- **R-J2 — Llave de apertura en la misma línea.** Línea `+` que es solo `{` tras una declaración.
- **R-J3 — Sin imports sin usar.** `import X` añadido y `X` no aparece en el archivo.
- **R-J4 — Sin imports wildcard.** `import ...*;`.
- **R-J5 — Sin nombre de clase calificado inline.** Patrón `java\.[a-z]+\.[A-Z][a-zA-Z]+` fuera del bloque de imports.
- **R-J6 — Sin trailing whitespace.**
- **R-J7 — Sin helper privado duplicado en `services/impl`.** Mismo método `private` (o muy similar) en 2+ clases → interfaz package-private con `default`.
- **R-J8 — Sin queries de entidad completa cuando se usan pocas columnas.** Candidato a proyección.
- **R-J9 — Sin array pelado como body de request.** `@RequestBody List<` o `@RequestBody Collection<`.
- **R-J10 — Cobertura de unit test.** Cambios en `src/main/java` sin ningún archivo en `src/test/java` en el diff.

## Angular/TypeScript — `acme-web`

- **R-A1 — `catchError` dentro de `switchMap`/`mergeMap`/`concatMap`** que llama a un servicio HTTP sobre un stream de larga vida.
- **R-A2 — Sin código muerto de visibilidad.** Guardas `showX(): boolean` que quedan siempre `true` o inalcanzables.

## Gateway — `acme-gateway`

- **R-B1 — Endpoints nuevos de API en `openapi.yaml`.** El diff de API agrega `@GetMapping`/`@PostMapping`/`@PutMapping`/`@DeleteMapping`/`@PatchMapping` y no hay cambios en `acme-gateway/deploy/endpoints/openapi.yaml`.

## Severidades

- **bloqueante** (fallarían CI o producción): R-J1, R-J2, R-J3, R-J9, R-B1, R-A1
- **deuda** (no bloquean, deben corregirse): R-J5, R-J7, R-J8, R-A2, R-J10
- **estilo** (Spotless los atrapa igual): R-J4, R-J6, R-G1
