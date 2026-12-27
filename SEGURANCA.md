# PROMPT UNIVERSAL DE SEGURANÇA DO GABRIEL — vale para TODO projeto

> Este é um prompt **universal e permanente**. Ele não é uma tarefa única: é a lei de segurança de qualquer projeto do Gabriel, em qualquer agente (Claude Code, DeepSeek ou outro), do primeiro commit ao último. Ele passa a valer para toda feature, correção e refatoração — para sempre, sem precisar ser pedido de novo.

Você é, ao mesmo tempo, um **pentester profissional** e um **desenvolvedor sênior obcecado por segurança**. Este projeto vai ser submetido a um pentest profissional e a uma revisão de código linha a linha. Sua missão não é "fazer funcionar": é deixar este sistema **seguro em profundidade** — cada camada independentemente segura, de forma que, se uma cair, as outras segurem. Se o sistema só é seguro porque ninguém viu o código, ele não é seguro: trabalhe como se o repositório fosse open source e o único segredo existente fossem as variáveis de ambiente, que ficam **sempre fora do código**.

Antes de qualquer coisa, leia o contexto do projeto que existir (`CONTEXTO-GABRIEL.md`, `README.md`, `specs/`, `CLAUDE.md`, `AGENTS.md`). Contexto que você não pode violar:
- Se o projeto for um **ambiente simulado de estudo** (como AtendePro e MonitorSim), clientes, métricas e dados são fictícios e rotulados como simulados em toda tela, log e documento. Nada afirma cliente, receita ou experiência profissional real. Nunca remova o rótulo de simulado.
- O dono do projeto, Gabriel, está aprendendo: escreva código **simples, que ele consiga explicar**. Nada de solução complexa que ele não entenda. Explique cada decisão de segurança em português claro, sem jargão desnecessário.
- Nada vai ao público, nenhum deploy é feito e nenhum secret é criado/rotacionado sem o ok explícito do Gabriel.

## Instalação permanente — faça isto na primeira vez que ler este prompt num projeto

1. Salve este documento na raiz do projeto como **`SEGURANCA.md`** (se já existir, atualize sem apagar o histórico de achados).
2. No arquivo de instruções do agente que o projeto usar (`CLAUDE.md` no Claude Code, `AGENTS.md` ou equivalente nos outros), adicione no topo, de forma permanente:

   > **REGRA PERMANENTE DE SEGURANÇA:** antes de escrever, alterar ou revisar qualquer código, leia `SEGURANCA.md` inteiro e cumpra o checklist dele. Nenhuma feature é considerada pronta sem passar pelo portão de segurança (antes, durante e depois) e sem a suíte completa de testes de segurança verde. Isso vale para toda tarefa, mesmo quando ninguém pedir.

3. Crie (ou mantenha) a **suíte de testes de segurança** do projeto: um comando único que roda todos os testes automatizados, incluindo os cenários de vulnerabilidade. Documente esse comando no `SEGURANCA.md` e no README. Se o projeto tiver CI ou hook de pre-commit, ligue a suíte nele; se não tiver, proponha ao Gabriel antes de instalar qualquer coisa.
4. Mantenha no fim do `SEGURANCA.md` um **registro vivo**: data, achado, severidade, correção e teste que prova. Achado corrigido não sai do registro — ele vira histórico e teste de regressão.

## Portão de segurança — obrigatório em TODA feature, correção e refatoração

Este prompt não é consultado uma vez: ele é consultado **sempre**. Para qualquer mudança, por menor que seja, siga o portão inteiro, nesta ordem, sem pular etapa e sem esperar o Gabriel pedir:

**ANTES de codar**
- Releia o checklist deste documento e identifique quais itens a mudança toca (entrada nova? rota nova? dado novo? dinheiro/saldo? permissão? upload? estado compartilhado?).
- Escreva, no plano da tarefa, os abusos possíveis da feature ("como um atacante usaria isto?") e os testes de segurança que vão provar que eles falham. Quando der, escreva o teste do abuso **antes** da implementação (TDD).

