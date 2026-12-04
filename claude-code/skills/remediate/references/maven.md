# Playbook Maven

## Exploración

- `pom.xml` raíz y de módulos, `<parent>` (p. ej. `spring-boot-starter-parent`),
  `<properties>` de versiones, `<dependencyManagement>` y BOMs importados.
- Wrapper (`mvnw`) y JDK requerido (`maven.compiler.release`/`java.version`).
- `~/.m2/settings.xml` o `.mvn/` con el registro de artefactos (nunca se commitean
  credenciales). Notas del registro: `security.registry_notes`.

## JDK (`JAVA_HOME`)

Igual que en `gradle.md`: `security.java_home` si está definido; si no, Linux
`update-alternatives --list java` o `/usr/lib/jvm`, macOS `/usr/libexec/java_home -v <v>`.

## Mapeo

```bash
JAVA_HOME=<ruta> ./mvnw -q dependency:tree -Dincludes=<groupId>:<artifactId>
```

- Directa → cambiar `<version>` (o la propiedad que la define).
- Gestionada por el parent/BOM → preferir subir el parent dentro de la misma minor; si
  no alcanza, sobrescribir la propiedad de versión que expone el BOM (p. ej.
  `<jackson-bom.version>`) o fijarla en `<dependencyManagement>`:

```xml
<dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>group</groupId>
      <artifactId>artifact</artifactId>
      <version>X.Y.Z</version> <!-- Security fix: CVE-XXXX-YYYY -->
    </dependency>
  </dependencies>
</dependencyManagement>
```

## Verificación (antes del commit)

```bash
JAVA_HOME=<ruta> ./mvnw clean verify
```

o `commands.build` del repo. Mismos errores comunes que en Gradle (registro, versión
inexistente, tests). Commitear solo los `pom.xml` modificados.
