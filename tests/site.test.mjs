// Testes das páginas (português e inglês): estrutura, acessibilidade básica,
// nada de fora carregando, nenhum formulário e as duas línguas em paridade.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { ler, SITE } from './util.mjs';

const paginas = { pt: ler('site/index.html'), en: ler('site/en/index.html') };
const ids = (h) => [...h.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]);

test('cada página declara a língua certa e aponta para a outra versão', () => {
  assert.match(paginas.pt, /<html lang="pt-BR">/);
  assert.match(paginas.en, /<html lang="en">/);
  for (const h of Object.values(paginas)) {
    assert.match(h, /hreflang="pt-BR" href="\/"/);
    assert.match(h, /hreflang="en" href="\/en\/"/);
  }
  assert.match(paginas.pt, /class="idioma" href="en\/"/);
  assert.match(paginas.en, /class="idioma" href="\.\.\/"/);
});

test('português e inglês têm as mesmas seções, na mesma ordem', () => {
  assert.deepEqual(ids(paginas.pt), ids(paginas.en));
  for (const id of ['conteudo', 'inicio', 'site', 'suporte', 'python', 'contato']) {
    assert.ok(ids(paginas.pt).includes(id), `seção ${id}`);
  }
  const conta = (h, re) => (h.match(re) || []).length;
  for (const re of [/<section/g, /<h2/g, /<li/g, /<svg/g, /<a /g, /<button/g]) {
    assert.equal(conta(paginas.pt, re), conta(paginas.en, re), String(re));
  }
});

test('um único h1, frase central no topo e link de pular para o conteúdo', () => {
  for (const h of Object.values(paginas)) {
    assert.equal((h.match(/<h1/g) || []).length, 1);
    assert.match(h, /class="pular" href="#conteudo"/);
  }
  const titulo = (h) => h.match(/<h1[^>]*>([\s\S]*?)<\/h1>/)[1].replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
  assert.equal(titulo(paginas.pt), 'Tiro site do papel, dou suporte e sei vender.');
  assert.equal(titulo(paginas.en), 'I get sites built, I do tech support and I can sell.');
});

