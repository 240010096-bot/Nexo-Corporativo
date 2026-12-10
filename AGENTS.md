# Arquitectura técnica de Nexo Corporativo

Documento vivo para personas y agentes que modifican el repositorio. Leer junto con `REGLAS_NEGOCIO.md` antes de cambiar base de datos, autenticación, API o permisos.

## Stack

| Capa | Tecnología | Responsabilidad |
|---|---|---|
| Frontend | React 18, TypeScript, Vite | Login, interfaz de empleado y panel RR. HH. |
| Autenticación | Supabase Auth | Cuentas, sesiones, confirmación y recuperación |
| API privada | Node.js `http`, `pg` | Validar JWT con Supabase y consultar PostgreSQL como `nexo_app_user` |
| Datos | PostgreSQL en Supabase | Modelo relacional, restricciones y permisos |
| Seguridad | RLS, roles PostgreSQL, TLS, CORS | Mínimo privilegio y aislamiento de datos |

## Flujo de autenticación

1. El navegador autentica mediante Supabase Auth con la clave pública.
2. El trigger `handle_new_nexo_user` crea `usuarios_auth`, `empleados` y `perfiles_matching`.
3. El frontend envía el access token a `GET /api/profile`.
4. La API verifica el token en Supabase y consulta el perfil usando una consulta parametrizada.
5. `ADMIN_RRHH` entra a `/admin`; los demás roles entran a `/app`.

## Rutas

| Método/ruta | Acceso | Resultado |
|---|---|---|
| `GET /api/health` | Diagnóstico | Estado de la API y rol PostgreSQL efectivo |
| `GET /api/profile` | Bearer token válido | Perfil del UUID autenticado |
| `GET /api/reports/dashboard` | `ADMIN_RRHH` | Cinco conjuntos de datos reales para dashboard y exportación |
| `/` | Público | Login, registro y recuperación |
| `/app` | Sesión válida | Interfaz de empleado/líder |
| `/admin` | `ADMIN_RRHH` | Panel administrativo |

## Roles

| Rol de aplicación | Acceso actual |
|---|---|
| `EMPLEADO` | `/app` |
| `LIDER` | `/app`; reservado para ampliación |
| `ADMIN_RRHH` | `/admin` |

| Rol PostgreSQL | Usuario | Privilegios |
|---|---|---|
| `nexo_read_only` | `nexo_auditor` | `SELECT` |
| `nexo_read_write` | `nexo_app_user` | `SELECT`, `INSERT`, `UPDATE`, `DELETE` |
| `nexo_full_admin` | `nexo_dba` | DML y DDL en `public` |

Los roles de aplicación controlan funciones de la interfaz. Los roles PostgreSQL controlan acciones directas sobre la base de datos; no son cuentas para iniciar sesión en la app.

## Diagrama entidad-relación

```mermaid
erDiagram
  USUARIOS_AUTH ||--|| EMPLEADOS : identifica
  DEPARTAMENTOS ||--o{ EMPLEADOS : agrupa
  EMPLEADOS ||--|| PERFILES_MATCHING : configura
  PERFILES_MATCHING ||--o{ PERFIL_INTERESES : selecciona
  INTERESES ||--o{ PERFIL_INTERESES : clasifica
  EMPLEADOS ||--o{ INTERACCIONES_MATCHING : emite
  EMPLEADOS ||--o{ INTERACCIONES_MATCHING : recibe
  INTERACCIONES_MATCHING ||--o| SALAS_CHAT : genera
  SALAS_CHAT ||--o{ MENSAJES : contiene
  EMPLEADOS ||--o{ MENSAJES : envia
  EMPLEADOS ||--o{ PUBLICACIONES : crea
  PUBLICACIONES ||--o{ PUBLICACIONES_MEDIA : adjunta

  USUARIOS_AUTH { uuid usuario_id PK varchar email UK estado_cuenta_enum estado }
  DEPARTAMENTOS { bigint departamento_id PK varchar nombre UK varchar codigo_area UK }
  EMPLEADOS { uuid empleado_id PK,FK bigint departamento_id FK varchar nombre varchar apellido varchar puesto tipo_empleado_enum rol }
  PERFILES_MATCHING { bigint perfil_id PK uuid empleado_id FK,UK text biografia boolean visibilidad_matching int max_distancia_interes_km }
  INTERESES { int interes_id PK varchar nombre UK varchar categoria }
  PERFIL_INTERESES { bigint perfil_id PK,FK int interes_id PK,FK int nivel_afinidad }
  INTERACCIONES_MATCHING { bigint interaccion_id PK uuid emisor_id FK uuid receptor_id FK boolean es_like estado_interaccion_enum estado }
  PUBLICACIONES { bigint publicacion_id PK uuid autor_id FK tipo_publicacion_enum tipo_publicacion text contenido boolean es_oficial }
  PUBLICACIONES_MEDIA { bigint media_id PK bigint publicacion_id FK text url_archivo tipo_medio_enum tipo_medio }
  SALAS_CHAT { bigint sala_id PK bigint interaccion_id FK,UK boolean es_grupo }
  MENSAJES { bigint mensaje_id PK bigint sala_id FK uuid emisor_id FK text contenido boolean leido }
```

## Estado de implementación

Autenticación, aprovisionamiento, perfil, redirección por rol y dashboard administrativo están conectados a Supabase/PostgreSQL. El dashboard consulta resumen, departamentos, histórico de publicaciones, actividad reciente y estados de matching. Feed y descubrimiento del empleado todavía presentan contenido demostrativo y no se contabilizan como reportes funcionales.

## Skills activas

`security-best-practices`, `database-design`, `architecture-sync`, `understand-anything`, `automated-testing` y `deployment-hardening` se encuentran en `.agent/skills/`.

Todo cambio de tabla, enum, relación, ruta, rol o endpoint debe actualizar este archivo, las reglas afectadas y sus pruebas dentro del mismo cambio.
