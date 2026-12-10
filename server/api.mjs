import http from 'node:http';
import { existsSync, readFile } from 'node:fs';
import { extname, resolve, sep } from 'node:path';
import pg from 'pg';
import { loadServerEnv } from './env.mjs';
import { applySecurityHeaders, canAccessAdmin, extractBearerToken, isAllowedOrigin, isBlockedInternalPath, parseAllowedOrigins } from './security.mjs';

loadServerEnv();

const { Pool } = pg;
const port = Number(process.env.PORT || process.env.API_PORT || 8787);
const host = process.env.API_HOST || '127.0.0.1';
const allowedOrigins = parseAllowedOrigins(process.env.ALLOWED_ORIGINS || 'http://localhost:5174,http://127.0.0.1:5174');
const distRoot = resolve(process.cwd(), 'dist');
const required = ['SUPABASE_URL', 'SUPABASE_PUBLISHABLE_KEY', 'PGHOST', 'PGDATABASE', 'PGUSER', 'PGPASSWORD'];
const missing = required.filter((key) => !process.env[key]);
const configured = missing.length === 0;

const databaseLoginRole = process.env.PGUSER?.split('.', 1)[0];

if (databaseLoginRole && databaseLoginRole !== 'nexo_app_user') {
  throw new Error(
    'PGUSER debe identificar a nexo_app_user para cumplir el perfil Read-Write.',
  );
}

const pool = configured ? new Pool({
  host: process.env.PGHOST,
  port: Number(process.env.PGPORT || 6543),
  database: process.env.PGDATABASE,
  user: process.env.PGUSER,
  password: process.env.PGPASSWORD,
  ssl: process.env.PGSSLMODE === 'disable' ? false : { rejectUnauthorized: false },
  max: 5,
  idleTimeoutMillis: 10_000,
}) : null;

function json(response, status, body) {
  response.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  response.end(JSON.stringify(body));
}

function serveFile(response, path) {
  const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.webp': 'image/webp', '.ico': 'image/x-icon' };
  readFile(path, (error, data) => {
    if (error) return json(response, 404, { error: 'Recurso no encontrado.' });
    response.writeHead(200, { 'Content-Type': types[extname(path)] || 'application/octet-stream', 'Cache-Control': extname(path) === '.html' ? 'no-store' : 'public, max-age=31536000, immutable' });
    response.end(data);
  });
}

function serveFrontend(request, response, pathname) {
  if (request.method !== 'GET' && request.method !== 'HEAD') return false;
  if (!existsSync(distRoot)) return false;
  if (isBlockedInternalPath(pathname)) {
    json(response, 404, { error: 'Ruta no encontrada.' });
    return true;
  }
  const requested = pathname.startsWith('/assets/') ? resolve(distRoot, `.${pathname}`) : resolve(distRoot, 'index.html');
  if (!requested.startsWith(`${distRoot}${sep}`)) {
    json(response, 404, { error: 'Ruta no encontrada.' });
    return true;
  }
  serveFile(response, requested);
  return true;
}

async function authenticatedUser(request) {
  const token = extractBearerToken(request.headers.authorization || '');
  if (!token) return null;
  const result = await fetch(`${process.env.SUPABASE_URL}/auth/v1/user`, {
    headers: {
      apikey: process.env.SUPABASE_PUBLISHABLE_KEY,
      authorization: `Bearer ${token}`,
    },
  });
  if (!result.ok) return null;
  return result.json();
}

async function authenticatedProfile(request) {
  const user = await authenticatedUser(request);
  if (!user?.id) return null;
  const result = await pool.query(
    `select empleado_id, nombre, apellido, puesto, rol, departamento_id
       from public.empleados where empleado_id = $1 limit 1`,
    [user.id],
  );
  return result.rows[0] || null;
}

const server = http.createServer(async (request, response) => {
  try {
    applySecurityHeaders(response);
    const requestUrl = new URL(request.url || '/', `http://${request.headers.host || 'localhost'}`);
    const pathname = requestUrl.pathname;
    const origin = request.headers.origin;
    if (!isAllowedOrigin(origin, allowedOrigins)) {
      return json(response, 403, { error: 'Origen no autorizado.' });
    }
    if (origin) {
      response.setHeader('Access-Control-Allow-Origin', origin);
      response.setHeader('Vary', 'Origin');
      response.setHeader('Access-Control-Allow-Headers', 'Authorization, Content-Type');
      response.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
    }
    if (request.method === 'OPTIONS') {
      response.writeHead(204);
      return response.end();
    }

    if (request.method === 'GET' && pathname === '/api/health') {
      if (!pool) return json(response, 503, { ok: false, error: `Faltan variables: ${missing.join(', ')}` });
      const result = await pool.query('select current_user as database_user');
      return json(response, 200, { ok: true, databaseRole: result.rows[0].database_user });
    }

    if (request.method === 'GET' && pathname === '/api/profile') {
      if (!pool) return json(response, 503, { error: 'El backend Read-Write todavía no tiene credenciales privadas.' });
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      return json(response, 200, profile);
    }

    if (request.method === 'GET' && pathname === '/api/reports/dashboard') {
      if (!pool) return json(response, 503, { error: 'La base de datos no está configurada.' });
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o vencida.' });
      if (!canAccessAdmin(profile.rol)) return json(response, 403, { error: 'El rol actual no puede consultar reportes corporativos.' });

      const [summary, departments, weekly, recent, matching] = await Promise.all([
        pool.query(`select
          (select count(*)::int from public.empleados) as empleados,
          (select count(*)::int from public.publicaciones) as publicaciones,
          (select count(*)::int from public.interacciones_matching where estado = 'MATCH') as conexiones,
          (select count(*)::int from public.mensajes) as mensajes`),
        pool.query(`select d.nombre, count(e.empleado_id)::int as empleados
          from public.departamentos d left join public.empleados e using (departamento_id)
          group by d.departamento_id, d.nombre order by empleados desc, d.nombre limit 8`),
        pool.query(`select to_char(dia, 'YYYY-MM-DD') as dia, count(p.publicacion_id)::int as publicaciones
          from generate_series(current_date - interval '6 days', current_date, interval '1 day') dia
          left join public.publicaciones p on p.creado_en::date = dia::date
          group by dia order by dia`),
        pool.query(`select p.publicacion_id, p.tipo_publicacion, left(p.contenido, 90) as contenido,
          p.creado_en, concat(e.nombre, ' ', e.apellido) as autor
          from public.publicaciones p join public.empleados e on e.empleado_id = p.autor_id
          order by p.creado_en desc limit 8`),
        pool.query(`select estado::text, count(*)::int as total
          from public.interacciones_matching group by estado order by estado`),
      ]);
      return json(response, 200, {
        summary: summary.rows[0],
        departments: departments.rows,
        weekly: weekly.rows,
        recent: recent.rows,
        matching: matching.rows,
        generatedAt: new Date().toISOString(),
      });
    }

    if (pathname.startsWith('/api/')) return json(response, 404, { error: 'Ruta API no encontrada.' });
    if (serveFrontend(request, response, pathname)) return;
    return json(response, 404, { error: 'Ruta no encontrada.' });
  } catch (error) {
    console.error(error);
    return json(response, 500, { error: 'No fue posible consultar la base de datos.' });
  }
});

server.listen(port, host, () => {
  const status = configured ? `con el rol ${process.env.PGUSER}` : `pendiente de configurar (${missing.join(', ')})`;
  console.log(`API privada Nexo activa en http://${host}:${port}; ${status}`);
});