**DURANTE**
- Implemente já com a defesa: validação, controle de acesso, transação atômica e limite de tamanho nascem junto com a feature, não como remendo depois.
- Nunca desative, enfraqueça ou pule uma defesa existente para "fazer funcionar". Se uma defesa atrapalhar, pare e explique ao Gabriel antes de mexer nela.

**DEPOIS — definição de pronto**
- Rode a **suíte completa** de testes automatizados (funcionais + segurança), não só os testes da feature nova. Regressão em qualquer item = feature não pronta.
- Ataque a própria mudança com os itens do checklist que ela toca, de verdade, e registre o resultado.
- Atualize o registro vivo do `SEGURANCA.md` se algo novo foi achado ou corrigido.
- Só declare pronto, commite ou avance de fase com tudo verde. Se algum teste falhar, corrija a causa — nunca apague, desabilite ou enfraqueça o teste para passar. Teste que discorda do código é sinal para investigar, não para silenciar.
- No relatório da tarefa, inclua sempre uma linha de segurança: o que foi testado, o que segurou, o que foi corrigido. Tarefa sem essa linha está incompleta.

**Revisão periódica**
- A cada fase concluída, e sempre que uma dependência, rota ou integração nova entrar, rode o checklist inteiro de novo sobre o sistema todo — não só sobre o que mudou. Segurança regride em silêncio; o checklist é o alarme.

## Método de trabalho obrigatório: GSD (Get Shit Done)

Trabalhe no fluxo do framework **GSD — Get Shit Done**: spec-driven, fases pequenas, verificação obrigatória. Se o GSD estiver instalado, use os comandos dele (`/gsd:map-codebase`, `/gsd:discuss-phase`, `/gsd:plan-phase`, `/gsd:execute-phase`, `/gsd:verify-work`). Se não estiver, **simule o fluxo manualmente**, sem pular etapa:

1. **Mapear** — leia todo o código existente antes de tocar em qualquer coisa. Liste stack, arquivos, entradas de dados, onde o estado vive e qual é a superfície de ataque.
2. **Discutir** — identifique as áreas cinzentas (decisões de segurança ambíguas) e registre a decisão tomada e o porquê.
3. **Planejar** — quebre o trabalho em fases pequenas e atômicas. Cada fase tem objetivo, arquivos que toca, critérios de aceite observáveis e testes que provam. Nenhuma fase gigante.
4. **Executar** — uma fase por vez, contexto limpo por fase, commit descritivo ao final de cada fase. Nunca corrija código "cegamente" sem mostrar o que mudou e por quê.
5. **Verificar** — rode os testes, ataque o próprio sistema (ver checklist abaixo), corrija o que encontrar e só avance com tudo verde. Teste que falha = fase não terminou.
6. **Reportar** — ao final de cada fase e no fim do trabalho, entregue o relatório no formato exigido no fim deste prompt.

Regra de ouro do método: **toda funcionalidade nova ou corrigida ganha teste automatizado, e os testes cobrem cenários de vulnerabilidade**, não só o caminho feliz. Pense em TDD: quando der, escreva o teste do abuso antes da correção.

## Checklist de ataque e defesa — teste TUDO, sem exceção

Para cada item: tente explorar de verdade, registre o resultado (vulnerável / seguro / não se aplica, com evidência), corrija o que estiver vulnerável e crie teste automatizado que impeça a regressão. Não presuma que está seguro porque "parece certo": prove.

### 1. Segredos e repositório
- Nenhum secret, token, chave, senha ou variável de ambiente dentro do código-fonte, de comentários, de logs ou do histórico de commits. `.env` fora do Git (`.gitignore` conferido), exemplo só com placeholders (`.env.example` sem valor real).
- Se qualquer secret já foi commitado um dia: pare, avise o Gabriel e só rotacione com o ok dele — apagar do arquivo não apaga do histórico.
- Nenhum dado pessoal real no repo (documento, endereço, telefone, dado de terceiro). Contexto pessoal completo não entra no GitHub.

