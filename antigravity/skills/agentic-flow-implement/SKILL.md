---
name: agentic-flow-implement
description: >-
  Ejecuta el plan de implementación de una historia (plan.md generado por el planner):
  crea la rama feature en cada repo afectado, implementa con TDD respetando las reglas de
  código del proyecto, formatea y corre los tests, hace commit y push, genera el plan de
  pruebas y abre un PR/MR por repo hacia la rama de integración. Nunca hace merge. Úsala con
  /agentic-flow-implement <KEY> o "implementa la historia <KEY>".
---

# Implementación de un plan

Raíz del plugin (`<PLUGIN_ROOT>`): dos niveles arriba de este archivo `SKILL.md` (`../..`). En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza `<PLUGIN_ROOT>` por esa ruta absoluta del plugin (no la uses como variable de shell).

## Cuándo usar

Existe `<artifacts_dir>/stories/<KEY>/plan.md` y el usuario quiere ejecutarlo. Requiere en la config: `vcs.*` (proveedor, acceso, `repos[].path` y `commands`), `branches.integration`, `branches.feature`, `artifacts_dir`.

Lee antes: `<PLUGIN_ROOT>/core/shared/overview.md` y `<PLUGIN_ROOT>/core/vcs/overview.md` (+ adaptador).

## Procedimiento

1. **Leer el plan** `<artifacts_dir>/stories/<KEY>/plan.md` (y `spec.md` si existe).
   - Si no tiene la línea `Estado: LISTO` (o dice `PRELIMINAR`), detente: pide completar el plan con `/agentic-flow-plan <KEY>`. No implementes sobre un plan incompleto.
   - Extrae repos, tareas en orden, restricciones globales y criterios de aceptación.
2. **Reglas del proyecto.** Lee `<rules_dir>/coding-rules.md` (obligatorias), los fragmentos relevantes de `knowledge.primary` y el `knowledge.module_file` **solo** de los subdirectorios/módulos que toca el plan (incorporando otro si durante la implementación queda involucrado).
3. **Verificar repos.** Para cada repo del plan: existe `repos[].path` con clon local y la rama `branches.integration` existe en el remoto. Si falta el clon o la rama, detente y pide indicación (no implementes por API salvo que el usuario lo autorice).
4. **Compuerta `implement-start`.** Presenta y espera confirmación:
   ```
   Repos afectados: <lista>
   Rama a crear: <branches.feature con {key}=KEY> (desde <branches.integration>)
   Cambios:
     - <repo>: <resumen>
   ```
5. **Rama por repo** (git local): `git fetch origin`, `git checkout -b <rama> origin/<integration>` (si la rama ya existe en el remoto, `git checkout <rama>` y `git pull`).
6. **Implementar tarea por tarea** siguiendo los pasos del plan (TDD: test que falla → implementación → test que pasa). Solo lo que está en el plan.
7. **Antes de cada push**, por repo:
   - `commands.format` si está definido; revisa `git diff` después.
   - `commands.test`: si falla, **no hagas commit ni push**; corrige primero.
   - Commit solo de los archivos cambiados, mensajes en el idioma de `language` (`<tipo>(<KEY>): <descripción>`), y `git push -u origin <rama>`.
8. **Plan de pruebas:** escribe `<artifacts_dir>/stories/<KEY>/test-plan.md` con el formato de [references/test-plan-format.md](./references/test-plan-format.md) (`<PLUGIN_ROOT>/skills/agentic-flow-implement/references/test-plan-format.md`), basado en los criterios de aceptación y en lo implementado.
9. **PR por repo:** `vcs.open_pr` de `<rama>` a `branches.integration` con título `[<KEY>] <título de la historia>` y descripción según [references/pr-description.md](./references/pr-description.md) (`<PLUGIN_ROOT>/skills/agentic-flow-implement/references/pr-description.md`). Opcional: si `tracker.states.in_review` está definido, ofrece mover la historia a `in_review`.
10. **Reporte** por repo: URL del PR, rama → destino, archivos creados/modificados, casos de prueba generados (felices / borde / error / regresión) y cualquier punto del plan no implementado con su motivo. Sugiere `/agentic-flow-review <PR>` y `/agentic-flow-test <KEY>`.

## Reglas

- El plan es la única fuente de verdad: no agregues nada que no esté en él.
- Las reglas de `coding-rules.md` son obligatorias; ante conflicto con el plan, detente y pregunta.
- Nunca hagas merge ni cierres PRs; nunca `git push --force` a ramas compartidas; nunca `git add .` a ciegas.
- Nunca hagas push con tests fallando o con el formateo pendiente.
- Un PR por repo afectado.
- Si `commands.test` no está definido, busca el comando del proyecto y confírmalo con el usuario antes de usarlo; no omitas los tests.

## Conocimiento

Al terminar aplica `<PLUGIN_ROOT>/core/shared/knowledge.md`. Para este rol suele calificar: trampas encontradas al implementar (build, CI, formato, contratos entre repos), convenciones que el plan no anticipó.
