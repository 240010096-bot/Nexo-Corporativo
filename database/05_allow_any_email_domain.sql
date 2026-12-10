begin;

alter table public.usuarios_auth
  drop constraint if exists check_email_corporativo;

alter table public.usuarios_auth
  add constraint check_email_corporativo
  check (email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$')
  not valid;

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
    from public.departamentos
    where nombre = 'Sin asignar'
    limit 1;

    if pending_department_id is null then
      raise exception 'No existe el departamento Sin asignar';
    end if;

    first_name := coalesce(
      nullif(trim(new.raw_user_meta_data ->> 'nombre'), ''),
      split_part(new.email, '@', 1)
    );
    last_name := coalesce(
      nullif(trim(new.raw_user_meta_data ->> 'apellido'), ''),
      ''
    );

    insert into public.usuarios_auth (usuario_id, email, password_hash, estado)
    values (new.id, lower(new.email), null, 'ACTIVO')
    on conflict (usuario_id) do update set email = excluded.email;

    insert into public.empleados (
      empleado_id, departamento_id, nombre, apellido, puesto, rol
    )
    values (
      new.id, pending_department_id, first_name, last_name,
      'Por definir', 'EMPLEADO'
    )
    on conflict (empleado_id) do nothing;

    insert into public.perfiles_matching (
      empleado_id, biografia, visibilidad_matching
    )
    values (new.id, '', true)
    on conflict (empleado_id) do nothing;
  exception when others then
    insert into public.nexo_auth_errors (usuario_id, email, detalle)
    values (new.id, lower(new.email), sqlstate || ': ' || sqlerrm);
  end;

  return new;
end;
$$;

commit;
