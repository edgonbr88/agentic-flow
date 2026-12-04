# Reglas generales de revisión (todas las capas)

Se aplican siempre, además de las reglas del proyecto. Solo sobre líneas añadidas.

| Regla | Qué detectar | Severidad |
|---|---|---|
| **G-SEC1 — Secretos en el diff** | tokens, contraseñas, claves privadas, cadenas de conexión con credenciales, `.env` con valores reales | bloqueante |
| **G-SEC2 — Entrada no validada** | datos del usuario usados en SQL/comandos/rutas de archivo/HTML sin parametrizar o escapar (inyección, XSS, path traversal) | bloqueante |
| **G-SEC3 — Autorización** | endpoint o acción nueva sin control de acceso equivalente al de sus vecinos | bloqueante |
| **G-COR1 — Errores tragados** | `catch` vacío o que solo loguea y continúa en un camino que debería fallar | deuda |
| **G-COR2 — Nulos y bordes** | acceso a valores que pueden ser nulos/vacíos sin verificación, índices fuera de rango, división por cero | deuda |
| **G-COR3 — Concurrencia y recursos** | recursos sin cerrar, estado compartido mutable sin sincronización, llamadas bloqueantes en código asíncrono | deuda |
| **G-TEST1 — Tests faltantes** | lógica nueva o modificada sin tests en el diff (si el proyecto exige cobertura, sube a bloqueante) | deuda |
| **G-TEST2 — Tests débiles** | tests sin aserciones, que solo verifican mocks, o deshabilitados (`@Disabled`, `skip`, `xit`) | deuda |
| **G-MAN1 — Código muerto** | código comentado, ramas inalcanzables, flags que ya no cambian nada, imports o variables sin usar | estilo |
| **G-MAN2 — Duplicación** | la misma lógica no trivial copiada en 2+ lugares del diff | deuda |
| **G-MAN3 — Comentarios superfluos** | comentarios que repiten el código o explican el cambio (eso va en el PR), si el proyecto los prohíbe sube según su regla | estilo |
| **G-PERF1 — Consultas** | consultas dentro de bucles (N+1), traer entidades/columnas completas cuando se usan pocas, falta de paginación en listados | deuda |
| **G-API1 — Contratos** | cambios incompatibles en APIs, DTOs o eventos que otros consumen, sin versión ni coordinación | bloqueante |

Notas:

- Un hallazgo de secretos (G-SEC1) va primero en el reporte y recomienda **rotar la
  credencial**, no solo quitarla del diff: si llegó al remoto, ya está expuesta en el
  historial.

- Las reglas del proyecto (`review-rules.md`) prevalecen si definen otra severidad para el
  mismo caso.
- No reportes estilo que el formateador del proyecto corrige automáticamente si ya hay una
  regla del proyecto que lo cubre; evita duplicar hallazgos.
- Ante la duda sobre si algo es un error real, repórtalo como pregunta, no como hallazgo.
