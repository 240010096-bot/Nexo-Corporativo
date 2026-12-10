import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

export function loadServerEnv() {
  for (const filename of ['.env.local', '.env.server.local']) {
    const path = resolve(process.cwd(), filename);
    if (!existsSync(path)) continue;
    for (const rawLine of readFileSync(path, 'utf8').split(/\r?\n/)) {
      const line = rawLine.trim();
      if (!line || line.startsWith('#')) continue;
      const separator = line.indexOf('=');
      if (separator < 1) continue;
      const key = line.slice(0, separator).trim();
      const value = line.slice(separator + 1).trim().replace(/^['"]|['"]$/g, '');
      if (!(key in process.env)) process.env[key] = value;
    }
  }

  process.env.SUPABASE_URL ||= process.env.VITE_SUPABASE_URL;
  process.env.SUPABASE_PUBLISHABLE_KEY ||= process.env.VITE_SUPABASE_ANON_KEY;
}
