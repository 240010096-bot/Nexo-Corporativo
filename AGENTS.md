# Arquitectura técnica de Nexo Corporativo

Documento vivo para integrantes y agentes que modifiquen el repositorio. Debe leerse junto con `REGLAS_NEGOCIO.md` y `SEGURIDAD_NUBE.md` antes de cambiar autenticación, base de datos, API, roles o despliegue.

## Stack

| Capa | Tecnología | Responsabilidad |
|---|---|---|
| Frontend | React 18, TypeScript, Vite | Login, experiencia social y panel RR. HH. |
| Autenticación | Supabase Auth | Cuentas, sesiones, confirmación y recuperación |
| API privada | Node.js `http`, `pg` | Validación de JWT, reglas del servidor y consultas parametrizadas |
| Datos | PostgreSQL en Supabase | Modelo relacional, restricciones, triggers, RLS y reportes |
| Seguridad | RBAC, RLS, TLS, HTTPS, CORS | Mínimo privilegio y aislamiento de recursos |
| Hosting | Render | Construcción y ejecución del frontend y API bajo un dominio |

## Componentes principales

| Archivo | Función |
|---|---|
| `src/app/social/LoginScreen.tsx` | Registro, login y recuperación de contraseña |
| `src/app/auth/AuthContext.tsx` | Sesión, perfil autenticado y cierre de sesión |
| `src/app/auth/ProtectedRoute.tsx` | Protección de `/app` y `/admin` por sesión y rol |
| `src/app/social/EmployeeScreen.tsx` | Feed social, comentarios, reacciones, notificaciones, perfil, matching, conexiones y chat |
| `src/app/social/AdminScreen.tsx` | Dashboard, empleados, roles, comunicados y CSV |
| `server/api.mjs` | API autenticada y acceso PostgreSQL Read-Write |
| `server/security.mjs` | Bearer token, RBAC, CORS, cabeceras y bloqueo de rutas internas |
| `database/*.sql` | Esquema, seguridad, roles, semillas y pruebas |

## Flujo de autenticación

1. El navegador autentica con Supabase Auth mediante la clave pública.
2. `handle_new_nexo_user()` crea `usuarios_auth`, `empleados` y `perfiles_matching`.
3. La cuenta inicia con el rol `EMPLEADO` y departamento `Sin asignar`.
4. El frontend envía el access token como `Bearer` a `GET /api/profile`.
5. La API consulta `/auth/v1/user` de Supabase para validar el token.
6. La API recupera exclusivamente el perfil asociado al UUID autenticado.
7. `ADMIN_RRHH` se dirige a `/admin`; `EMPLEADO` se dirige a `/app`.

## Flujo social

1. El empleado completa biografía, visibilidad e intereses.
2. `GET /api/discover` devuelve perfiles visibles no evaluados por el usuario.
3. `POST /api/matches` registra interés o rechazo usando el UUID autenticado como emisor.
4. `resolve_nexo_match()` detecta likes recíprocos, cambia ambas interacciones a `MATCH` y crea una sala única.
5. `GET /api/connections` devuelve exclusivamente matches del usuario.
6. Las rutas de mensajes verifican en el servidor que el usuario pertenezca a la sala antes de leer o escribir.

## Inventario de rutas

### Rutas web

| Ruta | Acceso | Resultado |
|---|---|---|
| `/` | Público | Registro, login y recuperación |
| `/app` | `EMPLEADO` | Feed, perfil, matching, conexiones y chat |
| `/admin` | `ADMIN_RRHH` | Dashboard y administración corporativa |

### API autenticada

