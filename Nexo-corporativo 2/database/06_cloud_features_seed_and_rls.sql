-- Funciones cloud, seguridad por fila y datos de demostración.
-- Ejecutar después de 01_schema.sql, 02_auth_and_rls.sql y 03_roles_and_permissions.sql.

begin;

create index if not exists idx_empleados_departamento on public.empleados(departamento_id);
create index if not exists idx_publicaciones_creado on public.publicaciones(creado_en desc);
create index if not exists idx_interacciones_receptor on public.interacciones_matching(receptor_id, estado);
create index if not exists idx_mensajes_sala_enviado on public.mensajes(sala_id, enviado_en desc);

-- Un like recíproco cambia ambas interacciones a MATCH y crea una sala individual.
create or replace function public.resolve_nexo_match()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  reciprocal_id bigint;
  canonical_interaction bigint;
begin
  if not new.es_like or new.estado = 'MATCH' then
    return new;
  end if;

  select interaccion_id into reciprocal_id
  from public.interacciones_matching
  where emisor_id = new.receptor_id
    and receptor_id = new.emisor_id
    and es_like = true
  limit 1;

  if reciprocal_id is not null then
    update public.interacciones_matching
       set estado = 'MATCH'
     where interaccion_id in (new.interaccion_id, reciprocal_id)
       and estado <> 'MATCH';

    canonical_interaction := least(new.interaccion_id, reciprocal_id);
    insert into public.salas_chat (interaccion_id, es_grupo)
    values (canonical_interaction, false)
    on conflict (interaccion_id) do nothing;
  end if;
  return new;
end;
$$;

drop trigger if exists trg_resolve_nexo_match on public.interacciones_matching;
create trigger trg_resolve_nexo_match
after insert or update of es_like on public.interacciones_matching
for each row execute function public.resolve_nexo_match();

-- Solo RR. HH. puede crear contenido oficial mediante el cliente autenticado.
create or replace function public.validate_nexo_publication()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if (new.es_oficial or new.tipo_publicacion = 'COMUNICADO_OFICIAL')
     and not public.is_nexo_admin() then
    raise exception 'Solo ADMIN_RRHH puede publicar comunicados oficiales';
  end if;
  return new;
end;
$$;

drop trigger if exists trg_validate_nexo_publication on public.publicaciones;
create trigger trg_validate_nexo_publication
before insert or update on public.publicaciones
for each row execute function public.validate_nexo_publication();

alter table public.intereses enable row level security;
alter table public.perfil_intereses enable row level security;
alter table public.interacciones_matching enable row level security;
alter table public.publicaciones enable row level security;
alter table public.publicaciones_media enable row level security;
alter table public.salas_chat enable row level security;
alter table public.mensajes enable row level security;

-- Catálogo de intereses.
drop policy if exists "intereses visibles" on public.intereses;
create policy "intereses visibles" on public.intereses
for select to authenticated using (true);

-- Intereses del perfil propio; administradores pueden auditar.
drop policy if exists "perfil intereses visibles" on public.perfil_intereses;
create policy "perfil intereses visibles" on public.perfil_intereses
for select to authenticated using (
  exists (select 1 from public.perfiles_matching p
          where p.perfil_id = perfil_intereses.perfil_id
            and (p.empleado_id = auth.uid() or p.visibilidad_matching or public.is_nexo_admin()))
);
drop policy if exists "perfil intereses propios" on public.perfil_intereses;
create policy "perfil intereses propios" on public.perfil_intereses
for all to authenticated
using (exists (select 1 from public.perfiles_matching p where p.perfil_id = perfil_intereses.perfil_id and p.empleado_id = auth.uid()))
with check (exists (select 1 from public.perfiles_matching p where p.perfil_id = perfil_intereses.perfil_id and p.empleado_id = auth.uid()));

-- Interacciones privadas entre participantes.
drop policy if exists "interacciones participantes" on public.interacciones_matching;
create policy "interacciones participantes" on public.interacciones_matching
for select to authenticated using (auth.uid() in (emisor_id, receptor_id) or public.is_nexo_admin());
drop policy if exists "crear interaccion propia" on public.interacciones_matching;
create policy "crear interaccion propia" on public.interacciones_matching
for insert to authenticated with check (emisor_id = auth.uid() and emisor_id <> receptor_id);

-- Feed visible; propiedad para escritura.
drop policy if exists "publicaciones visibles" on public.publicaciones;
create policy "publicaciones visibles" on public.publicaciones
for select to authenticated using (true);
drop policy if exists "crear publicacion propia" on public.publicaciones;
create policy "crear publicacion propia" on public.publicaciones
for insert to authenticated with check (autor_id = auth.uid());
drop policy if exists "editar publicacion propia" on public.publicaciones;
create policy "editar publicacion propia" on public.publicaciones
for update to authenticated using (autor_id = auth.uid() or public.is_nexo_admin())
with check (autor_id = auth.uid() or public.is_nexo_admin());

