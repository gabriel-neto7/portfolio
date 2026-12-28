// Testes da entrada (/), da página do metal, da carreira antiga (que hoje só redireciona) e do que vale para o site todo.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { inflateSync } from 'node:zlib';
import { ler, RAIZ, SITE } from './util.mjs';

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

// Lê um PNG de 8 bits RGBA e devolve a cor de cada ponto.
function lerPng(png) {
  const [l, h] = [png.readUInt32BE(16), png.readUInt32BE(20)];
  assert.deepEqual([png[24], png[25], png[28]], [8, 6, 0], 'PNG RGBA de 8 bits, sem entrelaçar');
  const partes = [];
  for (let i = 8; i < png.length; i += 12 + png.readUInt32BE(i)) if (png.toString('latin1', i + 4, i + 8) === 'IDAT') partes.push(png.subarray(i + 8, i + 8 + png.readUInt32BE(i)));
  const cru = inflateSync(Buffer.concat(partes)), n = l * 4, fora = Buffer.alloc(n * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < n; x++) {
    const a = x > 3 ? fora[y * n + x - 4] : 0, b = y ? fora[(y - 1) * n + x] : 0, c = x > 3 && y ? fora[(y - 1) * n + x - 4] : 0, p = a + b - c;
    const [pa, pb, pc] = [a, b, c].map((v) => Math.abs(p - v));
    fora[y * n + x] = cru[y * (n + 1) + 1 + x] + [0, a, b, (a + b) >> 1, pa <= pb && pa <= pc ? a : pb <= pc ? b : c][cru[y * (n + 1)]];
  }
  return (x, y) => [...fora.subarray((y * l + x) * 4, (y * l + x) * 4 + 4)];
}

test('o ícone está na aba de cada página, e os SVGs são só desenho', () => {
  // O navegador guarda o ícone da aba pelo nome do arquivo. Trocou o desenho? Troque o nome também.
  for (const p of ['index.html', 'carreira/index.html', 'en/index.html', 'demos/metal/index.html', 'en/demos/metal/index.html', '404.html', 'cadence/index.html', 'cadence/privacidade/index.html', 'en/cadence/index.html', 'en/cadence/privacy/index.html']) {
    assert.match(ler(`site/${p}`), /<link rel="icon" href="(\/|\.\.\/)?icone-gabriel-neto\.png" type="image\/png"/, p);
  }
  // Regra do Gabriel (27/12/2026): o ícone é o retrato dele. PNG quadrado, leve e sem metadados.
  const icone = readFileSync(join(RAIZ, 'site/icone-gabriel-neto.png'));
  assert.equal(icone.toString('latin1', 1, 4), 'PNG');
  assert.deepEqual([icone.readUInt32BE(16), icone.readUInt32BE(20)], [180, 180]);
  assert.ok(icone.length < 80e3, `${icone.length} bytes`);
  assert.doesNotMatch(icone.toString('latin1'), /eXIf|tEXt|iTXt|zTXt/);
  // Bug de 27/12/2026: o corte tirou o queixo. Com a cabeça inteira, perto da base só há gola e fundo, sem pele.
  const px = lerPng(icone);
  const pele = Array.from({ length: 180 }, (_, x) => px(x, 150)).filter(([r, g, b]) => r > 110 && g > 65 && g > b && r > b + 25).length;
  assert.ok(pele < 10, `${pele} pontos de pele perto da base: o queixo foi cortado`);
  // Bug de 27/12/2026: ele ficou puxado para a direita. A cabeça, do cabelo ao queixo, fica no meio.
  const cabeca = [];
  for (let y = 0; y < 150; y++) for (let x = 0; x < 180; x++) { const [r, g, b, a] = px(x, y); if (a > 250 && Math.hypot(r - 138, g - 21, b - 56) > 70) cabeca.push(x); }
  const [esq, dir] = [cabeca.reduce((m, x) => Math.min(m, x), 180), 179 - cabeca.reduce((m, x) => Math.max(m, x), 0)];
  assert.ok(Math.abs(esq - dir) <= 4, `sobra ${esq} à esquerda e ${dir} à direita`);
});

test('sem laranja: nenhuma cor do estilo do site é laranja', () => {
  // Regra do Gabriel (27/12/2026): "Eu não quero laranja." A cor do portfólio é o vinho.
  const matiz = (hex) => {
    const [r, g, b] = [0, 2, 4].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
    const [mx, mn] = [Math.max(r, g, b), Math.min(r, g, b)];
    return { laranja: mx === r && g >= b && mx > .4 && (mx - mn) / mx > .55 && (g - b) / (mx - mn) > .12 && (g - b) / (mx - mn) < .72 };
  };
  for (const c of ['B8400E', 'C2440F', 'F26B2E', 'CF4B14', '7E2A08']) assert.ok(matiz(c).laranja, c);
  for (const c of ['8A1538', 'FF8FA9', 'FFFFFF', '56298C']) assert.ok(!matiz(c).laranja, c);
  for (const f of readdirSync(join(RAIZ, 'site'), { recursive: true }).filter((n) => /\.(css|html)$/.test(n))) {
    const css = ler(`site/${f}`);
    const cores = [...css.matchAll(/#([0-9a-f]{6}|[0-9a-f]{3})(?![0-9a-z])/gi)].map((m) => (m[1].length === 3 ? m[1].replace(/./g, '$&$&') : m[1]));
    assert.deepEqual(cores.filter((c) => matiz(c).laranja), [], f);
  }
  assert.match(ler('site/css/base.css'), /--acento: #8A1538/);
  // Nas demonstrações o fundo é escuro, e uma delas já é vinho: ali o botão é claro.
  assert.match(ler('site/css/demos.css'), /:is\(\.ficha, \.chamada\) \.principal[^}]*background: var\(--claro\)[^}]*color: var\(--texto\)/);
});

test('nas histórias do trabalho, só a da garrafa térmica tem imagem', () => {
  // Regra do Gabriel (27/12/2026): cena ilustrativa que não mostra nada não entra.
  for (const h of [entrada, entradaEn]) {
    const historias = h.match(/<section class="bloco" id="experiencia">[\s\S]*?<\/section>/)[0];
    assert.deepEqual([...new Set([...historias.matchAll(/<img src="([^"]+)"/g)].map((m) => m[1]))], ['/img/cena-cafe.webp']);
  }
});
