# Seguridad de la solución en la nube

## Alcance

Nexo Corporativo se ejecuta en Render y utiliza PostgreSQL y Supabase Auth en Supabase. El modelo de seguridad considera al navegador como un cliente no confiable: ninguna operación privada depende únicamente de validaciones visuales o valores enviados por el frontend.

- Aplicación: https://nexo-corporativo-kalp.onrender.com
- Base de datos: PostgreSQL administrado por Supabase.
- Autenticación: Supabase Auth.
- API privada: Node.js desplegado en Render.
- Conexión PostgreSQL: SSL obligatorio mediante el Session Pooler.

## Modelo de confianza

El navegador contiene exclusivamente la URL de Supabase y una clave publicable. Estas variables permiten utilizar Supabase Auth, pero no conceden privilegios administrativos sobre PostgreSQL.

Las credenciales `PGHOST`, `PGUSER` y `PGPASSWORD` existen únicamente como variables privadas del servidor en Render. La API valida el access token antes de consultar o modificar información.

El flujo protegido es:

1. Supabase Auth autentica al usuario y entrega un token temporal.
2. El navegador envía el token en `Authorization: Bearer <token>`.
3. La API valida el token contra Supabase.
4. La API recupera el perfil asociado al UUID autenticado.
5. El servidor verifica rol, propiedad o participación antes de ejecutar la consulta.
6. PostgreSQL aplica restricciones, triggers y políticas RLS como segunda capa.

## Gestión de secretos

Los valores reales se almacenan en **Render → Environment** o en archivos locales ignorados por Git.

Variables públicas del frontend:

```text
VITE_SUPABASE_URL
VITE_SUPABASE_ANON_KEY
```

Variables privadas del servidor:

```text
SUPABASE_URL
SUPABASE_PUBLISHABLE_KEY
PGHOST
PGPORT
PGDATABASE
PGUSER
PGPASSWORD
PGSSLMODE
ALLOWED_ORIGINS
```

`.env.example` incluye solamente los nombres. `.gitignore` bloquea `.env`, `.env.local`, `.env.server.local`, archivos de llaves, dependencias y compilados.

Nunca deben subirse a GitHub:

- Contraseñas PostgreSQL.
- Cadenas de conexión completas con contraseña.
- Claves `service_role`.
- Archivos `.env*`, excepto `.env.example`.
- Certificados o llaves privadas.
- Respaldos con información personal.

## Roles PostgreSQL y mínimo privilegio

| Perfil | Usuario | Privilegios esperados |
|---|---|---|
| Read-Only | `nexo_auditor` | `SELECT` |
| Read-Write | `nexo_app_user` | `SELECT`, `INSERT`, `UPDATE`, `DELETE` |
| Full Admin | `nexo_dba` | DML y DDL dentro de `public` |

La aplicación utiliza únicamente `nexo_app_user`. No utiliza `postgres`, `nexo_dba` ni `nexo_auditor` para atender solicitudes web.

Con el Session Pooler de Supabase, Render configura:

```text
PGUSER=nexo_app_user.<project-ref>
PGSSLMODE=require
```

El Pooler utiliza el sufijo para identificar el proyecto, pero PostgreSQL conserva `current_user = nexo_app_user`. `/api/health` permite comprobar el rol efectivo sin revelar la contraseña.

## Roles funcionales de la aplicación

| Rol | Acceso permitido |
|---|---|
| `EMPLEADO` | Feed, perfil, intereses, descubrimiento, conexiones y chat |
| `ADMIN_RRHH` | Dashboard, empleados, roles y comunicados oficiales |

Los roles funcionales no son usuarios PostgreSQL. La API consulta el rol del perfil después de validar el token y vuelve a comprobarlo en cada endpoint administrativo.

## Autenticación y contraseñas

- Supabase Auth almacena y protege las credenciales.
- La aplicación no guarda contraseñas en texto plano ni duplica hashes en tablas públicas.
- El registro crea un perfil mediante `handle_new_nexo_user()`.
- La confirmación de correo y recuperación utilizan las URLs autorizadas en Supabase.
- Los mensajes de login no revelan si una contraseña almacenada es correcta internamente.
- Las sesiones se validan en el servidor antes de consultar PostgreSQL.

## Protección contra inyección

Las consultas de `server/api.mjs` utilizan parámetros posicionales:

```sql
select ... where empleado_id = $1
```

Los valores del usuario no se concatenan dentro del SQL. Además, el servidor limita longitud, normaliza texto y valida identificadores y roles permitidos.

Un payload como:

```text
' OR '1'='1
```

se trata como texto y no modifica la estructura de la consulta.

## Autorización y protección contra IDOR

La API no confía en un `empleado_id` enviado por el navegador para establecer propiedad. El UUID del usuario se obtiene del token validado.

Controles principales:

