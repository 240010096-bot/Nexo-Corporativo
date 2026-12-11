begin;

alter table public.perfiles_matching
  add column if not exists habilidades text[] not null default '{}',
  add column if not exists ubicacion varchar(120),
  add column if not exists modalidad_trabajo varchar(20),
  add column if not exists fecha_ingreso date,
  add column if not exists contacto_corporativo varchar(180);

alter table public.perfiles_matching
  drop constraint if exists check_modalidad_trabajo;
alter table public.perfiles_matching
  add constraint check_modalidad_trabajo
  check (modalidad_trabajo is null or modalidad_trabajo in ('PRESENCIAL','HIBRIDO','REMOTO'));

alter table public.publicaciones
  add column if not exists editado_en timestamptz,
  add column if not exists fijada boolean not null default false;

create table if not exists public.comentarios_publicacion (
  comentario_id bigint generated always as identity primary key,
  publicacion_id bigint not null references public.publicaciones(publicacion_id) on delete cascade,
  autor_id uuid not null references public.empleados(empleado_id) on delete cascade,
  comentario_padre_id bigint references public.comentarios_publicacion(comentario_id) on delete cascade,
  contenido varchar(500) not null check (char_length(trim(contenido)) between 1 and 500),
  creado_en timestamptz not null default now(),
  editado_en timestamptz
);

create table if not exists public.reacciones_publicacion (
  publicacion_id bigint not null references public.publicaciones(publicacion_id) on delete cascade,
  empleado_id uuid not null references public.empleados(empleado_id) on delete cascade,
  tipo varchar(20) not null check (tipo in ('ME_GUSTA','CELEBRAR','APOYAR','INTERESANTE')),
  creado_en timestamptz not null default now(),
  primary key (publicacion_id, empleado_id)
);

create table if not exists public.notificaciones (
  notificacion_id bigint generated always as identity primary key,
  destinatario_id uuid not null references public.empleados(empleado_id) on delete cascade,
  actor_id uuid references public.empleados(empleado_id) on delete cascade,
  tipo varchar(30) not null check (tipo in ('REACCION','COMENTARIO','RESPUESTA','MATCH','MENSAJE','COMUNICADO')),
  publicacion_id bigint references public.publicaciones(publicacion_id) on delete cascade,
  comentario_id bigint references public.comentarios_publicacion(comentario_id) on delete cascade,
  texto varchar(240) not null,
  leida boolean not null default false,
  creado_en timestamptz not null default now()
);

create index if not exists idx_comentarios_publicacion on public.comentarios_publicacion(publicacion_id, creado_en);
create index if not exists idx_notificaciones_destinatario on public.notificaciones(destinatario_id, leida, creado_en desc);
create index if not exists idx_publicaciones_fijadas on public.publicaciones(fijada desc, creado_en desc);

alter table public.comentarios_publicacion enable row level security;
alter table public.reacciones_publicacion enable row level security;
alter table public.notificaciones enable row level security;

grant select, insert, update, delete on public.comentarios_publicacion, public.reacciones_publicacion, public.notificaciones to nexo_read_write;
grant usage, select on all sequences in schema public to nexo_read_write;

drop policy if exists "api privada read write" on public.comentarios_publicacion;
create policy "api privada read write" on public.comentarios_publicacion for all to nexo_read_write using (true) with check (true);
drop policy if exists "api privada read write" on public.reacciones_publicacion;
create policy "api privada read write" on public.reacciones_publicacion for all to nexo_read_write using (true) with check (true);
drop policy if exists "api privada read write" on public.notificaciones;
create policy "api privada read write" on public.notificaciones for all to nexo_read_write using (true) with check (true);

commit;
