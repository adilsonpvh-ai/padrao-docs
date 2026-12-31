# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e versões em [SemVer](https://semver.org/lang/pt-BR/).

## [1.11.0] - 2026-12-31

### Adicionado
- Tamanho (`SIZ001`, `SIZ002`): aviso para instrução do agente (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `copilot-instructions.md`) acima de 200 linhas, `AGENTS.md` acima de 32 KiB (orçamento do Codex), `SKILL.md` acima de 500 linhas e doc de `docs/` acima de 400 linhas (referência deste padrão; `--ignore SIZ002`). O aviso traz o plano de divisão: o arquivo vira roteador (até 25 linhas) e as seções `##` grandes vão para uma pasta. `INDEX.md`, `work/`, ADR, `superpowers/` e `operations/erros.md` ficam de fora.
- Local (`LOC001`, `LOC002`, `LOC003`): aviso para `.md` solto na raiz do repositório, dentro do código (`src/`, `app/`, `lib/`... só em pasta com código nela ou abaixo: conteúdo de site em `src/content/` não conta) ou em `docs/` fora da pasta do seu tipo (`docs/api/` é livre), com o destino da seção 1. O limite de 32 KiB do `AGENTS.md` conta os bytes do arquivo, com `\r\n`, mas é por arquivo: o Codex soma a cadeia da raiz até a pasta de trabalho. As 200 linhas vêm do Claude Code e valem por analogia para `AGENTS.md`, `GEMINI.md` e `copilot-instructions.md`. Um `CLAUDE.md` que é link para o `AGENTS.md` não gera aviso em duplicidade (cada arquivo real é medido uma vez). A falha do `graphify` mostra a última linha do erro dele.
- `--graphify`: roda `graphify update .` antes de auditar quando o graphify está no PATH. Só com a flag; o hook, o `--affected` e o `--apontar` o recusam, e ele não roda se houver link para fora do projeto nem link dentro de `graphify-out/`. Sem o graphify, ou se ele falhar, avisa no stderr e a auditoria segue.

### Corrigido
- Hook: a leitura do projeto (a foto de arquivos) agora desiste aos 15 s (o hook é morto aos 20 s); antes, em disco lento, ele podia ser morto sem nunca gravar o estado.
- Hook: a limpeza de estado antigo não aborta mais a gravação do estado quando outra sessão apaga o mesmo arquivo ao mesmo tempo.
- `graph.json` com milhares de níveis de aninhamento vira o achado `GRF001`, não um traceback.

### Alterado
- Quem usa `--strict` passa a ver os avisos novos: `--ignore SIZ,LOC` os desliga.

## [1.10.3] - 2026-12-27

### Corrigido
- Segurança: um symlink relativo com `..` alcançado através de uma junção agora conta como fora do projeto, porque o Windows pode calcular o destino de outro jeito.

## [1.10.2] - 2026-12-27

### Corrigido
- Segurança: a auditoria ainda podia acessar um link de rede com a pasta escrita `Docs` (no Windows) ou com um link que saía da raiz do projeto e voltava. Agora nenhuma checagem consulta um caminho sem antes provar, pelo texto dos links, que ele fica no projeto; a varredura inicial só serve para recusar cedo. Alvo de link com `..` depois de um nome (`a/../b`) conta como fora.

## [1.10.1] - 2026-12-27

### Corrigido
- Segurança: um link de rede escapava da recusa quando ficava em pasta ignorada (`build`, `node_modules` etc.) dentro de `docs/`, ou era alcançado por um link interno que apontava para ela. A varredura passou a olhar também essas pastas. Link local para fora em pasta ignorada continua sem recusar.
- Segurança: o `--graph` que apontava para dentro do projeto através de um link acessava o alvo antes de julgar o link.

### Alterado
- Um link interno em `docs/` para uma pasta que tem link para fora agora também recusa a auditoria: no Windows ela entrava nessa pasta pelo atalho.

## [1.10.0] - 2026-12-27

