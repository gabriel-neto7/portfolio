// Testes das páginas de carreira (português) e de sua versão em inglês, e do que vale para o site todo.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { ler, SITE } from './util.mjs';

const venda = ler('site/index.html');
const pt = ler('site/carreira/index.html');
const vendaEn = ler('site/en/index.html');
const en = ler('site/en/career/index.html');
const carreira = { pt, en };
const paginas = { 'index.html': venda, 'carreira/index.html': pt, 'en/index.html': vendaEn, 'en/career/index.html': en };

test('cada página declara a língua certa; carreira e inglês apontam uma para a outra', () => {
  for (const h of [venda, pt]) assert.match(h, /<html lang="pt-BR">/);
  for (const h of [vendaEn, en]) assert.match(h, /<html lang="en">/);
  for (const h of [venda, vendaEn]) {
    assert.match(h, /hreflang="pt-BR" href="https:\/\/portfolio\.gabrielneto-prod\.workers\.dev\/"/);
    assert.match(h, /hreflang="en" href="https:\/\/portfolio\.gabrielneto-prod\.workers\.dev\/en\/"/);
  }
  for (const h of [pt, en]) {
    assert.match(h, /hreflang="pt-BR" href="https:\/\/portfolio\.gabrielneto-prod\.workers\.dev\/carreira\/"/);
    assert.match(h, /hreflang="en" href="https:\/\/portfolio\.gabrielneto-prod\.workers\.dev\/en\/career\/"/);
  }
  assert.match(pt, /<a [^>]*href="\/en\/career\/"/);
  assert.match(en, /<a [^>]*href="\/carreira\/"/);
  // Mesma estrutura nas duas línguas: mudou uma, muda a outra.
  const conta = (h, re) => (h.match(re) || []).length;
  for (const [a, b] of [[venda, vendaEn], [pt, en]]) for (const re of [/<section/g, /<h2/g, /<h3/g, /<li/g, /<p[ >]/g, /<a /g, /<button/g, /<img/g]) assert.equal(conta(a, re), conta(b, re), String(re));
});

test('as duas portas se encontram: venda leva à carreira e carreira leva à venda', () => {
  assert.match(venda, /<a href="\/carreira\/">Carreira<\/a>/);
  assert.match(pt, /href="\/">Sites para empresas<\/a>/);
});

test('um único h1 e link de pular para o conteúdo', () => {
  for (const [n, h] of Object.entries(paginas)) {
    assert.equal((h.match(/<h1/g) || []).length, 1, n);
    assert.match(h, /class="pular" href="#conteudo"/, n);
  }
  const titulo = (h) => h.match(/<h1[^>]*>([\s\S]*?)<\/h1>/)[1].replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').replace(/ \./g, '.').trim();
  assert.equal(titulo(venda), 'Site pra quem trabalha com as mãos.');
  assert.equal(titulo(pt), 'Tiro site do papel, dou suporte e sei vender.');
});

test('sem script ou estilo embutido, sem formulário, sem recurso de fora', () => {
  for (const [n, h] of Object.entries(paginas)) {
    assert.doesNotMatch(h, /<script(?![^>]*\bsrc=)/, n);
    assert.doesNotMatch(h, /<style|\sstyle="|\son[a-z]+="/, n);
    assert.doesNotMatch(h, /<form|<input|<textarea|<iframe/, n);
    for (const m of h.replace(/<link rel="(?:canonical|alternate)"[^>]*>/g, '').matchAll(/<(?:script|link|img)\b[^>]*\s(?:src|href)="([^"]+)"/g)) {
      assert.doesNotMatch(m[1], /^(https?:)?\/\//, `recurso de fora: ${m[1]}`);
    }
  }
});

