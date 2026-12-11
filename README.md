# Nexo Corporativo

## Multimedia y perfil

La aplicación permite guardar una fotografía de perfil, publicar imágenes, GIF y videos, y eliminar permanentemente la cuenta. Antes de desplegar esta versión, ejecuta `database/09_profile_media_and_account.sql` en el SQL Editor de Supabase con la cuenta propietaria del proyecto.

La eliminación de cuentas requiere agregar `SUPABASE_SECRET_KEY` únicamente en las variables privadas de Render. Debe contener la llave `sb_secret_...` de Supabase. El nombre anterior `SUPABASE_SERVICE_ROLE_KEY` continúa admitido por compatibilidad. Nunca uses esas llaves con el prefijo `VITE_`, ni las publiques en GitHub.

Aplicación web social corporativa que permite publicar información, descubrir compañeros por intereses, generar conexiones por aceptación mutua, conversar mediante chat y distribuir comunicados oficiales. El proyecto utiliza una base de datos PostgreSQL relacional en Supabase y está desplegado como aplicación web en Render.

## Estado y alcance

La versión actual incluye:

- Registro, confirmación de correo, inicio de sesión, cierre de sesión y recuperación de contraseña mediante Supabase Auth.
- Aprovisionamiento automático del empleado, perfil de matching y rol inicial `EMPLEADO`.
- Feed corporativo y creación de publicaciones persistentes.
- Comentarios con respuestas, cuatro reacciones, edición y eliminación de publicaciones propias.
- Notificaciones persistentes para actividad social, mensajes, matches y comunicados.
- Comunicados oficiales fijados y perfil profesional con habilidades, ubicación, modalidad, ingreso y contacto.
- Perfil editable con biografía, visibilidad e intereses.
- Descubrimiento de empleados registrados y registro de interés o rechazo.
- Creación automática de un `MATCH` y una sala cuando dos empleados se aceptan.
- Listado de conexiones y chat privado entre participantes de un match.
- Panel `ADMIN_RRHH` con indicadores, históricos, distribución por departamentos y exportación CSV.
- Administración de roles de aplicación y creación de comunicados oficiales.
- Roles PostgreSQL independientes para solo lectura, lectura/escritura y administración del esquema.

## Tecnologías

| Capa | Tecnología |
|---|---|
| Frontend | React 18, TypeScript y Vite |
| Backend/API | Node.js y `pg` |
| Autenticación | Supabase Auth |
| Base de datos | PostgreSQL en Supabase |
| Seguridad | RLS, RBAC, consultas parametrizadas, TLS, HTTPS y CORS |
| Despliegue | Render |
| Administración de BD | Supabase SQL Editor y DBeaver |

## Integrantes


- Viviana Tirado Mejia - 240010096
- Naylea Lara Sánchez - 240010104
- Fany Yaitza Mondragon Prado - 240010107
- Mary Carmen Camacho Beltran - 240010065
- José Enrique Rivas Camacho - 240010091



## Enlaces de entrega

- Aplicación en producción: https://nexo-corporativo-kalp.onrender.com
- Repositorio GitHub: https://github.com/240010096-bot/Nexo-Corporativo
- Diagnóstico de la API: https://nexo-corporativo-kalp.onrender.com/api/health

El plan gratuito de Render puede presentar un arranque en frío de aproximadamente 30 a 60 segundos después de un periodo sin actividad.

## Instalación local

Requisitos: Node.js 20 LTS o superior, proyecto de Supabase configurado y scripts SQL aplicados.

```bash
npm install
cp .env.example .env.local
npm run dev
```

En Windows pueden utilizarse dos terminales:

```powershell
npm run dev:api
npm run dev:web
```

La interfaz se sirve normalmente en `http://localhost:5174` y la API en `http://127.0.0.1:8787`.

## Variables de entorno

`.env.example` contiene exclusivamente los nombres de las variables. Los valores reales se configuran en archivos locales ignorados por Git o en Render.

```env
VITE_SUPABASE_URL=
VITE_SUPABASE_ANON_KEY=
SUPABASE_URL=
SUPABASE_PUBLISHABLE_KEY=
SUPABASE_SECRET_KEY=
SUPABASE_SERVICE_ROLE_KEY=
PGHOST=
PGPORT=
PGDATABASE=
PGUSER=
PGPASSWORD=
PGSSLMODE=
API_HOST=
API_PORT=
ALLOWED_ORIGINS=
```

