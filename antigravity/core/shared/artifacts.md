# Contrato de artefactos

Todos los artefactos de una historia viven en `<artifacts_dir>/stories/<KEY>/` (raíz del proyecto + `artifacts_dir`, por defecto `.agentic`). `<KEY>` es la clave del tracker (`ABC-123`, `TS-07`, `#42` → `42`).

```
<artifacts_dir>/stories/<KEY>/
  refinement.md       # refiner: aclaraciones acordadas y resumen del refinamiento
  spec.md             # planner: diseño, solo si la historia es Architectural
  plan.md             # planner → implementor: plan de implementación (formato único)
  test-plan.md        # implementor → tester: casos felices, borde, error y regresión
  e2e/                # tester: scripts E2E standalone (si no hay suite en el repo)
  test-results.md     # tester (modo analizar): resultados a partir del reporte del usuario
  correction-plan.md  # tester (modo analizar): plan de corrección si hay fallas
```

| Archivo | Escribe | Lee |
|---|---|---|
| `refinement.md` | refiner | planner |
| `spec.md` | planner | planner, implementor |
| `plan.md` | planner | implementor, tester |
| `test-plan.md` | implementor | tester |
| `e2e/` | tester | usuario (ejecuta) |
| `test-results.md` | tester | usuario, implementor |
| `correction-plan.md` | tester | implementor |

Reglas:

- Un artefacto contiene solo lo de esa historia: nada de arquitectura general ni copias del archivo de conocimiento.
- Las preguntas al usuario van por la compuerta, nunca dentro de los archivos (salvo el progreso guardado como `state_file`).
- Si el directorio no existe, créalo.
- Los artefactos son del proyecto: decide el usuario si se versionan (`agentic-flow-init` pregunta si `artifacts_dir` va al `.gitignore`).
