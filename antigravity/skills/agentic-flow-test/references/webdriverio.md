# Adaptador WebdriverIO

Lenguajes: JavaScript/TypeScript con Mocha.

## Standalone

```
e2e/
  package.json            # @wdio/cli, @wdio/local-runner, @wdio/mocha-framework, @wdio/spec-reporter, @wdio/junit-reporter
  wdio.conf.ts
  test/specs/<key>.e2e.ts
```

`wdio.conf.ts` (fragmento):

```ts
export const config = {
  runner: 'local',
  specs: ['./test/specs/**/*.ts'],
  capabilities: [{ browserName: 'chrome' }],
  baseUrl: process.env.E2E_BASE_URL,
  framework: 'mocha',
  reporters: ['spec', ['junit', { outputDir: './results', outputFileFormat: () => 'junit.xml' }]],
  mochaOpts: { timeout: 600000 },
};
```

```ts
describe('<KEY>', () => {
  it('TC-H01 — <descripción>', async () => {
    await browser.url('/<ruta>');
    // pasos del caso
    await expect($('[data-testid="<id>"]')).toBeDisplayed();
    await browser.saveScreenshot('./results/TC-H01.png');
  });
});
```

## Login

- **login manual**: en un `before` global, `await browser.url('/login')` y
  `await browser.debug()` (abre un REPL; el usuario inicia sesión en el navegador y escribe
  `.exit`), con `mochaOpts.timeout` alto. Ejecutar los specs en una sola sesión
  (`maxInstances: 1`).
- **env-credentials**: completar el formulario con `process.env.E2E_USER` /
  `process.env.E2E_PASSWORD`.

## Ejecución (la hace el usuario)

```bash
npm install
npx wdio run wdio.conf.ts                                   # todos
npx wdio run wdio.conf.ts --spec test/specs/<key>.e2e.ts    # uno
```

Reporte: **JUnit** en `results/junit.xml`.
