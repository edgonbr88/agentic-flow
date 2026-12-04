# Plantilla de historia — Ejemplo Startup (Trello)

Formato estándar de tarjeta refinada en Trello con prefijo secuencial.

## Dimensiones de análisis

Cruza cada tarjeta con el archivo de conocimiento (`knowledge.primary`), la especificación técnica del MVP y el DDL canónico en `app-migrations/migrations/`:

- **Propuesta de valor y lógica de negocio:** ¿cómo encaja en el flujo principal, el modelo de negocio y la experiencia de usuario?
- **Privacidad, datos sensibles y cumplimiento:** ¿involucra PII o datos sensibles? ¿Afecta consentimiento, términos de servicio o políticas de retención/borrado?
- **Arquitectura:** ¿cambios DDL en PostgreSQL (tablas, columnas, ENUMs) con dbmate? ¿Endpoints REST en Spring Boot 3? ¿Componentes o guards en Angular 18+?
- **Seguridad y roles:** ¿a qué perfiles o permisos aplica (usuarios estándar, organizaciones, administradores)?

Nunca asumas decisiones críticas de negocio o técnicas: pregúntalas con opciones claras.

## Formato

- **Título:** `[APP-XX] <Título descriptivo y claro>` (ID con `trello.py next-id --prefix APP`)
- **Descripción:**

```markdown
* **Lista en Trello:** `To Do`
* **Etiquetas:** `Backend`, `Frontend`, `<Categoría>`, `Sprint X`
* **Contexto de Negocio:**
  * <Justificación, valor aportado y usuarios impactados.>
  * <Consideraciones de privacidad y cumplimiento si aplican.>
* **Especificación Técnica:**
  1. <Base de datos: tablas impactadas, columnas o migraciones DDL con dbmate.>
  2. <Backend: endpoints REST (métodos, URLs), servicios, validaciones y seguridad.>
  3. <Frontend: componentes Angular 18+, formularios, navegación, estado.>
* **Criterios de Aceptación (DoD):**
  * <Criterio medible y verificable.>
* **Dependencias:** `APP-YY` (si requiere tareas previas).
```

- **Comentario al mover:** "Tarjeta refinada por agentic-flow y movida a 'To Do'. Se incorporaron especificaciones técnicas y la resolución de dudas del usuario."