### Adicionado
- `--apontar`: cria o `docs/work/handoff.md` que falta e faz `AGENTS.md` (Codex, Cursor, Antigravity) e `CLAUDE.md` apontarem para ele, sem reescrever o que existe. Também pede no `AGENTS.md` que o `README.md` da raiz fique em dia e põe nele o link para `docs/INDEX.md`. Não cria um segundo handoff em projeto que já o guarda em outro lugar; `--mesmo-assim` dispensa a suspeita vinda de texto livre.
- A skill confere o `README.md` da raiz contra o código quando roda, e o Stop o cobra quando muda o que ensina a instalar ou rodar.
- O hook sugere o `--apontar` ao abrir a sessão quando falta o handoff ou a instrução.

### Corrigido
- Segurança: a auditoria e o `--affected` seguiam link e caminho do `graph.json` para fora do projeto e podiam repetir na saída conteúdo alheio. Link para fora em `docs/`, ou link de rede, agora recusa a auditoria; no código, o link não é lido.
- Segurança: a auditoria podia não terminar com uma regex do catálogo ou numa linha muito longa. Há limite de 300 s e quatro regex lentas foram corrigidas.
- Segurança: nome de arquivo do repositório podia virar outro comando do GitHub Actions, no `--format github`, no texto ou no stderr.
- Hook: o prazo vale também na busca de códigos de erro (10 s) e a cobrança parcial sem nada a cobrar aparece uma vez por sessão.

## [1.9.3] - 2026-12-27

### Corrigido
- O Stop passava dos 20 s e era morto sem cobrar quando muitos arquivos mudavam num projeto com muitos docs. Ele agora procura cada doc uma vez, só roda a regex onde o nome aparece e para de ler aos 12 s: a cobrança sai marcada como parcial e a conta recomeça dali.
- Estado de sessão cortado ou inválido calava o hook até o fim da sessão; agora é refeito, e a gravação é atômica.
- `.output/`, `.expo/`, `.yarn/`, `Pods/`, `.dart_tool/` e `.terraform/` não contam como código mudado. Outra pasta gerada ainda conta, mesmo que esteja no `.gitignore`.
- A frase sobre o handoff na cobrança saía entre aspas, como se fosse nome de arquivo.

### Alterado
- Link dentro de `docs/` continua desligando o hook, mas agora ele avisa ao abrir a sessão.
- As linhas do handoff entram no contexto marcadas com `>`, para não se passarem por texto do hook.
- O bloco "pronto para colar" da seção 17 manda rodar `--affected` só em repositório de confiança.

## [1.9.2] - 2026-12-27

### Corrigido
- Segurança: quem usa 1.9.0 ou 1.9.1 deve atualizar. O `--hook` roda sozinho e chamava `git` na pasta aberta; numa pasta recebida pronta (zip, cópia), o `.git` podia fazê-lo executar comando (inclusive pelo git-lfs do sistema, apesar da 1.9.1), acessar pasta de rede ou ler fora do projeto. O `--hook` agora não usa `git` nem abre processo: compara data e tamanho dos arquivos, sem seguir link simbólico nem junção.
- A regex de "Padrão dos códigos" do catálogo podia travar o hook; nele vale sempre o padrão da seção 16. Regex internas lentas em linha muito longa (célula do INDEX, literal sozinho, código de erro repetido) também foram corrigidas.
- O handoff e os nomes de arquivo chegam ao agente sem caracteres de controle ou invisíveis e sem `<`; nome com espaço vai entre aspas, e a cobrança avisa que nome de arquivo não é instrução. Ela também não sugere mais o `--affected`.
- `--affected` e a auditoria anulam todo filtro do Git e não rodam hooks do repositório, mas continuam usando `git`: são para repositório de confiança.

### Alterado
- A abertura da sessão não lista mais os docs do código sem commit; para isso há o `--affected`.
- O hook vale também em projeto sem Git. `git checkout` ou `pull` durante a sessão conta como mudança. Acima de 20.000 arquivos, ele não cobra.

## [1.9.1] - 2026-12-27

### Corrigido
- Segurança: o `--hook` da 1.9.0 podia executar comando definido pelo próprio repositório ao abrir a sessão, via filtro do `.git/config` ou hook de `.git/hooks`. Atualize. Vale para pasta com `.git` recebido de terceiros (zip, cópia); `git clone` não traz esses arquivos.
  - Com filtro local, o hook não roda `git status`: entrega só o protocolo e o handoff.
  - Todo `git` do verificador roda sem hooks, fsmonitor, verificação de assinatura, busca pela rede, regravação do índice nem entrada em submódulos.