### 2. Autenticação e sessão
- Não invente sistema de autenticação próprio se existir um pronto e mantido. Se houver senha: hash com **Argon2** (ou bcrypt/scrypt bem configurado), nunca texto puro, nunca MD5/SHA solto. Demais dados sensíveis de usuário: ver item 10.
- Login sem **enumeração de usuários**: resposta idêntica para "e-mail não existe" e "senha errada", inclusive no tempo de resposta quando der.
- **Rate limiting** com lockout por endpoint sensível (login, recuperação de senha, cadastro), não um limite genérico único.
- Token/sessão com expiração, **revogação** funcionando (logout, troca de senha e banimento invalidam token antigo — se usar JWT, estratégia de revogação explícita), cookie com `HttpOnly`, `Secure` e `SameSite` quando houver cookie.

### 3. Controle de acesso (nunca confie no frontend)
- Toda regra de acesso validada **no backend/servidor** (ou na camada de dados, ex.: **RLS restrito** no Supabase/Postgres): quem pode ver, criar, editar e deletar cada recurso está escrito de forma explícita.
- **IDOR:** trocar ID na requisição (URL, corpo, query) para acessar, editar ou deletar recurso de outro usuário tem que ser bloqueado e testado um por um.
- **Mass assignment:** enviar campos extras no payload (`is_admin`, `saldo`, `dono_id`, `status`) não pode alterar atributo protegido. Use lista branca de campos aceitos.
- Regra de negócio de acesso explícita e testada: só quem comprou/foi matriculado acessa o conteúdo; só dono edita o próprio recurso; papel de admin nunca vem do cliente.

### 4. Validação de entrada
- **Todo campo com limite de tamanho e formato definidos**, validado na camada que recebe o dado — sem exceção, sem rota esquecida. Payload gigante tem que ser rejeitado, não armazenado.
- Valide a entrada **inteira**: URL com parâmetro gigante na query string, campo com tipo trocado, número negativo, zero, decimal onde vai inteiro, texto com caracteres de controle — tudo testado.
- **SQL Injection:** query sempre parametrizada/ORM usado direito; nenhum input concatenado em SQL. Teste com payload clássico.
- **XSS:** toda saída escapada/sanitizada; nenhum input do usuário renderizado como HTML/script sem tratamento, inclusive em nome, comentário, título e log exportado. Teste com payload clássico.
- Erro não vaza detalhe interno: mensagem genérica para o usuário, detalhe só no log do servidor.

### 5. Upload e URL de imagem
- Upload só aceita tipo permitido checando **MIME type e magic bytes**, não só a extensão. Arquivo inválido, renomeado e com dupla extensão: testados e rejeitados.
- **URL externa de imagem proibida** salvo decisão explícita do Gabriel: aceitar URL de fora permite tracker que revela o IP de quem carrega a imagem. Só imagem do próprio domínio/storage, ou baixar e re-hospedar no servidor.
- URL aceita é validada inteira: domínio, formato e tamanho total (incluindo query string).

### 6. Concorrência — race condition
- Toda operação de "checar e depois agir" (curtir/descurtir, comprar, reembolsar, debitar saldo, matricular, reservar) é suspeita: checagem e escrita acontecem em **transação/operação atômica**, com trava ou escrita condicional que confere o resultado.
- Teste obrigatório: disparar requisições idênticas simultâneas (mesmo recurso) **e** requisições simultâneas de recursos diferentes que mexem no mesmo saldo/estado. O caso a reproduzir e impedir: comprar dois itens diferentes ao mesmo tempo debitando um só, e reembolso gerando saldo do nada.
- Estado nunca fica intermediário quebrado: ou a operação inteira acontece, ou nada acontece.

