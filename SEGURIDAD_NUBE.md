# Seguridad de la solución en la nube

## Modelo de confianza

El navegador no es confiable. Solo contiene la URL y clave pública de Supabase. La contraseña PostgreSQL permanece en el servidor, que valida el token antes de consultar el perfil mediante parámetros SQL.

## Controles implementados

- Supabase Auth para contraseñas, sesiones, confirmación y recuperación.
- PostgreSQL mediante SSL (`PGSSLMODE=require`).
- API limitada a `nexo_app_user`; falla si se configura otro `PGUSER`.
- Consultas parametrizadas contra inyección SQL.
- RLS para cuenta, empleado, perfil, intereses, interacciones, publicaciones, archivos, salas y mensajes.
- Rutas administrativas protegidas por sesión y rol.
- CORS mediante `ALLOWED_ORIGINS` y encabezados de seguridad.
- Errores sin trazas internas y pool limitado a cinco conexiones.
- Archivos de entorno privados excluidos en `.gitignore`.
- Roles PostgreSQL separados para auditoría, operación y administración.

Las variables `VITE_*` son públicas. `PGPASSWORD` y cualquier credencial administrativa son privadas y nunca deben comenzar con `VITE_`.

## Evidencias

1. `npm run check` exitoso.
2. `/api/health` devuelve `databaseRole: nexo_app_user`.
3. Un empleado no accede a `/admin`; `ADMIN_RRHH` sí.
4. `nexo_auditor` ejecuta SELECT pero no INSERT.
5. `nexo_app_user` ejecuta DML pero no DDL.
6. `nexo_dba` ejecuta DDL en una tabla temporal.
7. Dos usuarios no pueden modificar el perfil del otro.

Usa `database/04_role_tests.sql` para las pruebas de roles PostgreSQL.

## Límites operativos

- Definir límites de tamaño y tipo antes de subir archivos.
- Incorporar rate limiting y auditoría para uso productivo.
- Revisar el historial con un detector de secretos antes de publicar GitHub.

## Despliegue seguro

- Usar HTTPS y secretos de la plataforma.
- Configurar el origen exacto en `ALLOWED_ORIGINS`.
- Establecer `API_HOST=0.0.0.0` solo si el hosting lo exige.
- Ejecutar `npm run check`.
- Registrar las URLs públicas en Supabase Authentication.
- No desplegar archivos `.env`, credenciales, `node_modules` ni un `dist` antiguo.
