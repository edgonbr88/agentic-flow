# Archivo de conocimiento del proyecto

El archivo `knowledge.primary` (por defecto `PROJECT_KNOWLEDGE.md` en la raíz del proyecto) es el contexto base: dominio de negocio, arquitectura, componentes, flujos, modelo de datos, integraciones, convenciones, decisiones y trampas conocidas. Lo genera `%agentic-flow-knowledge` y lo mantienen todos los roles.

## Al iniciar

- Lee `knowledge.primary` completo y los `knowledge.docs` relevantes para la tarea.
- Úsalos para **decidir** (qué capas toca, qué convenciones aplicar, qué trampas evitar), no para copiarlos: nunca vuelques su contenido en planes, PRs ni otros artefactos; referéncialos por sección si hace falta.
- Si el archivo no existe, continúa y sugiere al final `%agentic-flow-knowledge generate`.

Si el rol es de solo lectura (reviewer), devuelve `KNOWLEDGE_CANDIDATES` en el chat en lugar de editar el documento.

## Registro selectivo

El archivo **no es una bitácora**: no se registran tareas hechas, refactors rutinarios, correcciones de estilo, estado transitorio (una rama en curso, un bug resuelto sin aprendizaje) ni lo que se reconstruye leyendo un archivo puntual.

Al terminar tu trabajo, **agrega o actualiza** una entrada solo si cumple las tres condiciones:

1. Es **nueva o corrige** lo ya documentado (no un duplicado ni una reformulación).
2. Será **útil en tareas futuras** distintas de la actual.
3. **No es deducible fácilmente** leyendo el código en el momento.

Suele calificar:

- Decisiones de arquitectura y sus motivos; contratos entre capas o repos; flujos de punta a punta no evidentes.
- Reglas de negocio del dominio que no están explícitas en el código.
- Integraciones externas, endpoints, jobs, entornos, responsables.
- Riesgos, deuda técnica y trampas que ya causaron errores.
- Convenciones del equipo que deben repetirse.

Actualizar es tan importante como agregar: si una entrada quedó desactualizada o incompleta, corrígela en su lugar en vez de agregar otra.

## Contradicciones

Si el código contradice al documento, confía en el código y corrige el documento. Si no puedes verificar cuál es correcto, marca la entrada `pendiente de validar`.

## Formato de la entrada

- En la sección adecuada; crea una sección solo si no existe ninguna apropiada.
- Concisa y accionable: qué es, por qué importa, qué hacer.
- Indica los componentes o repos afectados.
- Lo relevante pero no verificado se marca `pendiente de validar`.
- Nunca secretos (tokens, contraseñas); como mucho el nombre de la variable o dónde obtenerlos.

## Aviso

Avisa al usuario en **una línea** qué entrada agregaste o actualizaste (sección + resumen). Si no hubo nada que registrar, no lo menciones.

## Concurrencia

Si eres un subagente que corre **en paralelo** con otros (por ejemplo, un `agentic-flow-vuln-remediator` por repo), **no edites** `knowledge.primary`. Agrega al final de tu reporte:

```
## KNOWLEDGE_CANDIDATES
- sección: <sección> — <entrada propuesta> — componentes: <…>
```

La sesión principal consolida los candidatos de todos los subagentes, aplica este mismo criterio y escribe una sola vez.

## Desactivar

Con `knowledge.feedback: off` en la config, no se edita el archivo automáticamente (se sigue leyendo como contexto).
