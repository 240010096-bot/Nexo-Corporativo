
begin;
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
grant nexo_full_admin to postgres;
grant usage on schema public to nexo_read_only, nexo_read_write;
grant usage, create on schema public to nexo_full_admin;
grant select on all tables in schema public to nexo_read_only;
grant select on all sequences in schema public to nexo_read_only;
alter default privileges in schema public grant select on tables to nexo_read_only;
alter default privileges in schema public grant select on sequences to nexo_read_only;
grant select, insert, update, delete on all tables in schema public to nexo_read_write;
grant usage, select on all sequences in schema public to nexo_read_write;
alter default privileges in schema public grant select, insert, update, delete on tables to nexo_read_write;
alter default privileges in schema public grant usage, select on sequences to nexo_read_write;
grant all privileges on all tables in schema public to nexo_full_admin;
grant all privileges on all sequences in schema public to nexo_full_admin;
grant all privileges on all functions in schema public to nexo_full_admin;
alter default privileges in schema public grant all privileges on tables to nexo_full_admin;
alter default privileges in schema public grant all privileges on sequences to nexo_full_admin;
alter default privileges in schema public grant all privileges on functions to nexo_full_admin;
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
alter table public.empleados enable row level security;
drop policy if exists "api read write consulta empleados" on public.empleados;
create policy "api read write consulta empleados" on public.empleados
for select to nexo_read_write using (true);

commit;