Las variables `VITE_*` son públicas. `PGPASSWORD` y las credenciales PostgreSQL solo pueden existir en el servidor. La API debe conectarse como `nexo_app_user`; con el Session Pooler el valor tiene el formato `nexo_app_user.<project-ref>`.

## Preparación de la base de datos

Para una instalación nueva, ejecutar con una conexión administrativa:

1. `database/01_schema.sql`: enums, tablas, llaves y restricciones.
2. `database/02_auth_and_rls.sql`: integración con Supabase Auth, aprovisionamiento y RLS base.
3. `database/03_roles_and_permissions.sql`: roles PostgreSQL y principio de mínimo privilegio.
4. `database/06_cloud_features_seed_and_rls.sql`: triggers de match y comunicados, índices, políticas sociales y datos semilla.
5. `database/08_functional_api_policies.sql`: políticas para los módulos funcionales consumidos por la API privada.

Scripts auxiliares:

- `database/04_role_tests.sql`: evidencia de aislamiento de privilegios.
- `database/05_allow_any_email_domain.sql`: migración opcional para instalaciones antiguas.
- `database/07_business_rule_tests.sql`: pruebas transaccionales de reglas de negocio.
- `database/09_profile_media_and_account.sql`: fotografías, archivos multimedia y eliminación de cuentas.
- `database/10_remove_leader_role.sql`: convierte líderes existentes en empleados y deja únicamente los roles funcionales `EMPLEADO` y `ADMIN_RRHH`.
- `database/11_social_interactions_and_profile.sql`: comentarios, reacciones, notificaciones, comunicados fijados y perfil profesional ampliado.

Las contraseñas de `nexo_auditor`, `nexo_app_user` y `nexo_dba` se asignan de manera privada y nunca se guardan en GitHub.

## Rutas de la aplicación

- `/`: registro, login y recuperación de contraseña.
- `/app`: feed, perfil, intereses, descubrimiento, conexiones y chat para `EMPLEADO`.
- `/admin`: reportes, empleados, roles y comunicados para `ADMIN_RRHH`.

El inventario completo de endpoints y su autorización está documentado en `AGENTS.md`.

## Cuentas de prueba

Crear y confirmar tres cuentas antes de la evaluación. Sus contraseñas deben entregarse en una ficha privada, no en el repositorio.

| Perfil | Correo | Permisos esperados |
|---|---|---|
| `EMPLEADO` | Pendiente | Feed, perfil, matching, conexiones y chat |
| `ADMIN_RRHH` | Pendiente | `/admin`, reportes, roles y comunicados |

## Verificación

```bash
npm test
npm run build
npm run check
```

También deben comprobarse:

- `/api/health` responde con `databaseRole: nexo_app_user`.
- `/.env` y `/.git/config` responden `403` o `404`.
- Un empleado no puede acceder a endpoints administrativos.
- Solo participantes de un match pueden consultar y enviar mensajes.
- `database/04_role_tests.sql` demuestra las diferencias entre los tres perfiles PostgreSQL.

## Despliegue en Render

`render.yaml` configura la construcción con `npm ci && npm run build`, el inicio con `npm start` y el diagnóstico en `/api/health`. Las variables reales se cargan en **Render → Environment**. `ALLOWED_ORIGINS` debe coincidir exactamente con la URL HTTPS y la misma dirección debe configurarse en **Supabase Authentication → URL Configuration**.

## Documentación viva

- `AGENTS.md`: arquitectura, rutas, roles y modelo de datos.
- `REGLAS_NEGOCIO.md`: reglas numeradas y trazabilidad.
- `SEGURIDAD_NUBE.md`: controles y evidencias de seguridad.
- `REPORTE_EVALUACION.md`: matriz de preparación para la evaluación.
- `.agent/skills/`: seis procedimientos requeridos para agentes de codificación IA.

Todo cambio de esquema, endpoint, rol o regla debe actualizar el código, las pruebas y estos documentos en el mismo cambio.
