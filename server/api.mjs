import http from 'node:http';
import { existsSync, readFile } from 'node:fs';
import { extname, resolve, sep } from 'node:path';
import pg from 'pg';
import { createClient } from '@supabase/supabase-js';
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
  throw new Error('PGUSER debe identificar a nexo_app_user para cumplir el perfil Read-Write.');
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
const supabaseSecretKey = process.env.SUPABASE_SECRET_KEY || process.env.SUPABASE_SERVICE_ROLE_KEY;
const supabaseAdmin = process.env.SUPABASE_URL && supabaseSecretKey
  ? createClient(process.env.SUPABASE_URL, supabaseSecretKey, {
      auth: { autoRefreshToken: false, persistSession: false },
    })
  : null;
const mediaPublicPrefix = process.env.SUPABASE_URL
  ? `${process.env.SUPABASE_URL.replace(/\/$/, '')}/storage/v1/object/public/nexo-media/`
  : '';

function json(response, status, body) {
  response.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  response.end(JSON.stringify(body));
}

async function readJson(request) {
  const chunks = [];
  let size = 0;
  for await (const chunk of request) {
    size += chunk.length;
    if (size > 64 * 1024) throw new Error('PAYLOAD_TOO_LARGE');
    chunks.push(chunk);
  }
  if (!chunks.length) return {};
  try { return JSON.parse(Buffer.concat(chunks).toString('utf8')); }
  catch { throw new Error('INVALID_JSON'); }
}

