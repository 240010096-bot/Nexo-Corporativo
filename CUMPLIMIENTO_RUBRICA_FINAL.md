# Matriz de cumplimiento de la rúbrica final

Fecha de revisión: 9 de diciembre de 2026.

## Etapa 1: presentación y defensa, 35 puntos

| Criterio | Estado del repositorio | Evidencia o acción final |
|---|---|---|
| Despliegue cloud y usabilidad | Preparado, pendiente de publicación | `render.yaml`, servidor de frontend/API y README. Se requiere crear el servicio Render y obtener URL HTTPS. |
| Justificación y modelo SQL | Cumple en código | Once tablas relacionales, Mermaid en `AGENTS.md`, PK, FK, checks, índices y Supabase PostgreSQL. |
| Defensa regla + código | Cumple en repositorio | Reglas RN-01 a RN-15 trazadas a SQL/API; pruebas 04 y 07. Debe ensayarse la defensa en vivo. |

## Etapa 2: repositorio y arquitectura, 25 puntos

| Criterio | Estado del repositorio | Evidencia o acción final |
|---|---|---|
| Estructura y seis skills | Cumple localmente | Archivos raíz y seis `SKILL.md` presentes. Falta subir a GitHub y agregar al docente. |
| Arquitectura sincronizada | Cumple | Diagrama, rutas, endpoint de reportes, roles y scripts coinciden. |
| Secretos y pruebas | Cumple localmente | `.env.example` vacío, `.gitignore` ampliado, 5 pruebas automáticas y build exitoso. Se debe revisar el historial del futuro repositorio. |

## Etapa 3: funcionalidad y seguridad, 40 puntos

| Criterio | Estado del repositorio | Evidencia o acción final |
|---|---|---|
| Reglas por perfil | Implementado | Supabase Auth, RBAC, triggers, checks y RLS. Faltan crear/probar las tres cuentas cloud. |
| Cuatro o más reportes | Implementado | Resumen, departamentos, histórico, actividad, matching y exportación CSV desde `/api/reports/dashboard`. Requiere ejecutar script 06. |
| Acceso, IDOR e inyección | Implementado | Bearer estricto, consultas parametrizadas, RBAC y RLS. Debe probarse dinámicamente en la URL final. |
| Endurecimiento cloud | Implementado en código | SSL, CORS, CSP, errores genéricos y bloqueo de rutas internas. HTTPS dependerá de Render. |

## Cambios aplicados

- API y frontend se sirven desde el mismo proceso de producción.
- `/.env`, `/.git/config`, `/server` y `/database` no se publican.
- Dashboard administrativo conectado a PostgreSQL.
- Cinco flujos de consulta y exportación CSV.
- Semillas: cinco departamentos, quince intereses y diez publicaciones.
- RLS para todas las tablas sociales.
- Match recíproco automático y sala única.
- Restricción de comunicados oficiales a `ADMIN_RRHH`.
- Pruebas automatizadas de token, roles, CORS y rutas ocultas.
- Ficha de credenciales/pruebas separada del repositorio.

## Acciones externas obligatorias antes de entregar

1. Ejecutar `database/06_cloud_features_seed_and_rls.sql` en Supabase.
2. Crear cuentas `EMPLEADO`, `LIDER` y `ADMIN_RRHH`; asignar roles y verificar login.
3. Subir el proyecto a GitHub sin archivos `.env`.
4. Agregar `cesar.altamirano@upve.edu.mx` como colaborador si el repositorio es privado.
5. Desplegar con `render.yaml` y registrar la URL en Supabase Auth.
6. Completar nombres, matrículas, correos, contraseñas de prueba y URLs en la ficha separada.
7. Ejecutar pruebas dinámicas desde otra sesión/navegador y tomar capturas.

El proyecto no puede considerarse 100% entregado mientras estas siete acciones externas permanezcan pendientes, aunque el repositorio ya incluye la implementación necesaria.
