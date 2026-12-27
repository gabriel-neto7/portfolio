// Página do metal (/demos/metal/), em português e inglês.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { ler, SITE } from './util.mjs';

const BASE = 'https://portfolio.gabrielneto-prod.workers.dev';
const pt = ler('site/demos/metal/index.html');
const en = ler('site/en/demos/metal/index.html');

test('metal: endereço oficial, línguas ligadas e nada embutido ou de fora', () => {
  for (const [h, url] of [[pt, '/demos/metal/'], [en, '/en/demos/metal/']]) {
    assert.ok(h.includes(`<link rel="canonical" href="${BASE}${url}">`));
    assert.ok(h.includes(`hreflang="pt-BR" href="${BASE}/demos/metal/">`));
    assert.ok(h.includes(`hreflang="en" href="${BASE}/en/demos/metal/">`));
    assert.equal((h.match(/<h1/g) || []).length, 1);
    assert.doesNotMatch(h, /<script(?![^>]*\bsrc=)|<style|\sstyle="|\son[a-z]+="|<form|<input|<iframe/);
    for (const m of h.matchAll(/<(?:script|img|link rel="(?:icon|preload|stylesheet)")[^>]*\s(?:src|href)="([^"]+)"/g)) assert.ok(/^\/(?!\/)/.test(m[1]) && existsSync(join(SITE, m[1])), m[1]);
  }
});

test('metal: a frase aprovada, só o ofício do metal e o aviso do caso da Sudeste', () => {
  assert.match(pt, /<h1>Sua obra não cabe numa foto de WhatsApp\.<\/h1>/);
  assert.doesNotMatch(pt, /marcenaria|vidraçaria|class="palavra"/i);
  assert.doesNotMatch(en, /joinery|glazing|class="palavra"/i);
  assert.match(pt, /Versão de teste[^<]*Claude Code/);
  assert.match(en, /Test version[^<]*Claude Code/);
});

test('metal: a casinha volta para o início e a página rola livre por cima do galpão', () => {
  assert.match(pt, /<a class="marca" href="\/" [^>]*>.*class="casa"/);
  assert.match(en, /<a class="marca" href="\/en\/" [^>]*>.*class="casa"/);
  assert.match(ler('site/css/metal.css'), /\.cena \{[^}]*touch-action: pan-y;/);
  for (const h of [pt, en]) assert.match(h, /data-sair hidden aria-label="[^"]+"/);
});
