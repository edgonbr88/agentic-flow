# Playbook npm (incluye Angular)

## Exploración

- `package.json` completo (`dependencies`, `devDependencies`, `overrides` existentes,
  `scripts`), cabecera de `package-lock.json` (`lockfileVersion`), `.npmrc` (flags como
  `legacy-peer-deps=true`, registro privado: ver `security.registry_notes`).
- `node --version && npm --version` frente a lo que pide el proyecto (`engines`, `.nvmrc`)
  y el CI.

## Mapeo

```bash
npm ls <paquete>     # todas las rutas del árbol que lo instalan
npm why <paquete>    # por qué está
```

Clasificar: **directa** (subir en `dependencies`/`devDependencies`), **transitiva** (solo
la sube un override o subir su ancestro) o **toolchain** (esbuild, vite, drivers de
pruebas: afecta el entorno de desarrollo, no el bundle; igual se corrige si hay fix).

Reglas: nunca proponer una versión menor o igual a la actual; si el advisory no tiene
`first_patched_version`, documentarlo como **sin fix disponible** y no agregar override.

## Aplicar (orden estricto)

1. Regenerar el lockfile primero (a veces resuelve cadenas sin overrides):
   `npm install --package-lock-only --ignore-scripts --no-audit`
2. Ver qué sigue vulnerable: `npm audit --audit-level=high` y `npm ls <paquete>`.
3. Agregar `overrides` solo para lo que siga por debajo del fix:

| Forma | Cuándo | Ejemplo |
|---|---|---|
| Global | uno o todos los consumidores deben subir | `"overrides": { "piscina": "^4.0.0" }` |
| Anidado por consumidor | consumidores necesitan versiones distintas | `"overrides": { "node-gyp": { "undici": "^6.27.0" } }` |
| Alias de reemplazo | paquete abandonado con fork drop-in | `"overrides": { "request": "npm:@cypress/request@^3.0.0" }` |
| Relajación de peers | librería de terceros exige un rango más estricto | `"overrides": { "lib-x": { "@angular/core": "^20.0.0" } }` |
| Promoción a directa | transitiva sin consumidor claro | agregar en `devDependencies` |

4. Paquetes `@angular/*`: ver `known-cases.md` (scope alineado y carriles independientes).
5. Regenerar el lockfile con los overrides aplicados (mismo comando del paso 1).

## Verificación (antes del commit)

```bash
npm audit --audit-level=high      # cierre: 0 high/critical con fix disponible
npm install --package-lock-only --ignore-scripts --no-audit --legacy-peer-deps=false 2>&1 | grep -i "ERESOLVE\|peer dep"
```

Si aparece `ERESOLVE`, el CI con `npm ci` fallará: resolverlo (override de relajación o
alinear versiones) antes del commit. Correr también `commands.build`/`commands.test` del
repo si están definidos.

Commitear **siempre `package.json` y `package-lock.json` juntos** (`npm ci` usa el
lockfile como fuente de verdad y falla si no coinciden).
