// Portão de CVEs: confere se alguma peça do projeto tem vulnerabilidade conhecida.
//
// O que faz, passo a passo:
// 1. Lê o package-lock.json e lista todos os pacotes npm com a versão exata.
// 2. Pergunta ao OSV.dev (base pública do Google) se algum desses pacotes,
//    naquela versão, tem vulnerabilidade conhecida.
// 3. Baixa o CISA KEV (lista oficial de CVEs que já foram exploradas em ataques).
// 4. Confere também as peças que não são pacotes npm (tools/componentes.json),
//    como a hospedagem, contra o KEV.
// 5. Falha (código de saída 1) se encontrar qualquer CVE aberta. Se a CVE está
//    no KEV, ela aparece como CRÍTICA.
//
// Uso: npm run cves   (precisa de internet; o build do Cloudflare roda isso antes de publicar)
// Se a internet falhar, o portão também falha: na dúvida, não publica.
//
// As funções "puras" (sem internet) são exportadas para os testes em
// tests/cves.test.mjs, que usam respostas de exemplo salvas em tests/exemplos/.

import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export const URL_KEV = 'https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.json';
export const URL_OSV_LOTE = 'https://api.osv.dev/v1/querybatch';
export const URL_OSV_DETALHE = 'https://api.osv.dev/v1/vulns/';
const TEMPO_MAXIMO_MS = 30000;

// Passo 1: lista { nome, versao } de todos os pacotes do package-lock.json (formato 2 ou 3).
export function listarPacotes(lock) {
  const pacotes = [];
  for (const [caminho, info] of Object.entries(lock.packages || {})) {
    if (caminho === '' || !info || !info.version) continue; // "" é o próprio projeto
    const nome = info.name || caminho.split('node_modules/').pop();
    pacotes.push({ nome, versao: info.version });
  }
  return pacotes;
}

// Guarda só o que interessa do KEV: um mapa CVE -> dados, e a versão do catálogo.
export function lerKev(kev) {
  if (!kev || !Array.isArray(kev.vulnerabilities)) throw new Error('Resposta do KEV em formato inesperado');
  const porCve = new Map(kev.vulnerabilities.map((v) => [v.cveID, v]));
  return { versao: kev.catalogVersion, total: kev.vulnerabilities.length, porCve, lista: kev.vulnerabilities };
}

// Passos 2 a 5 sem internet: recebe tudo já baixado e devolve o veredito.
// - pacotes: saída de listarPacotes
// - osvResultados: lista na mesma ordem dos pacotes, cada item com { vulns: [{ id }] }
// - detalhes: mapa id -> { id, aliases: ['CVE-...'], summary }
// - kev: saída de lerKev
// - componentes: lista de tools/componentes.json
export function cruzar({ pacotes, osvResultados, detalhes, kev, componentes }) {
  const achados = [];

  pacotes.forEach((p, i) => {
    for (const v of osvResultados[i]?.vulns || []) {
      const info = detalhes.get(v.id) || { id: v.id, aliases: [] };
      const cves = [info.id, ...(info.aliases || [])].filter((x) => /^CVE-\d{4}-\d+$/.test(x));
      const noKev = cves.filter((c) => kev.porCve.has(c));
      achados.push({
        onde: `${p.nome}@${p.versao}`,
        id: info.id,
        cves,
        critica: noKev.length > 0,
        motivo: noKev.length ? `no CISA KEV: ${noKev.join(', ')}` : 'vulnerabilidade conhecida no OSV',
      });
    }
  });

  for (const c of componentes) {
    const revisadas = new Set(c.cvesRevisadas || []);
    const doFornecedor = kev.lista.filter(
      (v) => v.vendorProject.toLowerCase() === c.kevFornecedor.toLowerCase() && !revisadas.has(v.cveID),
    );
    for (const v of doFornecedor) {
      achados.push({
        onde: `${c.nome} (${c.versao})`,
        id: v.cveID,
        cves: [v.cveID],
        critica: true,
        motivo: `no CISA KEV desde ${v.dateAdded}: ${v.vulnerabilityName}`,
      });
    }
  }

  return { ok: achados.length === 0, achados };
}

// Texto curto para o terminal e para o log de publicação.
export function relatorio({ ok, achados }, { pacotes, kev, componentes }) {
  const linhas = [
    `Portão de CVEs — KEV ${kev.versao} (${kev.total} CVEs exploradas)`,
    `Pacotes npm conferidos: ${pacotes.length} | Outras peças conferidas: ${componentes.length}`,
  ];
  if (ok) {
    linhas.push('Resultado: nenhuma CVE aberta. Pode publicar.');
  } else {
    linhas.push(`Resultado: ${achados.length} CVE(s) aberta(s). NÃO publicar.`);
    for (const a of achados) {
      linhas.push(`- ${a.critica ? 'CRÍTICA' : 'aberta'}: ${a.onde} -> ${a.id} (${a.motivo})`);
    }
  }
  return linhas.join('\n');
}

async function buscarJson(url, opcoes = {}) {
  const resposta = await fetch(url, { ...opcoes, signal: AbortSignal.timeout(TEMPO_MAXIMO_MS) });
  if (!resposta.ok) throw new Error(`${url} respondeu ${resposta.status}`);
  return resposta.json();
}

// Parte com internet: só roda quando o arquivo é chamado direto (npm run cves).
async function principal() {
  const raiz = new URL('..', import.meta.url);
  const lock = JSON.parse(readFileSync(new URL('package-lock.json', raiz), 'utf8'));
  const { componentes } = JSON.parse(readFileSync(new URL('tools/componentes.json', raiz), 'utf8'));
  const pacotes = listarPacotes(lock);

  const kev = lerKev(await buscarJson(URL_KEV));

  let osvResultados = [];
  const detalhes = new Map();
  if (pacotes.length > 0) {
    const lote = await buscarJson(URL_OSV_LOTE, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        queries: pacotes.map((p) => ({ package: { name: p.nome, ecosystem: 'npm' }, version: p.versao })),
      }),
    });
    osvResultados = lote.results || [];
    const ids = new Set(osvResultados.flatMap((r) => (r.vulns || []).map((v) => v.id)));
    for (const id of ids) detalhes.set(id, await buscarJson(URL_OSV_DETALHE + encodeURIComponent(id)));
  }

  const resultado = cruzar({ pacotes, osvResultados, detalhes, kev, componentes });
  console.log(relatorio(resultado, { pacotes, kev, componentes }));
  process.exitCode = resultado.ok ? 0 : 1;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  principal().catch((erro) => {
    console.error(`Portão de CVEs não conseguiu checar (${erro.message}). Na dúvida, não publica.`);
    process.exitCode = 1;
  });
}
