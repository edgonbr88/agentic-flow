# Casos conocidos

Hechos genéricos que ya costaron tiempo. Agrega aquí los nuevos casos que no dependan de
un proyecto concreto (los específicos van a `knowledge.primary`).

## Java

- **Sufijo `.1` en versiones recomendadas** (p. ej. `6.2.18.1`, `7.0.7.1`): algunos
  escáneres recomiendan builds comerciales con sufijo. Usar la versión base pública
  (`6.2.18`, `7.0.7`) disponible en Maven Central o en el registro del proyecto.
- **Bouncy Castle:** `bcprov-jdk15on` dejó de publicarse; las versiones nuevas
  existen solo como `bcprov-jdk18on`. Si el scan pide una
  versión que no existe en `jdk15on`, migrar a `bcprov-jdk18on` (y `bcpkix-jdk18on` si
  aplica) excluyendo el `jdk15on` transitivo, o, si no es posible, mantener la más alta
  disponible y documentarlo.
- **Jackson con fix por rama minor:** algunos CVEs se corrigen en varias ramas, no en una
  versión global. Comparar con el piso de la rama que usa el repo, p. ej.:
  `2.18.x` → `2.18.10`+, `2.21.x` → `2.21.6`+, `3.1.x` (`tools.jackson.core`) → `3.1.6`+.
  Un repo puede tener **ambos** groupIds (`com.fasterxml.jackson.core` 2.x y
  `tools.jackson.core` 3.x): corregir los dos por separado.
- **Spring Security:** si se sube `spring-security-core`, alinear `spring-security-web`,
  `spring-security-crypto` (y demás módulos usados) a la misma versión.
- **Transitivas no declaradas** (`jackson-core`, `opentelemetry-api`, …): si el BOM no
  trae la versión con fix, agregar un constraint nuevo.
- **Mockito + excepciones de Spring:** un test con `.thenThrow(SomeSpringException.class)`
  puede fallar con NPE tras un upgrade porque Mockito instancia la excepción sin el
  constructor requerido. Usar una instancia real:
  `.thenThrow(new SomeSpringException(HttpStatus.NOT_FOUND))`.
- **Gradle y JDK nuevos:** "Unsupported class file major version" = el JDK es más nuevo
  que el soportado por la versión de Gradle; usar el JDK del proyecto.

## npm / Angular

- **Peers exactos de `@angular/*`:** los paquetes del framework (`animations`, `common`,
  `compiler`, `core`, `forms`, `platform-browser`, `platform-browser-dynamic`, `router`)
  exigen la misma versión exacta entre sí. Para corregir cualquiera, mover **todo el
  scope** al mismo rango.
- **Carriles independientes** (no van con el scope framework): `@angular/cdk` +
  `@angular/material`; `@angular/cli` + `@angular-devkit/*` + `@schematics/angular`;
  `@angular/build`. Cada carril con su propio rango.
- **`legacy-peer-deps`:** con `legacy-peer-deps=true` en `.npmrc` los conflictos de peers
  no aparecen en local, pero un CI que corre `npm ci` sin esa flag aborta con `ERESOLVE`.
  Verificar siempre con `--legacy-peer-deps=false`.
- **Paquetes sin fix** (sin `first_patched_version`): no agregar override; documentar y,
  si existe, proponer un fork mantenido.
- **Lockfile:** `package.json` y `package-lock.json` siempre en el mismo commit.
