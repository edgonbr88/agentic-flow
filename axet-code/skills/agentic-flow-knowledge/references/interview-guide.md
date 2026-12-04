# Guía de la entrevista de enriquecimiento

Objetivo: completar lo que el código no revela, con preguntas específicas al proyecto.

## Temas y sección destino

| Tema | Sección |
|---|---|
| Visión y modelo de negocio (quién paga, qué valor entrega) | 1 |
| Usuarios, roles y qué puede hacer cada uno | 1, 7 |
| Reglas de negocio no explícitas (cálculos, estados, excepciones) | 1, 4 |
| Flujos críticos (lo que no puede fallar) | 4 |
| Regulación, datos sensibles, auditoría | 7 |
| Entornos, integraciones externas, dueños y equipos | 6 |
| Decisiones pasadas y sus motivos | 9 |
| Dolores, incidentes y trampas conocidas | 10 |
| Convenciones del equipo que no están escritas | 8 |

## Cómo formular las preguntas

- Parte de un **vacío concreto** del análisis, no de un cuestionario genérico. Ejemplo:
  "Vi las tablas `evaluation` y `calibration`, pero no quién puede calibrar. ¿Qué roles
  existen y qué puede hacer cada uno?"
- Una pregunta por mensaje. Si las respuestas posibles se pueden nombrar, ofrece opciones
  con una recomendada; si no, pregunta abierta.
- Prioriza por impacto: primero lo que cambiaría cómo se trabaja en el proyecto (reglas de
  negocio, flujos críticos, regulación), después lo descriptivo.
- Di por qué preguntas cuando no sea obvio ("lo pregunto porque cambia qué validaciones
  pide cada historia").
- Repregunta solo si la respuesta abre una consecuencia importante.

## Respuestas especiales

- **"no sé"** o "no estoy seguro": registra el tema como `pendiente de validar` y, si el
  usuario lo sabe, anota a quién preguntarle.
- **"suficiente"** (o equivalente): termina la entrevista; todo lo no cubierto queda
  `pendiente de validar`.
- **Corrección al análisis:** gana el usuario, salvo que el código lo contradiga; en ese
  caso muestra la evidencia y pregunta cuál es la verdad vigente.

## Cierre

Resume en 3–5 líneas lo aprendido en la entrevista antes de pasar a la confirmación del
índice.
