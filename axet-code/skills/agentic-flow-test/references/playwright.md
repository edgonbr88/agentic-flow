# Adaptador Playwright

Lenguajes: TypeScript/JavaScript (`@playwright/test`) y Python (`pytest-playwright`).

## Standalone TypeScript (`<artifacts_dir>/stories/<KEY>/e2e/`)

```
e2e/
  package.json            # devDependencies: @playwright/test
  playwright.config.ts
  tests/<KEY>.spec.ts
```

`playwright.config.ts`:

```ts
import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: './tests',
  use: { baseURL: process.env.E2E_BASE_URL, screenshot: 'on', trace: 'retain-on-failure' },
  reporter: [['list'], ['junit', { outputFile: 'results/junit.xml' }], ['html', { open: 'never' }]],
});
```

Test por caso:

```ts
import { test, expect } from '@playwright/test';

test.describe('<KEY>', () => {
  test('TC-H01 — <descripción>', async ({ page }) => {
    await page.goto('/<ruta>');
    // pasos del caso
    await expect(page.getByRole('heading', { name: '<texto>' })).toBeVisible();
    await page.screenshot({ path: 'results/TC-H01.png', fullPage: true });
  });
});
```

Selectores: prioriza `getByRole`, `getByLabel`, `getByTestId`; evita XPath y clases CSS
frágiles.

## Login

- **login manual** (`testing.auth: manual`): un setup headed que se detiene para que el
  usuario inicie sesión y luego guarda la sesión:

```ts
// tests/auth.setup.ts
import { test as setup } from '@playwright/test';
setup('login manual', async ({ page }) => {
  await page.goto('/login');
  await page.pause();               // el usuario inicia sesión y presiona "Resume" en el inspector
  await page.context().storageState({ path: '.auth/user.json' });
});
```

  En la config: proyecto `setup` con `testMatch: /auth\.setup\.ts/` y los demás con
  `dependencies: ['setup']`, `use: { storageState: '.auth/user.json' }`. Agregar `.auth/` al
  `.gitignore` de la carpeta.
- **storage-state**: mismo patrón, pero el setup se ejecuta una sola vez por separado.
- **env-credentials**: el setup completa usuario y contraseña desde
  `process.env.E2E_USER` / `process.env.E2E_PASSWORD`.

## Python

`pytest-playwright`: tests `test_tc_h01_<desc>(page)` con `page.goto(os.environ["E2E_BASE_URL"] + "/ruta")`;
login manual con `page.pause()`; reporte `pytest --junitxml=results/junit.xml`.

## Ejecución (la hace el usuario)

```bash
npm install && npx playwright install --with-deps chromium
npx playwright test --project=setup --headed       # login manual: una vez, guarda .auth/user.json
npx playwright test --no-deps                      # todos, reutilizando la sesión guardada
npx playwright test --no-deps -g "TC-H01"          # uno
```

Con `auth: manual` o `storage-state`, los comandos posteriores al setup llevan
`--no-deps`: sin esa opción Playwright vuelve a ejecutar el setup (en modo headless, donde
`page.pause()` no funciona) y pisa o bloquea la sesión guardada. Si la sesión expira,
repetir el comando del setup. Con `env-credentials` no hace falta `--no-deps`.

Reporte para el análisis: **JUnit** en `results/junit.xml` (y capturas en `results/`).