- O `--hook` só lê arquivo de dentro do projeto (ignora link para fora e arquivo acima de 2 MB), procura `docs/` só até a raiz do Git e limpa os nomes de arquivo antes de pô-los no contexto.

## [1.9.0] - 2026-12-26

### Adicionado
- `docs_check.py --hook`: o padrão age sem ninguém chamar a skill, em projeto com `docs/INDEX.md`. No `SessionStart` entram no contexto o protocolo, o handoff e os docs a conferir. No `Stop`, se o código mudou na sessão e o doc afetado ou o handoff não mudou, o agente é cobrado uma vez.
- `hooks/hooks.json`: o plugin já liga os dois hooks. A seção 17 traz o trecho para quem instala como skill.

### Alterado
- Descrição da skill reescrita para disparar em mais pedidos (atualizar docs, retomar pelo handoff, projeto novo).
- O roteiro do catálogo de erros saiu da célula da tabela do SKILL.md para uma lista própria.

### Corrigido
- Segurança: o verificador chamava `git` pelo nome, o que no Windows pode executar um `git.exe` da pasta verificada. Agora usa só pasta absoluta do `PATH` e desliga o `core.fsmonitor` do repositório.
- A descrição do SKILL.md não era YAML válido (`: ` em texto sem aspas).

## [1.8.1] - 2026-12-22

### Corrigido
- CON003: `> Fonte: src/a.ts e/ou src/b.ts` acusava "e/ou" como caminho inexistente, e um ponto final colado ao caminho (`src/a.ts.`) também. Conectivos (`e/ou`, `and/or`, `n/a`, `s/n`) e a pontuação final são ignorados.
- RBK002: `**Testado em:** 2026-11-30` (negrito) virava erro "sem data válida". O RBK001 também aceita a forma em negrito.
- HND003 e WRK003: data com formato certo e valor impossível (`2026-13-45`) passava calada como "de hoje". Agora avisa.
- Pasta de terceiros dentro de `docs/` (`node_modules`, `.venv`, `dist` de um site Docusaurus/MkDocs) deixou de ser lida e cobrada do INDEX (IDX004, CON001 e outros em massa) e deixou de custar tempo na varredura.

## [1.8.0] - 2026-12-13

### Adicionado
- `docs/work/handoff.md` (modelo 7.6): ponto de retomada para a próxima sessão, com estado, próximo passo e bloqueios. É `[V]`, até 40 linhas, sobrescrito a cada atualização. O verificador avisa quando falta (HND001), passa de 40 linhas (HND002) ou está sem data ou com mais de 30 dias (HND003). Só aviso, para não quebrar repositórios que já estavam conformes.
- AGT004: avisa quando o AGENTS.md/CLAUDE.md não cita o handoff num projeto que tem o arquivo.
- Seção 17 traz o protocolo automático do agente: ler handoff e INDEX no início, achar código pelo grafo, rodar `--affected` depois de alterar código e reescrever o handoff ao parar. Faz o agente documentar sem pedido, lendo só o necessário. Traz também um hook SessionStart opcional (sintaxe conferida na documentação do Claude Code) que põe o handoff e `--affected` no contexto sem depender de o agente obedecer.
- Nota de equipe na seção 9: handoff versionado conflita em PRs paralelos; reescrever ao mergear.

## [1.7.1] - 2026-12-12

### Alterado
- A instalação recomendada passa a ser como skill, chamada com `/padrao-docs`. O README traz um comando para macOS, Linux ou Git Bash e outro para PowerShell; o mesmo comando atualiza. O plugin continua disponível, mas o Claude Code sempre põe o nome do plugin na frente (`/padrao-docs:padrao-docs`).

## [1.7.0] - 2026-12-12

### Adicionado
- `--format sarif` gera um relatório SARIF 2.1.0 para o GitHub Code Scanning. Mantém os códigos de saída e respeita `--ignore` e `--strict`.
- `--affected` lista os docs a conferir para o código alterado e ainda não commitado: doc da capacidade (dados, contratos, UI, segurança), setup, runbook de release, catálogo de erros e qualquer doc que cite o arquivo. Marca [D] ou [N], respeita n/a e pendente do INDEX e aceita `--format text` ou `json`.

