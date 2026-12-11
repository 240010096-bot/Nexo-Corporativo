# Reglas de negocio

## Problema

Nexo Corporativo busca mejorar la integración y comunicación interna conectando empleados por intereses, habilitando conversaciones después de una aceptación mutua y ofreciendo un canal institucional.

## Estados válidos

- Cuenta: `PENDIENTE_ACTIVACION`, `ACTIVO`, `SUSPENDIDO`, `BLOQUEADO`.
- Interacción: `PENDIENTE`, `MATCH`, `RECHAZADO`.
- Rol: `EMPLEADO` o `ADMIN_RRHH`.
- Publicación: `ANUNCIO_EMPRESA`, `POST_EMPLEADO`, `COMUNICADO_OFICIAL`.
- Medio: `IMAGEN`, `VIDEO`, `DOCUMENTO`.

## Reglas

- **RN-01. Identidad única:** cada correo válido pertenece a una sola cuenta y cada UUID de Supabase Auth corresponde a un empleado.
- **RN-02. Contraseñas:** Supabase Auth administra las contraseñas; ningún secreto se almacena en tablas públicas ni en el frontend.
- **RN-03. Aprovisionamiento:** el usuario nuevo inicia como `EMPLEADO`, en `Sin asignar`, con perfil matching visible.
- **RN-04. Roles:** solo `ADMIN_RRHH` entra a `/admin`; un rol desconocido recibe privilegio de `EMPLEADO`.
- **RN-05. Propiedad:** un empleado modifica únicamente sus propios datos, salvo una operación administrativa autorizada.
- **RN-06. Interacción propia:** un empleado no puede reaccionar a su propio perfil.
- **RN-07. Duplicados:** solo existe una interacción por par ordenado emisor-receptor.
- **RN-08. Match:** el trigger `resolve_nexo_match` cambia a `MATCH` únicamente cuando existe un like recíproco y crea una sola sala individual.
- **RN-09. Chat:** el mensaje no puede estar vacío y las políticas RLS permiten leer o enviar únicamente a participantes de un match.
- **RN-10. Publicaciones:** el contenido contiene entre 1 y 280 caracteres.
- **RN-11. Comunicados:** el trigger `validate_nexo_publication` permite marcar contenido oficial únicamente a `ADMIN_RRHH`.
- **RN-12. Intereses:** un perfil no repite interés y la afinidad se encuentra entre 1 y 5.
- **RN-13. Visibilidad:** solo perfiles visibles, el propietario o un administrador pueden consultar matching.
- **RN-14. Publicaciones propias:** un empleado solo puede editar o eliminar publicaciones creadas por él; RR. HH. puede moderarlas.
- **RN-15. Reacción única:** cada empleado mantiene como máximo una reacción por publicación y puede cambiarla o retirarla.
- **RN-16. Comentarios:** los comentarios admiten una respuesta asociada y solo su autor o RR. HH. puede eliminarlos.
- **RN-17. Comunicados fijados:** únicamente `ADMIN_RRHH` puede crear y fijar contenido oficial.
- **RN-18. Notificaciones privadas:** cada empleado consulta y marca como leídas únicamente sus notificaciones.
- **RN-14. Auditoría:** las fallas de aprovisionamiento se registran sin contraseñas ni tokens.
- **RN-15. Mínimo privilegio:** la aplicación usa `nexo_app_user`, nunca `postgres`, `nexo_dba` o `nexo_auditor`.

## Trazabilidad

| Reglas | Implementación | Verificación |
|---|---|---|
| RN-01–03 | Restricciones y `handle_new_nexo_user()` | Registro y duplicado |
| RN-04 | `ProtectedRoute` y `security.mjs` | `npm test` |
| RN-05, RN-13 | RLS de empleado/perfil | Dos sesiones |
| RN-06–07 | Checks y `UNIQUE` | INSERT inválido |
| RN-08 | Trigger `resolve_nexo_match` | Likes recíprocos y sala única |
| RN-09 | Check de contenido y RLS de mensajes | Dos usuarios y tercero ajeno |
| RN-10 | Check de longitud | INSERT de 281 caracteres |
| RN-11 | Trigger `validate_nexo_publication` | Empleado rechazado/admin aceptado |
| RN-12 | PK compuesta y checks | Duplicado/fuera de rango |
| RN-14 | `nexo_auth_errors` | Consulta administrativa |
| RN-15 | Validación `PGUSER` | `/api/health` |

Las pruebas SQL reproducibles se encuentran en `database/07_business_rule_tests.sql`; las pruebas de seguridad del servidor se ejecutan con `npm test`.