drop policy if exists "media de publicaciones visibles" on public.publicaciones_media;
create policy "media de publicaciones visibles" on public.publicaciones_media
for select to authenticated using (true);
drop policy if exists "media de publicacion propia" on public.publicaciones_media;
create policy "media de publicacion propia" on public.publicaciones_media
for all to authenticated
using (exists (select 1 from public.publicaciones p where p.publicacion_id = publicaciones_media.publicacion_id and (p.autor_id = auth.uid() or public.is_nexo_admin())))
with check (exists (select 1 from public.publicaciones p where p.publicacion_id = publicaciones_media.publicacion_id and (p.autor_id = auth.uid() or public.is_nexo_admin())));

-- Chat disponible solo para participantes del match.
drop policy if exists "salas de participantes" on public.salas_chat;
create policy "salas de participantes" on public.salas_chat
for select to authenticated using (
  public.is_nexo_admin() or exists (
    select 1 from public.interacciones_matching i
    where i.interaccion_id = salas_chat.interaccion_id
      and auth.uid() in (i.emisor_id, i.receptor_id)
      and i.estado = 'MATCH'));

drop policy if exists "mensajes de participantes" on public.mensajes;
create policy "mensajes de participantes" on public.mensajes
for select to authenticated using (
  public.is_nexo_admin() or exists (
    select 1 from public.salas_chat s
    join public.interacciones_matching i on i.interaccion_id = s.interaccion_id
    where s.sala_id = mensajes.sala_id and auth.uid() in (i.emisor_id, i.receptor_id) and i.estado = 'MATCH'));
drop policy if exists "enviar mensaje como participante" on public.mensajes;
create policy "enviar mensaje como participante" on public.mensajes
for insert to authenticated with check (
  emisor_id = auth.uid() and exists (
    select 1 from public.salas_chat s
    join public.interacciones_matching i on i.interaccion_id = s.interaccion_id
    where s.sala_id = mensajes.sala_id and auth.uid() in (i.emisor_id, i.receptor_id) and i.estado = 'MATCH'));

-- La API privada valida JWT y RBAC antes de operar; su conexión permanece secreta.
do $$
declare t text;
begin
  foreach t in array array['intereses','perfil_intereses','interacciones_matching','publicaciones','publicaciones_media','salas_chat','mensajes'] loop
    execute format('drop policy if exists %I on public.%I', 'api privada read write', t);
    execute format('create policy %I on public.%I for all to nexo_read_write using (true) with check (true)', 'api privada read write', t);
  end loop;
end $$;

-- Datos semilla no personales e idempotentes.
insert into public.departamentos(nombre, codigo_area) values
  ('Tecnología','TEC'), ('Producto','PROD'), ('Marketing','MKT'), ('Ventas','VTA'), ('Operaciones','OPE')
on conflict do nothing;

insert into public.intereses(nombre, categoria) values
  ('Fotografía','Creatividad'), ('Ciclismo','Deportes'), ('Inteligencia artificial','Tecnología'),
  ('Jazz','Música'), ('Lectura','Cultura'), ('Yoga','Bienestar'), ('Voluntariado','Comunidad'),
  ('Café','Gastronomía'), ('Running','Deportes'), ('Cine','Cultura'), ('Viajes','Experiencias'),
  ('Diseño','Creatividad'), ('Videojuegos','Entretenimiento'), ('Senderismo','Deportes'), ('Idiomas','Aprendizaje')
on conflict (nombre) do nothing;

with autor as (
  select empleado_id from public.empleados order by creado_en limit 1
), semillas(contenido, dias) as (
  values
    ('Bienvenidos a Nexo: comparte tus intereses con la comunidad.', 9),
    ('Esta semana tendremos una sesión de innovación abierta.', 8),
    ('¿Quién se suma al grupo de fotografía corporativa?', 7),
    ('Compartimos recomendaciones para mantener un equilibrio saludable.', 6),
    ('El equipo de producto presenta sus aprendizajes del mes.', 5),
    ('Se abre la convocatoria para el programa de voluntariado.', 4),
    ('Nueva comunidad de lectura: vota por el primer libro.', 3),
    ('Consejos para colaborar mejor entre departamentos.', 2),
    ('Hoy celebramos los logros de nuestros compañeros.', 1),
    ('Consulta las actividades disponibles para esta semana.', 0)
)
insert into public.publicaciones(autor_id, tipo_publicacion, contenido, es_oficial, creado_en)
select autor.empleado_id, 'POST_EMPLEADO', semillas.contenido, false, now() - make_interval(days => semillas.dias)
from autor cross join semillas
where not exists (select 1 from public.publicaciones p where p.contenido = semillas.contenido);

commit;
