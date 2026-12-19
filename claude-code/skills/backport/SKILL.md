---
name: backport
description: >
  Sincroniza la rama productiva hacia la de integración (gitflow): crea una rama de
  backport desde producción, mergea integración para aflorar conflictos, se detiene si los
  hay para que el desarrollador los resuelva, y abre el PR/MR a integración recordando que
  debe mergearse con merge commit. Úsala con /agentic-flow:backport [<repo>] o "haz el
  backport de <production> a <integration>".
argument-hint: "[<repo>]"
---

# Backport producción → integración

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`. En los comandos de los archivos de `references/` y de los demás documentos que leas, reemplaza la variable CLAUDE_PLUGIN_ROOT por esta ruta absoluta (no la uses como variable de shell).

## Cuándo usar

Después de mergear algo a la rama productiva (hotfix, release) que integración todavía no
tiene. Requiere en la config: `branches.production`, `branches.integration`,
`branches.backport`, `vcs.*`.

Lee antes: `${CLAUDE_PLUGIN_ROOT}/skills/shared/SKILL.md` y la skill `vcs`
(`${CLAUDE_PLUGIN_ROOT}/skills/vcs/SKILL.md` + `references/<proveedor>.md`, sección
"Merge commit").

Repo: el de `$ARGUMENTS` (nombre o ruta de `vcs.repos`), el repo actual si estás dentro de
un clon, o pregunta si el workspace tiene varios. Se trabaja en el clon local con git.

## Procedimiento

Valores: `{production}` = `branches.production`, `{integration}` = `branches.integration`,
`{date}` = fecha actual `YYYY-MM-DD`. Rama = `branches.backport` con esos valores
(por defecto `backport/{production}-to-{integration}-{date}`).

**Fase 1 — rama y conflictos**

1. Verifica que el árbol de trabajo está limpio (`git status --porcelain` vacío); si no,
   detente y pide que guarden o descarten sus cambios.
2. `git fetch --all`
   - Si `git rev-list --count origin/{integration}..origin/{production}` es `0`,
     integración ya contiene todo lo de producción: no hay nada que sincronizar.
     Repórtalo y detente (sin rama ni PR).
3. `git checkout -b <rama> origin/{production}` (si la rama ya existe, pregunta si
   reutilizarla o crear una con sufijo).
4. `git merge --no-ff origin/{integration}` (siempre deja un merge commit, aunque sea
   posible un fast-forward).
5. **Punto de parada obligatorio:** `git diff --name-only --diff-filter=U`.
   - Sin archivos → Fase 2.
   - Con archivos → **compuerta `backport-conflicts`**: lista los archivos en conflicto y
     detente. El desarrollador los resuelve manualmente (marcadores `<<<<<<<`, `=======`,
     `>>>>>>>`) y avisa. No resuelvas conflictos por tu cuenta salvo que el usuario lo
     pida explícitamente, archivo por archivo. Guarda la lista para la Fase 2.

**Fase 2 — completar, push y PR** (solo sin conflictos o tras la confirmación)

6. Si hubo conflictos:
   - `git diff --check` no debe mostrar marcadores y `git diff --name-only --diff-filter=U`
     solo puede listar archivos de la lista guardada; si queda alguno con marcadores,
     vuelve a la compuerta.
   - `git add <archivo>` **solo** para cada archivo que estaba en conflicto.
   - `git status` no debe tener otros cambios sin relación; si los hay, detente y
     pregunta.
   - `git commit --no-edit` (conserva el mensaje de merge).
7. `git push -u origin <rama>`
8. `vcs.open_pr` de `<rama>` a `{integration}`:
   - Título: `backport: sync {production} → {integration} ({date})`
   - Descripción:
     ```
     ## Backport {production} → {integration}
     Sincronización del estado de `{production}` hacia `{integration}` para mantener el
     historial íntegro.
     <Conflictos resueltos: lista, si hubo>

     > ⚠️ CRÍTICO AL MERGEAR: usar <nombre de la opción "Merge commit" del proveedor>.
     > Nunca <opciones de squash / fast-forward / rebase del proveedor>.
     > El squash rompe la ancestría y el próximo backport tendrá conflictos.
     ```
     Los nombres de las opciones salen de la sección "Merge commit" del adaptador del
     proveedor (`gitlab.md`: "Merge commit"; `github.md`: "Create a merge commit";
     `bitbucket.md`: "Merge commit"; `custom.md`: el que haya definido el usuario).
9. **Reporte:** URL del PR, rama, conflictos resueltos y el aviso de merge commit
   destacado (el usuario es quien mergea).

**Por qué merge y no squash ni cherry-pick**

| Método | Padres en git | Resultado |
|---|---|---|
| `git merge` + merge commit | 2 padres, ancestría intacta | próximo backport limpio |
| squash | 1 padre, git olvida la relación | conflictos en el próximo backport |
| cherry-pick | SHA nuevo, producción nunca "llega" a integración | conflictos acumulados |

**Errores comunes**

| Error | Causa | Solución |
|---|---|---|
| CLI del proveedor no encuentra el remoto | no estás en la raíz del clon | ejecutar desde la raíz del repo |
| El PR recién creado aparece en conflicto | alguien pusheó a integración después del merge | repetir desde el paso 4 en la misma rama |
| Conflictos en archivos de dependencias (`build.gradle`, `package.json`, lockfiles) | ambas ramas tocaron las mismas líneas | el desarrollador decide qué versión conservar; regenerar el lockfile si aplica |
| La rama de integración no existe | config desactualizada | revisar `branches.integration` (`/agentic-flow:init edit branches`) |

## Reglas

- Nunca uses `git add .` ni `git add -A`: solo los archivos que estaban en conflicto.
- Nunca resuelvas conflictos sin la confirmación del desarrollador.
- Nunca hagas merge del PR, force-push ni rebase de la rama de backport.
- Nunca uses squash ni cherry-pick para sincronizar.

## Conocimiento

Al iniciar lee `knowledge.primary` y, si existe, el `knowledge.module_file` solo del repo
a sincronizar. Al terminar aplica
`${CLAUDE_PLUGIN_ROOT}/skills/shared/knowledge.md`. Para este rol suele calificar:
archivos que entran en conflicto de forma recurrente y cómo se resolvieron, y la
configuración de merge del proveedor (p. ej. squash por defecto en el proyecto).
