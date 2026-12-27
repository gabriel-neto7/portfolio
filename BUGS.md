# Bugs

Todo bug encontrado entra aqui com o resultado errado, o certo e o teste que impede a volta. O número será o mesmo da issue no GitHub.

## Regras
1. Escreva o teste e **veja reprovar** antes de corrigir.
2. **Falha de segurança só entra aqui, e na issue, depois de corrigida.**
3. Nada de dado pessoal: exemplo e print são sempre inventados.

Os bugs corrigidos antes de 26/12/2026 estão no histórico de commits.

## Corrigidos
| Nº | Data | Tipo | Resultado errado | Resultado certo | Teste |
|---|---|---|---|---|---|
| 1 | 2026-12-26 | uso | No cartão das demonstrações, arrastar com o mouse puxava a foto da peça, e a bandeja não girava | A bandeja gira e troca de peça | `arrastar para a esquerda`, em `tools/testar-ramos.mjs` |
| 3 | 2026-12-27 | uso | No carrossel, tocar numa peça que não era a da frente não fazia nada: nas do lado, no celular, e nas do fundo, em qualquer tela | Tocar na peça traz ela para a frente | `celular: toque na peça` e `computador: clique na peça`, em `tools/testar-ramos.mjs` |
| 4 | 2026-12-27 | visual | Em 320 px a entrada estourava para o lado; em 768 px o nome encostava no menu; em notebook de 1366x768 o carrossel não cabia na tela | Tudo cabe, sem um texto por cima do outro | `não estoura para o lado` e `o nome não encosta no menu`, em `tools/testar-entrada.mjs`; `cabe inteiro numa tela`, em `tools/testar-ramos.mjs` |
| 5 | 2026-12-27 | conteúdo | Páginas em desacordo: versão, telas e backup do Cadence desatualizados, foto da Sudeste com título cortado, página de erro com o visual antigo | Mesma informação e mesmo visual em todas as páginas | `tests/avaliacao.test.mjs` |

## Abertos
| Nº | Data | Tipo | Resultado errado | Resultado esperado |
|---|---|---|---|---|
