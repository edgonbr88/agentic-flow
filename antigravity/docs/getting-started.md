# Primeros pasos con agentic-flow en Antigravity

## 1. Init

1. Instala el plugin (ver `README.md`) y reinicia Antigravity. No necesitas tokens ni accesos todavía.
2. Abre Antigravity en la raíz del proyecto o workspace y ejecuta `/agentic-flow-init`.
3. Si el directorio está vacío, el init asume que empiezas un proyecto desde cero y ofrece lanzar `/agentic-flow-discovery` para guiarte por aspectos de negocio, técnicos y de riesgos; ese contexto alimenta `PROJECT_KNOWLEDGE.md` y propone defaults para el resto del init. En proyectos existentes, responde las preguntas con los valores propuestos a partir de lo detectado (remote git y stack de cada repo); te pregunta qué herramientas usas (GitLab o GitHub, Jira o Trello, etc.) y cómo accederás a ellas.
4. En el paso de conocimiento:
   - Adopta un documento existente, o genera uno nuevo. Para generarlo responde las preguntas iniciales, deja que analice los repos (en paralelo con subagentes `research`) y contesta la entrevista hasta que digas "suficiente".
   - Revisa el índice propuesto antes de que lo escriba.
5. Revisa `.agents/agentic-flow.yaml` y ajusta las reglas de `.agents/rules/` a tu equipo.
6. Al terminar, el init te entrega la lista de **accesos pendientes** y deja `.agentic-flow.env` con las variables vacías.

## 1b. Accesos

1. Pega tus tokens en `.agentic-flow.env` (nunca en el chat) y autentica lo que use CLI o MCP (`gh auth login`, `glab auth login`).
2. Cárgalo e inicia Antigravity desde esa terminal: `set -a; source .agentic-flow.env; set +a`.
3. Ejecuta `/agentic-flow-init check`: prueba cada integración en solo lectura, completa los estados del tracker y el mapeo de herramientas, y marca con ⏳ lo que falte.

## 2. Una historia de punta a punta

```
/agentic-flow-refine PROJ-123      # o sin argumento: lista los ítems por refinar
/agentic-flow-plan PROJ-123
/agentic-flow-implement PROJ-123
/agentic-flow-review <url del PR>
/agentic-flow-test PROJ-123        # genera los scripts y te da el comando
# … ejecutas las pruebas y obtienes el reporte JUnit …
/agentic-flow-test results e2e/results/junit.xml PROJ-123
```

Los artefactos quedan en `<artifacts_dir>/stories/PROJ-123/`: `refinement.md`, `spec.md`, `plan.md`, `test-plan.md`, `e2e/`, `test-results.md` y `correction-plan.md`.

También puedes pedirlo en lenguaje natural o iniciar una sesión directa con el agente (`agy --agent agentic-flow-planner` o seleccionándolo en la UI), o dejar que el agente principal delegue con `invoke_subagent`: "usa el agente `agentic-flow-planner` para PROJ-123".

## 3. Compuertas en modo subagente

Un subagente no puede conversar directamente con el usuario. Cuando un rol corre como subagente y llega a una compuerta (por ejemplo, confirmar las ramas a crear), termina con:

```
## NEEDS_INPUT
gate: implement-start
state_file: .agentic/stories/PROJ-123/.state-implement.md
questions:
  1. ¿Creo la rama feature/PROJ-123 desde develop en api y web? — opciones: a) sí b) solo en api c) cancelar (recomendada: a)
```

1. La sesión principal te hace esas preguntas (con `ask_question` o texto).
2. Retoma el mismo subagente (`send_message` con su `conversationId`) pasándole tus respuestas literales, o lanza uno nuevo con `invoke_subagent` indicándole el `state_file`.
3. El subagente lee `state_file` y continúa desde la compuerta.

Si lo prefieres, ejecuta el slash command de la skill directamente o inicia el agente como sesión principal. En sesión principal las compuertas se preguntan sin este intermedio.

## 4. Conocimiento compartido entre subagentes paralelos

En la remediación automática, cada repo lo atiende un subagente `agentic-flow-vuln-remediator` en paralelo. Para que no editen el archivo de conocimiento al mismo tiempo:

- Ninguno lo edita. Cada uno termina su reporte con:

```
## KNOWLEDGE_CANDIDATES
- sección: Tecnologías y versiones — api usa Jackson 2.18.x; el fix del CVE-… está en 2.18.10+ — componentes: api
```

- La sesión principal junta los candidatos, descarta duplicados y lo que ya está escrito, y aplica la regla de registro selectivo una sola vez.

## 5. Remediación y backport

- `/agentic-flow-remediate`:
  1. Obtiene los hallazgos de las fuentes configuradas.
  2. Separa los secretos detectados y te los reporta como urgentes.
  3. Omite los repos sin clon local.
  4. Te muestra una sola tabla para aprobar y, tras aprobarla, lanza un subagente `agentic-flow-vuln-remediator` por repo en paralelo para abrir los PRs.
- `/agentic-flow-backport`:
  1. Crea la rama de backport y mergea la rama de integración.
  2. Si hay conflictos, se detiene para que los resuelvas.
  3. Abre el PR con el aviso de mergear con merge commit.
