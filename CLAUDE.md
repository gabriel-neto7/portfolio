> **REGRA PERMANENTE DE SEGURANÇA:** antes de escrever, alterar ou revisar qualquer código, leia `SEGURANCA.md` inteiro e cumpra o checklist dele. Nenhuma feature é considerada pronta sem passar pelo portão de segurança (antes, durante e depois) e sem a suíte completa de testes de segurança verde. Isso vale para toda tarefa, mesmo quando ninguém pedir.

> **EXCEÇÃO DESTE PROJETO (Gabriel, 25/12/2026):** na reformulação com a vitrine de sites, a suíte de segurança e o pentest rodam uma vez, com tudo construído e aprovado, **antes** de qualquer push para a `main` (que publica sozinho). Durante a construção, não rodar a cada mudança.

# Portfólio do Gabriel Vicente Neto

Site estático pessoal: `/` é a entrada (carreira, projetos e demonstrações), `/demos/<ofício>/` são as páginas que vendem para cada ofício, `/cadence/` é o app e `/en/...` é a versão em inglês. `/carreira/` redireciona para `/`; `/sites/` está reservado para sites à venda. Projeto do Gabriel, que está aprendendo a programar: código simples, que ele consiga explicar.

## Regras do projeto
- Mudança grande, função nova e correção de bug (com o seu teste) vão por pull request, e o Merge é do Gabriel, ou do assistente quando ele autorizar explicitamente. Coisa menor, como teste avulso, texto ou troca de imagem, vai direto (regra dele, 26/12/2026). Aqui, o Merge na `main` publica o site.
- Nada de código novo sem o Gabriel aprovar o briefing antes (briefing no segundo cérebro: `Work/Portfolio/Briefing Portfólio.md`; visual vigente em `Work/Portfolio/Visuais 23-12/modelo-2.html`).
- Não inventar números, clientes, depoimentos ou credenciais. Tudo que está no site tem fonte.
- Português e inglês sempre juntos: mudou uma página, muda a outra (o teste de paridade confere).
- Só a pasta `site/` é publicada. Sem servidor, sem banco, sem scripts, fontes ou imagens de terceiros, sem cookies.
- Commits com a linha "Co-Authored-By" do Claude (pedido do Gabriel, 26/12/2026; antes, desde 20/12, era sem).
- Nada vai ao público, nenhum deploy e nenhum segredo sem ok do Gabriel.

## Comandos
- Testes (funcionais + segurança): `npm test`
- Portão de CVEs: `npm run cves`
- Publicação roda: `npm run build` (testes + CVEs)
- Ver no computador: `python3 -m http.server -d site 8080`
