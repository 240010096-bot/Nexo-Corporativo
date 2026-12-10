import { spawn } from 'node:child_process';

const api = spawn(process.execPath, ['server/api.mjs'], { stdio: 'inherit' });
const vite = spawn(process.platform === 'win32' ? 'npm.cmd' : 'npm', ['run', 'dev:web'], { stdio: 'inherit' });

function stop(signal = 'SIGTERM') {
  api.kill(signal);
  vite.kill(signal);
}

process.on('SIGINT', () => stop('SIGINT'));
process.on('SIGTERM', () => stop('SIGTERM'));

api.on('exit', (code) => { if (code) { vite.kill('SIGTERM'); process.exitCode = code; } });
vite.on('exit', (code) => { api.kill('SIGTERM'); process.exitCode = code ?? 0; });