| Método y ruta | Acceso | Operación |
|---|---|---|
| `GET /api/health` | Diagnóstico | Conectividad y rol PostgreSQL efectivo |
| `GET /api/profile` | Sesión | Perfil del UUID autenticado |
| `PATCH /api/profile` | Sesión | Biografía, visibilidad e intereses propios |
| `GET /api/feed` | Sesión | Publicaciones corporativas reales |
| `POST /api/posts` | Sesión | Publicación propia; oficial solo para RR. HH. |
| `PATCH/DELETE /api/posts/:id` | Propietario o admin | Editar o eliminar publicaciones |
| `GET/POST /api/posts/:id/comments` | Sesión | Consultar, comentar y responder |
| `DELETE /api/comments/:id` | Propietario o admin | Eliminar comentarios |
| `POST /api/reactions` | Sesión | Crear, cambiar o quitar una reacción |
| `GET/PATCH /api/notifications` | Sesión | Consultar y marcar notificaciones como leídas |
| `GET /api/discover` | Sesión | Perfiles visibles no evaluados |
| `POST /api/matches` | Sesión | Like o rechazo emitido por el usuario actual |
| `GET /api/connections` | Sesión | Matches confirmados y salas asociadas |
| `GET /api/messages?room=<id>` | Participante | Historial de una sala autorizada |
| `POST /api/messages` | Participante | Mensaje en una sala autorizada |
| `GET /api/interests` | Sesión | Catálogo y selección del perfil propio |
| `GET /api/reports/dashboard` | `ADMIN_RRHH` | Indicadores, históricos y datos para CSV |
| `GET /api/admin/employees` | `ADMIN_RRHH` | Usuarios, perfiles y roles |
| `GET /api/admin/comments` | `ADMIN_RRHH` | Moderación de comentarios |
| `PATCH /api/admin/employees` | `ADMIN_RRHH` | Cambio controlado de rol de aplicación |
| `DELETE /api/admin/posts/:id` | `ADMIN_RRHH` | Eliminación administrativa de publicación |

Todas las operaciones de escritura usan parámetros SQL. Los UUID de propiedad se obtienen del token validado, no de valores confiados al navegador.

## Roles

### Roles de aplicación

| Rol | Acceso |
|---|---|
| `EMPLEADO` | Feed, perfil, intereses, descubrimiento, conexiones y chat |
| `ADMIN_RRHH` | `/admin`, dashboard, administración de roles y comunicados oficiales |

### Roles PostgreSQL

| Perfil | Usuario de conexión | Privilegios |
|---|---|---|
| `nexo_read_only` | `nexo_auditor` | `SELECT` para auditoría y reportes |
| `nexo_read_write` | `nexo_app_user` | `SELECT`, `INSERT`, `UPDATE` y `DELETE` sin DDL |
| `nexo_full_admin` | `nexo_dba` | DML, DDL y propiedad de objetos de `public` |

La aplicación desplegada se conecta únicamente como `nexo_app_user`. Con Supavisor, `PGUSER` usa el formato `nexo_app_user.<project-ref>`, pero PostgreSQL reporta `current_user = nexo_app_user`.

