// Testes da entrada (/), da página do metal, da carreira antiga (que hoje só redireciona) e do que vale para o site todo.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { ler, SITE } from './util.mjs';

const entrada = ler('site/index.html');
const entradaEn = ler('site/en/index.html');
const venda = ler('site/demos/metal/index.html');
const pt = ler('site/carreira/index.html');
const vendaEn = ler('site/en/demos/metal/index.html');
const en = ler('site/en/career/index.html');
const carreira = { pt, en };
const paginas = { 'index.html': entrada, 'en/index.html': entradaEn, 'demos/metal/index.html': venda, 'carreira/index.html': pt, 'en/demos/metal/index.html': vendaEn, 'en/career/index.html': en };

// Páginas dos outros ofícios: entram em todas as regras gerais abaixo.
const OFICIOS = ['moveis', 'vidro', 'portao', 'madeira'];
for (const o of OFICIOS) for (const p of [`demos/${o}/index.html`, `en/demos/${o}/index.html`]) paginas[p] = ler(`site/${p}`);

test('cada ofício tem página própria nas duas línguas, avisa que é demonstração e não usa a obra da Sudeste', () => {
  const base = 'https://portfolio.gabrielneto-prod.workers.dev';
  for (const o of OFICIOS) {
    const [a, b] = [paginas[`demos/${o}/index.html`], paginas[`en/demos/${o}/index.html`]];
    assert.match(a, /<html lang="pt-BR">/);
    assert.match(b, /<html lang="en">/);
    for (const [h, url] of [[a, `/demos/${o}/`], [b, `/en/demos/${o}/`]]) {
      assert.ok(h.includes(`<link rel="canonical" href="${base}${url}">`) && h.includes(`hreflang="pt-BR" href="${base}/demos/${o}/"`) && h.includes(`hreflang="en" href="${base}/en/demos/${o}/"`), url);
      assert.ok(ler('site/sitemap.xml').includes(`<loc>${base}${url}</loc>`), url);
      assert.ok(h.includes(`${base}/capa-${o}.jpg`) && existsSync(join(SITE, `capa-${o}.jpg`)), url);
      assert.doesNotMatch(h, /sudeste/i, url);
    }
    assert.match(a, /Não é\s+obra de cliente/, o);
    assert.match(b, /Not a client job/, o);
    assert.match(a, /<a class="marca" href="\/"/, o);
    assert.ok(entrada.includes(`href="/demos/${o}/"`) && entradaEn.includes(`href="/en/demos/${o}/"`), o);
    for (const re of [/<section/g, /<h2/g, /<li/g, /<p[ >]/g, /<a /g, /<button/g, /<img/g]) assert.equal((a.match(re) || []).length, (b.match(re) || []).length, `${o} ${re}`);
    for (let q = 0; q < 48; q++) assert.ok(existsSync(join(SITE, 'img', `grande-${o}-${String(q).padStart(2, '0')}.webp`)), `${o} ${q}`);
  }
});

