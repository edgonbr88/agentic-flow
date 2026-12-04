# Reglas de planificación — Ejemplo Enterprise

- **Regla Gateway:** cada endpoint nuevo en `acme-api` siempre requiere una tarea en `acme-gateway` para registrarlo en `GatewayRoutes.java` cuando corresponda y en `deploy/endpoints/openapi.yaml` (ver `coding-rules.md`).
- **Cobertura en API:** en `acme-api`, todo método creado o modificado queda cubierto por un unit test en el mismo plan. Si no aplica, documentar por qué.
- **Impacto por capas:** antes de proponer el diseño, validar impacto en Web, Gateway, API, autenticación (`acme-auth`) y BD (`acme-migrations`).
- **Liquibase:** los changelogs aplicados son inmutables; todo cambio de esquema va en un changelog nuevo.
- **Comandos de verificación:** Gradle (`./gradlew test --tests "<Clase>.<método>"`) en API y Gateway; `npm test` en Web.