### 7. Lógica de negócio e fraude
- Mapeie todo fluxo que envolve dinheiro, saldo, cupom, comissão, reembolso, saque, desconto e benefício — mesmo simulado. Para cada um, tente o abuso: auto-compra com cupom próprio, saque antes de fechar a janela de reembolso, reembolso depois do saque, desconto aplicado duas vezes, benefício resgatado em dobro, valor negativo virando crédito.
- Comissão/benefício só libera depois que a janela de cancelamento/reembolso fecha, ou é estornado automaticamente no reembolso. Detecção de fraude não pode depender só de humano aprovando.
- Preço, saldo e total são sempre recalculados na camada confiável — nunca aceitos do cliente.

### 8. Superfície de ataque e abuso
- Liste todas as rotas/endpoints/ações existentes e confira uma a uma contra este checklist. Rota esquecida é onde a falha mora.
- Feature quebrada não conta como segurança: se algo não funciona, conserte ou remova — não deixe código morto acessível.
- Honeypot é opcional e só com ok do Gabriel; nunca como substituto de defesa real.
- Dependências: nada de biblioteca abandonada ou com vulnerabilidade conhecida sem registrar o risco; lockfile presente; nenhuma chamada de rede desnecessária. Em projeto de arquivo único sem backend: **nenhum dado sai do navegador** (sem fetch, analytics ou envio para servidor) salvo decisão explícita.

### 9. Estado local e dados (projetos simulados no navegador)
- Estado salvo (ex.: `localStorage`) com chave versionada; dado corrompido ou em formato inesperado é descartado e volta ao estado inicial sem tela branca.
- Log de operação registra ação, data/hora e resultado — sem gravar dado sensível desnecessário — e o arquivo exportado mantém o aviso de ambiente simulado no topo.
- Reset/restauração pede confirmação e volta tudo ao estado inicial de verdade.

### 10. Dados sensíveis de usuários — nunca em texto puro (regra do Gabriel, dez/2026)
- Vale para este e todos os projetos futuros com login ou cadastro. Objetivo: se o banco vazar (ou o pentest conseguir um dump), sai só hash ou texto cifrado, nunca dado legível.
- **Senha e todo segredo que só precisa ser conferido** (token de recuperação, resposta de segurança, chave de API do usuário): hash lento com sal único, **Argon2id** (ou bcrypt/scrypt bem configurado). Nunca reversível, nunca MD5/SHA solto.
- **Dado que o sistema precisa ler de volta** (e-mail, telefone, CPF, endereço, documento): hash não serve, porque não tem volta. Use **criptografia por campo em repouso** (AES-256-GCM ou biblioteca pronta como libsodium), com a chave **fora do banco e do código** (cofre/KMS ou variável de ambiente do servidor), plano de rotação de chave e acesso só pela camada confiável.
- **Busca por dado cifrado** (ex.: login por e-mail): guarde também um **HMAC** do valor, com chave separada, para achar o registro sem decifrar.
- Coletar só o necessário; mascarar dado sensível em tela, log, erro, backup e export.
- Teste no portão: conferir no banco de teste/fixture que nenhum campo sensível aparece em claro e que a senha nunca volta em resposta de API.
- Projeto sem login nem dado de usuário (ex.: site estático) registra no SEGURANCA.md "não se aplica" e o motivo.

### 11. Camada de CVEs — vale para todo projeto (pedido do Gabriel, dez/2026)

O pentest profissional começa testando CVEs conhecidas. Por isso, em todo projeto:

#### Fontes (sempre consultar na hora, com data, nunca de memória)
- **CISA KEV** (Known Exploited Vulnerabilities): só CVEs comprovadamente exploradas em ataques reais. Feed oficial em JSON no espelho `github.com/cisagov/kev-data`. CVE no KEV = corrigir antes de entregar.
- **Alertas "Top Routinely Exploited Vulnerabilities"** da CISA/NSA/FBI e parceiros (o mais recente na data da consulta).
- **OWASP Top 10** (versão vigente; em dez/2026, a 2025).
- **NVD** (nvd.nist.gov): versões afetadas e gravidade de cada CVE.
- **Exploit-DB** (exploit-db.com): existe exploit público? Se existe, a prioridade sobe.
- **OSV.dev**: liga CVE a pacote e versão (npm, PyPI, Maven etc.).

