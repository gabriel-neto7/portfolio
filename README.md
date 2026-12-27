# Portfólio — Gabriel Vicente Neto

Site pessoal em português e inglês. Estático, sem framework, publicado no Cloudflare Workers (plano grátis).

| Pasta ou arquivo | O que é |
|---|---|
| `site/` | O site. **Só esta pasta vai para o ar.** |
| `site/index.html`, `site/en/index.html` | Entrada, em português e em inglês. |
| `site/demos/`, `site/en/demos/` | Uma página de demonstração por ofício, com o projeto em 3D. |
| `site/js/entrada.js`, `site/js/ramos.js` | Cartões que abrem como balão e carrossel das demonstrações. |
| `site/carreira/`, `site/en/career/` | Página antiga: hoje os endereços redirecionam para a entrada. |
| `site/cadence/`, `site/en/cadence/` | App Cadence: página do app e política de privacidade, em português e inglês. O login do Google do app aponta para estes endereços: não mudar. |
| `site/js/caixa.js` | Cena do caixa que parou de falar com o servidor: 4 passos, pela rolagem ou por clique. |
| `site/docs/` | Currículo em PDF, em português e em inglês. |
| `site/css/style.css` | Cores, tipografia e layout. |
| `site/_headers` | Cabeçalhos de segurança (o Cloudflare lê e não publica o arquivo). |
| `tests/` | Testes funcionais e de segurança (`node --test`, sem dependências). |
| `tools/checar_cves.mjs` | Portão de CVEs: bloqueia a publicação se alguma peça tiver vulnerabilidade conhecida (OSV + CISA KEV). |
| `tools/testar-entrada.mjs`, `tools/testar-ramos.mjs`, `tools/testar-oficios.mjs` | Testes no Chrome de verdade. O `npm test` roda os três quando há Chrome no computador. |
| `tools/oficina.py`, `tools/pecas.py`, `tools/grandes.py`, `tools/cena_*.py` | Peças e cenas em 3D, feitas no Blender. |
| `SEGURANCA.md` | Regra permanente de segurança e registro de achados. |

## Como foi feito
Eu decido o que entra, escolho o visual, testo e aprovo cada versão. O código foi escrito com o Claude Code, que aparece como coautor nos commits. Todo erro corrigido vira teste, e nenhuma versão sai com teste reprovado: a lista está em `BUGS.md`.

## Comandos
- `npm test` — todos os testes (Node 20+, nada para instalar)
- `npm run cves` — portão de CVEs (precisa de internet)
- `npm run build` — o que a publicação roda: testes + CVEs
- `python3 -m http.server -d site 8080` — ver no computador

Fonte: Bricolage Grotesque (SIL Open Font License, em `site/fonts/`).

No Windows, clone com `git config core.autocrlf false`: com fim de linha CRLF um teste falha.
