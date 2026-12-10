---
name: database-design
description: Diseña o modifica el esquema PostgreSQL de Nexo conservando integridad, relaciones, índices, migraciones, RLS y trazabilidad documental.
---

# Diseño PostgreSQL

Antes de editar SQL, lee el diagrama de `AGENTS.md` y las reglas de `REGLAS_NEGOCIO.md`.

1. Identifica tablas, funciones, políticas y código dependiente.
2. Define tipos exactos, PK, FK, nulabilidad, unicidad y checks.
3. Añade índices para FK y filtros frecuentes cuando exista una consulta real que los necesite.
4. Usa una migración idempotente; no destruyas datos existentes sin autorización.
5. Define RLS y privilegios para toda tabla expuesta a Supabase.
6. Prueba casos válidos, duplicados, límites y accesos denegados.
7. Actualiza el Mermaid de `AGENTS.md` y la trazabilidad de reglas.

PostgreSQL/Supabase no concede SUPERUSER real al cliente. Mantén la administración total acotada al esquema del proyecto.
