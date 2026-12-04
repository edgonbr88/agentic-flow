# Reglas de pruebas E2E — Ejemplo Enterprise

## Suite existente

`acme-web` tiene una suite Playwright en `e2e/` (`e2e/fixtures.ts`, `e2e/auth/global-setup.ts`, `e2e/pages/*.page.ts`, `e2e/tests/*.spec.ts`, `playwright.config.ts`). Los tests generados van dentro de esta suite:

- Antes de inventar selectores, busca un Page Object en `e2e/pages/<pantalla>.page.ts` y reutilízalo; si la pantalla no tiene uno, créalo siguiendo el estilo de los existentes.
- Usa los fixtures de `e2e/fixtures.ts` y el setup de autenticación de `e2e/auth/`.
- Ambiente: URL desde la variable `E2E_BASE_URL` (p. ej. `https://app.dev.example.com`).

## Sesión y pruebas con otro rol

- Con SSO corporativo, usar `auth: manual` (pausa en modo headed para iniciar sesión).
- Si el ambiente permite simular/suplantar roles para QA, genera siempre la **limpieza obligatoria** en `afterEach`/`afterAll` para devolver la cuenta a su estado original al finalizar el caso.
