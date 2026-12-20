// Testes do portão de CVEs (tools/checar_cves.mjs), sem internet:
// usam respostas de exemplo salvas em tests/exemplos/.
import test from 'node:test';
import assert from 'node:assert/strict';
import { ler } from './util.mjs';
import { listarPacotes, lerKev, cruzar, relatorio, URL_KEV, URL_OSV_LOTE } from '../tools/checar_cves.mjs';

const json = (caminho) => JSON.parse(ler(caminho));
const kev = lerKev(json('tests/exemplos/kev-amostra.json'));
const osv = json('tests/exemplos/osv-respostas.json');
const detalhes = new Map(Object.entries(osv.detalhes));
const componentesDoProjeto = json('tools/componentes.json').componentes;

test('o projeto de verdade não tem nenhum pacote npm hoje', () => {
  assert.deepEqual(listarPacotes(json('package-lock.json')), []);
});

test('lista pacotes e versões de um package-lock', () => {
  assert.deepEqual(listarPacotes(json('tests/exemplos/lock-com-pacotes-antigos.json')), [
    { nome: 'jquery', versao: '3.4.1' },
    { nome: 'lodash', versao: '4.17.15' },
  ]);
});

test('sem pacotes e sem componente no KEV: o portão deixa publicar', () => {
  const r = cruzar({ pacotes: [], osvResultados: [], detalhes: new Map(), kev, componentes: componentesDoProjeto });
  assert.equal(r.ok, true);
  assert.match(relatorio(r, { pacotes: [], kev, componentes: componentesDoProjeto }), /nenhuma CVE aberta/);
});

test('jQuery antigo (CVE no KEV) é bloqueio CRÍTICO; lodash antigo (fora do KEV) também bloqueia', () => {
  const pacotes = listarPacotes(json('tests/exemplos/lock-com-pacotes-antigos.json'));
  const r = cruzar({ pacotes, osvResultados: osv.lote.results, detalhes, kev, componentes: [] });
  assert.equal(r.ok, false);
  const jquery = r.achados.find((a) => a.onde === 'jquery@3.4.1');
  const lodash = r.achados.find((a) => a.onde === 'lodash@4.17.15');
  assert.equal(jquery.critica, true);
  assert.match(jquery.motivo, /CVE-2020-11023/);
  assert.equal(lodash.critica, false);
  assert.deepEqual(lodash.cves, ['CVE-2019-10744']);
  assert.match(relatorio(r, { pacotes, kev, componentes: [] }), /NÃO publicar/);
});

test('peça fora do npm (ex.: hospedagem) com CVE no KEV bloqueia, a não ser que esteja revisada', () => {
  const comp = [{ nome: 'Peça de teste', versao: '1.0', kevFornecedor: 'FornecedorDeTeste', cvesRevisadas: [] }];
  assert.equal(cruzar({ pacotes: [], osvResultados: [], detalhes: new Map(), kev, componentes: comp }).ok, false);
  const revisada = [{ ...comp[0], cvesRevisadas: ['CVE-0000-0001'] }];
  assert.equal(cruzar({ pacotes: [], osvResultados: [], detalhes: new Map(), kev, componentes: revisada }).ok, true);
});

test('resposta do KEV em formato estranho faz o portão falhar (na dúvida, não publica)', () => {
  assert.throws(() => lerKev({}), /formato inesperado/);
  assert.throws(() => lerKev(null), /formato inesperado/);
});

test('o portão só fala com endereços oficiais e fixos (KEV no GitHub da CISA e OSV)', () => {
  assert.equal(new URL(URL_KEV).hostname, 'raw.githubusercontent.com');
  assert.match(URL_KEV, /\/cisagov\/kev-data\//);
  assert.equal(new URL(URL_OSV_LOTE).hostname, 'api.osv.dev');
});

test('o portão está ligado: npm run cves existe e a publicação roda testes + portão antes', () => {
  assert.equal(json('package.json').scripts.cves, 'node tools/checar_cves.mjs');
  assert.equal(json('package.json').scripts.build, 'npm test && npm run cves');
});
