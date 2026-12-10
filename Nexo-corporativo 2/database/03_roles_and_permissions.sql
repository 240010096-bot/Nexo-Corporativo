-- Nexo Corporativo · roles PostgreSQL solicitados por la práctica
-- Ejecutar en DBeaver como el usuario propietario `postgres`.
-- Los roles LOGIN se crean sin contraseña intencionalmente. Asígnalas de forma
-- privada en DBeaver y nunca las copies al frontend ni al repositorio.

begin;

-- Roles de grupo: concentran privilegios y facilitan la auditoría.
do $$ begin
  if not exists (select 1 from pg_roles where rolname = 'nexo_read_only') then
    create role nexo_read_only nologin nosuperuser nocreatedb nocreaterole noinherit;
  end if;
  if not exists (select 1 from pg_roles where rolname = 'nexo_read_write') then
    create role nexo_read_write nologin nosuperuser nocreatedb nocreaterole noinherit;
  end if;
  if not exists (select 1 from pg_roles where rolname = 'nexo_full_admin') then
    create role nexo_full_admin nologin nosuperuser nocreatedb nocreaterole noinherit;
  end if;
end $$;

-- Usuarios de prueba para la demostración en DBeaver.
do $$ begin
  if not exists (select 1 from pg_roles where rolname = 'nexo_auditor') then
    create role nexo_auditor login nosuperuser nocreatedb nocreaterole inherit;
  end if;
  if not exists (select 1 from pg_roles where rolname = 'nexo_app_user') then
    create role nexo_app_user login nosuperuser nocreatedb nocreaterole inherit;
  end if;
  if not exists (select 1 from pg_roles where rolname = 'nexo_dba') then
    create role nexo_dba login nosuperuser nocreatedb nocreaterole inherit;
  end if;
end $$;

grant nexo_read_only to nexo_auditor;
grant nexo_read_write to nexo_app_user;
grant nexo_full_admin to nexo_dba;

-- PostgreSQL exige que quien transfiere la propiedad pueda hacer SET ROLE al
-- nuevo propietario. En Supabase, la conexión administrativa usa `postgres`.
-- La membresía permite ejecutar los ALTER ... OWNER sin convertir al rol en
-- SUPERUSER ni exponerlo a la aplicación.
grant nexo_full_admin to postgres;

-- Acceso común al esquema.
grant usage on schema public to nexo_read_only, nexo_read_write;
grant usage, create on schema public to nexo_full_admin;

-- Solo lectura: auditoría y reportes.
grant select on all tables in schema public to nexo_read_only;
grant select on all sequences in schema public to nexo_read_only;
alter default privileges in schema public grant select on tables to nexo_read_only;
alter default privileges in schema public grant select on sequences to nexo_read_only;

-- Lectura/escritura: aplicación y operación, sin DDL.
grant select, insert, update, delete on all tables in schema public to nexo_read_write;
grant usage, select on all sequences in schema public to nexo_read_write;
alter default privileges in schema public grant select, insert, update, delete on tables to nexo_read_write;
alter default privileges in schema public grant usage, select on sequences to nexo_read_write;

-- Administración equivalente dentro del esquema del proyecto.
-- Supabase no entrega SUPERUSER real; se aplica máximo privilegio acotado a public.
grant all privileges on all tables in schema public to nexo_full_admin;
grant all privileges on all sequences in schema public to nexo_full_admin;
grant all privileges on all functions in schema public to nexo_full_admin;
alter default privileges in schema public grant all privileges on tables to nexo_full_admin;
alter default privileges in schema public grant all privileges on sequences to nexo_full_admin;
alter default privileges in schema public grant all privileges on functions to nexo_full_admin;

-- El rol administrativo debe ser propietario de los objetos del proyecto para
-- poder ejecutar ALTER y DROP, operaciones que GRANT ALL por sí solo no concede.
alter table public.usuarios_auth owner to nexo_full_admin;
alter table public.departamentos owner to nexo_full_admin;
alter table public.empleados owner to nexo_full_admin;
alter table public.perfiles_matching owner to nexo_full_admin;
alter table public.intereses owner to nexo_full_admin;
alter table public.perfil_intereses owner to nexo_full_admin;
alter table public.interacciones_matching owner to nexo_full_admin;
alter table public.publicaciones owner to nexo_full_admin;
alter table public.publicaciones_media owner to nexo_full_admin;
alter table public.salas_chat owner to nexo_full_admin;
alter table public.mensajes owner to nexo_full_admin;

-- La API privada utiliza nexo_app_user. La API valida primero el token de
-- Supabase Auth y limita cada consulta al UUID autenticado.
alter table public.empleados enable row level security;
drop policy if exists "api read write consulta empleados" on public.empleados;
create policy "api read write consulta empleados" on public.empleados
for select to nexo_read_write using (true);

commit;

-- ASIGNACIÓN MANUAL DE CONTRASEÑAS (ejecuta con valores robustos y no los guardes):
-- alter role nexo_auditor password '<CONTRASEÑA_READ_ONLY>';
-- alter role nexo_app_user password '<CONTRASEÑA_READ_WRITE>';
-- alter role nexo_dba password '<CONTRASEÑA_ADMIN>';

-- Verificación:
-- select rolname, rolsuper, rolcreatedb, rolcreaterole, rolcanlogin
-- from pg_roles where rolname like 'nexo_%' order by rolname;
-- select tablename, tableowner from pg_tables
-- where schemaname = 'public' order by tablename;
