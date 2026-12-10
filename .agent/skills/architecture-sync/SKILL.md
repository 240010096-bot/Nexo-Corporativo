---
name: architecture-sync
description: Mantiene sincronizados arquitectura, rutas, esquema, roles y reglas documentadas de Nexo después de cambios técnicos.
---

# Documentación viva

Lee primero `AGENTS.md` y `REGLAS_NEGOCIO.md`.

Cuando cambie una tabla, enum, función, política, endpoint, ruta o rol:

- actualiza su descripción y relaciones en `AGENTS.md`;
- actualiza la regla y su estado en `REGLAS_NEGOCIO.md`;
- actualiza controles o riesgos en `SEGURIDAD_NUBE.md`;
- corrige comandos, variables o alcance en `README.md`;
- añade o modifica pruebas que demuestren el nuevo comportamiento.

Describe únicamente comportamiento comprobado. Separa claramente funciones conectadas a Supabase de prototipos visuales.