test('todo arquivo e toda página citados existem na pasta publicada', () => {
  for (const [n, h] of Object.entries(paginas)) {
    const locais = [...h.matchAll(/\s(?:src|href|srcset)="([^"]+)"/g)].flatMap((m) => m[1].split(',').map((x) => x.trim().split(/\s+/)[0]))
      .filter((u) => !/^(https?:|mailto:|#)/.test(u));
    assert.ok(locais.length >= 8, n);
    for (const u of locais) {
      const alvo = u.startsWith('/') ? join(SITE, u) : join(SITE, dirname(n), u);
      assert.ok(existsSync(u.endsWith('/') ? join(alvo, 'index.html') : alvo), `${n}: não existe ${u}`);
    }
  }
  assert.ok(existsSync(join(SITE, '404.html')));
});

test('imagens com tamanho declarado e texto alternativo (vazio só na logo com nome ao lado e nas fotos do zoom)', () => {
  for (const [n, h] of Object.entries(paginas)) {
    for (const img of h.match(/<img\b[^>]*>/g) || []) {
      assert.match(img, /width="\d+" height="\d+"/, n);
      if (/class="perto"/.test(img) || (/career|carreira/.test(n) && /marca\.svg/.test(img))) assert.match(img, /\salt=""/);
      else assert.match(img, /\salt="[^"]{20,}"/, `${n}: ${img}`);
    }
  }
});

test('links de fora só por HTTPS e para destinos conhecidos', () => {
  const permitidos = /^(https:\/\/(wa\.me\/5516997376869\?text=[\w%.!~-]+$|github\.com\/gabriel-neto7|www\.linkedin\.com\/in\/gabrielneto7\/|sudeste-site\.gabrielneto-prod\.workers\.dev\/)|mailto:gabrielneto\.prod@gmail\.com(\?subject=[\w%]+)?$)/;
  for (const [n, h] of Object.entries(paginas)) {
    for (const m of h.matchAll(/<a\b[^>]*href="([^"#][^"]*)"/g)) if (/^[a-z]+:/i.test(m[1])) assert.match(m[1], permitidos, n);
  }
});

test('a demonstração do Throttle tem pausa, rajada, 5 espaços e textos nas duas línguas', () => {
  for (const h of Object.values(carreira)) {
    assert.match(h, /<button[^>]*data-acao="pausar"/);
    assert.match(h, /<button[^>]*data-acao="rajada"/);
    assert.match(h, /data-texto-pausar="[^"]+" data-texto-continuar="[^"]+"/);
    assert.equal((h.match(/data-espaco/g) || []).length, 5);
  }
});

test('a cena do caixa tem 4 passos em botão e o texto deles aparece sem JavaScript', () => {
  for (const h of Object.values(carreira)) {
    const passos = [...h.matchAll(/<button[^>]*data-ir="(\d)"[^>]*>\s*<b>[^<]+<\/b>\s*<span>[^<]{10,}<\/span>/g)].map((m) => m[1]);
    assert.deepEqual(passos, ['1', '2', '3', '4']);
    assert.equal((h.match(/aria-current="step"/g) || []).length, 1);
  }
});

test('contadores que mudam sozinhos não são anunciados sem parar pelo leitor de tela', () => {
  for (const h of Object.values(carreira)) assert.doesNotMatch(h, /<output|aria-live|role="status"/);
});

test('diz que o site da Sudeste foi feito com Claude Code, em todas as páginas que o mostram', () => {
  assert.match(venda, /Feito com Claude Code e conduzido por mim/);
  assert.match(pt, /feito com Claude Code e conduzido por mim/);
  for (const h of [vendaEn, en]) assert.match(h, /Built with Claude Code and led by me/);
});

test('o currículo baixa de verdade: link com download e PDF na pasta publicada', () => {
  for (const h of Object.values(carreira)) assert.equal((h.match(/href="(?:\.\.|)\/docs\/Curriculo-Gabriel-Neto\.pdf" download/g) || []).length, 2);
  assert.equal(readFileSync(join(SITE, 'docs', 'Curriculo-Gabriel-Neto.pdf')).toString('ascii', 0, 5), '%PDF-');
});

test('a logo está no topo de cada página e na aba, e os SVGs são só desenho', () => {
  for (const [n, h] of Object.entries(paginas)) assert.match(h, /<img src="(?:\.\.|)\/marca\.svg" width="60" height="60"/, n);
  // O navegador guarda o ícone da aba pelo nome do arquivo. Trocou o desenho? Troque o nome também.
  for (const p of ['index.html', 'carreira/index.html', 'en/index.html', '404.html', 'cadence/index.html', 'cadence/privacidade/index.html', 'en/cadence/index.html', 'en/cadence/privacy/index.html']) {
    assert.match(ler(`site/${p}`), /<link rel="icon" href="(\/|\.\.\/)?icone-dragoes\.svg"/, p);
  }
  for (const arquivo of ['site/marca.svg', 'site/marca-escuro.svg', 'site/marca-clara.svg', 'site/icone-dragoes.svg']) {
    const svg = ler(arquivo);
    assert.match(svg, /^<svg [^>]*viewBox=/, arquivo);
    assert.doesNotMatch(svg, /<script|<style|<text|<image|<foreignObject|\son[a-z]+=|href=|url\((?!#)/i, arquivo);
  }
});