test('cada página declara a língua certa; carreira e inglês apontam uma para a outra', () => {
  for (const h of [entrada, venda, pt]) assert.match(h, /<html lang="pt-BR">/);
  for (const h of [entradaEn, vendaEn, en]) assert.match(h, /<html lang="en">/);
  for (const h of [entrada, entradaEn]) {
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
  for (const [a, b] of [[entrada, entradaEn], [venda, vendaEn], [pt, en]]) for (const re of [/<section/g, /<h2/g, /<h3/g, /<li/g, /<p[ >]/g, /<a /g, /<button/g, /<img/g]) assert.equal(conta(a, re), conta(b, re), String(re));
});

test('as duas portas se encontram: a carreira é a entrada, leva ao metal, e o metal volta para ela', () => {
  assert.match(entrada, /<a [^>]*href="\/demos\/metal\/"/);
  assert.match(entradaEn, /<a [^>]*href="\/en\/demos\/metal\/"/);
  assert.match(venda, /<a class="marca" href="\/"/);
  assert.match(vendaEn, /<a class="marca" href="\/en\/"/);
  // Os endereços antigos da carreira não quebram: levam para a entrada.
  assert.match(ler('site/_redirects'), /^\/carreira\/ \/ 301$/m);
  assert.match(ler('site/_redirects'), /^\/en\/career\/ \/en\/ 301$/m);
});

test('um único h1 e link de pular para o conteúdo', () => {
  for (const [n, h] of Object.entries(paginas)) {
    assert.equal((h.match(/<h1/g) || []).length, 1, n);
    assert.match(h, /class="pular" href="#conteudo"/, n);
  }
  const titulo = (h) => h.match(/<h1[^>]*>([\s\S]*?)<\/h1>/)[1].replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').replace(/ \./g, '.').trim();
  assert.equal(titulo(entrada), 'Gabriel Neto');
  assert.match(entrada, /<p class="frase">Resolvo problemas com sites e apps\.<\/p>/);
  assert.equal(titulo(venda), 'Sua obra não cabe numa foto de WhatsApp.');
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

test('imagens com tamanho declarado e texto alternativo (vazio só na logo com nome ao lado, nas fotos do zoom e nas peças do carrossel, que têm o nome no botão)', () => {
  for (const [n, h] of Object.entries(paginas)) {
    for (const img of h.match(/<img\b[^>]*>/g) || []) {
      assert.match(img, /width="\d+" height="\d+"/, n);
      if (/class="perto"/.test(img) || /marca\.svg/.test(img) || /src="\/img\/ramo-/.test(img)) assert.match(img, /\salt=""/);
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

test('o método fica no README: nenhuma página do site diz "feito com Claude Code e conduzido por mim"', () => {
  // Regra do Gabriel (27/12/2026), no lugar da anterior, que obrigava a frase nas páginas.
  for (const [n, h] of Object.entries({ ...paginas, cadence: ler('site/cadence/index.html'), cadenceEn: ler('site/en/cadence/index.html') })) {
    assert.doesNotMatch(h, /(com|with) Claude Code|conduzid[oa] por mim|led by me/i, n);
  }
  assert.match(ler('README.md'), /O código foi escrito com o Claude Code/);
});

test('o currículo baixa de verdade: link com download e PDF na pasta publicada', () => {
  for (const h of [entrada, ...Object.values(carreira)]) assert.equal((h.match(/href="(?:\.\.|)\/docs\/Curriculo-Gabriel-Neto\.pdf" download/g) || []).length, 2);
  assert.equal((entradaEn.match(/href="\/docs\/Gabriel-Neto-Resume\.pdf" download/g) || []).length, 2);
  for (const f of ['Curriculo-Gabriel-Neto.pdf', 'Gabriel-Neto-Resume.pdf']) assert.equal(readFileSync(join(SITE, 'docs', f)).toString('ascii', 0, 5), '%PDF-');
});

// Pedido do Gabriel (27/12/2026): o nome já abre a página, e a logo antiga não combina com o visual novo.
test('o topo é a cápsula: sem logo e sem o nome, em todas as páginas novas', () => {
  const novas = [...Object.keys(paginas).filter((n) => !/carreira|career/.test(n)), '404.html', 'cadence/index.html', 'cadence/privacidade/index.html', 'en/cadence/index.html', 'en/cadence/privacy/index.html'];
  assert.equal(novas.length, 17);
  for (const n of novas) {
    const topo = ler(`site/${n}`).match(/<header class="barra">([\s\S]*?)<\/header>/)[1];
    assert.doesNotMatch(topo, /<img|marca\.svg/, n);
    assert.doesNotMatch(topo.replace(/<[^>]*>/g, ''), /Gabriel/, n);
    // Só a entrada não precisa da casinha de voltar.
    if (!/^(en\/)?index\.html$/.test(n)) assert.match(topo, /<a class="marca" href="\/(en\/)?" aria-label="[^"]+"><svg class="casa"/, n);
  }
});

test('o ícone está na aba de cada página, e os SVGs são só desenho', () => {
  // O navegador guarda o ícone da aba pelo nome do arquivo. Trocou o desenho? Troque o nome também.
  for (const p of ['index.html', 'carreira/index.html', 'en/index.html', 'demos/metal/index.html', 'en/demos/metal/index.html', '404.html', 'cadence/index.html', 'cadence/privacidade/index.html', 'en/cadence/index.html', 'en/cadence/privacy/index.html']) {
    assert.match(ler(`site/${p}`), /<link rel="icon" href="(\/|\.\.\/)?icone-dragoes\.svg"/, p);
  }
  for (const arquivo of ['site/marca.svg', 'site/icone-dragoes.svg']) {
    const svg = ler(arquivo);
    assert.match(svg, /^<svg [^>]*viewBox=/, arquivo);
    assert.doesNotMatch(svg, /<script|<style|<text|<image|<foreignObject|\son[a-z]+=|href=|url\((?!#)/i, arquivo);
  }
});

test('nas histórias do trabalho, só a da garrafa térmica tem imagem', () => {
  // Regra do Gabriel (27/12/2026): cena ilustrativa que não mostra nada não entra.
  for (const h of [entrada, entradaEn]) {
    const historias = h.match(/<section class="bloco" id="experiencia">[\s\S]*?<\/section>/)[0];
    assert.deepEqual([...new Set([...historias.matchAll(/<img src="([^"]+)"/g)].map((m) => m[1]))], ['/img/cena-cafe.webp']);
  }
});
