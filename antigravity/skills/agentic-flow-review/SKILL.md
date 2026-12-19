---
name: agentic-flow-review
description: >-
  Revisa un pull/merge request (GitLab, GitHub o Bitbucket) y reporta malas prácticas en el
  chat aplicando las reglas generales del kit y las reglas de revisión del proyecto, solo
  sobre las líneas añadidas, con severidades. No publica comentarios salvo que la config lo
  habilite. Úsala con /agentic-flow-review <url-o-número-del-PR> [repo].
---

# Revisión de PR/MR

Raíz del plugin (`<PLUGIN_ROOT>`): dos niveles arriba de este archivo `SKILL.md` (`../..`). En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza `<PLUGIN_ROOT>` por esa ruta absoluta del plugin (no la uses como variable de shell).

## Cuándo usar

El usuario pide revisar un PR/MR indicando la URL o el número (y el repo si hay varios). Requiere en la config: `vcs.*`; usa `<rules_dir>/review-rules.md` si existe.

Lee antes: `<PLUGIN_ROOT>/core/shared/overview.md` y `<PLUGIN_ROOT>/core/vcs/overview.md` (+ adaptador).

## Procedimiento

1. **Obtener el PR.** Resuelve repo y número desde la URL o los argumentos; `vcs.get_pr`.
2. **Obtener el diff completo** con `vcs.get_pr_diff`, siguiendo **todas las páginas**. Si el diff tiene más de 50 archivos, avisa al usuario y procesa primero las capas críticas según el orden de prioridad de `review-rules.md` (o: backend, frontend, configuración de despliegue, resto).
3. **Clasificar archivos por capa** con la tabla "Mapeo de capas" de `<rules_dir>/review-rules.md`; sin esa tabla, por tipo de archivo.
4. **Aplicar reglas** a cada archivo:
   - Reglas generales del kit: [references/general-rules.md](./references/general-rules.md) (`<PLUGIN_ROOT>/skills/agentic-flow-review/references/general-rules.md`).
   - Reglas del proyecto de `review-rules.md` según la capa (y las de `coding-rules.md` como referencia).
   - **Solo líneas añadidas** (prefijo `+`). No marques líneas eliminadas ni de contexto.
   - Para reglas que dependen de otros archivos (import sin usar, test faltante, sincronía entre capas), mira el resto del diff y, si hace falta, el archivo completo en la rama del PR.
5. **Reportar en el chat:**

```
## Revisión de PR <número> — <título>

Repositorio: <repo> · Rama: `<origen>` → `<destino>` · Archivos revisados: <N>

### Hallazgos (<total>)

#### `<ruta del archivo>`
| # | Línea | Regla | Severidad | Descripción y corrección sugerida |
|---|---|---|---|---|
| 1 | ~42 | R-J5 | deuda | Nombre calificado inline `java.util.List`. Importa y usa `List`. |

### Sin hallazgos
- `<ruta>`

### Resumen
| Regla | Ocurrencias | Severidad |
|---|---|---|
```

   Severidades: **bloqueante** (fallaría CI o producción), **deuda** (debe corregirse, no bloquea), **estilo**. Si no hay hallazgos, dilo explícitamente.
6. **Publicar** (solo si `review.post_comments: true`): pregunta antes de publicar y usa `vcs.comment_pr` (un comentario por hallazgo con archivo y línea si el proveedor lo permite; si no, un comentario resumen).

## Reglas

- No publiques nada en el PR si `review.post_comments` es `false` o no está definido.
- No hagas merge, no apruebes, no cambies el estado del PR.
- No modifiques archivos (este rol es de solo lectura).
- Si no puedes acceder al PR (permisos, URL inválida), reporta el mensaje exacto de la API y detente.
- Cada hallazgo cita la regla y propone una corrección concreta.
- Responde en el idioma de `language`.

## Conocimiento

Al iniciar lee `knowledge.primary` y, si existe, el `knowledge.module_file` **solo** de los subdirectorios/módulos tocados por el diff. Al terminar aplica `<PLUGIN_ROOT>/core/shared/knowledge.md`. Para este rol suele calificar: un tipo de error que se repite entre PRs (sugiere además agregarlo como regla en `review-rules.md`), convenciones implícitas del equipo detectadas en la revisión.
