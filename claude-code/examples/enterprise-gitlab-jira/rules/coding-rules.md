# Reglas de código — Ejemplo Enterprise

Reglas obligatorias para el implementor (y referencia del reviewer).

## General (todos los repos)

- **No dejes comentarios innecesarios en el código** que escribas o modifiques; si una decisión no es obvia, explícala en la descripción del MR/PR.
- No implementes nada que no esté en el plan.

## `acme-api` (Java / Spring Boot / Gradle)

### Spotless (el pipeline corre `spotlessCheck` y falla el build)

```groovy
spotless {
    java {
        googleJavaFormat()
        removeUnusedImports()
        importOrder()
        trimTrailingWhitespace()
    }
}
```

- Trabaja siempre en checkout local y corre `./gradlew spotlessApply` antes de pushear; revisa `git diff` después.
- Google Java Format: indentación de 2 espacios (nunca tabs), llave de apertura en la misma línea, ~100 columnas, una clase pública por archivo.
- Sin imports sin usar; imports ordenados; sin wildcard (`import java.util.*;`).
- Sin trailing whitespace (incluidas líneas vacías).
- **Nunca nombres de clase calificados inline** (`java.util.List<Integer> x = new java.util.ArrayList<>();`): agrega el `import` y usa el nombre simple.
- Corre `./gradlew test`; no commitees ni pushees si algún test falla.

### No duplicar un helper privado en varias clases de `services/impl`

Si el mismo comportamiento se necesita en más de una clase `*ServiceImpl`, no copies el método privado: extrae la lógica a una interfaz package-private en `com.example.platform.services.impl` con un método abstracto que exponga la dependencia (ej. `UserContext getUserContext()`) y un método `default` con la lógica compartida. Cada clase la implementa además de su interfaz pública.

### Queries (JPA / repositorios)

- No uses `SELECT *` ni `SELECT e FROM Entity e` cuando el consumidor usa pocas columnas: proyecta solo esas (interfaz de proyección Spring Data o JPQL con columnas explícitas).
- Si el llamador usa muchos campos o hace `save()` sobre el resultado, no lo cambies: la regla aplica a lecturas con consumo puntual de columnas.

### Nunca un array JSON pelado como body de request

Ningún endpoint recibe `@RequestBody List<X>`; usa un DTO wrapper (`{ "items": [1, 2] }`). Las respuestas `GET` de colección como lista sí están permitidas.

**Motivo:** proxies OpenAPI→gRPC (como Cloud Endpoints / ESPv2) rechazan bodies con arrays raíz (`body field path must be a non-repeated message`).

### Cobertura de unit tests

Todo método creado o modificado queda cubierto por un unit test nuevo o ajustado en el mismo cambio. Si no aplica, documenta por qué en el MR/PR.

## Sincronizar endpoints nuevos de API hacia el Gateway (obligatorio)

Todo endpoint nuevo (o con firma modificada) en un controller de `acme-api` se refleja en `acme-gateway/deploy/endpoints/openapi.yaml` **en el mismo trabajo**, incluyendo `tags`, `operationId`, método HTTP, `parameters` y `responses` con `$ref` al DTO correspondiente.

## `acme-web` (Angular / RxJS)

### `catchError` dentro de `switchMap`/`mergeMap`/`concatMap` sobre streams de larga vida

Si el observable interno (HTTP) falla sin `catchError` adentro, RxJS termina la suscripción exterior y el componente queda congelado el resto de la sesión, aunque haya un `error:` en `.subscribe()`.

```typescript
switchMap(id =>
  this.someService.getSomething(id).pipe(
    catchError(() => of(fallbackValue))
  )
)
```

- `fallbackValue` = valor vacío natural (`null`, `[]`, objeto con defaults).
- No aplica a pipes de un solo uso (ej. submit de formulario).

### Código muerto de visibilidad

Si un cambio modifica la visibilidad de una sección (ej. "solo ciertos perfiles" → "todos"), elimina en el mismo cambio los métodos/flags de guarda que queden obsoletos (ej. `showXSection(): boolean` que ahora siempre retorna `true`).
