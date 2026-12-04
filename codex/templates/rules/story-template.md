# Plantilla de historia refinada

La usa el refiner para analizar y redactar cada ítem. Ajústala al proyecto.

## Dimensiones de análisis

Cruza cada ítem con el archivo de conocimiento y los documentos de referencia:

- **Negocio:** ¿qué valor aporta?, ¿a qué usuarios impacta?, ¿cómo encaja en el producto?
- **Datos sensibles y regulación:** ¿involucra datos personales, de menores, financieros o
  de salud?, ¿qué normativa aplica?
- **Arquitectura:** ¿cambios de base de datos (tablas, columnas, migraciones)?, ¿endpoints
  o servicios nuevos?, ¿componentes de interfaz?, ¿integraciones?
- **Seguridad y roles:** ¿qué roles pueden hacerlo?, ¿cambia permisos o autenticación?

Nunca asumas decisiones de negocio o de diseño: pregúntalas con opciones y una recomendación.

## Formato

**Título:** `[<KEY>] <Título descriptivo y claro>`

**Descripción:**

```markdown
**Etiquetas:** <capa>, <categoría>, <sprint>

**Contexto de negocio**
- <Justificación, valor aportado y usuarios impactados.>
- <Consideraciones de datos sensibles o regulación, si aplican.>

**Especificación técnica**
1. <Base de datos: tablas, columnas, migraciones.>
2. <Backend: endpoints (método y ruta), servicios, validaciones, seguridad.>
3. <Frontend: componentes, formularios, navegación, estado.>

**Criterios de aceptación**
- <Criterio medible y verificable.>

**Dependencias:** <claves de ítems previos, si aplica>
```
