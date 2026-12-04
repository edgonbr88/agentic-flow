# Playbook Gradle

## Exploración

- Estructura (single o multi-module), `settings.gradle(.kts)`, `build.gradle(.kts)`.
- Todo `gradle/` (catálogo `libs.versions.toml`, scripts de constraints o dependencias
  aplicados con `apply from:`).
- Versión del wrapper (`gradle/wrapper/gradle-wrapper.properties`) y JDK requerido
  (`java.toolchain`, `sourceCompatibility`).
- Existencia de `gradle.properties` con credenciales del registro (nunca se commitea ni se
  imprime). Notas del registro: `security.registry_notes`.

## JDK (`JAVA_HOME`)

1. Si `security.java_home` está definido, úsalo.
2. Si no, detecta el JDK que pide el proyecto (toolchain o compatibilidad):
   - Linux: `update-alternatives --list java` o `ls /usr/lib/jvm`.
   - macOS: `/usr/libexec/java_home -V` y `/usr/libexec/java_home -v <versión>`.
3. Ejecuta con `JAVA_HOME=<ruta> ./gradlew …`. Un error "Unsupported class file major
   version" indica que el JDK es más nuevo que lo que soporta la versión de Gradle.

## Mapeo

Por hallazgo: ¿declarada directamente (plugin o dependencia), transitiva gestionada por
un BOM (p. ej. el de Spring Boot) o ya con un constraint existente que hay que actualizar?

```bash
JAVA_HOME=<ruta> ./gradlew dependencies --configuration runtimeClasspath | grep -E "<paquete>"
JAVA_HOME=<ruta> ./gradlew dependencyInsight --dependency <paquete> --configuration runtimeClasspath
```

Preferir subir el plugin/BOM dentro de la misma minor (p. ej. Spring Boot `3.5.x` →
último `3.5.y`) cuando arregla varias transitivas a la vez; el resto, con constraints.

## Cambios típicos

Versión de plugin:

```groovy
id 'org.springframework.boot' version 'X.Y.Z'
```

Constraint de seguridad (dentro de `dependencies { }` o del script de constraints que ya
use el proyecto; respetar su ubicación y estilo):

```groovy
constraints {
    implementation('group:artifact') {
        version { require 'X.Y.Z' }
        because 'Security fix: CVE-XXXX-YYYY'
    }
}
```

Con catálogo de versiones, actualizar `libs.versions.toml` en vez de literales.

## Verificación (antes del commit)

```bash
JAVA_HOME=<ruta> ./gradlew clean build
```

o `commands.build` del repo. Errores comunes:
- Autenticación del registro / repositorio inalcanzable → falta `gradle.properties` o
  credenciales; pide al usuario que lo configure (ver `security.registry_notes`).
- `Could not find group:artifact:X.Y.Z` → esa versión no existe en el registro: probar la
  inmediatamente inferior que siga corrigiendo el CVE o documentarlo como sin fix.
- Tests que fallan tras el upgrade → ver `known-cases.md` (Mockito + excepciones Spring);
  si el fallo es preexistente, documentarlo.

Archivos a commitear: los de build modificados (`build.gradle`, scripts de `gradle/`,
`libs.versions.toml`), nunca `gradle.properties` con credenciales.