### Corrigido
- O aviso de código alterado sem commit (GRF005) lê o caminho antigo de arquivos renomeados, arquivos novos em pastas novas e caminhos de monorepo a partir da pasta verificada.
- CON002 indica a linha do link, ignora exemplos em blocos cercados por tils ou crases e verifica destinos com título, consulta, espaços entre sinais de menor e maior ou parênteses simples.
- Arquivos removidos do disco que ainda estão no índice do Git deixam de contar como presentes.
- CAP001 prioriza evidências de caminho, mesmo quando três imports aparecem antes. Um teste com `apps/web`, `apps/api` e `packages/ui` cobre o caso e a leitura de `docs/` na raiz.

## [1.6.1] - 2026-12-09

Correções de uma revisão da skill e do verificador.

### Corrigido
- **Layout antigo:** criar `docs/INDEX.md` ou o template de ADR, como o NUC001 manda, não desfaz mais o layout numerado. Antes isso virava MIG001/MIG002 em cascata.
- Só nome do mapa da seção 10 conta como layout antigo. `docs/work/12-reuniao.md` e planos em `superpowers/` não disparam mais MIG001/MIG003.
- **Doc equivalente noutro layout:** não vale mais em `modules/`, `architecture/adr/`, `superpowers/`, `work/` nem `api/`. Exemplo: `docs/api/errors.md`, de códigos HTTP, deixa de virar o catálogo. O INDEX vale só em `docs/INDEX.md`.
- **Catálogo de erros:**
  - chamada quebrada em linhas (`throw new AppError(\n 'AUTH-001'`) agora é vista: para literal sozinho na linha, contam também as 2 de cima;
  - `code` vale como palavra ou fim de nome (`reasonCode`, `error_code`) e `fail` só no começo de palavra, então `encode`, `decode` e `failover` não marcam a linha como de erro;
  - siglas curtas (`ES-001`, `PS-100`, `MD-001`) voltam a contar como código;
  - status do gRPC (`NOT_FOUND`, `INTERNAL`...) só são ignorados quando o arquivo ou as linhas próximas falam de status, gRPC ou Firestore, tanto em texto quanto em membro de enum;
  - "Onde ocorre" aceita `./src/a.ts`, `src\a.ts`, `a.ts:12` e pasta (`src/`), sem ERR004 falso;
  - a seção "Erros sem código" aceita `##` ou `###`, termina no próximo título e compara caminhos inteiros, não pedaços de texto;
  - cabeçalho `**Código**` é reconhecido; tabela dentro de bloco de código (fechado só por cerca igual à de abertura) e `\|` em célula não quebram mais a leitura;
  - `ferro.py` e `terror.ts` não são mais tratados como arquivo de erros; `AppErrors.cs` passa a ser;
  - `FooTest.java` e `FooSpec.kt` ficam fora da varredura.
- **SKILL.md:**
  - descrição com 969 caracteres, abaixo do limite de 1.024;
  - versão no frontmatter;
  - `erros` na lista de docs [D];
  - o passo do catálogo agora diz o que o verificador mostra sem `erros.md`, que é preciso trocar a regex de exemplo do modelo e que o ERR006 mostra até 5 linhas por arquivo.
- **Spec:**
  - a Regra 1 ganhou a linha "Códigos de erro";
  - a §16 diz que a migração ignora todos os ADRs, documenta OUT000 e as exclusões do padrão;
  - o modelo de INDEX usa `pendente (T-12)` e não se contradiz mais.

### Mantido
- Regex inválida em "Padrão dos códigos" continua como ERR005. Separar num código próprio fica para uma versão maior, porque o CONTRIBUTING só permite mudar código de achado nela.

## [1.6.0] - 2026-12-09