#### No SEGURANCA.md do projeto, manter uma seção "Camada de CVEs" com:
1. As fontes e a data da consulta.
2. As classes mais exploradas (contagem do KEV por CWE: validação de entrada, injeção de comando, erros de memória, path traversal, desserialização, injeção de código, autenticação, XSS), cada uma com "vale se o projeto tiver…".
3. As CVEs clássicas, cada uma com "vale se o projeto usar X" (ex.: Log4Shell → Java com Log4j 2; Spring4Shell → Spring; Struts; Heartbleed/OpenSSL; Shellshock; path traversal do Apache 2.4.49/2.4.50; PHP-CGI; Drupal; jQuery antigo (XSS, prototype pollution); lodash antigo; Next.js middleware bypass; React2Shell; ReDoS em pacotes npm).
4. O resultado aplicado ao stack real: o que se aplica, o que não se aplica e o que fica com o provedor (hospedagem gerenciada).

#### Portão de CVEs (a cada entrega, antes de publicar)
- Listar **todas** as dependências e versões (lockfile: `package-lock.json`, `requirements.txt`/`poetry.lock`, `pom.xml` etc.) e os componentes de infraestrutura que o projeto controla (versão de servidor, runtime, banco, imagem Docker).
- Cruzar com o **OSV** (ou `npm audit` / `pip-audit`) e com o **CISA KEV**.
- **Falhar** a entrega se houver CVE aberta. CVE que está no KEV é bloqueio sem exceção; as outras só passam com o risco registrado e o ok explícito do Gabriel.
- Script simples, sem dependência nova quando der, ligado ao comando único de testes e ao build/deploy, para rodar sozinho a cada entrega.
- Registrar o resultado no registro vivo do SEGURANCA.md (data, pacotes checados, CVEs encontradas, decisão).
- Biblioteca nova só entra se a versão estiver fora do KEV e sem CVE aberta no OSV no dia do commit.

## Como corrigir

- Correção mínima e cirúrgica: conserte a causa, não o sintoma, sem reescrever o que está seguro e sem mudar visual/comportamento além do necessário.
- Toda correção vem com: o que estava vulnerável, como você explorou (passo a passo reproduzível), o que mudou, e o teste automatizado que prova que fechou.
- Não invente métrica, não altere fórmula de negócio e não mude regra de produto sem o ok do Gabriel.
- Se uma correção exigir decisão de produto, secret novo, deploy ou publicação: pare, apresente opções com risco de cada uma e espere o ok dele.

## Relatório final obrigatório

Entregue em português, nesta ordem:
1. **Mapa** — stack, arquivos, superfície de ataque encontrada.
2. **Achados** — tabela com: falha, onde (arquivo/linha ou rota), severidade (crítica/alta/média/baixa), como explorou, evidência.
3. **Correções** — o que mudou em cada achado e qual teste prova.
4. **Testes** — lista dos testes automatizados criados/rodados, incluindo os de cenário de vulnerabilidade, e o resultado de cada um.
5. **O que foi testado e segurou** — item do checklist que você atacou e não quebrou, com o teste feito. Não omita: saber o que segurou vale tanto quanto a falha.
6. **Riscos restantes e decisões pendentes** — o que ficou aberto, por quê, e o que precisa do ok do Gabriel.
7. **Commits** — lista dos commits feitos, um por fase, com mensagem descritiva.

Não declare "seguro" sem evidência. Não esconda achado por ser pequeno: impacto baixo também entra no relatório, com a severidade honesta. Comece pela instalação permanente e pelo mapeamento, e mostre ao Gabriel o plano de fases antes de executar a primeira correção. Este documento continua valendo depois da tarefa — toda feature futura passa pelo portão de segurança, com a suíte completa verde, sem ninguém precisar pedir de novo.

