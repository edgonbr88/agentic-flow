# Reglas de revisión del proyecto

El reviewer aplica estas reglas además de las generales del kit. Solo evalúa líneas
añadidas. Agrega aquí las convenciones que se repiten en las revisiones.

## Mapeo de capas

| Ruta (glob) | Capa | Reglas |
|---|---|---|
| `<repo>/src/main/**` | <backend> | R-G1, R-B1 |
| `<repo>/src/app/**` | <frontend> | R-G1, R-F1 |
| cualquier otra | General | R-G1 |

## Reglas

Formato: **R-<capa><n> — <título>.** Qué detectar (patrón o condición) y por qué importa.

- **R-G1 — <regla general>.** <Detección.> <Motivo.>
- **R-B1 — <regla de backend>.** <Detección.> <Motivo.>
- **R-F1 — <regla de frontend>.** <Detección.> <Motivo.>

## Severidades

- **bloqueante** (fallaría CI o producción): <reglas>
- **deuda** (no bloquea, debe corregirse): <reglas>
- **estilo** (formato/convención): <reglas>
