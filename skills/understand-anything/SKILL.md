---
name: understand-anything
description: Mapea dependencias y alcance antes de cambiar código, tablas, autenticación o permisos existentes de Nexo.
---

# Análisis previo al cambio

Antes de modificar:

1. Busca todas las referencias del símbolo, tabla, campo, rol o ruta.
2. Sigue el flujo desde la interfaz hasta API, Supabase, SQL y documentación.
3. Identifica restricciones, triggers, RLS, grants y scripts duplicados en `database/entrega/`.
4. Señala datos del prototipo que todavía no provienen de la base.
5. Conserva cambios ajenos y evita reemplazos globales sin revisar impacto.
6. Define qué prueba observable demostrará que el cambio funciona.

Si una modificación de esquema afecta instalaciones existentes, crea una migración además de actualizar el esquema inicial.
