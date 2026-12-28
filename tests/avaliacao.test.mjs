// Defeitos achados na avaliação de 27/12/2026. Cada teste impede um deles de voltar.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { ler } from './util.mjs';

const OFICIOS = ['metal', 'moveis', 'vidro', 'portao', 'madeira'];
const entradas = ['site/index.html', 'site/en/index.html'];
const cadence = ['site/cadence/index.html', 'site/en/cadence/index.html'];
const politica = ['site/cadence/privacidade/index.html', 'site/en/cadence/privacy/index.html'];
const demos = OFICIOS.flatMap((o) => [`site/demos/${o}/index.html`, `site/en/demos/${o}/index.html`]);

test('o Cadence tem a mesma versão e as mesmas telas em todas as páginas', () => {
  for (const p of [...entradas, ...cadence]) {
    const h = ler(p);
    assert.deepEqual([...new Set(h.match(/\b2\.\d+\.\d+\b/g))], ['2.1.1'], p);
    assert.match(h, /cadence-grade\.webp[\s\S]*cadence-mes\.webp/, p);
    assert.doesNotMatch(h, /51(?:&nbsp;|\s)test|mais de 50|(?:more than|over) 50/i, p);
  }
});

test('o backup é descrito do mesmo jeito no site e na política', () => {
  for (const [i, p] of [...entradas, ...cadence, ...politica].entries()) {
    assert.match(ler(p), i % 2 ? /one copy per day[^.<]*updated minutes after each change/ : /uma cópia por dia[^.<]*atualizada minutos depois de cada mudança/, p);
  }
});

test('as páginas do Cadence terminam com contato e têm a casinha de voltar', () => {
  for (const p of [...cadence, ...politica]) {
    const h = ler(p);
    assert.match(h, /<footer class="rodape">[\s\S]*href="mailto:gabrielneto\.prod@gmail\.com"/, p);
    assert.match(h, /class="casa"/, p);
  }
});

test('a página de erro usa o visual novo, com barra e contato', () => {
  const h = ler('site/404.html');
  assert.match(h, /href="\/css\/base\.css"/);
  assert.doesNotMatch(h, /style\.css/);
  assert.match(h, /<header class="barra">/);
  assert.match(h, /mailto:gabrielneto\.prod@gmail\.com/);
});

test('toda peça em 3D avisa que é demonstração, também no metal', () => {
  for (const [i, p] of demos.entries()) assert.match(ler(p), i % 2 ? /<p class="aviso">[^<]*Not a client job/ : /<p class="aviso">[^<]*Não é obra de cliente/, p);
});

test('a foto da Sudeste no metal tem o mesmo corte da entrada, sem título pela metade', () => {
  assert.match(ler('site/css/entrada.css'), /\.azul \.telas img \{ aspect-ratio: 1280 \/ 665; object-fit: cover; object-position: top; \}/);
  assert.match(ler('site/css/metal.css'), /\.telas img \{[^}]*aspect-ratio: 1280 \/ 665; object-fit: cover; object-position: top;/);
});

test('link para fora abre em outra aba em todas as páginas', () => {
  for (const p of [...entradas, ...cadence, ...politica, ...demos, 'site/404.html']) {
    for (const a of ler(p).match(/<a\b[^>]*href="https:[^>]*>/g) || []) assert.match(a, /target="_blank" rel="noopener"/, `${p}: ${a}`);
  }
});

test('em inglês, o supermercado tem um nome só', () => {
  assert.doesNotMatch(ler('site/en/index.html'), /Favo Supermarket/);
});

// Site novo da Sudeste (27/12/2026): o portfólio não pode descrever o que saiu de lá.
test('Sudeste: nada do site antigo (formulário, obras separadas por serviço, 49 testes) e a mesma conta de testes em todo lugar', () => {
  const paginas = ['site/index.html', 'site/en/index.html', 'site/carreira/index.html', 'site/en/career/index.html', 'site/demos/metal/index.html', 'site/en/demos/metal/index.html'].map((p) => [p, ler(p)]);
  for (const [p, h] of paginas) assert.doesNotMatch(h, /separad[ao]s? por serviço|Separei as obras|sorted (by|the jobs)|O formulário (escreve|monta)|The form writes|49&nbsp;/, p);
  // Só no trecho da Sudeste: o Cadence tem a conta dele.
  const conta = (p, ini, fim) => ler(p).split(ini)[1].split(fim)[0].match(/(?:mais de|more than) (\d+)&nbsp;(?:automated )?test(?:es|s)\b/)?.[1];
  const contas = [...paginas.slice(0, 2).map(([p]) => conta(p, 'id="sudeste"', '</dialog>')), ...paginas.slice(2, 4).map(([p]) => conta(p, 'id="site"', '</section>'))];
  assert.deepEqual(contas, ['60', '60', '60', '60']);
});

test('Sudeste: as telas declaram o tamanho certo, para a página não pular', () => {
  const tamanho = (f) => { const b = readFileSync(new URL(`../site/img/${f}`, import.meta.url)); return [b.readUInt16LE(26) & 0x3fff, b.readUInt16LE(28) & 0x3fff].join('x'); };
  for (const p of ['site/index.html', 'site/en/index.html', 'site/carreira/index.html', 'site/en/career/index.html', 'site/demos/metal/index.html', 'site/en/demos/metal/index.html']) {
    for (const [, f, w, h] of ler(p).matchAll(/src="\/img\/(sudeste-[\w-]+\.webp)" width="(\d+)" height="(\d+)"/g)) assert.equal(`${w}x${h}`, tamanho(f), `${p}: ${f}`);
  }
});

// Pedido do Gabriel (27/12/2026): o topo e a prévia do link vendem o que ele faz e como pensa, não o emprego atual nem o suporte.
test('apresentação: topo, título e prévia do link sem Poupatempo, supermercado ou suporte; o pessoal fica lá embaixo', () => {
  for (const p of entradas) {
    const h = ler(p);
    const topo = h.split('</head>')[0] + h.split('<section class="abre">')[1].split('</section>')[0];
    assert.doesNotMatch(topo, /Poupatempo|supermercado|supermarket|suporte|support|service center|anime e mang|violão|guitar/i, p);
    // Também saíram, a pedido dele: a história do app, a vaga procurada e o nome de Harvard.
    assert.doesNotMatch(topo, /não me servia|didn’t work for me|vaga|junior|Harvard/i, p);
    assert.match(topo, /CS50/, p);
    assert.ok(h.indexOf('id="fora"') > h.indexOf('class="painel"'), p);
  }
});
