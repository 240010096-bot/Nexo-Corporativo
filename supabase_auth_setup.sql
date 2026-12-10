-- Nexo Corporativo · configuración de autenticación para Supabase
-- Ejecutar una sola vez en DBeaver conectado a la base postgres de Supabase.
-- Requiere que el esquema original de Nexo ya haya sido creado.

begin;

-- Supabase Auth administra las contraseñas. Nunca se duplica su hash en public.
alter table public.usuarios_auth alter column password_hash drop not null;
alter table public.usuarios_auth drop constraint if exists check_email_corporativo;
alter table public.usuarios_auth
  add constraint check_email_corporativo
  check (email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$') not valid;

-- Área segura para empleados recién registrados.
insert into public.departamentos (nombre, codigo_area)
values ('Sin asignar', 'PEND')
on conflict (nombre) do nothing;

-- Registra errores de aprovisionamiento sin guardar contraseñas ni tokens.
create table if not exists public.nexo_auth_errors (
  error_id bigint generated always as identity primary key,
  usuario_id uuid,
  email text,
  detalle text not null,
  creado_en timestamptz not null default now()
);
revoke all on public.nexo_auth_errors from anon, authenticated;

-- Crea automáticamente los registros públicos después de crear auth.users.
create or replace function public.handle_new_nexo_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  pending_department_id bigint;
  first_name text;
  last_name text;
begin
  if new.email !~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$' then
    raise exception 'La dirección de correo no es válida';
  end if;

  begin
    select departamento_id into pending_department_id
    from public.departamentos where nombre = 'Sin asignar' limit 1;

    if pending_department_id is null then
      raise exception 'No existe el departamento Sin asignar';
    end if;

    first_name := coalesce(nullif(trim(new.raw_user_meta_data ->> 'nombre'), ''), split_part(new.email, '@', 1));
    last_name := coalesce(nullif(trim(new.raw_user_meta_data ->> 'apellido'), ''), '');

    insert into public.usuarios_auth (usuario_id, email, password_hash, estado)
    values (new.id, lower(new.email), null, 'ACTIVO')
    on conflict (usuario_id) do update set email = excluded.email;

    insert into public.empleados (empleado_id, departamento_id, nombre, apellido, puesto, rol)
    values (new.id, pending_department_id, first_name, last_name, 'Por definir', 'EMPLEADO')
    on conflict (empleado_id) do nothing;

    insert into public.perfiles_matching (empleado_id, biografia, visibilidad_matching)
    values (new.id, '', true)
    on conflict (empleado_id) do nothing;
  exception when others then
    insert into public.nexo_auth_errors (usuario_id, email, detalle)
    values (new.id, lower(new.email), sqlstate || ': ' || sqlerrm);
  end;

  return new;
end;
$$;

drop trigger if exists on_auth_user_created_nexo on auth.users;
create trigger on_auth_user_created_nexo
  after insert on auth.users
  for each row execute procedure public.handle_new_nexo_user();

-- Recupera usuarios corporativos que ya existían antes de instalar el trigger.
insert into public.usuarios_auth (usuario_id, email, password_hash, estado)
select id, lower(email), null, 'ACTIVO'
from auth.users
where email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'
on conflict (usuario_id) do nothing;

insert into public.empleados (empleado_id, departamento_id, nombre, apellido, puesto, rol)
select u.id, d.departamento_id,
       coalesce(nullif(trim(u.raw_user_meta_data ->> 'nombre'), ''), split_part(u.email, '@', 1)),
       coalesce(nullif(trim(u.raw_user_meta_data ->> 'apellido'), ''), ''),
       'Por definir', 'EMPLEADO'
from auth.users u
cross join lateral (
  select departamento_id from public.departamentos where nombre = 'Sin asignar' limit 1
) d
where u.email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'
on conflict (empleado_id) do nothing;

insert into public.perfiles_matching (empleado_id, biografia, visibilidad_matching)
select e.empleado_id, '', true from public.empleados e
on conflict (empleado_id) do nothing;

-- Helper anti-recursión para políticas administrativas.
create or replace function public.is_nexo_admin()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1 from public.empleados
    where empleado_id = auth.uid() and rol = 'ADMIN_RRHH'
  );
$$;

grant execute on function public.is_nexo_admin() to authenticated;

alter table public.usuarios_auth enable row level security;
alter table public.empleados enable row level security;
alter table public.perfiles_matching enable row level security;

revoke all on public.usuarios_auth from anon, authenticated;
revoke all on public.empleados from anon, authenticated;
revoke all on public.perfiles_matching from anon, authenticated;
grant select on public.usuarios_auth to authenticated;
grant select on public.empleados to authenticated;
grant update (nombre, apellido, puesto, departamento_id) on public.empleados to authenticated;
grant select on public.perfiles_matching to authenticated;
grant update (biografia, visibilidad_matching, max_distancia_interes_km, actualizado_en) on public.perfiles_matching to authenticated;

drop policy if exists "usuario consulta su cuenta" on public.usuarios_auth;
create policy "usuario consulta su cuenta" on public.usuarios_auth
for select to authenticated using (usuario_id = auth.uid() or public.is_nexo_admin());

drop policy if exists "empleado consulta su perfil" on public.empleados;
create policy "empleado consulta su perfil" on public.empleados
for select to authenticated using (empleado_id = auth.uid() or public.is_nexo_admin());

drop policy if exists "empleado actualiza su perfil" on public.empleados;
create policy "empleado actualiza su perfil" on public.empleados
for update to authenticated using (empleado_id = auth.uid() or public.is_nexo_admin())
with check (empleado_id = auth.uid() or public.is_nexo_admin());

drop policy if exists "perfil matching visible" on public.perfiles_matching;
create policy "perfil matching visible" on public.perfiles_matching
for select to authenticated using (visibilidad_matching or empleado_id = auth.uid() or public.is_nexo_admin());

drop policy if exists "empleado actualiza matching" on public.perfiles_matching;
create policy "empleado actualiza matching" on public.perfiles_matching
for update to authenticated using (empleado_id = auth.uid() or public.is_nexo_admin())
with check (empleado_id = auth.uid() or public.is_nexo_admin());

commit;

-- Para convertir un usuario existente en administrador:
-- update public.empleados set rol = 'ADMIN_RRHH' where empleado_id = '<UUID DEL USUARIO>';

-- Diagnóstico: si una cuenta se crea sin perfil, consulta el motivo con:
-- select * from public.nexo_auth_errors order by creado_en desc limit 20;
