# Guía de descubrimiento de proyecto desde cero

Objetivo: guiar al usuario para clarificar los aspectos de negocio, técnicos y de riesgos de un proyecto nuevo antes de escribir código o configurar el flujo.

## Cómo conducir la entrevista

- **Empieza abierto:** pide primero una descripción breve de la idea o iniciativa. Si el usuario ya responde varios puntos en su explicación inicial, **no los repitas**: márcalos como cubiertos y profundiza solo en los vacíos.
- **Un tema a la vez:** haz una pregunta por turno (nunca lances todo el cuestionario junto). Cuando haya opciones claras (por ejemplo, tipo de modelo de retorno, alojamiento o nivel de sensibilidad de datos), usa opciones concretas con una recomendada y deja espacio para matices.
- **Transiciones claras:** al pasar de un bloque a otro, resume en 2–3 líneas lo acordado y anuncia el siguiente bloque ("Con esto cerramos negocio; ahora veamos los aspectos técnicos…").
- **Detecta tensiones:** si notas contradicciones o riesgos evidentes (p. ej. fecha límite inamovible con stack desconocido por el equipo, datos regulados con MVP muy agresivo, o alta escala sin plan de operación), señálalo en el momento con tacto y pregunta cómo quieren manejarlo.
- **Repregunta con criterio:** profundiza solo si la respuesta abre una decisión con impacto real en arquitectura, alcance, plazos o cumplimiento.

## Bloques y temas

### 1. Aspectos de Negocio (El "Por qué" y el "Qué")

| # | Tema | Preguntas guía | Sección destino en conocimiento |
|---|---|---|---|
| 1.1 | **Problema y propuesta de valor** | ¿Qué problema específico estamos resolviendo y para quién? ¿Cómo lo resuelven hoy los usuarios y por qué nuestra solución será mejor? | 1 |
| 1.2 | **Métricas de éxito (KPIs)** | ¿Qué número concreto debe cambiar para considerar el proyecto un éxito (ingresos, retención, ahorro de horas, reducción de errores)? | 1 |
| 1.3 | **Alcance y MVP** | ¿Cuál es la versión mínima viable que ya entrega valor real? Más importante aún: ¿qué queda explícitamente fuera del alcance inicial? | 1 |
| 1.4 | **Restricciones de tiempo y presupuesto** | ¿Existe una fecha límite inamovible (lanzamiento comercial, regulación, evento)? ¿El presupuesto contempla solo la construcción o también la operación y el marketing? | 1, 9, 10 |
| 1.5 | **Modelo de retorno** | ¿Cómo se sostiene financieramente el proyecto (suscripción, venta directa, eficiencia operativa interna)? | 1 |
| 1.6 | **Gobernanza y stakeholders** | ¿Quién tiene la autoridad final para aprobar entregables, priorizar funcionalidades y aceptar cambios de alcance? | 1, 6 |

### 2. Aspectos Técnicos (El "Cómo")

| # | Tema | Preguntas guía | Sección destino en conocimiento |
|---|---|---|---|
| 2.1 | **Escala y rendimiento** | ¿Cuántos usuarios concurrentes o volumen de datos esperamos el día 1 versus en 12 meses? ¿Hay picos de tráfico predecibles? | 2 |
| 2.2 | **Construir vs. comprar (Build vs. Buy)** | ¿Qué partes del proyecto son el core del negocio (deben programarse a medida) y cuáles conviene resolver con servicios de terceros (pagos, autenticación, correos, analítica)? | 2, 9 |
| 2.3 | **Stack y capacidades del equipo** | ¿Qué tecnologías domina el equipo actual? Introducir herramientas nuevas añade curva de aprendizaje y riesgo a los plazos. | 2, 8, 9 |
| 2.4 | **Integraciones y datos** | ¿Con qué sistemas internos o APIs externas debe conectarse? ¿De dónde salen los datos iniciales y qué tan limpios o estructurados están? | 5, 6 |
| 2.5 | **Seguridad y cumplimiento legal** | ¿Se procesarán datos sensibles (financieros, personales, de salud)? ¿Qué normativas de privacidad o estándares de seguridad aplican en los países donde operará? | 7 |
| 2.6 | **Infraestructura y operación** | ¿Dónde se alojará (nube, híbrido, on-premise)? ¿Cómo se gestionarán los entornos (desarrollo, pruebas, producción), los respaldos y el monitoreo de errores? | 2, 6 |
| 2.7 | **Mantenimiento y costos recurrentes** | ¿Quién operará y dará soporte al sistema tras el lanzamiento? ¿Cuál es el costo mensual estimado de servidores, licencias y consumo de APIs? | 6, 10 |

### 3. Alineación y Gestión de Riesgos

| # | Tema | Preguntas guía | Sección destino en conocimiento |
|---|---|---|---|
| 3.1 | **Supuestos críticos** | ¿Cuál es la hipótesis más arriesgada del proyecto (técnica o de mercado) que, si resulta falsa, invalida todo lo demás? ¿Cómo podemos validarla rápido y barato? | 10 |
| 3.2 | **Dependencias externas** | ¿Dependemos de aprobaciones legales, proveedores externos o equipos de otras áreas que puedan convertirse en cuellos de botella? | 6, 10 |

## Respuestas especiales

- **"no sé" / "aún no definido"**: registra el tema como `pendiente de validar` y, si el usuario lo sabe, anota a quién consultarlo o qué experimento lo resuelve.
- **"saltar bloque"**: omite los temas restantes del bloque actual (quedan `pendiente de validar`) y pasa al siguiente bloque.
- **"suficiente"** (o equivalente): termina la entrevista de inmediato; todo lo no cubierto queda `pendiente de validar`.

## Cierre y síntesis

Antes de escribir el archivo de conocimiento:

1. Presenta una síntesis de 5–10 líneas con los acuerdos clave de **Negocio**, **Técnico** y **Riesgos**.
2. Destaca hasta 3 tensiones o riesgos críticos detectados durante la conversación (si los hay) junto con los temas que quedaron `pendiente de validar`.
3. Si esta sesión fue invocada desde `agentic-flow-init`, resume los **insumos técnicos** que alimentarán la configuración (stack elegido, estructura de repositorios prevista, framework de pruebas E2E, proveedor VCS/tracker preferido y necesidades de seguridad).
