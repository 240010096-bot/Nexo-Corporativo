---
name: deployment-hardening
description: Prepara Nexo para despliegue web seguro verificando configuración, secretos, CORS, TLS, errores, pruebas y documentación de operación.
---

# Endurecimiento de despliegue

Antes de publicar:

1. Ejecuta `npm run check`.
2. Confirma que `.env*` privados estén ignorados y no rastreados.
3. Usa secretos administrados por el proveedor y SSL para PostgreSQL.
4. Configura `ALLOWED_ORIGINS` con URLs exactas, sin comodín.
5. Registra URLs de producción y redirección en Supabase Auth.
6. Conserva errores públicos genéricos y logs sin secretos.
7. Verifica límites de conexiones y, si hay archivos, tamaño y MIME.
8. Comprueba `/api/health`, login, empleado, administrador y denegaciones.
9. Actualiza URL pública, instrucciones y cuentas de demostración en `README.md`.

No afirmes que el despliegue está completo sin una URL accesible y una prueba desde una sesión nueva.
