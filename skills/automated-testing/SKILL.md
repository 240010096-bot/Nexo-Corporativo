---
name: automated-testing
description: Crea y ejecuta pruebas de regresión para autenticación, roles, validaciones, API y reglas críticas de Nexo.
---

# Pruebas automatizadas

Prioriza comportamiento y límites de seguridad:

- token Bearer ausente o inválido;
- acceso administrativo permitido y denegado;
- rol desconocido reducido a mínimo privilegio;
- CORS permitido y rechazado;
- validaciones y reglas de negocio conectadas;
- respuestas sin información sensible.

Usa `node:test` para lógica del servidor mientras no exista otro framework. Las pruebas no deben depender de credenciales reales. Mantén las pruebas de integración con Supabase separadas y opt-in.

Ejecuta `npm test` y luego `npm run build`. Una prueba no debe limitarse a buscar texto en archivos; debe verificar resultados observables.