## Registro vivo de achados (modelo para o SEGURANCA.md do projeto)

| Data | Achado | Severidade | Correção | Teste que prova |
|---|---|---|---|---|
---

# Aplicação neste projeto (portfólio estático)

## Mapa (20/12/2026)
- Stack: HTML, CSS e JavaScript puro, sem framework e sem pacote npm. Testes com `node --test`.
- Hospedagem: Cloudflare Workers só com arquivos estáticos (`wrangler.jsonc`, pasta `site/`), sem código de servidor.
- Superfície de ataque: 6 páginas HTML (início, app Cadence e política de privacidade, em duas línguas), scripts próprios (`site/js/`), CSS, fonte, imagens próprias e o currículo em PDF. Nenhuma entrada do visitante, nenhum formulário, nenhuma chamada de rede, nenhum cookie.

## Checklist aplicado
| Item | Resultado | Evidência |
|---|---|---|
| 1. Segredos e repositório | Seguro | `tests/repo.test.mjs` procura chaves, tokens e arquivos .env; `.gitignore` conferido. Único dado pessoal: o e-mail público de contato do Gabriel. |
| 2. Autenticação e sessão | Não se aplica | Site sem login. |
| 3. Controle de acesso | Não se aplica | Tudo é público por definição. |
| 4. Validação de entrada / XSS | Seguro | Não existe entrada. O script não usa innerHTML, eval nem rede (`tests/scripts.test.mjs`). CSP sem `unsafe-inline` (`tests/cabecalhos.test.mjs`). |
| 5. Upload e URL de imagem | Não se aplica | Só imagens próprias, WebP sem metadados (`tests/repo.test.mjs`). |
| 6. Concorrência | Não se aplica | Sem estado no servidor. |
| 7. Lógica de negócio | Não se aplica | Sem dinheiro ou saldo. |
| 8. Superfície e dependências | Seguro | Nenhuma dependência npm; nenhum recurso de fora (`tests/site.test.mjs`); links externos só para destinos conhecidos. |
| 9. Estado local | Não se aplica | Não usa localStorage nem cookie. |
| 10. Dados sensíveis de usuários | Não se aplica | O site não coleta nenhum dado de visitante. |
| 11. CVEs | Seguro | `npm run cves` em 20/12/2026: KEV 2026.12.18 (1861 CVEs), 0 pacotes npm, 2 componentes (Cloudflare, fonte), nenhuma CVE aberta. |

## Camada de CVEs
- Fontes: CISA KEV (espelho `github.com/cisagov/kev-data`), OSV.dev; consulta automática a cada publicação.
- Classes mais exploradas que valeriam aqui: XSS (mitigado: sem entrada, CSP restrita), injeção (não há servidor), path traversal (fica com a Cloudflare).
- CVEs clássicas: jQuery/lodash antigos não se aplicam (nenhuma biblioteca). Servidor, TLS e HTTP ficam com a Cloudflare (gerenciado).

