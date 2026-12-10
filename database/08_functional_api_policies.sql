-- Acceso de la API privada a los módulos funcionales.
-- La API valida el token de Supabase antes de ejecutar estas operaciones.

begin;

alter table public.usuarios_auth enable row level security;
alter table public.empleados enable row level security;
alter table public.departamentos enable row level security;
alter table public.perfiles_matching enable row level security;

drop policy if exists "api consulta usuarios" on public.usuarios_auth;
create policy "api consulta usuarios" on public.usuarios_auth
for select to nexo_read_write using (true);

drop policy if exists "api administra empleados" on public.empleados;
create policy "api administra empleados" on public.empleados
for all to nexo_read_write using (true) with check (true);

drop policy if exists "api consulta departamentos" on public.departamentos;
create policy "api consulta departamentos" on public.departamentos
for select to nexo_read_write using (true);

drop policy if exists "api administra matching" on public.perfiles_matching;
create policy "api administra matching" on public.perfiles_matching
for all to nexo_read_write using (true) with check (true);

grant select on public.usuarios_auth, public.departamentos to nexo_read_write;
grant select, update on public.empleados, public.perfiles_matching to nexo_read_write;
grant select, insert, update, delete on public.perfil_intereses, public.interacciones_matching,
  public.publicaciones, public.salas_chat, public.mensajes to nexo_read_write;
grant usage, select on all sequences in schema public to nexo_read_write;

commit;
