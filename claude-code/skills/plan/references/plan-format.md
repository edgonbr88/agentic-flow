# Formato único del plan (`plan.md`)

Lo escribe el planner y lo ejecuta el implementor como única fuente de verdad.

## Cabecera obligatoria

```markdown
# [<KEY>] <Título de la historia> — Plan de implementación

> Para el implementor: ejecuta este plan tarea por tarea. Los pasos usan checkbox (`- [ ]`).

Estado: LISTO
<!-- Línea literal "Estado: LISTO" o "Estado: PRELIMINAR" (si queda algo [a confirmar]); el implementor la verifica tal cual. -->

**Goal:** <una oración: qué construye esta historia>
**Architecture:** <2–3 oraciones sobre el enfoque elegido>
**Tech Stack:** <tecnologías y librerías involucradas>
**Spec:** <ruta de spec.md si es Architectural; "N/A - Bounded">
**Repos:** <repo-1> (<rama base>), <repo-2> (<rama base>)

## Restricciones globales

<Requisitos válidos para todas las tareas: versiones, nombres, contratos, reglas del
proyecto aplicables. Una línea cada uno, valores exactos.>

## Tareas

### Tarea N: <componente>
...

## Criterios de aceptación

- <criterio de la historia, copiado o refinado>
```

## Estructura de cada tarea

````markdown
### Tarea N: <componente> (repo: <nombre>)

**Archivos:**
- Crear: `ruta/exacta/Archivo.ext`
- Modificar: `ruta/exacta/Existente.ext:123-145`
- Test: `ruta/exacta/ArchivoTest.ext`

**Interfaces:**
- Consume: <qué usa de tareas anteriores — firmas exactas>
- Produce: <en qué confían las tareas siguientes — nombres, tipos>

- [ ] **Paso 1: Escribe el test que falla**
```<lenguaje>
<código real del test>
```
- [ ] **Paso 2: Ejecuta el test y verifica que falla**
Comando: `<comando exacto del proyecto>`
Esperado: FAIL con "<mensaje>"
- [ ] **Paso 3: Implementa el código mínimo**
```<lenguaje>
<código concreto, sin placeholders>
```
- [ ] **Paso 4: Ejecuta el test y verifica que pasa**
Comando: `<comando>`
Esperado: PASS
- [ ] **Paso 5: Commit**
```bash
git add <archivos>
git commit -m "<tipo>(<KEY>): <descripción concisa>"
```
````

## Reglas de calidad

**Prohibido (son fallas del plan):**
- "TBD", "TODO", "implementar después", "agregar validación apropiada".
- "Similar a la Tarea N": repite lo necesario; el implementor puede leer tareas fuera de orden.
- Pasos que dicen qué hacer sin mostrar cómo (los pasos de código llevan bloque de código).
- Referencias a tipos, métodos o clases que ninguna tarea define ni existen en el código.
- Preguntas pendientes dentro del archivo.

**Requerido:**
- Cada tarea termina con un entregable testeable por sí mismo.
- Tests con código real, no pseudocódigo.
- Comandos exactos del proyecto (de `vcs.repos[].commands` o del build del repo).
- Rutas exactas dentro del repo correspondiente; indicar el repo en cada tarea.
- Mensajes de commit en el idioma de `language`.

## Autorrevisión antes de guardar

1. ¿Cada requisito y criterio de aceptación tiene una tarea que lo implementa? Lista las brechas y agrégalas.
2. ¿Hay algún texto prohibido? Corrígelo.
3. ¿Los tipos y firmas usados en tareas tardías coinciden con los definidos antes? Un nombre distinto es un bug.
4. ¿Se incluyeron las tareas obligatorias de `<rules_dir>/planning.md`?
5. ¿Queda algo `[a confirmar]`? Entonces `Estado: PRELIMINAR`.
