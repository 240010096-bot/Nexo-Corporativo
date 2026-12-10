---
name: security-best-practices
description: Audita cambios de seguridad en Nexo relacionados con autenticación, secretos, consultas PostgreSQL, RLS, CORS y autorización por rol.
---

# Seguridad de Nexo

Lee `AGENTS.md`, `REGLAS_NEGOCIO.md` y `SEGURIDAD_NUBE.md` antes de modificar autenticación, API o permisos.

- Considera no confiable toda entrada del navegador.
- Mantén contraseñas PostgreSQL fuera de `src/` y de variables `VITE_*`.
- Usa consultas parametrizadas y valida el token de Supabase en el servidor.
- Aplica autorización en servidor o RLS; una condición visual no es seguridad.
- Comprueba propiedad de registros para evitar IDOR.
- Usa mínimo privilegio: la API solo puede conectarse como `nexo_app_user`.
- No muestres trazas, tokens, contraseñas ni cadenas de conexión en respuestas o logs.
- Si cambia un control, actualiza `SEGURIDAD_NUBE.md` y añade una prueba reproducible.

No declares seguro un módulo social con datos reales hasta que sus tablas tengan RLS y pruebas entre dos usuarios.
