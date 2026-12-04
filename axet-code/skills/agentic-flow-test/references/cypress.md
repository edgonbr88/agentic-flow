# Adaptador Cypress

Lenguajes: JavaScript/TypeScript.

## Standalone

```
e2e/
  package.json            # devDependencies: cypress
  cypress.config.ts
  cypress/e2e/<key>.cy.ts
```

```ts
// cypress.config.ts
import { defineConfig } from 'cypress';
export default defineConfig({
  e2e: { baseUrl: process.env.E2E_BASE_URL, specPattern: 'cypress/e2e/**/*.cy.ts' },
  reporter: 'junit',
  reporterOptions: { mochaFile: 'results/junit-[hash].xml' },
  screenshotsFolder: 'results/screenshots',
});
```

```ts
describe('<KEY>', () => {
  it('TC-H01 — <descripción>', () => {
    cy.visit('/<ruta>');
    // pasos del caso
    cy.get('[data-testid="<id>"]').should('be.visible');
    cy.screenshot('TC-H01');
  });
});
```

## Login

- **login manual**: `cy.session('usuario', () => { cy.visit('/login'); cy.pause(); })` y
  ejecutar con `npx cypress open` (modo interactivo) para que el usuario inicie sesión y
  continúe; la sesión se reutiliza entre tests. SSO en otro dominio puede requerir
  `cy.origin`.
- **env-credentials**: `Cypress.env('E2E_USER')` / `Cypress.env('E2E_PASSWORD')` (definir
  `CYPRESS_E2E_USER` y `CYPRESS_E2E_PASSWORD`) dentro de `cy.session`.

## Ejecución (la hace el usuario)

```bash
npm install
npx cypress open                                   # interactivo (login manual)
npx cypress run                                    # todos, headless
npx cypress run --spec cypress/e2e/<key>.cy.ts     # una spec
```

Reporte: **JUnit** en `results/junit-*.xml` (y capturas en `results/screenshots`).
