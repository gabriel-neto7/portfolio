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
  // O vídeo da página /sites/ é baixado inteiro do próprio site e tocado a partir da memória (blob).
  assert.equal(d['connect-src'], "'self'");
  assert.equal(d['media-src'], 'blob:');
  for (const k of ['object-src', 'base-uri', 'form-action', 'frame-ancestors']) assert.equal(d[k], "'none'", k);
  assert.doesNotMatch(csp, /unsafe-inline|unsafe-eval|\*|data:|http:|https:/);
  assert.equal((csp.match(/blob:/g) || []).length, 1, 'blob só para vídeo, nunca para script');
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

test('site aberto aos buscadores desde 20/12/2026 (pedido do Gabriel), com sitemap', () => {
  assert.equal(cabecalhos['X-Robots-Tag'], undefined);
  const robots = ler('site/robots.txt');
  assert.doesNotMatch(robots, /Disallow: \/\s*$/m);
  assert.match(robots, /Sitemap: https:\/\/portfolio\.gabrielneto-prod\.workers\.dev\/sitemap\.xml/);
  const mapa = ler('site/sitemap.xml');
  assert.match(mapa, /<loc>https:\/\/portfolio\.gabrielneto-prod\.workers\.dev\/<\/loc>/);
  assert.match(mapa, /<loc>https:\/\/portfolio\.gabrielneto-prod\.workers\.dev\/en\/<\/loc>/);
  assert.match(mapa, /<loc>https:\/\/portfolio\.gabrielneto-prod\.workers\.dev\/demos\/metal\/<\/loc>/);
  for (const p of ['site/index.html', 'site/carreira/index.html', 'site/demos/metal/index.html', 'site/en/index.html', 'site/en/career/index.html', 'site/en/demos/metal/index.html']) {
    assert.match(ler(p), /<link rel="canonical" href="https:\/\/portfolio\.gabrielneto-prod\.workers\.dev\//);
    assert.doesNotMatch(ler(p), /noindex/);
  }
});
