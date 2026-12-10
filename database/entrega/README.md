# Scripts de base de datos

Ejecutar desde DBeaver o el SQL Editor de Supabase.

1. `01_esquema.sql`: crea tipos, tablas, llaves y restricciones. Se ejecuta una sola vez.
2. `02_autenticacion_rls.sql`: conecta Supabase Auth con los perfiles y configura RLS.
3. `03_roles_permisos.sql`: crea Read-Only, Read-Write y Full Admin, y asigna sus permisos.
4. `04_pruebas_roles.sql`: contiene bloques separados para comprobar cada usuario.

Las pruebas del cuarto archivo no deben ejecutarse todas desde la misma conexión. Cada sección indica el usuario correspondiente.

Las contraseñas se asignan por separado y no deben guardarse en estos archivos:

```sql
alter role nexo_auditor password 'CONTRASEÑA_PRIVADA';
alter role nexo_app_user password 'CONTRASEÑA_PRIVADA';
alter role nexo_dba password 'CONTRASEÑA_PRIVADA';
```
