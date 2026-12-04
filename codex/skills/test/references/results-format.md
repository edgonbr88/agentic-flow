# Formatos de resultados

## `test-results.md`

```markdown
# Resultados de pruebas — <KEY>

**Fecha del reporte:** <fecha de ejecución del reporte>
**Ambiente:** <URL o nombre, si el reporte lo indica>
**Ejecutado por:** <usuario> · **Analizado por:** agentic-flow (tester)
**Reporte fuente:** `<ruta del reporte>`

## Resumen
| Tipo | Total | PASS | FAIL | BLOQUEADO |
|---|---|---|---|---|
| Casos felices | N | N | N | N |
| Casos borde | N | N | N | N |
| Casos de error | N | N | N | N |
| Regresión | N | N | N | N |
| **Total** | **N** | **N** | **N** | **N** |

**Estado general:** APROBADO | RECHAZADO

## Detalle
| ID | Caso | Resultado esperado | Resultado real | Estado | Evidencia |
|---|---|---|---|---|---|
| TC-H01 | … | … | … | PASS/FAIL/BLOQUEADO | `results/TC-H01.png` |

## Errores observados
<Mensajes de error, stack traces relevantes o errores de consola del reporte.>
```

Estado general: **APROBADO** si no hay FAIL (los BLOQUEADO se listan como pendientes); **RECHAZADO** si hay al menos un FAIL.

## `correction-plan.md` (solo si hay FAIL)

```markdown
# Plan de corrección — <KEY>

**Generado:** <fecha> · **Fallas:** N de M casos

## Fallas críticas (bloquean la historia)

### Falla 1: <descripción breve>
**Caso:** TC-XX — <nombre>
**Esperado:** <…>
**Real:** <…>
**Evidencia:** <captura o mensaje>

**Causa probable:** <análisis basado en plan.md, el diff de la rama y el conocimiento del proyecto; indica la capa o repo probable>

**Archivos a revisar:**
- `<repo>/<ruta>`: <qué revisar o cambiar>

**Pasos de corrección:**
1. …

## Fallas menores (no bloquean, deben corregirse)
<mismo formato>

## Siguientes pasos
1. Corregir las fallas críticas en la rama feature de cada repo afectado.
2. Volver a ejecutar los scripts y entregar el nuevo reporte (`$agentic-flow:test results …`).
3. Con todo en PASS, el PR puede pasar a revisión humana.
```

Reglas: no marques como FAIL un "valor especial" del plan; no reportes casos "fuera de alcance"; un caso sin resultado en el reporte es BLOQUEADO, nunca PASS.
