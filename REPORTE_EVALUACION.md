# Reporte de evaluación técnica

## Identificación

- Proyecto: Nexo Corporativo
- Equipo: pendiente de completar nombres y matrículas
- Aplicación cloud: pendiente de URL HTTPS de Render
- Repositorio: pendiente de URL GitHub
- Stack: React, TypeScript, Node.js, Supabase Auth y PostgreSQL
- Modelo: SQL relacional en la nube

## Etapa 1: presentación y defensa

| Evidencia | Ubicación |
|---|---|
| Modelo y justificación SQL | `AGENTS.md` y panel Supabase |
| Regla elegida | `REGLAS_NEGOCIO.md` |
| Implementación SQL | `database/01_schema.sql` y `database/06_cloud_features_seed_and_rls.sql` |
| Implementación API | `server/api.mjs` |
| Reportes reales | `/admin` y `GET /api/reports/dashboard` |

## Etapa 2: repositorio

- Estructura obligatoria completa.
- Seis skills en `.agent/skills/`.
- Diagrama Mermaid sincronizado con once tablas.
- Variables privadas bloqueadas por `.gitignore`.
- `.env.example` sin valores.
- Pruebas ejecutables con `npm test`.

## Etapa 3: pruebas dinámicas

| Caso | Resultado esperado |
|---|---|
| Ruta privada sin token | 401 o redirección al login |
| Empleado consulta dashboard | 403 |
| Administrador consulta dashboard | 200 y datos PostgreSQL |
| `/.env` y `/.git/config` | 404 |
| Payload SQL en ruta inexistente | 404 sin error interno |
| Perfil ajeno mediante Supabase | Denegado por RLS |
| Publicación de 281 caracteres | Rechazada por check |
| Like al mismo usuario | Rechazado por check |
| Dos likes recíprocos | Estado MATCH y una sala |

## Reportes disponibles

1. Indicadores generales de empleados, publicaciones, conexiones y mensajes.
2. Distribución de empleados por departamento.
3. Histórico de publicaciones durante siete días.
4. Historial reciente con autor y fecha.
5. Estadística por estado de matching.
6. Exportación CSV del resumen y departamentos.

## Resultado previo a entrega

La evaluación final solo puede marcarse completa después de ejecutar el script 06 en Supabase, desplegar el repositorio en una URL HTTPS, crear las cuentas de prueba y completar la ficha separada de credenciales.
