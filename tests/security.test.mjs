import test from 'node:test';
import assert from 'node:assert/strict';
import {
  canAccessAdmin,
  extractBearerToken,
  isAllowedOrigin,
  isBlockedInternalPath,
  normalizeAppRole,
  parseAllowedOrigins,
} from '../server/security.mjs';

test('acepta únicamente un token Bearer bien formado', () => {
  assert.equal(extractBearerToken('Bearer token-seguro'), 'token-seguro');
  assert.equal(extractBearerToken('Basic token-seguro'), null);
  assert.equal(extractBearerToken('Bearer'), null);
});

test('solo ADMIN_RRHH puede acceder a funciones administrativas', () => {
  assert.equal(canAccessAdmin('ADMIN_RRHH'), true);
  assert.equal(canAccessAdmin('EMPLEADO'), false);
  assert.equal(canAccessAdmin('ROL_INEXISTENTE'), false);
});

test('un rol desconocido se reduce al privilegio mínimo', () => {
  assert.equal(normalizeAppRole('SUPER_ADMIN'), 'EMPLEADO');
  assert.equal(normalizeAppRole(undefined), 'EMPLEADO');
});

test('CORS permite solo los orígenes configurados', () => {
  const origins = parseAllowedOrigins('https://nexo.example, http://localhost:5174');
  assert.equal(isAllowedOrigin('https://nexo.example', origins), true);
  assert.equal(isAllowedOrigin('https://sitio-malicioso.example', origins), false);
  assert.equal(isAllowedOrigin(undefined, origins), true);
});

test('bloquea archivos internos y rutas ocultas del servidor web', () => {
  assert.equal(isBlockedInternalPath('/.env'), true);
  assert.equal(isBlockedInternalPath('/.git/config'), true);
  assert.equal(isBlockedInternalPath('/server/api.mjs'), true);
  assert.equal(isBlockedInternalPath('/app'), false);
  assert.equal(isBlockedInternalPath('/assets/index.js'), false);
});
