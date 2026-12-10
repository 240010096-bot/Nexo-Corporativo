# Cumplimiento de los apartados 2.2 y 2.3

## Roles de infraestructura

- `nexo_auditor` hereda `nexo_read_only`: únicamente `SELECT`.
- `nexo_app_user` hereda `nexo_read_write`: `SELECT`, `INSERT`, `UPDATE` y `DELETE`, sin DDL.
- `nexo_dba` hereda `nexo_full_admin`: propietario de los objetos del proyecto y con DDL dentro de `public`.

Supabase es un servicio administrado y no permite entregar un `SUPERUSER` real. `nexo_dba` representa el máximo administrador del esquema del proyecto sin intervenir en los esquemas internos de Supabase.

## Login y conexión segura

1. React autentica correo y contraseña mediante Supabase Auth.
2. Supabase devuelve una sesión firmada; la contraseña nunca llega a las tablas públicas.
3. React envía el token de sesión a `GET /api/profile`.
4. El backend valida el token directamente con Supabase Auth.
5. El backend consulta `public.empleados` usando exclusivamente `PGUSER=nexo_app_user`.
6. La interfaz muestra el nombre y el rol recuperados desde PostgreSQL.

La contraseña de `nexo_app_user` se guarda únicamente en `.env.server.local`, archivo excluido del repositorio. Nunca debe llevar prefijo `VITE_` porque las variables Vite son visibles en el navegador.

## Ejecución

1. Ejecutar `database/03_roles_and_permissions.sql` como propietario de la base.
2. Asignar una contraseña privada a `nexo_app_user`.
3. Copiar `.env.server.example` como `.env.server.local` y completar las credenciales.
4. Ejecutar `npm run dev`; este comando inicia la API privada y Vite.
5. Comprobar `http://127.0.0.1:5173/api/health`: debe responder `databaseRole: nexo_app_user`.
