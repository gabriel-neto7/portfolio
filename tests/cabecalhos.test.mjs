// Testes dos cabeçalhos de segurança (site/_headers) e de como o site é publicado.
import test from 'node:test';
import assert from 'node:assert/strict';
import { ler } from './util.mjs';

const linhas = ler('site/_headers').split('\n');
const regra = linhas.findIndex((l) => l.trim() === '/*');
const cabecalhos = Object.fromEntries(
  linhas.slice(regra + 1)
    .filter((l) => /^\s+[A-Za-z-]+:\s/.test(l))
    .map((l) => { const i = l.indexOf(':'); return [l.slice(0, i).trim(), l.slice(i + 1).trim()]; }),
);

test('cabeçalhos valem para o site todo e o arquivo segue o formato do Cloudflare', () => {
  assert.ok(regra >= 0, 'regra "/*" presente');
  assert.ok(linhas.every((l) => !/^\s+#/.test(l)), 'sem comentário recuado');
  assert.equal(linhas.filter((l) => /^\S/.test(l) && !l.startsWith('#')).length, 1, 'uma única regra de caminho');
});

test('a publicação roda testes + portão de CVEs antes e serve só a pasta site/', () => {
  assert.equal(JSON.parse(ler('package.json')).scripts.build, 'npm test && npm run cves');
  assert.equal(ler('.node-version').trim(), '22');
  const wrangler = ler('wrangler.jsonc');
  assert.match(wrangler, /"directory":\s*"\.\/site"/);
  assert.doesNotMatch(wrangler, /"main"\s*:/, 'sem código de servidor');
});

test('CSP restrita: só o próprio site, sem inline, sem eval, sem curinga', () => {
  const csp = cabecalhos['Content-Security-Policy'];
  assert.ok(csp);
  const d = Object.fromEntries(csp.split(';').map((x) => x.trim().split(/\s+/)).map(([k, ...v]) => [k, v.join(' ')]));
  assert.equal(d['default-src'], "'none'");
  for (const k of ['script-src', 'style-src', 'img-src', 'font-src']) assert.equal(d[k], "'self'", k);
  for (const k of ['connect-src', 'object-src', 'base-uri', 'form-action', 'frame-ancestors']) assert.equal(d[k], "'none'", k);
  assert.doesNotMatch(csp, /unsafe-inline|unsafe-eval|\*|data:|http:/);
});

test('demais cabeçalhos de segurança presentes', () => {
  assert.match(cabecalhos['Strict-Transport-Security'] || '', /max-age=\d{7,}/);
  assert.equal(cabecalhos['X-Frame-Options'], 'DENY');
  assert.equal(cabecalhos['X-Content-Type-Options'], 'nosniff');
  assert.equal(cabecalhos['Referrer-Policy'], 'no-referrer');
  assert.match(cabecalhos['Permissions-Policy'] || '', /camera=\(\).*microphone=\(\).*geolocation=\(\)/);
  assert.equal(cabecalhos['Cross-Origin-Opener-Policy'], 'same-origin');
  assert.equal(cabecalhos['Cross-Origin-Resource-Policy'], 'same-origin');
});

test('fase de teste: fora dos buscadores (cabeçalho e robots.txt)', () => {
  assert.match(cabecalhos['X-Robots-Tag'] || '', /noindex/);
  assert.match(ler('site/robots.txt'), /Disallow: \//);
});
