# Adaptador para otro framework

Si el proyecto usa un framework sin adaptador (TestCafe, Robot Framework, Nightwatch,
Katalon…), genera siguiendo la suite existente y documenta aquí, o en
`<rules_dir>/testing.md`, lo siguiente:

| Tema | Qué definir |
|---|---|
| Estructura | dónde viven config, tests y helpers |
| Plantilla de test | cómo se nombra un caso (incluyendo el ID `TC-…`) y cómo se escriben pasos y aserciones |
| Configuración | cómo se lee la URL base desde la variable de entorno |
| login manual | cómo pausar la ejecución para que el usuario inicie sesión y cómo reutilizar la sesión |
| Credenciales por entorno | cómo leer usuario y contraseña desde variables |
| Evidencia | cómo tomar capturas con el ID del caso en el nombre |
| Ejecución | comando para todos los casos y para uno |
| Reporte | cómo generar **JUnit** XML (o JSON) para el modo analizar |

Si el framework no puede generar JUnit ni JSON, pide al usuario que copie la salida de
consola completa en un archivo de texto y analízala buscando los IDs de los casos.