### Adicionado
- **Catálogo de erros**: o novo doc `docs/operations/erros.md` (modelo 7.5, tipo [D]) é o único lugar dos códigos de erro do sistema. Cada linha diz o que o código significa, onde ocorre (o arquivo entre crases), a causa provável e o que fazer. Uma seção "Erros sem código" registra os pontos que lançam erro sem código e a decisão sobre cada um. Ele entra na seção 3 (capacidade), na 9 (conteúdo mínimo) e no modelo do INDEX.
- O verificador acha os códigos de erro em qualquer linguagem:
  - texto entre aspas numa linha de erro (`throw`, `raise`, `Error`, `code`, `panic`...);
  - membro de enum em arquivo de erros (`errors.ts`, `erros.py`, `error_codes.go`).
- O padrão da busca vem da linha "Padrão dos códigos" do catálogo. Sem essa linha, vale `AUTH-001`, `E1001` e `MAIUSCULAS_COM_SUBLINHADO`, excluindo nomes de algoritmo e códigos de terceiros, como os status do gRPC.
- Novos achados:
  - `ERR001`: há códigos de erro e não há catálogo;
  - `ERR002`: código fora do catálogo, com a indicação de arquivo e linha;
  - `ERR003`: código do catálogo que não existe mais;
  - `ERR004`: "Onde ocorre" não aponta para onde o código está;
  - `ERR005`: linha incompleta ou regex inválida;
  - `ERR006`: erro lançado sem código (`new Error("...")`, `raise X("...")`, `panic`, `errors.New`) fora de "Erros sem código".
- Testes e fixtures ficam fora da varredura.

### Mudou
- Os códigos de saída de CLI saem do `trd.md` e vão para o `erros.md` (regra 1).

## [1.5.1] - 2026-12-03

### Corrigido
- O verificador não acusa mais "lugar errado" em projeto que usa outro layout de docs/:
  - **Layout numerado antigo inteiro** (`01-onboarding.md`...): vira um aviso só, `MIG003`. Antes, eram um erro por arquivo e um erro por citação válida a esses arquivos (93 erros num projeto real).
  - **Doc em outro lugar dentro de `docs/`**: o núcleo e as capacidades aceitam o equivalente em qualquer pasta, com ou sem número na frente. `11-trd.md` conta como `trd.md`, e uma pasta `docs/deploy/` conta como runbook de release.
  - **Migração pela metade**: continua sendo erro.
- `MIG002` ignora todos os ADRs, não só o 0001, porque o ADR que registra a migração pode ter qualquer número.

## [1.5.0] - 2026-12-01

### Adicionado
- `references/organizar-pastas.md`: roteiro para reorganizar um projeto existente em backend, frontend e `public/`, com uma pasta por feature (login, menu, pedidos...). Diz o que é cada camada (`public/` é só arquivo estático e público), quando separar e quando não separar, onde fica o menu, como descobrir as features pelo código (comunidades do graphify, rotas, banco, menu) e como mover sem quebrar (branch, `git mv` em commit separado, referências, build verde, ADR).
- SKILL.md: rota e exemplo para esse pedido; a seção 15 da especificação aponta para o roteiro.

## [1.4.0] - 2026-11-30

### Adicionado
- `CON006` função citada entre crases num doc descritivo (`calcularJuros()`) que não existe mais no grafo nem no código. Chamadas de biblioteca usadas no código não são acusadas.
- `COB002` nós mais conectados do grafo (até 5, com 5+ conexões) que não aparecem no `overview.md` nem num ADR. Nomes genéricos (`init`, `main`, `render`...) e nomes repetidos em 3+ arquivos ficam de fora.
- `GRF005` grafo gerado no HEAD, mas com código alterado e ainda não commitado.
- Amostra de grafo real gerado pelo graphify (`tests/fixtures/grafo-real.json`), para os testes pegarem mudança de formato.

### Medido antes de publicar
- Em dois projetos reais (o maior com cerca de 3.300 nós no grafo): o falso positivo de `init()` repetido em cada página foi eliminado; restou um aviso plausível.

## [1.3.0] - 2026-11-30

