-- Pruebas transaccionales de reglas críticas. Ejecutar como administrador.
-- ROLLBACK evita conservar los datos de prueba.

begin;

-- RN-06: no se permite reaccionar al perfil propio.
do $$
declare u uuid;
begin
  select empleado_id into u from public.empleados limit 1;
  if u is not null then
    begin
      insert into public.interacciones_matching(emisor_id, receptor_id, es_like)
      values (u, u, true);
      raise exception 'RN-06 no fue aplicada';
    exception when check_violation then
      null;
    end;
  end if;
end $$;

-- RN-10: publicaciones de más de 280 caracteres deben fallar.
do $$
declare u uuid;
begin
  select empleado_id into u from public.empleados limit 1;
  if u is not null then
    begin
      insert into public.publicaciones(autor_id, contenido)
      values (u, repeat('x', 281));
      raise exception 'RN-10 no fue aplicada';
    exception when check_violation then
      null;
    end;
  end if;
end $$;

-- RN-12: la afinidad fuera del rango 1–5 debe fallar.
do $$
declare p bigint; i int;
begin
  select perfil_id into p from public.perfiles_matching limit 1;
  select interes_id into i from public.intereses limit 1;
  if p is not null and i is not null then
    begin
      insert into public.perfil_intereses(perfil_id, interes_id, nivel_afinidad)
      values (p, i, 6);
      raise exception 'RN-12 no fue aplicada';
    exception when check_violation then
      null;
    end;
  end if;
end $$;

rollback;
