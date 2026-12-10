-- Pruebas para demostrar aislamiento de privilegios en DBeaver.
-- Conecta cada bloque con el usuario indicado y registra capturas.

-- 1) nexo_auditor: debe funcionar SELECT.
select count(*) as empleados_visibles from public.empleados;
-- Debe fallar por permisos:
-- insert into public.intereses (nombre, categoria) values ('Prueba auditor', 'Prueba');

-- 2) nexo_app_user: deben funcionar SELECT, INSERT, UPDATE y DELETE.
begin;
insert into public.intereses (nombre, categoria) values ('Prueba temporal', 'Prueba');
update public.intereses set categoria = 'Prueba modificada' where nombre = 'Prueba temporal';
delete from public.intereses where nombre = 'Prueba temporal';
rollback;
-- Debe fallar por permisos DDL:
-- create table public.prueba_no_autorizada (id int);

-- 3) nexo_dba: DML y DDL dentro del esquema public.
begin;
create table public.prueba_admin_temporal (id int primary key);
alter table public.prueba_admin_temporal add column descripcion text;
drop table public.prueba_admin_temporal;
rollback;

-- Debe mostrar nexo_full_admin como propietario de las tablas del proyecto.
select tablename, tableowner
from pg_tables
where schemaname = 'public'
order by tablename;

-- Matriz efectiva de privilegios sobre tablas del proyecto.
select grantee, privilege_type, count(*) as objetos
from information_schema.role_table_grants
where grantee in ('nexo_read_only','nexo_read_write','nexo_full_admin')
group by grantee, privilege_type
order by grantee, privilege_type;
