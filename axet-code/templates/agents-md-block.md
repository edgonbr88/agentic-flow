<!-- agentic-flow:axet-code:knowledge:start -->
## Contexto del proyecto (agentic-flow)

Usa `{{knowledge_primary}}` como contexto global e índice antes de analizar o editar código
en este proyecto. Si el proyecto usa conocimiento modular por subdirectorio (tabla índice
en `{{knowledge_primary}}`), carga **únicamente** el `KNOWLEDGE.md` (o `knowledge.module_file`)
de los subdirectorios/módulos involucrados en la tarea —y agrega otro al contexto solo si la
tarea termina involucrándolo— para no sobrecargar la ventana de contexto.

**Registro selectivo de conocimiento.** Ni `{{knowledge_primary}}` ni los `KNOWLEDGE.md`
locales son una bitácora: no se registran tareas hechas, refactors rutinarios, correcciones
de estilo ni estado transitorio. Al terminar una tarea, agrega o actualiza una entrada solo
si cumple las tres condiciones:

1. Es nueva o corrige lo ya documentado.
2. Será útil en tareas futuras distintas de la actual.
3. No es deducible fácilmente leyendo el código.

En modo modular, escribe cada aprendizaje en su nivel: lo propio de un subdirectorio/módulo
va a su `KNOWLEDGE.md` local (creándolo y registrándolo en el índice si es un módulo nuevo
con responsabilidad propia); en `{{knowledge_primary}}` va solo lo transversal (negocio,
arquitectura global, contratos entre módulos e índice). Si el código contradice al documento,
confía en el código y corrige el documento. Ubica la entrada en la sección adecuada, concisa
e indicando los componentes afectados; lo no verificado va marcado `pendiente de validar`.
Nunca escribas secretos. Avisa en una línea qué entrada agregaste o actualizaste; si no hubo
nada, no lo menciones.
<!-- agentic-flow:axet-code:knowledge:end -->
