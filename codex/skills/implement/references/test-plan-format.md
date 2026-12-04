# Formato del plan de pruebas (`test-plan.md`)

Lo genera el implementor y lo consume el tester para generar los scripts E2E. Cada caso
tiene un ID estable que el tester usa en el nombre del test.

```markdown
# Plan de pruebas — <KEY>

**Historia:** [<KEY>](<URL del tracker>) — <título>
**Repos y ramas:** <repo>: <rama feature> → <integration>
**Ambiente sugerido:** <local | dev | staging> (URL vía variable `<testing.base_url_env>`)

## Casos felices
| ID | Precondición | Acción | Resultado esperado |
|---|---|---|---|
| TC-H01 | … | … | … |

## Casos borde
| ID | Precondición | Acción | Resultado esperado |
|---|---|---|---|
| TC-B01 | … | … | … |

## Casos de error
| ID | Precondición | Acción | Resultado esperado |
|---|---|---|---|
| TC-E01 | … | … | … |

## Regresión
| ID | Funcionalidad existente | Cómo verificarla | Resultado esperado |
|---|---|---|---|
| TC-R01 | … | … | … |

## Valores especiales
<Campos o indicadores que por diseño pueden mostrar `0`, `-` o vacío; no son fallas.>

## Fuera de alcance
<Lo que deliberadamente no se prueba en esta historia.>

## Datos y roles necesarios
<Datos que deben existir, roles/permisos requeridos y cómo obtenerlos (sin contraseñas).>
```

Reglas:

- Felices: el flujo esperado cuando todo funciona. Borde: límites, vacíos, máximos, nulos.
  Error: dependencias que fallan, datos inválidos, permisos insuficientes.
- Precondición, acción y resultado esperado concretos y observables en la UI o la API.
- Si un caso depende de otro, indícalo en la precondición (`requiere TC-H01`).
- Omite las secciones opcionales (valores especiales, fuera de alcance, datos) si no aplican.