- `PATCH /api/profile` modifica exclusivamente el perfil autenticado.
- `POST /api/posts` asigna automáticamente el autor autenticado.
- `PATCH/DELETE /api/posts/:id` comprueba propiedad o privilegio administrativo.
- Comentarios y reacciones asignan el UUID de la sesión; no aceptan un autor enviado por el navegador.
- Las notificaciones se filtran siempre por el destinatario autenticado.
- La moderación de comentarios y los comunicados fijados requieren `ADMIN_RRHH`.
- `POST /api/matches` asigna automáticamente el emisor autenticado y rechaza el perfil propio.
- `GET /api/connections` devuelve únicamente matches donde participa el usuario.
- Las rutas `/api/messages` verifican que el usuario pertenezca a la sala y que la interacción esté en `MATCH`.
- `/api/reports/dashboard` y `/api/admin/*` exigen `ADMIN_RRHH`.
- El cambio de roles impide que un administrador retire accidentalmente su propio acceso.
- Las políticas RLS y restricciones SQL actúan como defensa adicional.

## Reglas protegidas en PostgreSQL

- Correos y UUID únicos.
- Interacción única por par ordenado.
- Prohibición de likes al perfil propio.
- Estados limitados mediante enums.
- Match únicamente con likes recíprocos.
- Una sala por interacción canónica.
- Mensajes no vacíos.
- Publicaciones entre 1 y 280 caracteres.
- Comunicados oficiales exclusivos de `ADMIN_RRHH`.
- Intereses sin duplicados y afinidad entre 1 y 5.

Los scripts `06_cloud_features_seed_and_rls.sql` y `08_functional_api_policies.sql` contienen triggers y políticas utilizadas por los módulos sociales y la API privada.

## Seguridad HTTP y despliegue

Render proporciona HTTPS para el dominio público. La API agrega:

- `Content-Security-Policy`.
- `X-Content-Type-Options: nosniff`.
- `X-Frame-Options: DENY`.
- `Referrer-Policy: no-referrer`.
- `Permissions-Policy` restrictiva.
- `Cache-Control: no-store` en respuestas sensibles.
- CORS limitado al dominio configurado en `ALLOWED_ORIGINS`.
- Respuestas de error genéricas sin stack trace para el cliente.

El servidor solo publica los archivos construidos de `dist`. Las rutas internas, archivos ocultos y directorios sensibles se bloquean antes de servir contenido.

## Evidencias obligatorias

### Aplicación y API

1. `https://nexo-corporativo-kalp.onrender.com` carga mediante HTTPS.
2. `/api/health` responde correctamente y muestra `databaseRole: nexo_app_user`.
3. Una petición privada sin token recibe `401`.
4. Un empleado que intenta usar una ruta administrativa recibe `403`.
5. `ADMIN_RRHH` puede consultar reportes y administrar roles.

### Archivos internos

Estas direcciones deben devolver `403` o `404`, nunca `200`:

```text
https://nexo-corporativo-kalp.onrender.com/.env
https://nexo-corporativo-kalp.onrender.com/.git/config
```

### IDOR y reglas

1. Un usuario no puede modificar el perfil de otro cambiando un UUID.
2. Un usuario no puede consultar una sala ajena cambiando `room`.
3. Un empleado no puede crear un comunicado oficial.
4. Una publicación mayor de 280 caracteres es rechazada.
5. Un like al mismo usuario es rechazado.
6. Dos likes recíprocos crean un solo match y una sola sala.

### Roles PostgreSQL

Utilizar `database/04_role_tests.sql` para demostrar:

1. `nexo_auditor` ejecuta `SELECT`, pero no `INSERT`.
2. `nexo_app_user` ejecuta DML, pero no `CREATE TABLE`.
3. `nexo_dba` ejecuta DML y DDL dentro de `public`.

## Pruebas automatizadas

```bash
npm test
npm run build
npm run check
```

Las pruebas actuales validan tokens Bearer, autorización administrativa, reducción de privilegios para roles desconocidos, CORS y bloqueo de rutas internas.

## Riesgos y límites operativos

- El plan gratuito de Render puede presentar arranque en frío.
- Debe añadirse rate limiting antes de un uso productivo de gran escala.
- Los archivos multimedia requieren límites de tamaño, tipo y almacenamiento antes de habilitar cargas reales.
- El historial de Git debe revisarse con un detector de secretos antes de publicar el repositorio.
- Las contraseñas de las cuentas demostrativas deben entregarse en un documento privado, no en GitHub.

## Lista de verificación antes de entregar

- [ ] Confirmar que `.env.local` y `.env.server.local` no aparecen en GitHub.
- [ ] Confirmar que no hay contraseñas en el historial de commits.
- [ ] Verificar HTTPS y `/api/health`.
- [ ] Probar `/.env` y `/.git/config`.
- [ ] Probar sesión de `EMPLEADO` y `ADMIN_RRHH`.
- [ ] Demostrar rechazo de acceso administrativo para un empleado.
- [ ] Demostrar protección de una sala ajena.
- [ ] Ejecutar `npm run check`.
- [ ] Ejecutar las pruebas de roles PostgreSQL.
- [ ] Guardar capturas de las evidencias.
