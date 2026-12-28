// Testes do repositório: segredos, dados pessoais, .gitignore e imagens limpas.
import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync, readdirSync } from 'node:fs';
import { relative, basename, join } from 'node:path';
import { RAIZ, SITE, ler, listarArquivos, infoWebp } from './util.mjs';

const textos = listarArquivos()
  .filter((f) => /\.(html|css|js|mjs|json|jsonc|md|txt|svg)$/.test(f) || basename(f) === '.gitignore' || basename(f) === '_headers')
  .filter((f) => !f.endsWith('OFL-Bricolage-Grotesque.txt'))
  .map((f) => ({ nome: relative(RAIZ, f), texto: readFileSync(f, 'utf8') }));

test('nenhum arquivo de segredo no projeto (.env, chaves, credenciais)', () => {
  for (const f of listarArquivos()) {
    const nome = basename(f);
    assert.ok(!/^\.env(\..*)?$/.test(nome) || nome === '.env.example', `arquivo .env: ${nome}`);
    assert.ok(!/\.(pem|key|p12|pfx)$/.test(nome) && !/^credentials.*\.json$/.test(nome), `arquivo de chave: ${nome}`);
  }
});

test('nenhum segredo dentro do código ou dos documentos', () => {
  const padroes = [
    /-----BEGIN [A-Z ]*PRIVATE KEY-----/,
    /\bAKIA[0-9A-Z]{16}\b/,
    /\bgh[pousr]_[A-Za-z0-9]{30,}\b/,
    /\bgithub_pat_[A-Za-z0-9_]{30,}\b/,
    /\bsk-[A-Za-z0-9_-]{20,}\b/,
    /\bAIza[0-9A-Za-z_-]{35}\b/,
    /\bxox[abprs]-[A-Za-z0-9-]{10,}\b/,
    /(senha|password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['"][^'"\s]{6,}['"]/i,
  ];
  for (const { nome, texto } of textos) {
    for (const p of padroes) assert.doesNotMatch(texto, p, `possível segredo em ${nome}`);
  }
});

test('nenhum dado pessoal além do contato público (sem CPF, telefone ou outro e-mail)', () => {
  for (const { nome, texto } of textos) {
    assert.doesNotMatch(texto, /\b\d{3}\.\d{3}\.\d{3}-\d{2}\b/, `CPF em ${nome}`);
    assert.doesNotMatch(texto, /\(?\b\d{2}\)?\s?9\d{4}-?\d{4}\b/, `telefone em ${nome}`);
    // Único telefone público: o WhatsApp do Gabriel, com ok dele em 26/12/2026.
    for (const m of texto.matchAll(/wa\.me\/(\d+)/g)) assert.equal(m[1], '5516997376869', nome);
    const emails = [...texto.matchAll(/[\w.+-]+@[\w-]+(\.[\w-]+)*\.[a-z]{2,}\b/gi)].map((m) => m[0])
      .filter((e) => e !== 'gabrielneto.prod@gmail.com');
    assert.deepEqual(emails, [], `e-mail inesperado em ${nome}`);
  }
});

test('.gitignore protege .env e chaves', () => {
  const gi = ler('.gitignore').split('\n');
  for (const linha of ['.env', '.env.*', '*.pem', '*.key', '.wrangler/', 'node_modules/']) assert.ok(gi.includes(linha), linha);
});

test('imagens publicadas são WebP sem metadados (sem GPS, câmera ou data)', () => {
  const pasta = join(SITE, 'img');
  for (const f of readdirSync(pasta)) {
    assert.match(f, /\.webp$/);
    const info = infoWebp(join(pasta, f));
    assert.equal(info.temMetadados, false, f);
    // As fotos do galpão são ampliadas pela página, então vão até 1600 px.
    assert.ok(info.largura <= (f.startsWith('galpao-') ? 1600 : 1280), f);
  }
});

test('a pasta de documentos publica só o currículo nas duas línguas, sem autor nem palavras-chave escondidas', () => {
  const pasta = join(SITE, 'docs');
  assert.deepEqual(readdirSync(pasta), ['Curriculo-Gabriel-Neto.pdf', 'Gabriel-Neto-Resume.pdf']);
  for (const f of readdirSync(pasta)) assert.doesNotMatch(readFileSync(join(pasta, f), 'latin1'), /\/(Author|Keywords|Subject)\s*[(<]/);
});

// Pedido do Gabriel (27/12/2026): o currículo do site acompanha os projetos. O texto do PDF é comprimido, então quem confere a letra é o pdftotext do PC.
test('currículo do site: dev na frente, conta de testes atual e sem "feito com Claude Code", nas duas línguas', (t) => {
  for (const f of ['Curriculo-Gabriel-Neto.pdf', 'Gabriel-Neto-Resume.pdf']) {
    const r = spawnSync('pdftotext', ['-enc', 'UTF-8', join(SITE, 'docs', f), '-'], { encoding: 'utf8' });
    if (r.error) return t.skip('sem pdftotext nesta máquina');
    const texto = r.stdout.replace(/\s+/g, ' ');
    assert.doesNotMatch(texto, /feito com Claude Code|built with Claude Code|conduzido por mim|led by me|\b(49|51) (testes|automated)/i, f);
    assert.equal(texto.match(/mais de 60 testes|more than 60 automated tests/gi)?.length, 2, f);
    // Dev vem primeiro, com atendimento, suporte e treinamento como prova logo depois, e a IA aparece como auxílio, nas palavras do Gabriel.
    const sobre = texto.split(/SOBRE|ABOUT/)[1].split(/PROJETOS|PROJECTS/)[0];
    assert.match(sobre, /vaga de desenvolvedor júnior|junior developer job/, f);
    assert.match(sobre, /25 (?:a|to) 40/, f);
    assert.match(sobre, /com auxílio de ferramentas de IA|with the help of AI tools/, f);
    assert.doesNotMatch(texto, /IA escrevendo o código|AI writing the code|Throttle/i, f);
    assert.ok(texto.search(/PROJETOS|PROJECTS/) < texto.search(/EXPERIÊNCIA|EXPERIENCE/), f);
  }
});

test('toda fonte publicada tem a licença ao lado e está na lista do portão de CVEs', () => {
  const arquivos = readdirSync(join(SITE, 'fonts'));
  assert.deepEqual(arquivos.sort(), ['OFL-Bricolage-Grotesque.txt', 'bricolage-grotesque-latin.woff2', 'bricolage-vitrine.woff2']);
  assert.match(ler('tools/componentes.json'), /Bricolage Grotesque/);
});
