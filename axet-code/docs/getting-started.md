# Primeros pasos con agentic-flow en aXet.code

## 1. Preparar el proyecto

Instala el paquete con `install.py` según [README.md](../README.md). No necesitas tokens ni
accesos todavía. Abre una sesión nueva de aXet.code en la raíz del proyecto o workspace y
selecciona las skills escribiendo `%agentic-flow-`.

```text
%agentic-flow-init
```

Durante el init, si el directorio está vacío, el asistente asume que empiezas un
proyecto desde cero y ofrece lanzar `%agentic-flow-discovery` para indagar sobre
negocio, aspectos técnicos y riesgos; ese contexto alimenta `PROJECT_KNOWLEDGE.md` y
propone defaults para el resto de la configuración. En proyectos existentes, indica qué
herramientas usas (GitLab o GitHub, Jira o Trello, etc.), cómo accederás a ellas, los
comandos de cada repo y las ramas. Los estados del tracker se leen cuando haya acceso;
si aún no lo hay, quedan pendientes. Adopta un documento de conocimiento o genera uno
(único o modular por subdirectorio) mediante la entrevista. Revisa
`.axet-code/agentic-flow.yaml` y las reglas de `.axet-code/rules/`. El bloque de
`AGENTS.md` es opcional y tiene marcadores propios de aXet.code.

Al terminar, el init te entrega la lista de **accesos pendientes** y deja `.agentic-flow.env`
con las variables vacías (ignorado por git y añadido a `.axetcode-denylist`).

## 1b. Accesos

1. Pega tus tokens en `.agentic-flow.env` (nunca en el chat), autentica lo que use CLI
   (`gh auth login`, `glab auth login`) y pide que te habiliten el conector en aXet Agentic si lo
   elegiste.
2. Cárgalo e inicia aXet.code desde esa terminal: `set -a; source .agentic-flow.env; set +a`.
3. Ejecuta `%agentic-flow-init check`: prueba cada integración en solo lectura, completa los
   estados del tracker y el mapeo de herramientas, y marca con ⏳ lo que falte.

## 2. Completar una historia

Escribe estas peticiones en el chat, avanzando después de revisar cada resultado:

```text
%agentic-flow-refine PROJ-123
%agentic-flow-plan PROJ-123
%agentic-flow-implement PROJ-123
%agentic-flow-review <url-del-PR>
%agentic-flow-test PROJ-123
```

El plan debe tener `Estado: LISTO` antes de implementar. La implementación ejecuta
los tests del proyecto antes de abrir PRs. La skill de E2E genera los scripts y
te entrega el comando; tú los ejecutas y devuelves el reporte:

```text
%agentic-flow-test results e2e/results/junit.xml PROJ-123
```

Los artefactos quedan en `<artifacts_dir>/stories/PROJ-123/`: `refinement.md`,
`spec.md`, `plan.md`, `test-plan.md`, `e2e/`, `test-results.md` y, si hay fallos,
`correction-plan.md`.

## 3. Trabajar con agentes

Para delegar explícitamente, pide: «Usa el agente agentic-flow-planner para
planificar PROJ-123». Si el entorno no permite agentes, invoca la skill en la
sesión principal; su resultado y compuertas son los mismos.

Un agente con una decisión pendiente devuelve, por ejemplo:

```text
## NEEDS_INPUT
gate: implement-start
state_file: .agentic/stories/PROJ-123/.state-implement.md
questions:
  1. ¿La implementación debe abarcar api y web, o solo api?
```

La sesión principal presenta la pregunta y devuelve tu respuesta literal al
agente. Usa la operación de continuación disponible; si no puede reactivarlo,
continúa desde ese estado con otro agente o secuencialmente. No repite permisos
ya concedidos para el mismo alcance. El revisor, que no escribe archivos,
devuelve su estado en el mensaje con `state_file: none`.

## 4. Remediación, backport y conocimiento

`%agentic-flow-remediate` obtiene hallazgos, excluye secretos y repos sin clon,
presenta los cambios y, tras su aprobación, procesa cada repo. Delega cuando el
entorno lo permite, con un solo escritor por repo; en otro caso trabaja en
secuencia. Si el ciclo de verificación no progresa, reporta el bloqueo.

`%agentic-flow-backport` prepara el PR de producción hacia integración. Si hay
conflictos, solicita la decisión necesaria antes de continuar. Ningún rol hace
merge del PR.

Los subagentes que trabajan en paralelo no escriben el conocimiento compartido;
devuelven candidatos:

```text
## KNOWLEDGE_CANDIDATES
- sección: Integraciones — el gateway requiere regenerar el contrato al cambiar la API — componentes: api, gateway
```

La sesión principal descarta duplicados y consolida solo información duradera.
El reviewer devuelve candidatos sin editar el documento. Puedes desactivar el
mantenimiento automático con `knowledge.feedback: off`.
