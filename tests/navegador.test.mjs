// Roda os testes de navegador (balões da entrada, carrossel e páginas de ofício) num Chrome de verdade, com os cabeçalhos do _headers.
// Onde não há Chrome, como no servidor que publica, eles são pulados: por isso rodam no PC antes de cada envio.
import test, { after, before } from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { extname, join, sep } from 'node:path';
import { ler, RAIZ, SITE } from './util.mjs';

const skip = existsSync('C:/Program Files/Google/Chrome/Application/chrome.exe') ? false : 'sem Chrome nesta máquina';
const tipos = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.woff2': 'font/woff2', '.mp4': 'video/mp4' };
const csp = ler('site/_headers').match(/^  Content-Security-Policy: (.+)/m)[1].trim().replace('; upgrade-insecure-requests', '');
const servidor = http.createServer((q, r) => {
  let a = join(SITE, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (!(a + sep).startsWith(SITE + sep)) return r.writeHead(403).end();
  if (existsSync(a) && statSync(a).isDirectory()) a = join(a, 'index.html');
  if (!existsSync(a)) return r.writeHead(404).end();
  r.writeHead(200, { 'Content-Type': tipos[extname(a)] ?? 'application/octet-stream', 'Content-Security-Policy': csp }).end(readFileSync(a));
});
const roda = (script, ...args) => new Promise((pronto) => {
  let saida = '';
  const p = spawn(process.execPath, [join(RAIZ, 'tools', script), ...args]);
  for (const s of [p.stdout, p.stderr]) s.on('data', (d) => { saida += d; });
  p.on('close', (codigo) => pronto({ codigo, saida }));
});

let base = '';
before(async () => {
  await new Promise((r) => servidor.listen(0, '127.0.0.1', r));
  base = `http://127.0.0.1:${servidor.address().port}`;
});
after(() => { servidor.close(); servidor.closeAllConnections(); });

test('os testes de navegador usam a CSP de verdade, e não um comentário do _headers', () => {
  assert.match(csp, /^default-src 'none'; script-src 'self';/);
});

// Um grupo por vez: com nove Chromes juntos o computador fica lento e os testes reprovam sem haver defeito.
test('balões e carrossel funcionam no Chrome, em português e inglês', { skip, timeout: 280000 }, async () => {
    // As duas línguas e os dois scripts rodam juntos: cada um abre o seu Chrome, numa porta própria.
    const casos = ['/', '/en/'].flatMap((lingua) => ['testar-entrada.mjs', 'testar-ramos.mjs'].map((s) => [lingua, s]));
    const saidas = await Promise.all(casos.map(([lingua, s]) => roda(s, base + lingua)));
    saidas.forEach(({ codigo, saida }, i) => assert.equal(codigo, 0, `${casos[i]}\n${saida.split('\n').filter((l) => !l.startsWith('passou')).join('\n')}`));
});

test('os quatro ofícios abrem, giram e respondem no Chrome, em português e inglês', { skip, timeout: 280000 }, async () => {
  const saidas = await Promise.all(['moveis', 'vidro', 'portao', 'madeira'].map((o, i) => roda('testar-oficios.mjs', `${base}/`, String(9721 + i), o)));
  saidas.push(await roda('testar-oficios.mjs', `${base}/`, '9725', 'calmo', 'moveis', 'vidro', 'portao', 'madeira'));
  for (const { codigo, saida } of saidas) assert.equal(codigo, 0, saida.split('\n').filter((l) => !l.startsWith('  ok')).join('\n'));
});
