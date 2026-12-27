// Testes do Cadence: página do app e política de privacidade, em português e inglês.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { ler, SITE } from './util.mjs';

const BASE = 'https://portfolio.gabrielneto-prod.workers.dev';
const pares = [
  ['/cadence/', '/en/cadence/'],
  ['/cadence/privacidade/', '/en/cadence/privacy/'],
];
const abrir = (caminho) => ler(`site${caminho}index.html`);
const todas = pares.flat().map((caminho) => ({ caminho, h: abrir(caminho) }));
const conta = (h, re) => (h.match(re) || []).length;

test('cada página tem língua, endereço oficial e link para a outra versão', () => {
  for (const [pt, en] of pares) {
    assert.match(abrir(pt), /<html lang="pt-BR">/);
    assert.match(abrir(en), /<html lang="en">/);
    for (const caminho of [pt, en]) {
      const h = abrir(caminho);
      assert.ok(h.includes(`<link rel="canonical" href="${BASE}${caminho}">`), caminho);
      assert.ok(h.includes(`hreflang="pt-BR" href="${BASE}${pt}"`) && h.includes(`hreflang="en" href="${BASE}${en}"`), caminho);
      assert.ok(ler('site/sitemap.xml').includes(`<loc>${BASE}${caminho}</loc>`), `sitemap: ${caminho}`);
    }
  }
});

test('português e inglês têm a mesma estrutura', () => {
  for (const [pt, en] of pares) {
    for (const re of [/<section/g, /<h1/g, /<h2/g, /<li/g, /<p[ >]/g, /<a /g, /<img/g]) {
      assert.equal(conta(abrir(pt), re), conta(abrir(en), re), `${pt} ${re}`);
    }
  }
});

test('um h1, link de pular, sem script, estilo embutido, formulário ou recurso de fora', () => {
  for (const { caminho, h } of todas) {
    assert.equal(conta(h, /<h1/g), 1, caminho);
    assert.match(h, /class="pular" href="#conteudo"/);
    assert.doesNotMatch(h, /<script|<style|\sstyle="|\son[a-z]+="|<form|<input|<textarea|<iframe/, caminho);
    for (const m of h.matchAll(/<(?:img|link rel="(?:icon|preload|stylesheet)")[^>]*(?:src|href)="([^"]+)"/g)) {
      assert.match(m[1], /^\/(?!\/)/, `recurso de fora: ${m[1]}`);
      assert.ok(existsSync(join(SITE, m[1])), `não existe: ${m[1]}`);
    }
  }
});

test('links internos existem e os de fora só vão para destinos conhecidos', () => {
  const deFora = /^(https:\/\/github\.com\/gabriel-neto7\/cadence|https:\/\/ailair\.akitaonrails\.com\/|https:\/\/myaccount\.google\.com\/connections|https:\/\/developers\.google\.com\/terms\/api-services-user-data-policy|mailto:gabrielneto\.prod@gmail\.com)$/;
  for (const { caminho, h } of todas) {
    for (const m of h.matchAll(/<a\b[^>]*href="([^"#][^"]*)"/g)) {
      if (m[1].startsWith('/')) assert.ok(existsSync(join(SITE, m[1].split('#')[0], 'index.html')), `${caminho}: ${m[1]}`);
      else assert.match(m[1], deFora, caminho);
    }
  }
});

test('o Google exige: página do app com link para a política, e política com o essencial', () => {
  assert.match(abrir('/cadence/'), /href="\/cadence\/privacidade\/"/);
  assert.match(abrir('/en/cadence/'), /href="\/en\/cadence\/privacy\/"/);
  const [pt, en] = pares[1].map(abrir);
  for (const h of [pt, en]) assert.match(h, /drive\.appdata/);
  assert.match(pt, /requisitos de uso limitado/);
  assert.match(en, /Limited Use requirements/);
  assert.match(pt, /Como apagar seus dados/);
  assert.match(en, /How to delete your data/);
});

test('a entrada e a carreira antiga mostram o Cadence e dizem como foi feito, sem prometer além', () => {
  assert.match(ler('site/index.html'), /id="cadence"[\s\S]*com Claude Code e conduzido por mim[\s\S]*href="\/cadence\/privacidade\/"/);
  assert.match(ler('site/en/index.html'), /id="cadence"[\s\S]*built with Claude Code and led by me[\s\S]*href="\/en\/cadence\/privacy\/"/);
  assert.match(ler('site/carreira/index.html'), /id="cadence"[\s\S]*com Claude Code e conduzido por mim[\s\S]*href="\/cadence\/privacidade\/"/);
  assert.match(ler('site/en/career/index.html'), /id="cadence"[\s\S]*built with Claude Code and led by me[\s\S]*href="\/en\/cadence\/privacy\/"/);
});