function cleanText(value, maxLength) {
  return typeof value === 'string' ? value.trim().slice(0, maxLength) : '';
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
    `select e.empleado_id, e.nombre, e.apellido, e.puesto, e.rol, e.departamento_id,
       pm.foto_url, pm.habilidades, pm.ubicacion, pm.modalidad_trabajo,
       pm.fecha_ingreso, pm.contacto_corporativo
       from public.empleados e
       left join public.perfiles_matching pm on pm.empleado_id=e.empleado_id
       where e.empleado_id = $1 limit 1`,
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
      response.setHeader('Access-Control-Allow-Methods', 'GET, POST, PATCH, DELETE, OPTIONS');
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

    if (request.method === 'GET' && pathname === '/api/feed') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      const result = await pool.query(`select p.publicacion_id, p.contenido, p.tipo_publicacion,
        p.es_oficial, p.fijada, p.creado_en, p.editado_en, e.empleado_id as autor_id,
        concat(e.nombre, ' ', e.apellido) as autor, e.puesto, e.rol, pm.foto_url,
        (select count(*)::int from public.comentarios_publicacion c where c.publicacion_id=p.publicacion_id) as comentarios_total,
        (select count(*)::int from public.reacciones_publicacion r where r.publicacion_id=p.publicacion_id) as reacciones_total,
        (select r.tipo from public.reacciones_publicacion r where r.publicacion_id=p.publicacion_id and r.empleado_id=$1) as mi_reaccion,
        coalesce((select json_agg(json_build_object('url',m.url_archivo,'type',m.tipo_medio) order by m.orden)
          from public.publicaciones_media m where m.publicacion_id=p.publicacion_id), '[]'::json) as media
        from public.publicaciones p join public.empleados e on e.empleado_id = p.autor_id
        left join public.perfiles_matching pm on pm.empleado_id=e.empleado_id
        order by p.fijada desc, p.creado_en desc limit 50`, [profile.empleado_id]);
      return json(response, 200, { posts: result.rows });
    }

    if (request.method === 'POST' && pathname === '/api/posts') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      const body = await readJson(request);
      const content = cleanText(body.content, 280);
      const official = body.official === true;
      const pinned = official && body.pinned === true;
      const media = Array.isArray(body.media) ? body.media.slice(0, 4).map((item) => ({
        url: cleanText(item?.url, 1000),
        type: item?.type === 'VIDEO' ? 'VIDEO' : 'IMAGEN',
      })) : [];
      if (!content) return json(response, 400, { error: 'Escribe un contenido para publicar.' });
      if (media.some((item) => !mediaPublicPrefix || !item.url.startsWith(`${mediaPublicPrefix}${profile.empleado_id}/`))) {
        return json(response, 400, { error: 'Uno de los archivos no pertenece a tu cuenta.' });
      }
      if (official && !canAccessAdmin(profile.rol)) return json(response, 403, { error: 'Solo RR. HH. puede publicar comunicados.' });
      const client = await pool.connect();
      try {
        await client.query('begin');
        await client.query(`select set_config('request.jwt.claim.sub', $1, true)`, [profile.empleado_id]);
        const result = await client.query(`insert into public.publicaciones
          (autor_id, tipo_publicacion, contenido, es_oficial, fijada)
          values ($1, $2, $3, $4, $5)
          returning publicacion_id, contenido, tipo_publicacion, es_oficial, fijada, creado_en`,
          [profile.empleado_id, official ? 'COMUNICADO_OFICIAL' : 'POST_EMPLEADO', content, official, pinned]);
        if (media.length) {
          await client.query(`insert into public.publicaciones_media(publicacion_id,url_archivo,tipo_medio,orden)
            select $1, x.url, x.type::public.tipo_medio_enum, x.ord
            from jsonb_to_recordset($2::jsonb) as x(url text,type text,ord int)`,
          [result.rows[0].publicacion_id, JSON.stringify(media.map((item, index) => ({ ...item, ord: index + 1 })))]);
        }
        if (official) {
          await client.query(`insert into public.notificaciones(destinatario_id,actor_id,tipo,publicacion_id,texto)
            select empleado_id,$1,'COMUNICADO',$2,'Recursos Humanos publicó un nuevo comunicado.'
            from public.empleados where empleado_id<>$1`, [profile.empleado_id, result.rows[0].publicacion_id]);
        }
        await client.query('commit');
        return json(response, 201, { post: result.rows[0] });
      } catch (error) { await client.query('rollback'); throw error; }
      finally { client.release(); }
    }

    const postRoute = /^\/api\/posts\/(\d+)$/.exec(pathname);
    if (postRoute && request.method === 'PATCH') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      const postId = Number(postRoute[1]);
      const body = await readJson(request);
      const content = cleanText(body.content, 280);
      if (!content) return json(response, 400, { error: 'La publicación no puede quedar vacía.' });
      const result = await pool.query(`update public.publicaciones set contenido=$3, editado_en=now(),
        fijada=case when $4 then coalesce($5,fijada) else fijada end
        where publicacion_id=$1 and (autor_id=$2 or $4)
        returning publicacion_id,contenido,editado_en,fijada`,
      [postId, profile.empleado_id, content, canAccessAdmin(profile.rol), typeof body.pinned === 'boolean' ? body.pinned : null]);
      if (!result.rowCount) return json(response, 403, { error: 'No puedes editar esta publicación.' });
      return json(response, 200, { post: result.rows[0] });
    }

    if (postRoute && request.method === 'DELETE') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      const postId = Number(postRoute[1]);
      const allowed = await pool.query('select autor_id from public.publicaciones where publicacion_id=$1', [postId]);
      if (!allowed.rowCount) return json(response, 404, { error: 'Publicación no encontrada.' });
      if (allowed.rows[0].autor_id !== profile.empleado_id && !canAccessAdmin(profile.rol)) return json(response, 403, { error: 'No puedes eliminar esta publicación.' });
      const files = await pool.query('select url_archivo from public.publicaciones_media where publicacion_id=$1', [postId]);
      await pool.query('delete from public.publicaciones where publicacion_id=$1', [postId]);
      if (supabaseAdmin && files.rowCount) {
        const paths = files.rows.map(({ url_archivo }) => String(url_archivo).split('/nexo-media/')[1]).filter(Boolean).map(decodeURIComponent);
        if (paths.length) await supabaseAdmin.storage.from('nexo-media').remove(paths);
      }
      return json(response, 200, { ok: true });
    }

    const commentsRoute = /^\/api\/posts\/(\d+)\/comments$/.exec(pathname);
    if (commentsRoute && request.method === 'GET') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      const result = await pool.query(`select c.comentario_id,c.publicacion_id,c.comentario_padre_id,c.contenido,
        c.creado_en,c.editado_en,c.autor_id,concat(e.nombre,' ',e.apellido) as autor,pm.foto_url
        from public.comentarios_publicacion c join public.empleados e on e.empleado_id=c.autor_id
        left join public.perfiles_matching pm on pm.empleado_id=e.empleado_id
        where c.publicacion_id=$1 order by c.creado_en asc limit 200`, [Number(commentsRoute[1])]);
      return json(response, 200, { comments: result.rows });
    }

    if (commentsRoute && request.method === 'POST') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      const postId = Number(commentsRoute[1]);
      const body = await readJson(request);
      const content = cleanText(body.content, 500);
      const parentId = body.parentId != null && Number.isInteger(Number(body.parentId)) ? Number(body.parentId) : null;
      if (!content) return json(response, 400, { error: 'Escribe un comentario.' });
      const target = parentId
        ? await pool.query(`select c.autor_id,p.autor_id as post_author from public.comentarios_publicacion c
            join public.publicaciones p on p.publicacion_id=c.publicacion_id where c.comentario_id=$1 and c.publicacion_id=$2`, [parentId, postId])
        : await pool.query('select autor_id,autor_id as post_author from public.publicaciones where publicacion_id=$1', [postId]);
      if (!target.rowCount) return json(response, 404, { error: 'Publicación o comentario no encontrado.' });
      const result = await pool.query(`insert into public.comentarios_publicacion(publicacion_id,autor_id,comentario_padre_id,contenido)
        values($1,$2,$3,$4) returning comentario_id,publicacion_id,comentario_padre_id,contenido,creado_en,autor_id`,
      [postId, profile.empleado_id, parentId, content]);
      const recipient = parentId ? target.rows[0].autor_id : target.rows[0].post_author;
      if (recipient !== profile.empleado_id) await pool.query(`insert into public.notificaciones
        (destinatario_id,actor_id,tipo,publicacion_id,comentario_id,texto) values($1,$2,$3,$4,$5,$6)`,
      [recipient, profile.empleado_id, parentId ? 'RESPUESTA' : 'COMENTARIO', postId, result.rows[0].comentario_id,
        parentId ? `${profile.nombre} respondió tu comentario.` : `${profile.nombre} comentó tu publicación.`]);
      return json(response, 201, { comment: result.rows[0] });
    }

    const commentRoute = /^\/api\/comments\/(\d+)$/.exec(pathname);
    if (commentRoute && request.method === 'DELETE') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      const result = await pool.query(`delete from public.comentarios_publicacion where comentario_id=$1
        and (autor_id=$2 or $3) returning comentario_id`, [Number(commentRoute[1]), profile.empleado_id, canAccessAdmin(profile.rol)]);
      if (!result.rowCount) return json(response, 403, { error: 'No puedes eliminar este comentario.' });
      return json(response, 200, { ok: true });
    }

    if (request.method === 'POST' && pathname === '/api/reactions') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      const body = await readJson(request);
      const postId = Number(body.postId);
      const type = cleanText(body.type, 20);
      if (!Number.isInteger(postId)) return json(response, 400, { error: 'Publicación inválida.' });
      if (!type) {
        await pool.query('delete from public.reacciones_publicacion where publicacion_id=$1 and empleado_id=$2', [postId, profile.empleado_id]);
      } else {
        if (!['ME_GUSTA','CELEBRAR','APOYAR','INTERESANTE'].includes(type)) return json(response, 400, { error: 'Reacción inválida.' });
        const post = await pool.query('select autor_id from public.publicaciones where publicacion_id=$1', [postId]);
        if (!post.rowCount) return json(response, 404, { error: 'Publicación no encontrada.' });
        await pool.query(`insert into public.reacciones_publicacion(publicacion_id,empleado_id,tipo) values($1,$2,$3)
          on conflict(publicacion_id,empleado_id) do update set tipo=excluded.tipo,creado_en=now()`, [postId, profile.empleado_id, type]);
        if (post.rows[0].autor_id !== profile.empleado_id) await pool.query(`insert into public.notificaciones
          (destinatario_id,actor_id,tipo,publicacion_id,texto)
          select $1,$2,'REACCION',$3,$4 where not exists (select 1 from public.notificaciones
          where destinatario_id=$1 and actor_id=$2 and publicacion_id=$3 and tipo='REACCION' and creado_en>now()-interval '1 day')`,
        [post.rows[0].autor_id, profile.empleado_id, postId, `${profile.nombre} reaccionó a tu publicación.`]);
      }
      return json(response, 200, { ok: true, reaction: type || null });
    }

    if (request.method === 'GET' && pathname === '/api/notifications') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      const result = await pool.query(`select n.notificacion_id,n.tipo,n.texto,n.leida,n.creado_en,n.publicacion_id,
        concat(e.nombre,' ',e.apellido) as actor,pm.foto_url
        from public.notificaciones n left join public.empleados e on e.empleado_id=n.actor_id
        left join public.perfiles_matching pm on pm.empleado_id=e.empleado_id
        where n.destinatario_id=$1 order by n.creado_en desc limit 50`, [profile.empleado_id]);
      return json(response, 200, { notifications: result.rows });
    }

    if (request.method === 'PATCH' && pathname === '/api/notifications') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      await pool.query('update public.notificaciones set leida=true where destinatario_id=$1', [profile.empleado_id]);
      return json(response, 200, { ok: true });
    }

    if (request.method === 'GET' && pathname === '/api/discover') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      const result = await pool.query(`select e.empleado_id, e.nombre, e.apellido, e.puesto,
        d.nombre as departamento, coalesce(pm.biografia, '') as biografia, pm.foto_url,
        pm.habilidades,pm.ubicacion,pm.modalidad_trabajo,pm.fecha_ingreso,pm.contacto_corporativo,
        coalesce(array_agg(distinct i.nombre) filter (where i.nombre is not null), '{}') as intereses
        from public.empleados e
        join public.departamentos d on d.departamento_id = e.departamento_id
        left join public.perfiles_matching pm on pm.empleado_id = e.empleado_id
        left join public.perfil_intereses pi on pi.perfil_id = pm.perfil_id
        left join public.intereses i on i.interes_id = pi.interes_id
        where e.empleado_id <> $1 and coalesce(pm.visibilidad_matching, true)
          and not exists (select 1 from public.interacciones_matching x where x.emisor_id = $1 and x.receptor_id = e.empleado_id)
        group by e.empleado_id, d.nombre, pm.biografia, pm.foto_url,pm.habilidades,pm.ubicacion,
          pm.modalidad_trabajo,pm.fecha_ingreso,pm.contacto_corporativo
        order by e.creado_en desc limit 30`, [profile.empleado_id]);
      return json(response, 200, { people: result.rows });
    }

    if (request.method === 'POST' && pathname === '/api/matches') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      const body = await readJson(request);
      const receiverId = cleanText(body.receiverId, 50);
      if (!receiverId || receiverId === profile.empleado_id) return json(response, 400, { error: 'Perfil de destino inválido.' });
      const result = await pool.query(`insert into public.interacciones_matching (emisor_id, receptor_id, es_like, estado)
        values ($1, $2, $3, $4)
        on conflict (emisor_id, receptor_id) do update set es_like = excluded.es_like, estado = excluded.estado
        returning interaccion_id, estado`, [profile.empleado_id, receiverId, body.like === true, body.like === true ? 'PENDIENTE' : 'RECHAZADO']);
      const current = await pool.query('select estado from public.interacciones_matching where interaccion_id = $1', [result.rows[0].interaccion_id]);
      if (current.rows[0]?.estado === 'MATCH') {
        await pool.query(`insert into public.notificaciones(destinatario_id,actor_id,tipo,texto)
          select $1,$2,'MATCH',$3 where not exists (select 1 from public.notificaciones
          where destinatario_id=$1 and actor_id=$2 and tipo='MATCH' and creado_en>now()-interval '1 day')`,
        [receiverId, profile.empleado_id, `¡Hiciste match con ${profile.nombre}! Ya pueden conversar.`]);
      }
      return json(response, 200, { interaction: { ...result.rows[0], estado: current.rows[0]?.estado || result.rows[0].estado } });
    }

    if (request.method === 'GET' && pathname === '/api/connections') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      const result = await pool.query(`select distinct on (least(i.emisor_id::text,i.receptor_id::text), greatest(i.emisor_id::text,i.receptor_id::text))
        s.sala_id, e.empleado_id, e.nombre, e.apellido, e.puesto, d.nombre as departamento, pm.foto_url,
        (select m.contenido from public.mensajes m where m.sala_id=s.sala_id order by m.enviado_en desc limit 1) as ultimo_mensaje
        from public.interacciones_matching i
        join public.salas_chat s on s.interaccion_id = least(i.interaccion_id,
          coalesce((select i2.interaccion_id from public.interacciones_matching i2 where i2.emisor_id=i.receptor_id and i2.receptor_id=i.emisor_id limit 1), i.interaccion_id))
        join public.empleados e on e.empleado_id = case when i.emisor_id=$1 then i.receptor_id else i.emisor_id end
        join public.departamentos d on d.departamento_id=e.departamento_id
        left join public.perfiles_matching pm on pm.empleado_id=e.empleado_id
        where $1 in (i.emisor_id,i.receptor_id) and i.estado='MATCH'
        order by least(i.emisor_id::text,i.receptor_id::text), greatest(i.emisor_id::text,i.receptor_id::text), s.sala_id`, [profile.empleado_id]);
      return json(response, 200, { connections: result.rows });
    }

    if (request.method === 'GET' && pathname === '/api/messages') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      const roomId = Number(requestUrl.searchParams.get('room'));
      if (!Number.isInteger(roomId)) return json(response, 400, { error: 'Sala inválida.' });
      const allowed = await pool.query(`select 1 from public.salas_chat s join public.interacciones_matching i on i.interaccion_id=s.interaccion_id
        where s.sala_id=$1 and $2 in (i.emisor_id,i.receptor_id) and i.estado='MATCH'`, [roomId, profile.empleado_id]);
      if (!allowed.rowCount) return json(response, 403, { error: 'No perteneces a esta conversación.' });
      const result = await pool.query(`select m.mensaje_id, m.contenido, m.enviado_en, m.emisor_id,
        concat(e.nombre,' ',e.apellido) as emisor from public.mensajes m join public.empleados e on e.empleado_id=m.emisor_id
        where m.sala_id=$1 order by m.enviado_en asc limit 200`, [roomId]);
      return json(response, 200, { messages: result.rows });
    }

    if (request.method === 'POST' && pathname === '/api/messages') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      const body = await readJson(request);
      const roomId = Number(body.roomId);
      const content = cleanText(body.content, 1000);
      if (!Number.isInteger(roomId) || !content) return json(response, 400, { error: 'Mensaje o sala inválidos.' });
      const allowed = await pool.query(`select 1 from public.salas_chat s join public.interacciones_matching i on i.interaccion_id=s.interaccion_id
        where s.sala_id=$1 and $2 in (i.emisor_id,i.receptor_id) and i.estado='MATCH'`, [roomId, profile.empleado_id]);
      if (!allowed.rowCount) return json(response, 403, { error: 'No perteneces a esta conversación.' });
      const result = await pool.query(`insert into public.mensajes(sala_id,emisor_id,contenido) values($1,$2,$3)
        returning mensaje_id, contenido, enviado_en, emisor_id`, [roomId, profile.empleado_id, content]);
      await pool.query(`insert into public.notificaciones(destinatario_id,actor_id,tipo,texto)
        select case when i.emisor_id=$2 then i.receptor_id else i.emisor_id end,$2,'MENSAJE',$3
        from public.salas_chat s join public.interacciones_matching i on i.interaccion_id=s.interaccion_id
        where s.sala_id=$1`, [roomId, profile.empleado_id, `${profile.nombre} te envió un mensaje.`]);
      return json(response, 201, { message: result.rows[0] });
    }

    if (request.method === 'GET' && pathname === '/api/interests') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      const [catalog, selected, matching] = await Promise.all([
        pool.query('select interes_id, nombre, categoria from public.intereses order by categoria,nombre'),
        pool.query(`select pi.interes_id from public.perfil_intereses pi join public.perfiles_matching pm on pm.perfil_id=pi.perfil_id where pm.empleado_id=$1`, [profile.empleado_id]),
        pool.query(`select biografia, visibilidad_matching, foto_url, habilidades, ubicacion,
          modalidad_trabajo, fecha_ingreso, contacto_corporativo
          from public.perfiles_matching where empleado_id=$1`, [profile.empleado_id]),
      ]);
      return json(response, 200, { interests: catalog.rows, selected: selected.rows.map((x) => x.interes_id), matching: matching.rows[0] });
    }

    if (request.method === 'PATCH' && pathname === '/api/profile') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      const body = await readJson(request);
      const biography = cleanText(body.biography, 500);
      const photoUrl = body.photoUrl === null ? null : cleanText(body.photoUrl, 1000);
      const skills = Array.isArray(body.skills) ? [...new Set(body.skills.map((item) => cleanText(item, 50)).filter(Boolean))].slice(0, 12) : [];
      const location = cleanText(body.location, 120) || null;
      const workMode = ['PRESENCIAL','HIBRIDO','REMOTO'].includes(body.workMode) ? body.workMode : null;
      const corporateContact = cleanText(body.corporateContact, 180) || null;
      const joinDate = /^\d{4}-\d{2}-\d{2}$/.test(body.joinDate || '') ? body.joinDate : null;
      if (photoUrl && (!mediaPublicPrefix || !photoUrl.startsWith(`${mediaPublicPrefix}${profile.empleado_id}/avatar/`))) {
        return json(response, 400, { error: 'La foto de perfil no pertenece a tu cuenta.' });
      }
      const ids = Array.isArray(body.interestIds) ? [...new Set(body.interestIds.map(Number).filter(Number.isInteger))].slice(0, 10) : [];
      const client = await pool.connect();
      try {
        await client.query('begin');
        const matching = await client.query(`update public.perfiles_matching
          set biografia=$2, visibilidad_matching=$3, foto_url=coalesce($4,foto_url), habilidades=$5,
              ubicacion=$6, modalidad_trabajo=$7, fecha_ingreso=$8, contacto_corporativo=$9, actualizado_en=now()
          where empleado_id=$1 returning perfil_id`, [profile.empleado_id, biography, body.visible !== false,
            photoUrl, skills, location, workMode, joinDate, corporateContact]);
        const matchingId = matching.rows[0]?.perfil_id;
        if (matchingId) {
          await client.query('delete from public.perfil_intereses where perfil_id=$1', [matchingId]);
          if (ids.length) await client.query(`insert into public.perfil_intereses(perfil_id,interes_id)
            select $1, interes_id from public.intereses where interes_id = any($2::int[])`, [matchingId, ids]);
        }
        await client.query('commit');
      } catch (error) { await client.query('rollback'); throw error; }
      finally { client.release(); }
      return json(response, 200, { ok: true });
    }

    if (request.method === 'DELETE' && pathname === '/api/account') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida o perfil inexistente.' });
      if (!supabaseAdmin) return json(response, 503, { error: 'Falta configurar SUPABASE_SECRET_KEY en el servidor.' });
      const body = await readJson(request);
      if (body.confirmation !== 'ELIMINAR') return json(response, 400, { error: 'Escribe ELIMINAR para confirmar.' });
      const files = await pool.query(`select url_archivo as url from public.publicaciones_media m
        join public.publicaciones p using(publicacion_id) where p.autor_id=$1
        union select foto_url from public.perfiles_matching where empleado_id=$1 and foto_url is not null`, [profile.empleado_id]);
      const paths = files.rows.map(({ url }) => String(url).split('/nexo-media/')[1]).filter(Boolean).map(decodeURIComponent);
      if (paths.length) {
        const { error: storageError } = await supabaseAdmin.storage.from('nexo-media').remove(paths);
        if (storageError) throw storageError;
      }
      const { error: authError } = await supabaseAdmin.auth.admin.deleteUser(profile.empleado_id);
      if (authError) throw authError;
      await pool.query('delete from public.usuarios_auth where usuario_id=$1', [profile.empleado_id]);
      return json(response, 200, { ok: true });
    }

    if (request.method === 'GET' && pathname === '/api/admin/employees') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      if (!canAccessAdmin(profile.rol)) return json(response, 403, { error: 'Acceso reservado a RR. HH.' });
      const result = await pool.query(`select e.empleado_id, e.nombre, e.apellido, e.puesto, e.rol,
        d.nombre as departamento, u.email, u.estado, e.creado_en
        from public.empleados e join public.departamentos d on d.departamento_id=e.departamento_id
        join public.usuarios_auth u on u.usuario_id=e.empleado_id order by e.creado_en desc`);
      return json(response, 200, { employees: result.rows });
    }

    if (request.method === 'GET' && pathname === '/api/admin/comments') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      if (!canAccessAdmin(profile.rol)) return json(response, 403, { error: 'Acceso reservado a RR. HH.' });
      const result = await pool.query(`select c.comentario_id,c.contenido,c.creado_en,p.publicacion_id,
        left(p.contenido,100) as publicacion,concat(e.nombre,' ',e.apellido) as autor
        from public.comentarios_publicacion c join public.publicaciones p using(publicacion_id)
        join public.empleados e on e.empleado_id=c.autor_id order by c.creado_en desc limit 100`);
      return json(response, 200, { comments: result.rows });
    }

    if (request.method === 'PATCH' && pathname === '/api/admin/employees') {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      if (!canAccessAdmin(profile.rol)) return json(response, 403, { error: 'Acceso reservado a RR. HH.' });
      const body = await readJson(request);
      const employeeId = cleanText(body.employeeId, 50);
      const role = cleanText(body.role, 20);
      if (!['EMPLEADO','ADMIN_RRHH'].includes(role)) return json(response, 400, { error: 'Rol inválido.' });
      if (employeeId === profile.empleado_id && role !== 'ADMIN_RRHH') return json(response, 400, { error: 'No puedes retirar tu propio acceso administrativo.' });
      const result = await pool.query('update public.empleados set rol=$2 where empleado_id=$1 returning empleado_id,rol', [employeeId, role]);
      if (!result.rowCount) return json(response, 404, { error: 'Empleado no encontrado.' });
      return json(response, 200, { employee: result.rows[0] });
    }

    if (request.method === 'DELETE' && pathname.startsWith('/api/admin/posts/')) {
      const profile = await authenticatedProfile(request);
      if (!profile) return json(response, 401, { error: 'Sesión inválida.' });
      if (!canAccessAdmin(profile.rol)) return json(response, 403, { error: 'Acceso reservado a RR. HH.' });
      const postId = Number(pathname.split('/').pop());
      if (!Number.isInteger(postId)) return json(response, 400, { error: 'Publicación inválida.' });
      await pool.query('delete from public.publicaciones where publicacion_id=$1', [postId]);
      return json(response, 200, { ok: true });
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
