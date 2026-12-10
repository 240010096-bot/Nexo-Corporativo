# Matriz de permisos de Nexo

| Perfil PostgreSQL | Usuario de prueba | SELECT | INSERT | UPDATE | DELETE | CREATE/ALTER/DROP |
|---|---|---:|---:|---:|---:|---:|
| `nexo_read_only` | `nexo_auditor` | Sí | No | No | No | No |
| `nexo_read_write` | `nexo_app_user` | Sí | Sí | Sí | Sí | No |
| `nexo_full_admin` | `nexo_dba` | Sí | Sí | Sí | Sí | Sí, dentro de `public` |

Supabase no concede `SUPERUSER` real a proyectos administrados. El perfil Full Admin se implementa con privilegios totales acotados al esquema del proyecto, manteniendo aislados los esquemas internos de la plataforma.

La aplicación React no incorpora contraseñas PostgreSQL. Utiliza la clave pública de Supabase, Supabase Auth y RLS; cada sesión autenticada recibe permisos de lectura/escritura controlados por políticas. Esto evita exponer credenciales Read-Write en el navegador.
