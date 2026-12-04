# <Nombre del proyecto> — Base de conocimiento

> Contexto base del proyecto para personas y agentes. Se mantiene con registro selectivo:
> solo conocimiento nuevo, durable y no deducible del código (ver sección 12). Las
> secciones sin información se omiten.

## 1. Visión y dominio de negocio
<!-- Qué es el producto, para quién, qué problema resuelve, modelo de negocio, usuarios y
roles, glosario del dominio y reglas de negocio que no están explícitas en el código. -->

## 2. Arquitectura y stack
<!-- Diagrama o descripción de capas, tecnologías y versiones clave, runtime, frameworks,
bases de datos, infraestructura. -->

## 3. Repositorios y componentes
<!-- Un renglón por repo/módulo: responsabilidad, tecnología, punto de entrada, de qué
depende y quién lo consume. -->

## 4. Flujos end-to-end
<!-- Flujos críticos de punta a punta (p. ej. login → consulta → persistencia), con los
componentes que atraviesan y los contratos entre ellos. -->

## 5. Modelo de datos
<!-- Entidades principales, relaciones, enums, reglas de integridad, dónde viven las
migraciones y cómo se versionan. -->

## 6. Integraciones, entornos y responsables
<!-- Servicios externos, endpoints, jobs y colas; ambientes (local, dev, staging, prod) con
URLs; dueños/equipos de contacto. Nunca secretos: solo dónde obtenerlos. -->

## 7. Seguridad, datos sensibles y regulación
<!-- Autenticación y autorización, roles y permisos, datos sensibles, normativa aplicable
y cómo se cumple. -->

## 8. Convenciones del equipo
<!-- Ramas y flujo de PRs, estilo de código, testing, commits, revisiones, reglas que deben
repetirse en cada cambio. -->

## 9. Decisiones de arquitectura
<!-- Decisión — motivo — fecha/historia. Incluye alternativas descartadas cuando importe. -->

## 10. Riesgos, deuda y trampas conocidas
<!-- Problemas que ya causaron incidentes o errores, deuda técnica priorizada y cómo
evitarlos. -->

## 11. Onboarding
<!-- Orden recomendado para recorrer el código, cómo levantar el entorno, primer caso a
trazar de punta a punta. -->

## 12. Mantención de este documento
Registrar solo conocimiento nuevo o que corrige lo documentado, útil en tareas futuras y no
deducible fácilmente del código: decisiones y sus motivos, contratos entre capas, reglas de
negocio no explícitas, integraciones/entornos/responsables, riesgos que ya causaron
incidentes y convenciones. No es una bitácora: no registrar tareas hechas, refactors
rutinarios ni estado transitorio. Si el código contradice este documento, manda el código y
se corrige aquí. Lo no verificado se marca `pendiente de validar`.
