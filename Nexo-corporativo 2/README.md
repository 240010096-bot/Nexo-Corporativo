# Nexo Corporativo

Aplicación web social interna que conecta empleados por intereses, facilita publicaciones y comunicados y propone conexiones personales dentro de una empresa. Es un proyecto académico de Bases de Datos en la Nube construido sobre PostgreSQL y Supabase.

## Estado y alcance

- Funcional: registro, confirmación por correo, inicio y cierre de sesión, recuperación de contraseña, aprovisionamiento del perfil, consulta del rol y separación entre `/app` y `/admin`.
- Base de datos: esquema relacional, llaves foráneas, restricciones, RLS y roles PostgreSQL de lectura, lectura/escritura y administración.
- Dashboard administrativo conectado a datos reales: resumen, departamentos, histórico semanal, actividad reciente, matching y exportación CSV.
- El feed y descubrimiento del empleado conservan contenido demostrativo; no forman parte de los reportes evaluables hasta completar sus formularios de escritura.

## Tecnologías

React 18, TypeScript, Vite, Node.js, Supabase Auth, PostgreSQL, Row Level Security y DBeaver.

## Integrantes

Completar antes de entregar:

- Integrante 1 — carrera
- Integrante 2 — carrera
- Integrante 3 — carrera
- Integrante 4 — carrera
- Integrante 5 — carrera

## Enlaces de entrega

- Aplicación desplegada: **pendiente de agregar URL pública**
- Repositorio GitHub: **pendiente de agregar URL**

## Instalación local

Requisitos: Node.js 20 LTS o superior y acceso al proyecto de Supabase.

```bash
npm install
cp .env.example .env.local
npm run dev
```

Configura las variables públicas en `.env.local` y las credenciales PostgreSQL privadas en `.env.server.local`. Nunca uses el usuario `postgres`, `nexo_dba` ni una clave `service_role` en el navegador.

En Windows, si el comando conjunto presenta problemas, utiliza dos terminales:

```powershell
npm run dev:api
npm run dev:web
```

La interfaz queda disponible normalmente en `http://localhost:5174` y la API en `http://127.0.0.1:8787`.

## Variables de entorno

Consulta `.env.example`, que contiene únicamente nombres vacíos. Las variables `VITE_*` son públicas; `PGPASSWORD` es privada y solo puede existir en el servidor.

## Base de datos

Ejecuta los scripts con una conexión administrativa y en este orden:

1. `database/01_schema.sql`
2. `database/02_auth_and_rls.sql`
3. `database/03_roles_and_permissions.sql`
4. `database/04_role_tests.sql` para evidencias
5. `database/05_allow_any_email_domain.sql` solo si se migra una instalación anterior
6. `database/06_cloud_features_seed_and_rls.sql` para RLS social, matches, índices, reportes y semillas
7. `database/07_business_rule_tests.sql` para evidencias transaccionales

Asigna las contraseñas de los roles de forma privada. No las guardes en Git.

## Rutas y cuentas de prueba

- `/`: autenticación y registro.
- `/app`: experiencia del empleado o líder.
- `/admin`: panel exclusivo de `ADMIN_RRHH`.

Antes de entregar, crea cuentas de demostración en Supabase Auth y completa sin publicar contraseñas de infraestructura:

| Perfil | Correo | Contraseña de demostración |
|---|---|---|
| Empleado | Pendiente | Entregar por canal privado |
| Administrador RR. HH. | Pendiente | Entregar por canal privado |

## Verificación

```bash
npm test
npm run build
# o ambas:
npm run check
```

La evidencia manual de permisos PostgreSQL se obtiene con `database/04_role_tests.sql` desde las conexiones `nexo_auditor`, `nexo_app_user` y `nexo_dba`.

## Despliegue en Render

El repositorio incluye `render.yaml`. En Render selecciona **New Blueprint**, conecta GitHub y carga las variables indicadas en `.env.example`. Render ejecutará `npm ci && npm run build` y después `npm start`, sirviendo frontend y API desde el mismo dominio HTTPS. Configura `ALLOWED_ORIGINS` con esa URL y agrégala en Supabase Authentication → URL Configuration.

Después verifica que `/api/health` responda correctamente y que `/.env` y `/.git/config` devuelvan 404.

## Documentación viva

- `AGENTS.md`: arquitectura, esquema, rutas y componentes.
- `REGLAS_NEGOCIO.md`: reglas funcionales verificables.
- `SEGURIDAD_NUBE.md`: controles, riesgos y evidencias.
- `.agent/skills/`: procedimientos para mantener el proyecto con agentes de IA.

## Uso de agentes de IA

Antes de cambiar el esquema, backend o reglas, el agente debe leer `AGENTS.md` y `REGLAS_NEGOCIO.md`, aplicar las skills relevantes y actualizar la documentación afectada en el mismo cambio.
