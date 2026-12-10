-- Ejecutar con la conexión nexo_auditor.
select current_user;
select count(*) as empleados_visibles from public.empleados;

-- Debe devolver permission denied.
insert into public.intereses (nombre, categoria)
values ('Prueba auditor', 'Prueba');

-- Ejecutar con la conexión nexo_app_user.
select current_user;

begin;
insert into public.intereses (nombre, categoria)
values ('Prueba temporal', 'Prueba');

update public.intereses
set categoria = 'Prueba modificada'
where nombre = 'Prueba temporal';

delete from public.intereses
where nombre = 'Prueba temporal';
rollback;

-- Debe devolver permission denied.
create table public.prueba_no_autorizada (id int);

-- Ejecutar con la conexión nexo_dba.
select current_user;

begin;
create table public.prueba_admin_temporal (id int primary key);
alter table public.prueba_admin_temporal add column descripcion text;
drop table public.prueba_admin_temporal;
rollback;

-- Ejecutar con la conexión postgres.
select tablename, tableowner
from pg_tables
where schemaname = 'public'
order by tablename;

select grantee, privilege_type, count(*) as objetos
from information_schema.role_table_grants
where grantee in ('nexo_read_only', 'nexo_read_write', 'nexo_full_admin')
group by grantee, privilege_type
order by grantee, privilege_type;
