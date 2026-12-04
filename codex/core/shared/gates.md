# Protocolo de compuertas

Una compuerta requiere una decisión todavía no resuelta: aclaraciones de negocio,
aprobación del diseño, alcance de ramas/cambios o conflictos. Cada skill nombra
sus compuertas. Una autorización explícita ya dada para el mismo alcance sigue
vigente: no la pidas de nuevo. Cambios de alcance o decisiones sin resolver sí
requieren una respuesta. Las compuertas no sustituyen los permisos del entorno.

## Sesión principal

Si conversas directamente con el usuario, presenta el resultado o cambio concreto
que necesita su decisión. Pregunta según [runtime.md](./runtime.md), con contexto
suficiente y pocas opciones cuando sean útiles. No ejecutes acciones dependientes
de una respuesta pendiente. Puedes continuar trabajo independiente autorizado.

## Subagente

Si recibiste una tarea delegada, no respondas en nombre del usuario. Guarda el
progreso en el artefacto del rol (`state_file`) y termina con este bloque:

```text
## NEEDS_INPUT
gate: <nombre de la compuerta, p. ej. plan-design>
state_file: <ruta del artefacto con el progreso>
questions:
  1. <pregunta autocontenida y opciones si corresponde>
```

Si eres un revisor de solo lectura, devuelve el progreso en el mensaje y usa
`state_file: none`; no crees un archivo para guardar estado.

La sesión principal presenta las preguntas y transmite las respuestas literales
con la operación de continuación disponible. Puede iniciar otro agente con el
estado o continuar la tarea ella misma. Al retomar, conserva el trabajo y las
aprobaciones anteriores; no repitas operaciones externas ya realizadas.