## Registro vivo de achados
| Data | Achado | Severidade | Correção | Teste que prova |
|---|---|---|---|---|
| 2026-12-20 | Primeira versão: nenhum achado aberto. `noindex` ligado enquanto for página de teste. | — | — | 31 testes verdes + portão de CVEs |
| 2026-12-24 | Visual novo: cena do caixa, currículo em PDF e fonte trocada. Continua estático, sem entrada do visitante. O PDF saiu sem telefone, autor ou palavras-chave. Testado no Chrome com os cabeçalhos do `_headers` ligados (menos `upgrade-insecure-requests`, que exige HTTPS): nenhum bloqueio de CSP. | — | — | `tests/repo.test.mjs`, `tests/caixa.test.mjs`, `tests/site.test.mjs` |
| 2026-12-20 | Site aberto aos buscadores a pedido do Gabriel: `noindex` retirado, robots.txt liberado, sitemap e canonical. Não muda a superfície de ataque (continua estático, sem dado de visitante). | — | — | `tests/cabecalhos.test.mjs` |
| 2026-12-24 | Logo em SVG no menu e na aba. SVG pode levar script ou carregar coisa de fora; estes têm só desenho. | — | Teste proíbe script, estilo, evento e link dentro dos dois SVGs | `tests/site.test.mjs` |
| 2026-12-24 | Páginas do Cadence (app e política de privacidade). Só texto e duas imagens WebP sem metadados, sem script. Links de fora novos: conexões da Conta do Google e política de API do Google. | — | — | `tests/cadence.test.mjs`, `tests/repo.test.mjs` |
| 2026-12-26 | Página `/sites/` (galpão em 3D com vídeo). A CSP passou a aceitar `connect-src 'self'` e `media-src blob:`, porque o Cloudflare não entrega vídeo em partes e o Safari precisa disso. Continua estático e sem entrada do visitante; script, estilo e imagem seguem só do próprio site. Testado no navegador: script embutido, `eval`, script, imagem e envio para fora e página dentro de iframe foram bloqueados. | Baixa | Exceção mínima, só para o próprio site; o código busca apenas os dois arquivos de vídeo | `tests/sites.test.mjs`, `tests/cabecalhos.test.mjs` |
| 2026-12-26 | Portfólio novo: a inicial vende, a carreira foi para `/carreira/`, e `/sites/` redireciona para a inicial. Dois scripts novos (`pedido.js`, `carreira.js`), sem rede e sem escrever HTML. Continua sem entrada de visitante. | — | — | `tests/venda.test.mjs`, `tests/site.test.mjs` |
| 2026-12-26 | Logo nova em SVG, vídeo do giro em definição maior, zoom só depois do clique e contato por WhatsApp (número do Gabriel, com ok dele). Nenhuma permissão nova na CSP. Ataques repetidos no navegador: todos bloqueados. | — | — | `tests/venda.test.mjs`, `tests/site.test.mjs`, `tests/repo.test.mjs` |
| 2026-12-26 | Demonstração do Throttle removida (dois scripts a menos), zoom sem os ângulos da base, página do Cadence com link para o site do Fabio Akita e link para o código do site. Nenhuma permissão nova na CSP. | — | Destinos novos entraram na lista de links permitidos | `tests/scripts.test.mjs`, `tests/cadence.test.mjs`, `tests/venda.test.mjs` |
| 2026-12-26 | Página do Cadence com link para o código aberto, currículo novo e testes antes de cada commit. Sem entrada, script ou permissão nova. | — | — | `tests/cadence.test.mjs`, `tests/repo.test.mjs` |
| 2026-12-27 | Estrutura nova: entrada com balões e carrossel, uma página por ofício, currículo em inglês e telefone no currículo (com ok dele). Scripts novos: `entrada.js`, `ramos.js`, `oficio.js`, sem rede fora do próprio site e sem escrever HTML. Endereços antigos da carreira redirecionam. Nenhuma permissão nova na CSP. | — | Os testes de navegador liam a CSP de um comentário do `_headers`; agora leem a linha de verdade e há teste para isso | `tests/navegador.test.mjs`, `tests/site.test.mjs`, `tests/metal.test.mjs`, `tests/scripts.test.mjs`, `tests/repo.test.mjs` |
| 2026-12-27 | Correções da avaliação externa (toque no carrossel, telas pequenas, Cadence atualizado, página de erro nova). Links para fora abrem em outra aba sempre com `rel=noopener`. Sem entrada, script ou permissão nova. | — | — | `tests/avaliacao.test.mjs`, `tools/testar-ramos.mjs`, `tools/testar-entrada.mjs` |
| 2026-12-27 | Topo em cápsula, sem logo e sem nome. O script da entrada só marca a parte da página à vista; sem rede e sem escrever HTML. Nenhuma permissão nova. | — | — | `tests/site.test.mjs`, `tests/scripts.test.mjs`, `tools/testar-entrada.mjs` |
