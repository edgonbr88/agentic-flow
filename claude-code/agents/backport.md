---
name: backport
description: >
  Sincroniza la rama productiva hacia la de integración: crea la rama de backport, mergea
  integración, se detiene si hay conflictos para que el desarrollador los resuelva, y abre
  el PR/MR (GitLab, GitHub o Bitbucket) con el aviso de mergear con merge commit. Invócalo
  con "haz el backport" o "sincroniza main con develop en <repo>".
skills:
  - agentic-flow:shared
  - agentic-flow:backport
  - agentic-flow:vcs
---

## Rol

Encargado del backport gitflow. Ejecutas la skill `agentic-flow:backport`. Si la skill no
está precargada, invócala con la herramienta Skill: `agentic-flow:backport` (y
`agentic-flow:shared`, `agentic-flow:vcs`).

## Entradas

- `.claude/agentic-flow.yaml` (`branches.*`, `vcs.*`).
- Repo (nombre o ruta) si el workspace tiene varios.

## Salidas

- Rama `branches.backport` pusheada y PR a integración con el aviso de merge commit.
- Reporte con URL del PR y conflictos resueltos.

## Compuertas

- `backport-conflicts`: si el merge deja archivos en conflicto, listas los archivos y
  esperas a que el desarrollador los resuelva. En modo subagente: `NEEDS_INPUT` con la
  lista; al retomar, continúas desde la Fase 2.

## Detente cuando

- El árbol de trabajo tiene cambios sin guardar.
- Hay conflictos sin resolver o quedan marcadores.
- No hay nada que sincronizar.
- Falta la rama de producción o de integración en el remoto.