test('sem script ou estilo embutido, sem formulário, sem recurso de fora', () => {
  for (const h of Object.values(paginas)) {
    assert.doesNotMatch(h, /<script(?![^>]*\bsrc=)/, 'script embutido');
    assert.doesNotMatch(h, /<style|\sstyle="/, 'estilo embutido');
    assert.doesNotMatch(h, /\son[a-z]+="/, 'evento embutido');
    assert.doesNotMatch(h, /<form|<input|<textarea|<iframe/, 'formulário ou iframe');
    // O canonical é só o endereço oficial da página (não carrega nada), por isso fica de fora.
    for (const m of h.replace(/<link rel="canonical"[^>]*>/g, '').matchAll(/<(?:script|link|img)\b[^>]*\s(?:src|href)="([^"]+)"/g)) {
      assert.doesNotMatch(m[1], /^(https?:)?\/\//, `recurso de fora: ${m[1]}`);
    }
  }
});

test('todo arquivo citado pelas páginas existe na pasta publicada', () => {
  for (const [lingua, h] of Object.entries(paginas)) {
    const pasta = lingua === 'pt' ? SITE : join(SITE, 'en');
    const locais = [...h.matchAll(/(?:src|href|srcset)="([^"]+)"/g)]
      .flatMap((m) => m[1].split(',').map((x) => x.trim().split(/\s+/)[0]))
      .filter((u) => !/^(https?:|mailto:|#|\/)/.test(u) && !u.endsWith('/'));
    assert.ok(locais.length >= 8);
    for (const u of locais) assert.ok(existsSync(join(pasta, u)), `não existe: ${u}`);
  }
  assert.ok(existsSync(join(SITE, '404.html')));
});

test('imagens com texto alternativo e tamanho declarado', () => {
  for (const h of Object.values(paginas)) {
    for (const img of h.match(/<img\b[^>]*>/g) || []) {
      assert.match(img, /\salt="[^"]{20,}"/, 'alt descritivo');
      assert.match(img, /width="\d+" height="\d+"/, 'tamanho declarado');
    }
  }
});

test('links de fora só por HTTPS e para destinos conhecidos', () => {
  const permitidos = /^(https:\/\/(github\.com\/gabriel-neto7|www\.linkedin\.com\/in\/gabrielneto7\/|sudeste-site\.gabrielneto-prod\.workers\.dev\/)|mailto:gabrielneto\.prod@gmail\.com$)/;
  for (const h of Object.values(paginas)) {
    for (const m of h.matchAll(/<a\b[^>]*href="([^"#][^"]*)"/g)) {
      const u = m[1];
      if (!/^[a-z]+:/i.test(u)) continue; // link interno (en/, ../)
      assert.match(u, permitidos, `link inesperado: ${u}`);
    }
  }
});

test('a demonstração do Throttle tem pausa, rajada, 5 espaços e textos nas duas línguas', () => {
  for (const h of Object.values(paginas)) {
    assert.match(h, /<button[^>]*data-acao="pausar"/);
    assert.match(h, /<button[^>]*data-acao="rajada"/);
    assert.match(h, /data-texto-pausar="[^"]+" data-texto-continuar="[^"]+"/);
    assert.equal((h.match(/data-espaco/g) || []).length, 5);
    assert.match(h, /<div class="pista" aria-hidden="true">/);
  }
});

test('a cena do caixa tem 4 passos em botão e o texto deles aparece sem JavaScript', () => {
  for (const h of Object.values(paginas)) {
    const passos = [...h.matchAll(/<button[^>]*data-ir="(\d)"[^>]*><b>[^<]+<\/b><span>[^<]{10,}<\/span>/g)].map((m) => m[1]);
    assert.deepEqual(passos, ['1', '2', '3', '4']);
    assert.match(h, /data-passo="3"/, 'passo inicial');
    assert.equal((h.match(/aria-current="step"/g) || []).length, 1);
  }
});

test('contadores que mudam sozinhos não são anunciados sem parar pelo leitor de tela', () => {
  for (const h of Object.values(paginas)) assert.doesNotMatch(h, /<output|aria-live|role="status"/);
});

test('diz que o site da Sudeste foi feito com Claude Code e não promete além disso', () => {
  assert.match(paginas.pt, /feito com Claude Code e conduzido por mim/);
  assert.match(paginas.en, /Built with Claude Code and led by me/);
});

test('o currículo baixa de verdade: link com download e PDF na pasta publicada', () => {
  for (const h of Object.values(paginas)) {
    assert.equal((h.match(/href="(?:\.\.\/)?docs\/Curriculo-Gabriel-Neto\.pdf" download/g) || []).length, 2);
  }
  assert.equal(readFileSync(join(SITE, 'docs', 'Curriculo-Gabriel-Neto.pdf')).toString('ascii', 0, 5), '%PDF-');
});

test('a logo fica no menu com o nome como texto alternativo, e também na aba', () => {
  assert.match(paginas.pt, /<strong><a href="#inicio"><img src="marca\.svg" width="58" height="57" alt="Gabriel Neto, voltar ao início"><\/a><\/strong>/);
  assert.match(paginas.en, /<strong><a href="#inicio"><img src="\.\.\/marca\.svg" width="58" height="57" alt="Gabriel Neto, back to the top"><\/a><\/strong>/);
  // O navegador guarda o ícone da aba pelo nome do arquivo. Trocou o desenho? Troque o nome também.
  for (const p of ['index.html', 'en/index.html', '404.html', 'cadence/index.html', 'cadence/privacidade/index.html', 'en/cadence/index.html', 'en/cadence/privacy/index.html']) {
    assert.match(ler(`site/${p}`), /<link rel="icon" href="(\/|\.\.\/)?icone-dragao\.svg"/, p);
  }
  for (const arquivo of ['site/marca.svg', 'site/icone-dragao.svg']) {
    const svg = ler(arquivo);
    assert.match(svg, /^<svg [^>]*viewBox=/, arquivo);
    // Só desenho: SVG pode levar script ou puxar coisa de fora, então isso fica proibido.
    assert.doesNotMatch(svg, /<script|<style|<text|<image|<foreignObject|\son[a-z]+=|href=|url\((?!#)/i, arquivo);
  }
});
