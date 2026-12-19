---
name: test
description: >
  Genera scripts de pruebas E2E (Playwright, Selenium, Cypress, WebdriverIO u otro
  framework configurado) a partir del plan de pruebas de una historia, para que el usuario
  los ejecute; nunca ejecuta las pruebas. Luego analiza el reporte que el usuario entrega
  y produce los resultados y un plan de corrección. Úsala con /agentic-flow:test <KEY> o
  /agentic-flow:test results <ruta-del-reporte> [<KEY>].
argument-hint: "[<KEY> | results <ruta-reporte> [<KEY>]]"
---

# Pruebas E2E: generar scripts y analizar resultados

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`. En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza la variable CLAUDE_PLUGIN_ROOT por esta ruta absoluta (no la uses como variable de shell).

## Cuándo usar

- **Generar:** existe `<artifacts_dir>/stories/<KEY>/test-plan.md` y el usuario quiere los
  scripts (`$ARGUMENTS` = KEY).
- **Analizar:** el usuario ejecutó los scripts y entrega el reporte
  (`$ARGUMENTS` = `results <ruta> [<KEY>]`).

Requiere en la config: `testing.framework`, `testing.language`, `testing.base_url_env`,
`testing.auth`, `testing.report`, `artifacts_dir`; `testing.suite_path` opcional.

Lee antes: `${CLAUDE_PLUGIN_ROOT}/skills/shared/SKILL.md`, `<rules_dir>/testing.md` si
existe, y el adaptador del framework:
`${CLAUDE_PLUGIN_ROOT}/skills/test/references/<framework>.md` (`playwright`, `selenium`,
`cypress`, `webdriverio`; otro → `custom.md`).

## Procedimiento

## Modo generar

1. Lee `test-plan.md` (casos `TC-H*`, `TC-B*`, `TC-E*`, `TC-R*`, valores especiales, fuera
   de alcance, datos y roles) y `plan.md` para entender qué cambió.
2. **Dónde generar:**
   - Si `testing.suite_path` existe: inspecciona la suite (config del runner, fixtures,
     page objects, helpers de autenticación, convenciones de nombres) y genera los tests
     **dentro de la suite**, reutilizando page objects y selectores existentes; crea page
     objects nuevos solo para pantallas que no tengan uno, en el mismo estilo.
   - Si no: genera un proyecto mínimo standalone en
     `<artifacts_dir>/stories/<KEY>/e2e/` (config del runner, dependencias y tests) según
     el adaptador.
3. **Un test por caso** del plan, con el ID en el nombre (`TC-H01 — <descripción>`). Los
   casos "fuera de alcance" no se generan. Los casos que requieren datos o roles que no se
   pueden preparar automáticamente se generan marcados como `skip` con el motivo.
4. **Evidencia:** captura de pantalla por caso (al final y en cada paso relevante), con el
   ID en el nombre del archivo.
5. **Configuración y credenciales:** URL desde la variable `testing.base_url_env`; nunca
   credenciales ni URLs privadas escritas en el código. Login según `testing.auth`:
   `manual` = pausa en modo headed para que el usuario inicie sesión;
   `storage-state` = setup que guarda la sesión una vez y los tests la reutilizan;
   `env-credentials` = usuario y contraseña desde variables de entorno.
6. **Validación estática permitida:** puedes verificar sintaxis y tipos
   (`npx tsc --noEmit`, `python3 -m py_compile`, `mvn -q test-compile`, `npx eslint`), pero
   **nunca ejecutar las pruebas** (ni `npx playwright test`, `pytest`, `mvn test`,
   `npx cypress run`, `npx wdio`, ni abrir el navegador).
7. **Entrega al usuario:**
   - Archivos generados (rutas).
   - Prerrequisitos (dependencias e instalación de navegadores).
   - Variables de entorno a definir.
   - **Comando exacto** para ejecutar (todos los casos y uno solo).
   - Cómo producir el reporte en el formato `testing.report` y dónde dejarlo.
   - Siguiente paso: `/agentic-flow:test results <ruta-del-reporte> <KEY>`.

## Modo analizar

1. Lee el reporte (JUnit XML o JSON del runner) y mapea cada resultado a su caso por el ID
   del nombre del test. Casos del plan sin resultado → `BLOQUEADO` (no ejecutado).
2. Estados: `PASS`, `FAIL`, `BLOQUEADO` (no se pudo ejecutar: datos inexistentes, ambiente
   caído, skip). Respeta "valores especiales" y "fuera de alcance" del plan: no son fallas.
3. Si el usuario entrega capturas, logs o errores de consola, úsalos como evidencia.
4. Escribe `<artifacts_dir>/stories/<KEY>/test-results.md` y, si hay al menos un FAIL,
   `correction-plan.md`, con el formato de
   `${CLAUDE_PLUGIN_ROOT}/skills/test/references/results-format.md`. Para la causa probable
   usa `plan.md`, el diff de la rama, `knowledge.primary` y el `knowledge.module_file` de
   los módulos afectados.
5. Reporta: estado general (APROBADO/RECHAZADO), X/Y PASS, rutas de los archivos, resumen
   de fallas críticas y siguiente paso (corregir con el implementor sobre la misma rama y
   volver a ejecutar).

## Reglas

- **Nunca ejecutar las pruebas** ni abrir navegadores: el usuario las ejecuta.
- No inventes resultados: si algo no está en el reporte, es `BLOQUEADO` y se dice.
- Sin credenciales, tokens ni datos personales reales en los scripts.
- Respeta las convenciones de la suite existente por sobre las plantillas del adaptador.
- Si la prueba requiere crear datos o cambiar permisos (p. ej. sustituir un rol), genera
  también la limpieza.

## Conocimiento

Al terminar aplica `${CLAUDE_PLUGIN_ROOT}/skills/shared/knowledge.md`. Para este rol suele
calificar: flujos de la UI y selectores estables, cómo obtener sesiones con otros roles,
datos de prueba del ambiente, causas raíz de fallas recurrentes.
