# Plantilla de descripción del PR/MR

Limpia y legible, en el idioma de `language`:

- Sin encabezados Markdown (`#`, `##`, líneas solo en negrita): se renderizan grandes.
  Separa secciones con una línea de texto plano terminada en dos puntos (`Cambios:`).
- Sin negritas ni cursivas decorativas, sin emojis, sin líneas horizontales.
- Frases cortas, una idea por viñeta, máximo ~10 viñetas por sección.
- Archivos, clases, métodos y endpoints entre backticks.
- Omite las secciones que no apliquen (no dejes placeholders).
- Tablas solo para el plan de pruebas; cada tabla precedida por una línea de texto plano
  con su nombre y una línea en blanco.
- Las explicaciones de decisiones no obvias van aquí (en "Notas"), no como comentarios en
  el código.

```
Historia: [<KEY>](<URL del tracker>) - <título>

Cambios:
- <repo/capa>: <qué se implementó, en una frase>

Criterios de aceptacion:
- <criterio del plan>

Ambiente sugerido: <local / dev / staging>

Casos felices:

| ID | Precondicion | Accion | Resultado esperado |
|---|---|---|---|
| TC-H01 | ... | ... | ... |

Casos borde:

| ID | Precondicion | Accion | Resultado esperado |
|---|---|---|---|
| TC-B01 | ... | ... | ... |

Casos de error:

| ID | Precondicion | Accion | Resultado esperado |
|---|---|---|---|
| TC-E01 | ... | ... | ... |

Regresion a verificar:
- <funcionalidad existente>

Notas:
- <decisión técnica, si la hubo>
```
