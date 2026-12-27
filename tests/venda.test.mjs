// Testes da página do metal, que vende (até 26/12/2026 ela era a inicial): galpão que gira e aproxima até a solda, caso da Sudeste e pedido de orçamento.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { ler, SITE, infoWebp } from './util.mjs';

const BASE = 'https://portfolio.gabrielneto-prod.workers.dev';
const h = ler('site/demos/metal/index.html');
const js = ler('site/js/galpao.js');

test('aberta ao Google, com endereço oficial, sitemap e capa para quando o link for compartilhado', () => {
  assert.doesNotMatch(h, /noindex/);
  assert.ok(h.includes(`<link rel="canonical" href="${BASE}/demos/metal/">`));
  assert.ok(ler('site/sitemap.xml').includes(`<loc>${BASE}/demos/metal/</loc>`));
  assert.ok(ler('site/sitemap.xml').includes(`<loc>${BASE}/</loc>`));
  assert.ok(h.includes(`<meta property="og:image" content="${BASE}/capa-metal.jpg">`));
  for (const f of ['capa.jpg', 'capa-metal.jpg']) {
    const capa = readFileSync(join(SITE, f));
    assert.equal(capa.readUInt16BE(0), 0xffd8, 'é JPEG');
    assert.ok(!capa.includes('Exif') && !capa.includes('ns.adobe.com'), 'sem metadados');
  }
});

test('um h1, link de pular, sem script ou estilo embutido, formulário ou recurso de fora', () => {
  assert.match(h, /<html lang="pt-BR">/);
  assert.equal((h.match(/<h1/g) || []).length, 1);
  assert.match(h, /class="pular" href="#conteudo"/);
  assert.doesNotMatch(h, /<script(?![^>]*\bsrc=)|<style|\sstyle="|\son[a-z]+="|<form|<input|<textarea|<iframe/);
  for (const m of h.matchAll(/<(?:script|img|link rel="(?:icon|preload|stylesheet)")[^>]*\s(?:src|href)="([^"]+)"/g)) {
    assert.match(m[1], /^\/(?!\/)/, `recurso de fora: ${m[1]}`);
    assert.ok(existsSync(join(SITE, m[1])), `não existe: ${m[1]}`);
  }
});

test('links só para destinos conhecidos e todo botão tem nome', () => {
  const certos = ['#conteudo', '#sudeste', '#como', '/', '/en/demos/metal/', 'https://www.linkedin.com/in/gabrielneto7/', 'https://github.com/gabriel-neto7', 'mailto:gabrielneto.prod@gmail.com?subject=Quero%20um%20site', 'https://sudeste-site.gabrielneto-prod.workers.dev/'];
  for (const m of h.matchAll(/<a\b[^>]*href="([^"]*)"/g)) assert.ok(certos.includes(m[1]) || /^https:\/\/wa\.me\/5516997376869\?text=[\w%.!~-]+$/.test(m[1]), `link inesperado: ${m[1]}`);
  for (const b of h.match(/<button[\s\S]*?<\/button>/g)) assert.ok(/aria-label="[^"]+"/.test(b) || b.replace(/<[^>]+>/g, '').trim(), `botão sem nome: ${b}`);
});

test('o código não escreve HTML, não executa texto, não lê o endereço e só busca o próprio vídeo', () => {
  assert.doesNotMatch(js, /innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\b|new Function|localStorage|sessionStorage|document\.cookie|location\b|postMessage|import\(/);
  const buscas = [...js.matchAll(/fetch\(([^;]+)\);/g)].map((m) => m[1]);
  assert.deepEqual(buscas, ["innerWidth < 821 ? '/video/galpao-1280.mp4' : '/video/galpao-1600.mp4'"]);
  assert.doesNotMatch(js, /https?:|XMLHttpRequest|WebSocket|sendBeacon/);
});

test('as 98 fotos e os 2 vídeos que o código pede existem, e o que baixa na entrada é leve', () => {
  const pedidas = ['0-0'];
  for (const a of [0, 1, 2, 3, 4, 5, 8, 9]) for (let n = 1; n <= 6; n++) pedidas.push(`${a}-${n}`);
  for (const p of pedidas) for (const t of [800, 1600]) assert.equal(infoWebp(join(SITE, 'img', `galpao-${p}-${t}.webp`)).largura, t);
  assert.equal([...js.matchAll(/\[(\d+), [\d.]+, [\d.]+, [0-589]\]/g)].length, 8, '8 ângulos, sem os da base do pilar');
  const peso = (f) => statSync(join(SITE, f)).size;
  assert.ok(peso('img/galpao-0-0-1600.webp') < 120e3);
  assert.ok(peso('video/galpao-1280.mp4') < 3e6);
  assert.ok(peso('video/galpao-1600.mp4') < 6e6);
  assert.match(h, /<video [^>]*preload="none"/, 'o vídeo não baixa sozinho');
});

test('respeita movimento reduzido, tem pausa e as contas do zoom não viram número inválido', () => {
  assert.match(js, /prefers-reduced-motion: reduce/);
  assert.match(h, /data-pausa/);
  assert.match(js, /limitar\(1 - falta \/ Math\.max\(caminho, 0\.01\), 0, 1\) \*\* 1\.5/, 'o galpão sumia sem este limite');
  assert.match(js, /if \(!Number\.isFinite\(n\)\) return;/);
});

test('a página rola livre por cima do galpão: o zoom só liga com clique, toque ou teclado, e tem saída', () => {
  assert.match(js, /if \(!ativa\) return;\s*\/\/ Já está todo afastado/);
  assert.match(js, /'Escape'/);
  assert.match(h, /data-sair hidden aria-label="[^"]+"/);
  assert.match(ler('site/css/metal.css'), /\.cena \{[^}]*touch-action: pan-y;/);
  assert.match(ler('site/_redirects'), /^\/sites\/ \/ 302$/m);
});

test('ordem da página: orçamento e passo a passo vêm logo depois do galpão', () => {
  for (const p of [h, ler('site/en/demos/metal/index.html')]) {
    assert.deepEqual([...p.matchAll(/<section class="(?:parte )?([a-z]+)"/g)].map((m) => m[1]), ['palco', 'pedido', 'como', 'fala', 'caso', 'chamada']);
    assert.match(p, /<a href="[^"]+" hreflang="[^"]+" lang="[^"]+" aria-label="[^"]+">(EN|PT)<\/a>/, 'o botão da língua está na barra e tem nome');
  }
});

test('o código da mensagem só troca texto', () => {
  const pedido = ler('site/js/pedido.js');
  assert.match(pedido, /textContent/);
  assert.doesNotMatch(pedido, /innerHTML|eval|fetch|location|localStorage/);
});
