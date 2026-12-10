begin;

alter table public.perfiles_matching
  add column if not exists foto_url text;

grant select, insert, update, delete on public.publicaciones_media to nexo_read_write;
grant delete on public.usuarios_auth to nexo_read_write;

drop policy if exists "api administra media" on public.publicaciones_media;
create policy "api administra media" on public.publicaciones_media
for all to nexo_read_write using (true) with check (true);

drop policy if exists "api elimina cuenta" on public.usuarios_auth;
create policy "api elimina cuenta" on public.usuarios_auth
for delete to nexo_read_write using (true);

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'nexo-media',
  'nexo-media',
  true,
  26214400,
  array['image/jpeg','image/png','image/webp','image/gif','video/mp4','video/webm','video/quicktime']
)
on conflict (id) do update set
  public = excluded.public,
  file_size_limit = excluded.file_size_limit,
  allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists "usuarios suben sus archivos nexo" on storage.objects;
create policy "usuarios suben sus archivos nexo" on storage.objects
for insert to authenticated
with check (
  bucket_id = 'nexo-media'
  and (storage.foldername(name))[1] = auth.uid()::text
);

drop policy if exists "usuarios consultan sus archivos nexo" on storage.objects;
create policy "usuarios consultan sus archivos nexo" on storage.objects
for select to authenticated
using (bucket_id = 'nexo-media' and (storage.foldername(name))[1] = auth.uid()::text);

drop policy if exists "usuarios actualizan sus archivos nexo" on storage.objects;
create policy "usuarios actualizan sus archivos nexo" on storage.objects
for update to authenticated
using (bucket_id = 'nexo-media' and (storage.foldername(name))[1] = auth.uid()::text)
with check (bucket_id = 'nexo-media' and (storage.foldername(name))[1] = auth.uid()::text);

drop policy if exists "usuarios eliminan sus archivos nexo" on storage.objects;
create policy "usuarios eliminan sus archivos nexo" on storage.objects
for delete to authenticated
using (bucket_id = 'nexo-media' and (storage.foldername(name))[1] = auth.uid()::text);

commit;