Los roles de aplicación determinan acciones funcionales. Los roles PostgreSQL controlan acceso técnico a la base de datos y no sirven para iniciar sesión en la interfaz.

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
  PUBLICACIONES ||--o{ COMENTARIOS_PUBLICACION : recibe
  EMPLEADOS ||--o{ COMENTARIOS_PUBLICACION : escribe
  COMENTARIOS_PUBLICACION o|--o{ COMENTARIOS_PUBLICACION : responde
  PUBLICACIONES ||--o{ REACCIONES_PUBLICACION : recibe
  EMPLEADOS ||--o{ REACCIONES_PUBLICACION : realiza
  EMPLEADOS ||--o{ NOTIFICACIONES : recibe
  EMPLEADOS o|--o{ NOTIFICACIONES : origina
  PUBLICACIONES o|--o{ NOTIFICACIONES : referencia
  COMENTARIOS_PUBLICACION o|--o{ NOTIFICACIONES : referencia

  USUARIOS_AUTH {
    uuid usuario_id PK
    varchar email UK
    estado_cuenta_enum estado
    timestamptz ultimo_inicio_sesion
  }
  DEPARTAMENTOS {
    bigint departamento_id PK
    varchar nombre UK
    varchar codigo_area UK
    timestamptz creado_en
  }
  EMPLEADOS {
    uuid empleado_id PK,FK
    bigint departamento_id FK
    varchar nombre
    varchar apellido
    varchar puesto
    tipo_empleado_enum rol
  }
  PERFILES_MATCHING {
    bigint perfil_id PK
    uuid empleado_id FK,UK
    text biografia
    boolean visibilidad_matching
    text foto_url
    text_array habilidades
    varchar ubicacion
    varchar modalidad_trabajo
    date fecha_ingreso
    varchar contacto_corporativo
  }
  INTERESES {
    int interes_id PK
    varchar nombre UK
    varchar categoria
  }
  PERFIL_INTERESES {
    bigint perfil_id PK,FK
    int interes_id PK,FK
    int nivel_afinidad
  }
  INTERACCIONES_MATCHING {
    bigint interaccion_id PK
    uuid emisor_id FK
    uuid receptor_id FK
    boolean es_like
    estado_interaccion_enum estado
  }
  PUBLICACIONES {
    bigint publicacion_id PK
    uuid autor_id FK
    tipo_publicacion_enum tipo_publicacion
    text contenido
    boolean es_oficial
    boolean fijada
    timestamptz editado_en
  }
  PUBLICACIONES_MEDIA {
    bigint media_id PK
    bigint publicacion_id FK
    text url_archivo
    tipo_medio_enum tipo_medio
    int orden
  }
  COMENTARIOS_PUBLICACION {
    bigint comentario_id PK
    bigint publicacion_id FK
    uuid autor_id FK
    bigint comentario_padre_id FK
    varchar contenido
    timestamptz creado_en
  }
  REACCIONES_PUBLICACION {
    bigint publicacion_id PK,FK
    uuid empleado_id PK,FK
    varchar tipo
    timestamptz creado_en
  }
  NOTIFICACIONES {
    bigint notificacion_id PK
    uuid destinatario_id FK
    uuid actor_id FK
    varchar tipo
    bigint publicacion_id FK
    bigint comentario_id FK
    varchar texto
    boolean leida
  }
  SALAS_CHAT {
    bigint sala_id PK
    bigint interaccion_id FK,UK
    boolean es_grupo
    varchar nombre_grupo
  }
  MENSAJES {
    bigint mensaje_id PK
    bigint sala_id FK
    uuid emisor_id FK
    text contenido
    boolean leido
  }
  NEXO_AUTH_ERRORS {
    bigint error_id PK
    uuid usuario_id
    text email
    text detalle
    timestamptz creado_en
  }
```

`NEXO_AUTH_ERRORS` se mantiene sin llave foránea porque también debe registrar fallas ocurridas antes de que el usuario público pueda crearse. Los objetos de `storage` pertenecen al subsistema administrado por Supabase y no forman parte del modelo relacional `public` mostrado aquí.

## Scripts de base de datos

| Script | Responsabilidad |
|---|---|
| `01_schema.sql` | Modelo relacional y restricciones |
| `02_auth_and_rls.sql` | Supabase Auth, perfil automático y RLS base |
| `03_roles_and_permissions.sql` | Tres perfiles PostgreSQL y privilegios |
| `04_role_tests.sql` | Pruebas de aislamiento de privilegios |
| `05_allow_any_email_domain.sql` | Migración opcional de dominio de correo |
| `06_cloud_features_seed_and_rls.sql` | Match recíproco, comunicados, RLS social y semillas |
| `07_business_rule_tests.sql` | Pruebas SQL transaccionales |
| `08_functional_api_policies.sql` | Políticas del rol técnico para módulos funcionales |
| `09_profile_media_and_account.sql` | Fotografía, multimedia, Storage y eliminación de cuenta |
| `10_remove_leader_role.sql` | Normalización de roles a `EMPLEADO` y `ADMIN_RRHH` |
| `11_social_interactions_and_profile.sql` | Comentarios, respuestas, reacciones, notificaciones y perfil profesional |
| `12_department_management.sql` | Permisos para administrar departamentos desde RR. HH. |

## Reportes y flujos evaluables

1. Indicadores de empleados, publicaciones, matches y mensajes.
2. Distribución de empleados por departamento.
3. Histórico de publicaciones de siete días.
4. Actividad reciente con autor y fecha.
5. Estados de las interacciones de matching.
6. Exportación CSV.
7. Búsqueda dinámica del feed.
8. Administración de empleados y roles.

## Estado de implementación

La autenticación, feed, multimedia, comentarios, respuestas, reacciones, notificaciones, perfil profesional, intereses, descubrimiento, matching, conexiones, chat, dashboard, moderación, administración de roles, comunicados fijados y exportación están conectados con Supabase/PostgreSQL. No deben introducirse datos estáticos para reemplazar respuestas de la base de datos.

## Skills activas

La carpeta `.agent/skills/` contiene:

- `security-best-practices`
- `database-design`
- `architecture-sync`
- `understand-anything`
- `automated-testing`
- `deployment-hardening`

Todo cambio de tabla, enum, relación, ruta, rol o endpoint debe actualizar este archivo, las reglas afectadas y sus pruebas dentro del mismo cambio.
