# <Nombre del proyecto> — Base de conocimiento

> Contexto base del proyecto para personas y agentes. En proyectos modulares o multi-repo,
> este archivo funciona como **contexto global e índice** ligero (el detalle de cada módulo
> vive en `<subdirectorio>/KNOWLEDGE.md` y solo se carga cuando la tarea lo involucra). Se
> mantiene con registro selectivo: solo conocimiento nuevo, durable y no deducible del
> código (ver sección 12). Las secciones sin información se omiten.

## 1. Visión y dominio de negocio
<!-- Qué es el producto, para quién, qué problema resuelve y propuesta de valor, métricas de
éxito (KPIs), alcance del MVP y qué queda explícitamente fuera, restricciones de tiempo y
presupuesto, modelo de retorno, gobernanza y stakeholders, usuarios/roles, glosario del
dominio y reglas de negocio que no están explícitas en el código. -->

## 2. Arquitectura y stack
<!-- Diagrama o descripción de capas, tecnologías y versiones clave, capacidades del equipo,
decisiones Build vs. Buy, escala y rendimiento esperados (día 1 vs. 12 meses, picos),
runtime, frameworks, bases de datos, infraestructura y operación (nube/híbrido/on-premise,
entornos, respaldos, monitoreo). -->

## 3. Repositorios y componentes
<!-- En modo modular, usa esta sección como índice de subdirectorios/módulos para cargar su
conocimiento bajo demanda (solo los involucrados en la tarea). Formato recomendado:
| Módulo / subdirectorio | Responsabilidad | Stack | Conocimiento local | Cuándo cargarlo |
|---|---|---|---|---|
| `api/` | ... | ... | `api/KNOWLEDGE.md` | Al tocar endpoints, dominio o migraciones |
En proyectos de un solo archivo: un renglón por repo/módulo con responsabilidad, tecnología,
punto de entrada, de qué depende y quién lo consume. -->

## 4. Flujos end-to-end
<!-- Flujos críticos de punta a punta (p. ej. login → consulta → persistencia), con los
componentes que atraviesan y los contratos entre ellos. -->

## 5. Modelo de datos
<!-- Entidades principales, relaciones, enums, reglas de integridad, dónde viven las
migraciones y cómo se versionan. -->

## 6. Integraciones, entornos y responsables
<!-- Sistemas internos y APIs externas, endpoints, jobs y colas; ambientes (local, dev,
staging, prod) con URLs; operación, soporte post-lanzamiento y costos recurrentes estimados;
dueños/stakeholders/equipos de contacto. Nunca secretos: solo dónde obtenerlos. -->

## 7. Seguridad, datos sensibles y regulación
<!-- Autenticación y autorización, roles y permisos, datos sensibles (financieros, personales,
de salud), normativa de privacidad/seguridad aplicable por país y cómo se cumple. -->

## 8. Convenciones del equipo
<!-- Ramas y flujo de PRs, estilo de código, testing, commits, revisiones, reglas que deben
repetirse en cada cambio. -->

## 9. Decisiones de arquitectura
<!-- Decisión — motivo — fecha/historia. Incluye elecciones Build vs. Buy, stack y
alternativas descartadas cuando importe. -->

## 10. Riesgos, deuda y trampas conocidas
<!-- Supuestos críticos (hipótesis más arriesgada y plan de validación rápida), dependencias
externas y cuellos de botella, restricciones de presupuesto/operación, problemas que ya
causaron incidentes o errores, deuda técnica priorizada y cómo evitarlos. -->

## 11. Onboarding
<!-- Orden recomendado para recorrer el código, cómo levantar el entorno, primer caso a
trazar de punta a punta. -->

## 12. Mantención de este documento
Registrar solo conocimiento nuevo o que corrige lo documentado, útil en tareas futuras y no
deducible fácilmente del código: decisiones y sus motivos, contratos entre capas, reglas de
negocio no explícitas, integraciones/entornos/responsables, riesgos que ya causaron
incidentes y convenciones. En modo modular, registra aquí solo lo **transversal** (negocio,
arquitectura global, contratos entre módulos y el índice de la sección 3) y lleva los
detalles locales al `KNOWLEDGE.md` de cada subdirectorio. No es una bitácora: no registrar
tareas hechas, refactors rutinarios ni estado transitorio. Si el código contradice este
documento, manda el código y se corrige aquí. Lo no verificado se marca `pendiente de validar`.