### Adicionado
- Modelos prontos para copiar em `skills/padrao-docs/assets/templates/` (INDEX, ADR, runbook, INDEX de módulo), gerados da seção 7 por `tools/gerar_templates.py`. Um teste falha se divergirem da seção 7.
- README: perguntas frequentes e comparação com Diátaxis, arc42, spec-kit e "só README".
- `SECURITY.md` e modelos de issue (bug do verificador, proposta de mudança no padrão).
- SKILL.md: partir dos modelos e o que fazer quando outra skill (PRD, ADR) escreve o conteúdo.
- Regra 1: `.specify/` (spec-kit) e `_bmad-output/` (BMAD) como pastas de plano/spec de ferramenta.

### Mudou
- A seção 15 (pastas do código por tipo) passou para `references/pastas-por-tipo.md`; a especificação principal caiu de 899 para cerca de 750 linhas. O título e a numeração da seção 15 continuam no índice.
- Os modelos usam nomes planos (`adr-0000-template.md`...) porque pastas fundas estouram o limite de caminho do Windows dentro do cache de plugins.

## [1.2.0] - 2026-11-30

### Adicionado
O verificador passou a conferir regras do padrão que antes só estavam no texto:
- `CON004` overview sem a seção "Onde roda" (seção 5).
- `CON005` caminho citado entre crases que não existe mais (só caminhos cuja pasta de topo existe no repositório).
- `RBK002` cabeçalho de runbook copiado sem preencher ou "Testado em" sem data válida; `RBK003` runbook sem `Risco:` ou `## Rollback`.
- `ADR003` Status fora da lista; `ADR004` data do modelo não preenchida.
- `IDX006` n/a sem motivo; `IDX007` pendente sem tarefa; `IDX008` INDEX com mais de 80 linhas.
- `WRK002` "Armadilhas vigentes" acima de 30 linhas; `WRK003` espelho de tarefas com mais de 30 dias.
- `MOD003` INDEX de módulo sem `Escopo:`/`Código:` ou acima de 25 linhas.
- `NOM001` nome de doc com acento, maiúscula, espaço ou `_`; `NOM002` `.gitkeep` em `docs/`.
- `AGT003` CLAUDE.md e AGENTS.md juntos sem a linha `@AGENTS.md`.
- Links em estilo referência (`[nome]: ./caminho.md`) entram na checagem de link quebrado.
- Testes para regras antigas que só tinham caso negativo (IDX003, IDX004, IDX005, CON001, WRK001, AGT001, AGT002).

### Mudou
- As checagens novas ficam em funções pequenas por tema, fora de `checar_docs`.

## [1.1.0] - 2026-11-30

### Adicionado
- GitHub Action (`uses: adilsonpvh-ai/padrao-docs@v1`) que anota os problemas no pull request.
- Hook de pre-commit (`id: padrao-docs`).
- Verificador: código estável por achado (`IDX001`, `RBK001`...), campo `linha`, `--format github`, `--strict`, `--ignore` e `--version`.
- Projeto de exemplo que passa no verificador em `tests/fixtures/conforme/`.
- README: "Quando não usar", exemplo antes → depois, CI, atualização.

### Corrigido
- Capacidade detectada por palavra solta no começo do arquivo: agora só linhas de import contam.
- Cobertura pelo grafo casava texto sem fronteira de palavra (`a.ts` dentro de `schema.ts`).
- Avisos de capacidade em projeto sem `docs/` (abaixo do limiar).
- Doc curto e real (2 linhas) era acusado de esqueleto; o limite passou de 3 para 2 linhas úteis.
- Descrição da skill disparava em pedidos vizinhos (README isolado, docstring).

### Mudou
- Saída em texto mostra o código no lugar da regra; o JSON ganhou `versao`, `codigo` e `linha`.
- A referência a nome antigo (`MIG002`) traz o arquivo e a linha em campos separados.

## [1.0.0] - 2026-11-30

### Adicionado
- Skill `padrao-docs` com a especificação completa (18 seções): árvore `docs/`, tipos de projeto, capacidades, modelos (INDEX, ADR, runbook, módulo), regras, migração de layout numerado e estrutura de pastas do código por tipo.
- `docs_check.py`: verificador somente leitura, sem dependências, com integração opcional ao grafo do graphify.
- Plugin e marketplace para Claude Code; instalação também por `npx skills` ou cópia manual.
- Testes automáticos e CI em Linux, Windows e macOS (Python 3.10 e 3.13).
