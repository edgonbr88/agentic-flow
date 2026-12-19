# Archivo de conocimiento del proyecto

El archivo `knowledge.primary` (por defecto `PROJECT_KNOWLEDGE.md` en la raíz del proyecto) es el contexto base: dominio de negocio, arquitectura, componentes, flujos, modelo de datos, integraciones, convenciones, decisiones y trampas conocidas. Lo genera `$agentic-flow:knowledge` y lo mantienen todos los roles.

## Conocimiento modular por subdirectorio

Para evitar sobrecargar el contexto en proyectos multi-repo o con varios módulos independientes (`knowledge.modular: true` o `auto` cuando aplica):

- `knowledge.primary` (`PROJECT_KNOWLEDGE.md`) funciona como **contexto global e índice** ligero: visión y negocio, arquitectura general, contratos y flujos **entre** módulos, seguridad/convenciones globales, riesgos del proyecto y la tabla índice de módulos en la sección 3.
- Cada subdirectorio/módulo con responsabilidad propia (repositorios en un workspace multi-repo o carpetas principales como `backend/`, `frontend/`, `services/billing/`, `packages/auth/`; nunca carpetas triviales como `utils/` o `assets/`) tiene su propio `<subdirectorio>/<module_file>` (por defecto `KNOWLEDGE.md`), usando `<PLUGIN_ROOT>/templates/knowledge-module.md`.
- Los proyectos simples o de un solo módulo pueden seguir usando únicamente `knowledge.primary` (`knowledge.modular: false` o `auto` sin subdividir).

## Al iniciar

- Lee `knowledge.primary` completo (en modo modular es compacto y te da el índice de subdirectorios).
- **Carga bajo demanda (ahorro de contexto):** a partir del índice de `knowledge.primary`, identifica qué subdirectorios/módulos están involucrados en la tarea y lee **únicamente** su `<subdirectorio>/<module_file>` (y los `knowledge.docs` relevantes). **No cargues** los `KNOWLEDGE.md` de subdirectorios ajenos a la tarea.
- Si durante la tarea descubres que otro subdirectorio también está involucrado (p. ej. un contrato compartido o dependencia directa), agrega su `<subdirectorio>/<module_file>` al contexto en ese momento.
- Úsalos para **decidir** (qué capas toca, qué convenciones aplicar, qué trampas evitar), no para copiarlos: nunca vuelques su contenido en planes, PRs ni otros artefactos; referéncialos por sección si hace falta.
- Si `knowledge.primary` no existe, continúa y sugiere al final `$agentic-flow:knowledge generate`.

Si el rol es de solo lectura (reviewer), devuelve `KNOWLEDGE_CANDIDATES` en el chat en lugar de editar el documento.

## Registro selectivo

Ni `knowledge.primary` ni los `KNOWLEDGE.md` locales son una **bitácora**: no se registran tareas hechas, refactors rutinarios, correcciones de estilo, estado transitorio (una rama en curso, un bug resuelto sin aprendizaje) ni lo que se reconstruye leyendo un archivo puntual.

Al terminar tu trabajo, **agrega o actualiza** una entrada solo si cumple las tres condiciones:

1. Es **nueva o corrige** lo ya documentado (no un duplicado ni una reformulación).
2. Será **útil en tareas futuras** distintas de la actual.
3. **No es deducible fácilmente** leyendo el código en el momento.

**Dónde escribir cada aprendizaje (por nivel):**

- **En `<subdirectorio>/<module_file>` (local):** detalles propios de ese módulo o repo (flujos internos, modelo de datos local, variables/entornos específicos, decisiones locales, convenciones propias y trampas de ese subdirectorio). Si creaste un nuevo subdirectorio/módulo con responsabilidad propia y `knowledge.modular` no es `false`, créale su `<module_file>` desde `<PLUGIN_ROOT>/templates/knowledge-module.md` y agrégalo a la tabla índice de `knowledge.primary`.
- **En `knowledge.primary` (global):** visión y reglas de negocio del dominio, arquitectura general, contratos y flujos **entre** módulos/repos, convenciones globales, riesgos del proyecto y actualizaciones del índice de subdirectorios.

Suele calificar:

- Decisiones de arquitectura y sus motivos; contratos entre capas o repos; flujos de punta a punta no evidentes.
- Reglas de negocio del dominio que no están explícitas en el código.
- Integraciones externas, endpoints, jobs, entornos, responsables.
- Riesgos, deuda técnica y trampas que ya causaron errores.
- Convenciones del equipo que deben repetirse.

Actualizar es tan importante como agregar: si una entrada quedó desactualizada o incompleta, corrígela en su lugar en vez de agregar otra.

## Contradicciones

Si el código contradice al documento (principal o de módulo), confía en el código y corrige el documento correspondiente. Si no puedes verificar cuál es correcto, marca la entrada `pendiente de validar`.

## Formato de la entrada

- En el archivo y la sección adecuada; crea una sección solo si no existe ninguna apropiada.
- Concisa y accionable: qué es, por qué importa, qué hacer.
- Indica los componentes o repos afectados.
- Lo relevante pero no verificado se marca `pendiente de validar`.
- Nunca secretos (tokens, contraseñas); como mucho el nombre de la variable o dónde obtenerlos.

## Aviso

Avisa al usuario en **una línea** qué entrada agregaste o actualizaste (archivo + sección + resumen). Si no hubo nada que registrar, no lo menciones.

## Concurrencia

Si eres un subagente que corre **en paralelo** con otros (por ejemplo, un `agentic-flow-vuln-remediator` por repo), **no edites** `knowledge.primary` ni ningún `<module_file>`. Agrega al final de tu reporte:

```
## KNOWLEDGE_CANDIDATES
- destino: <ruta al KNOWLEDGE.md del módulo o global> — sección: <sección> — <entrada propuesta> — componentes: <…>
```

La sesión principal consolida los candidatos de todos los subagentes, aplica este mismo criterio y escribe cada destino una sola vez.

## Desactivar

Con `knowledge.feedback: off` en la config, no se edita ningún archivo de conocimiento automáticamente (se siguen leyendo como contexto).
