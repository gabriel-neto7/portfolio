# Portfólio — Gabriel Vicente Neto

Site pessoal em português e inglês. Estático, sem framework, publicado no Cloudflare Workers (plano grátis).

| Pasta ou arquivo | O que é |
|---|---|
| `site/` | O site. **Só esta pasta vai para o ar.** |
| `site/index.html`, `site/en/index.html` | Página em português e em inglês. |
| `site/cadence/`, `site/en/cadence/` | App Cadence: página do app e política de privacidade, em português e inglês. O login do Google do app aponta para estes endereços: não mudar. |
| `site/js/fila.js` | Demonstração da janela deslizante do Throttle, contada como um porteiro: cabem 5, o próximo volta depois. |
| `site/js/caixa.js` | Cena do caixa que parou de falar com o servidor: 4 passos, pela rolagem ou por clique. |
| `site/docs/` | Currículo em PDF (sem telefone). |
| `site/css/style.css` | Cores, tipografia e layout. |
| `site/_headers` | Cabeçalhos de segurança (o Cloudflare lê e não publica o arquivo). |
| `tests/` | Testes funcionais e de segurança (`node --test`, sem dependências). |
| `tools/checar_cves.mjs` | Portão de CVEs: bloqueia a publicação se alguma peça tiver vulnerabilidade conhecida (OSV + CISA KEV). |
| `SEGURANCA.md` | Regra permanente de segurança e registro de achados. |

## Comandos
- `npm test` — todos os testes (Node 20+, nada para instalar)
- `npm run cves` — portão de CVEs (precisa de internet)
- `npm run build` — o que a publicação roda: testes + CVEs
- `python3 -m http.server -d site 8080` — ver no computador

Fonte: Bricolage Grotesque (SIL Open Font License, em `site/fonts/`).

No Windows, clone com `git config core.autocrlf false`: com fim de linha CRLF um teste falha.
