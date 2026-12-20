// Testes das páginas (português e inglês): estrutura, acessibilidade básica,
// nada de fora carregando, nenhum formulário e as duas línguas em paridade.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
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
  for (const id of ['conteudo', 'nome', 'projetos', 'ia', 'antes', 'contato']) {
    assert.ok(ids(paginas.pt).includes(id), `seção ${id}`);
  }
  const conta = (h, re) => (h.match(re) || []).length;
  assert.equal(conta(paginas.pt, /<article/g), conta(paginas.en, /<article/g));
  assert.equal(conta(paginas.pt, /<dt>/g), conta(paginas.en, /<dt>/g));
});

test('um único h1, frase central no topo e link de pular para o conteúdo', () => {
  for (const h of Object.values(paginas)) {
    assert.equal((h.match(/<h1/g) || []).length, 1);
    assert.match(h, /class="pular" href="#conteudo"/);
  }
  assert.match(paginas.pt, /Dev full stack em formação\. Estou fazendo o site de um cliente real/);
  assert.match(paginas.en, /Full stack developer in training\. I'm building a website for a real client/);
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

test('a demonstração tem botão de pausa e textos nas duas línguas', () => {
  for (const h of Object.values(paginas)) {
    assert.match(h, /data-acao="pausar" aria-pressed="false"/);
    assert.match(h, /data-acao="rajada"/);
    assert.match(h, /data-texto-pausar="[^"]+" data-texto-continuar="[^"]+" data-texto-rodar="[^"]+"/);
    assert.match(h, /<div class="trilho" aria-hidden="true">/);
  }
});
