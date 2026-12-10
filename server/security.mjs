const APP_ROLES = new Set(['EMPLEADO', 'LIDER', 'ADMIN_RRHH']);

export function extractBearerToken(authorization = '') {
  const match = /^Bearer\s+([^\s]+)$/i.exec(authorization.trim());
  return match?.[1] ?? null;
}

export function normalizeAppRole(role) {
  return APP_ROLES.has(role) ? role : 'EMPLEADO';
}

export function canAccessAdmin(role) {
  return normalizeAppRole(role) === 'ADMIN_RRHH';
}

export function parseAllowedOrigins(value = '') {
  return new Set(value.split(',').map((origin) => origin.trim()).filter(Boolean));
}

export function isAllowedOrigin(origin, allowedOrigins) {
  if (!origin) return true;
  return allowedOrigins.has(origin);
}

export function applySecurityHeaders(response) {
  response.setHeader('X-Content-Type-Options', 'nosniff');
  response.setHeader('X-Frame-Options', 'DENY');
  response.setHeader('Referrer-Policy', 'no-referrer');
  response.setHeader('Permissions-Policy', 'camera=(), microphone=(), geolocation=()');
  response.setHeader('Content-Security-Policy', "default-src 'self'; img-src 'self' https: data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self' https://*.supabase.co; frame-ancestors 'none'; base-uri 'self'; form-action 'self'");
}

export function isBlockedInternalPath(pathname = '') {
  const decoded = decodeURIComponent(pathname).toLowerCase();
  return decoded.split('/').some((part) => part.startsWith('.') || ['node_modules', 'server', 'database'].includes(part));
}
