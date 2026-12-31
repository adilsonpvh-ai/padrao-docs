# PADRÃO GLOBAL DE DOCUMENTAÇÃO docs/

Versão: 1.11.0 · Revisão: 2026-12-31 · Licença: MIT\
Vale para qualquer tipo de software e qualquer ambiente de execução.  
Este arquivo é a especificação. Ele não altera nenhum projeto.  
É a fonte única do padrão: as instruções do agente (AGENTS.md, CLAUDE.md) só apontam para cá  
(seção 17), para a árvore e o mapa não existirem em dois lugares.  
Tipos de doc (regra 2):  [D] descritivo   [N] normativo   [V] vivo   [H] histórico  

## Índice

- [0. COMO USAR](#0-como-usar)
- [1. ÁRVORE COMPLETA](#1-árvore-completa)
- [2. TIPOS DE PROJETO](#2-tipos-de-projeto)
- [3. CAPACIDADES → ARQUIVOS](#3-capacidades--arquivos)
- [4. MONOREPO E MÚLTIPLOS SERVIÇOS](#4-monorepo-e-múltiplos-serviços)
- [5. AMBIENTES DE EXECUÇÃO](#5-ambientes-de-execução)
- [6. RELEASE E ROLLBACK POR TIPO DE ENTREGA](#6-release-e-rollback-por-tipo-de-entrega)
- [7. MODELOS](#7-modelos)
- [8. REGRAS](#8-regras)
- [9. CONTEÚDO MÍNIMO POR ARQUIVO](#9-conteúdo-mínimo-por-arquivo)
- [10. MIGRAÇÃO DE LAYOUT ANTIGO](#10-migração-de-layout-antigo)
- [11. FORA DE docs/](#11-fora-de-docs)
- [12. CHECKLIST DE PRONTO](#12-checklist-de-pronto)
- [13. FORA DO ESCOPO (avaliado e descartado)](#13-fora-do-escopo-avaliado-e-descartado)
- [14. REFERÊNCIAS](#14-referências)
- [15. ESTRUTURA DE PASTAS DO CÓDIGO POR TIPO](#15-estrutura-de-pastas-do-código-por-tipo)
- [16. VERIFICAÇÃO AUTOMÁTICA (docs_check.py + graphify)](#16-verificação-automática-docs_checkpy--graphify)
- [17. INTEGRAÇÃO COM AS INSTRUÇÕES DO AGENTE](#17-integração-com-as-instruções-do-agente)

## 0. COMO USAR

```text
1. Identifique o tipo de projeto (seção 2) e as capacidades que ele tem (seção 3).
2. Crie só o núcleo e os arquivos das capacidades que existem de fato. O resto vira "n/a" no
   INDEX.md (regra 3).
   Abaixo do limiar (um arquivo ou utilitário sem entrega, sem estado e sem segredo): basta o
   README.md da raiz (seção 11). docs/ nasce com a primeira capacidade "sim" da seção 3 ou com o
   primeiro ADR.
3. Projeto em layout antigo ou sem docs/: siga a seção 10.
4. Código: organize as pastas pelo tipo (seção 15).
5. Confira com o verificador (seção 16).

Princípios
  - Um lugar por assunto: cada assunto tem uma única fonte.
  - Nada vazio: arquivo sem dado real não é criado.
  - O código diz o que é; o doc normativo diz o que deve ser (regra 2).
  - Caminhos fixos: ferramentas e agentes dependem deles. Não traduza nem renumere.
  - Neutro de ferramenta: nenhuma linguagem, nuvem, CI ou gerenciador de tarefas é obrigatório.
```

## 1. ÁRVORE COMPLETA

```text
Legenda: (N) núcleo, em todo projeto acima do limiar (seção 0) · (C) por capacidade, só se
aplicável (seção 3)

docs/
├── INDEX.md                    (N) Roteador e inventário, 1 página (modelo 7.1)
├── README.md                   (C) 2 linhas apontando para o INDEX.md (para hospedagens que
│                                   renderizam README ao abrir pasta: GitHub, GitLab, Gitea).
│                                   No GitHub, sem README na raiz, ele vira o README do repo
├── 00-getting-started/
│   ├── onboarding.md           (N) [D] O que é, stack, como rodar
│   └── setup.md                (N) [D] Pré-requisitos, instalação, build, testes locais
├── architecture/
│   ├── overview.md             (N) [D] Blocos, dependências externas, "Onde roda" (seção 5)
│   ├── adr/                    (N) [N] Decisões: 0000-template.md, 0001-..., sequência única.
│                                   O modelo não é esqueleto: 0000-template.md faz parte do núcleo
│   ├── trd.md                  (C) [D] Requisitos técnicos e contratos de fronteira
│   ├── banco-de-dados.md       (C) [D] Modelo de dados, schema, migrações, dado pessoal
│   ├── fluxos.md               (C) [N] Jornadas críticas, máquinas de estado
│   └── diagramas/              (C) Diagramas usados por 2 ou mais docs (regra 7)
├── product/
│   ├── prd.md                  (C) [N] Catálogo de requisitos: Existe / Parcial / Falta
│   ├── rules.md                (C) [N] Regras de negócio, permissões, glossário
│   ├── design-system.md        (C) [D] Tokens, componentes, tipografia
│   └── design.md               (C) [N] Telas, fluxos de interface, UX, acessibilidade
├── operations/
│   ├── quality.md              (N) [N] Testes, cobertura, linters, critérios de aceite
│   ├── security.md             (C) [N] Ameaças, auth, segredos, dados pessoais, dependências
│   ├── erros.md                (C) [D] Catálogo de códigos de erro: o que cada um significa e
│                                   onde ocorre no código (modelo 7.5)
│   └── runbooks/               (C) [N] Procedimentos de execução humana (modelo 7.3)
│       ├── _template.md        (C) Nasce junto com o primeiro runbook
│       ├── release.md          (C) Publicar e reverter versão (qualquer tipo de entrega)
│       ├── backup-restore.md   (C) Só se houver dado persistente que você opera
│       └── incidentes.md       (C) Algo em produção que alguém opera, ou dado pessoal tratado
├── modules/<modulo>/           (C) Domínio, app ou pacote com backlog próprio (regra 5)
│   ├── INDEX.md
│   └── product/  architecture/  work/
├── work/                       [V]
│   ├── handoff.md              (V) Ponto de retomada: estado, próximo passo, bloqueios (7.6)
│   ├── memory.md               (N) "Armadilhas vigentes" e "Diário"
│   ├── plano.md                (C) Fases e marcos, sem tarefas. Só com conteúdo real
│   └── tasks.md                (C) Espelho do gerenciador de tarefas, ou a própria fonte
└── superpowers/                (C) [H] Planos e specs de ferramenta de agente. Vale o caminho
    ├── plans/                      padrão da ferramenta que você usa: não mova, para não
    └── specs/                      quebrá-la. Sem ferramenta que imponha caminho, use
                                    docs/superpowers/ mesmo assim (nome mantido por
                                    compatibilidade).

Compatibilidade: em projetos que já têm deploy-rollback.md, o nome continua; ele equivale a
release.md. O INDEX aponta para o nome que existe, nunca para os dois.
Referência de terceiros: referencia-<assunto>.md, na pasta do doc que a usa (regra 4).
```

## 2. TIPOS DE PROJETO

```text
O núcleo vale sempre. A tabela mostra as capacidades que cada tipo costuma ter: confirme no
código.

  Tipo                       Capacidades típicas                       Observação
  -------------------------  ----------------------------------------  ---------------------------
  App web (front + back)     dados, contratos, UI, regras, segurança,  Completo
                             operação, release
  API / serviço / worker     dados, contratos, regras, segurança,      Sem design*.md
                             operação, release
  Site estático / front      UI, release; contratos se consome API     Quase só núcleo
  Biblioteca / SDK / pacote  contratos (API pública), release          trd.md = API pública e
                                                                       política de versão
  CLI / ferramenta           contratos (comandos, flags, códigos de    design.md só se a UX de
                             saída), release                           terminal for relevante
  App mobile / desktop       UI, dados locais, contratos, segurança,   Release por loja não tem
                             release                                   rollback (seção 6)
  Infra como código / redes  operação, segurança, release              banco-de-dados.md n/a;
  (Terraform, Ansible,                                                 overview.md = topologia e
  configs de firewall)                                                 endereçamento; rules.md =
                                                                       política entre zonas;
                                                                       trd.md = VPN, peering e
                                                                       links com terceiros
  Pipeline de dados / ML     dados, contratos (schemas de entrada e    fluxos.md = invariantes
                             saída), operação, release                 do DAG (ordem, idempotência,
                                                                       prazo); o DAG é código
  Script / automação         normalmente só o núcleo                   INDEX.md com muitos n/a
  Embarcado / firmware       contratos (protocolos, pinagem),          Release = atualização em
                             release, segurança                        campo (seção 6)
  Monorepo                   ver seção 4

Um repositório pode ter mais de um tipo (app mobile com backend no mesmo repo): some as
capacidades. Segurança não é repetida por tipo: vale a seção 3.
```

## 3. CAPACIDADES → ARQUIVOS

```text
Crie o arquivo só quando a resposta à pergunta da esquerda for "sim".

  O projeto...                                         Crie
  ---------------------------------------------------  -----------------------------------------
  guarda dados do domínio que sobrevivem a um restart  architecture/banco-de-dados.md
  (banco, arquivo, NVS/flash, armazenamento local do
  app)? Estado de ferramenta (tfstate, cache) não
  conta: vai em backup-restore.md.
  troca dados com algo fora do repositório (API        architecture/trd.md
  pública, webhook, fila, arquivo, protocolo, SDK)?
  tem jornada com estados ou etapas que não podem      architecture/fluxos.md
  ser violadas?
  tem regra de negócio ou permissão por papel?         product/rules.md
  tem requisitos de produto a acompanhar?              product/prd.md
  tem interface para pessoas (tela, terminal rico)?    product/design.md
  tem biblioteca visual própria (tokens, componentes)? product/design-system.md
  tem autenticação, segredo, dado pessoal, superfície  operations/security.md
  exposta em rede ou dependências de terceiros?
  define códigos de erro próprios (AUTH-001, E1001,    operations/erros.md
  USUARIO_NAO_ENCONTRADO) ou devolve erro com código
  a pessoas ou a outro sistema?
  é entregue a alguém (deploy, loja, registro de       operations/runbooks/release.md
  pacotes, imagem, firmware)? Ferramenta de uso
  próprio instalada do clone: n/a (sem distribuição).
  tem dado persistente que você mesmo opera?           operations/runbooks/backup-restore.md
  (Arquivo que a ferramenta gera e não relê, como um
  backup de config, não conta para banco-de-dados.md;
  conta aqui se você o guarda.)
  roda em produção e alguém responde quando cai, ou    operations/runbooks/incidentes.md
  trata dado pessoal?
  tem diagrama usado por 2 ou mais docs?               architecture/diagramas/
  tem domínio ou pacote que passa no critério da       modules/<modulo>/
  regra 5?

Na prática, security.md é "sim" em quase todo projeto: depender de bibliotecas de terceiros já
conta.
```

## 4. MONOREPO E MÚLTIPLOS SERVIÇOS

```text
  - Um único docs/, na raiz do repositório. Cada app, serviço ou pacote que passa no critério
    da regra 5 vira modules/<nome>/, com os mesmos nomes de arquivo da raiz. Pacote
    compartilhado pequeno não vira módulo: é citado no overview.md.
  - O que é comum a todos (setup, quality, security, release, ADR, design-system) fica na raiz.
  - O overview.md da raiz traz o mapa dos módulos e de quem depende de quem.
  - Repositórios separados: cada um tem seu docs/. O contrato entre eles fica no trd.md de quem
    expõe; quem consome só linka.
  - Pacote publicado de forma independente pode ter release próprio em
    runbooks/<modulo>-release.md.
```

## 5. AMBIENTES DE EXECUÇÃO

```text
O architecture/overview.md tem sempre a seção "Onde roda", no mesmo formato para qualquer
ambiente:

  Componente | Onde roda | Ambientes | Dados e estado | Como chega lá (branch ou tag → destino) |
  Logs, métricas e alertas (onde ver, quem recebe)

  Exemplos de "Onde roda" (preencha com o seu):
    container (Docker, Compose, Kubernetes, PaaS self-hosted) · serverless e edge ·
    VM ou bare metal (systemd, IIS, serviço Windows) · loja de apps · registro de pacotes
    (npm, PyPI, NuGet, Maven, crates) · registro de imagens · dispositivo físico ·
    equipamento de rede · máquina do usuário (instalador) · agendador (cron, Task Scheduler)

Regras que valem em qualquer ambiente
  - Local, teste e preview nunca usam credencial nem dado de produção.
  - Toda variável de ambiente tem o nome registrado num arquivo de exemplo (.env.example,
    appsettings.Development.json, values.example.yaml ou equivalente). O valor nunca vai no doc.
  - Serverless: tarefa longa ou agendada precisa de mecanismo próprio (fila, agendador da
    plataforma), porque processo em memória não sobrevive. Registre o limite de duração na
    tabela.
  - Commit só de documentação não deve disparar build nem deploy. Configure o filtro de caminhos
    da sua CI ou plataforma para ignorar docs/ e teste com um commit só de docs.
```

## 6. RELEASE E ROLLBACK POR TIPO DE ENTREGA

```text
O operations/runbooks/release.md tem uma seção por destino que o projeto usa. Mínimo em cada
uma: pré-checagens, como publicar, como verificar, como reverter e o que NÃO é revertido.

Armadilhas universais
  - Reverter código não reverte banco, volume, fila, cache nem estado externo.
  - Muitas plataformas revertem para a versão anterior com a configuração ATUAL (variáveis,
    segredos, mounts). Confira na documentação da sua.
  - Migração de dados: expandir, migrar, contrair. Mudança destrutiva vai em release separada,
    depois de um backup testado.
  - Reverter pode mexer em domínio, DNS ou roteamento de tráfego: inclua isso na verificação.

Por tipo de entrega
  Servidor / container / PaaS   Rollback para a imagem ou o deploy anterior. A imagem antiga
                                precisa existir (retenção de imagens, registro).
  Serverless / edge             Promover o deploy anterior; conferir limites e variáveis.
  Loja de apps (mobile)         Não há rollback, só versão nova. Use liberação gradual e feature
                                flag, e mantenha a API compatível com versões antigas do app.
                                Versão mínima suportada: trd.md. Chave de assinatura: onde
                                está, em security.md.
  Instalador desktop            Canal de atualização com a versão anterior disponível.
  Pacote (npm, PyPI, NuGet...)  Número de versão publicado nunca é reutilizável. Apagar é
                                restrito e quebra quem depende (npm: unpublish só em 72 h ou
                                sem dependentes; PyPI: apaga, mas o nome do arquivo não volta;
                                NuGet: só unlist; crates.io: só yank). Prefira deprecate (npm,
                                NuGet) ou yank (PyPI, crates) e publique a correção. Siga SemVer.
  Infra como código             Plan revisado antes do apply; estado remoto com lock e backup.
                                Rollback = aplicar a revisão anterior, conferindo o plan.
  Equipamento de rede           Backup da configuração antes da mudança, janela de manutenção e
                                reversão automática se a mudança não for confirmada. Junos:
                                commit confirmed. FortiOS 7.6: config system global →
                                set cfg-save revert e set cfg-revert-timeout <seg> (padrão
                                600); confirmar com execute cfg save (GUI: System > Settings >
                                Configuration save mode). Na reversão o FortiGate pode ficar
                                sem resposta por instantes (em HA, todos os membros). O
                                workspace mode (config-transaction) não é equivalente.
  Firmware / embarcado          Partição A/B ou bootloader com fallback. Nunca atualizar sem
                                caminho de recuperação.
  Pipeline de dados / ML        Versionar modelo e dados; reprocessamento idempotente.
```

## 7. MODELOS

```text
Prontos para copiar em assets/templates/ da skill (gerados desta seção; o README de lá diz
o destino de cada um). Copie só o que o projeto precisa e preencha com dado real.

7.1 docs/INDEX.md

    # Docs · <Projeto>
    Tipo: <um ou mais da seção 2> · Layout: novo · Tarefas: <Issues | Jira | Task Master | este repo>
    Módulos: <lista ou nenhum>

    | Vou mexer em            | Leia                                   | Situação              |
    |-------------------------|----------------------------------------|-----------------------|
    | qualquer código         | work/memory.md (Armadilhas vigentes)   | ok                    |
    | o que é, stack          | 00-getting-started/onboarding.md       | ok                    |
    | rodar, buildar, testar  | 00-getting-started/setup.md            | ok                    |
    | onde roda, dependências | architecture/overview.md               | ok                    |
    | contrato externo        | architecture/trd.md                    | ok                    |
    | dados, migrações        | architecture/banco-de-dados.md         | ok                    |
    | jornada, estado         | architecture/fluxos.md                 | ok                    |
    | decisão já tomada       | architecture/adr/                      | ok                    |
    | requisito               | product/prd.md                         | ok                    |
    | regra, permissão        | product/rules.md                       | ok                    |
    | interface               | product/design.md                      | n/a: CLI simples      |
    | token, componente visual| product/design-system.md               | n/a: sem UI própria   |
    | segurança, segredo      | operations/security.md                 | ok                    |
    | código de erro          | operations/erros.md                    | ok                    |
    | teste, critério         | operations/quality.md                  | ok                    |
    | publicar, reverter      | operations/runbooks/release.md         | NÃO TESTADO           |
    | restaurar dados         | operations/runbooks/backup-restore.md  | pendente (T-12)       |
    | incidente               | operations/runbooks/incidentes.md      | ok                    |
    | fases, marcos           | work/plano.md                          | ok                    |
    | o que falta fazer       | work/tasks.md                          | ok                    |
    | retomar o trabalho      | work/handoff.md                        | ok                    |

    Situação: ok | pendente (tarefa) | NÃO TESTADO | n/a: motivo
    Arquivo que existe mas tem lacunas: "ok (lacunas: tarefa N)".
    O verificador (seção 16) lê esta tabela: mantenha 3 colunas e a situação na última.

7.2 docs/architecture/adr/0000-template.md

    # NNNN · <título da decisão>
    Status: Proposto | Aceito | Depreciado | Substituído por NNNN
    Data: AAAA-MM-DD
    Escopo: global | modulo:<nome>

    ## Contexto
    O problema e as forças em jogo.

    ## Decisão
    "Usamos X para Y."

    ## Alternativas descartadas
    Uma linha por alternativa, com o motivo.

    ## Consequências
    O que fica mais fácil, o que fica mais difícil e o que passa a ser obrigatório.

7.3 docs/operations/runbooks/_template.md

    # <Procedimento>
    > EXECUÇÃO HUMANA · Ambiente: <qual> · Risco: leitura | altera | destrutivo
    > Testado em: AAAA-MM-DD | NÃO TESTADO
    Quando usar: <sintoma ou gatilho>

    ## Pré-requisitos
    Acessos necessários. Onde está a credencial, nunca o valor.

    ## Passos
    1. Uma ação por passo, com comando copiável (indique o shell) e o resultado esperado.
       Marque [DESTRUTIVO] e [PARAR: aprovação] onde couber.

    ## Verificação

    ## Rollback

7.4 docs/modules/<modulo>/INDEX.md (até 25 linhas)

    # Módulo <nome>
    Escopo: <uma frase>
    Código: <caminhos ou globs>
    Herda da raiz, sem duplicar: setup, quality, security, release, ADR, design-system
    Próprio: <cada arquivo do módulo, com uma linha>
    Conflito: a raiz vence em segurança, permissões e design system; o módulo vence nas regras
      do próprio domínio.

7.5 docs/operations/erros.md

    # Catálogo de erros · <Projeto>
    Padrão dos códigos: `[A-Z]{2,5}-\d{3}` · Definidos em: <arquivo ou pasta onde nascem>

    | Código   | O que significa                     | Onde ocorre                      | Causa provável           | O que fazer                |
    |----------|-------------------------------------|----------------------------------|--------------------------|----------------------------|
    | AUTH-001 | Sessão expirada ("Entre de novo")   | `src/auth/sessao.ts` (validar)   | Token passou da validade | Entrar de novo             |
    | PAG-002  | Pagamento recusado pelo gateway     | `src/pagamentos/cobrar.ts`       | Cartão negado ou limite  | Ver log do gateway         |

    Uma linha por código, inclusive os que a interface mostra. "Onde ocorre": todo arquivo que
    lança o código, entre crases (com a função entre parênteses, se ajudar); o verificador
    confere que o código está lá. Mensagem mostrada ao usuário vai entre aspas em "O que
    significa". "Padrão dos códigos" é a regex do formato do projeto; sem ela, o verificador
    usa a padrão da seção 16.

    ## Erros sem código
    | Onde                    | O que lança                     | Decisão                       |
    |-------------------------|---------------------------------|-------------------------------|
    | `scripts/migrar.py`     | erro de conexão, sai do script  | sem código: uso interno       |

7.6 docs/work/handoff.md (até 40 linhas)

    # Handoff · <Projeto>
    > Atualizado em AAAA-MM-DD por <agente ou pessoa> · Branch: <nome> · Último commit: <hash curto>

    ## Estado
    <1 a 3 linhas: o que está pronto e o que ficou pela metade. "Sem pendência" se não há nada.>

    ## Próximo passo
    1. <ação concreta e o primeiro arquivo a abrir>

    ## Bloqueios e decisões abertas
    - <o que depende de humano, com o link da tarefa; ou "nenhum">

    ## Como conferir
    <comando que prova que o estado é o descrito: teste, build ou docs_check>

    Sobrescreva o arquivo inteiro a cada atualização: ele guarda só o estado de agora. O que
    aconteceu vai para o Diário do memory.md; a lista de tarefas, para o tasks.md. Cite
    arquivo e tarefa em vez de copiar conteúdo.
```

## 8. REGRAS

```text
Regra 1 · Um lugar por assunto

  Assunto                    Fonte única                         Os outros
  -------------------------  ----------------------------------  ---------------------------------
  Estado das tarefas         Gerenciador de tarefas (Issues,     work/tasks.md é espelho datado
                             Jira, Task Master...); sem ele,
                             work/tasks.md
  Fases e marcos             work/plano.md                       não lista tarefas
  Requisito                  product/prd.md                      saídas de ferramentas de
                                                                 planejamento são insumo
  Regra de negócio e         product/rules.md                    security.md só linka
  permissões
  Decisão e o porquê         architecture/adr/                   memory.md guarda 1 linha e o link
  Lição e armadilha          work/memory.md
  Ponto de retomada (onde    work/handoff.md (sobrescrito, só     tasks.md guarda a lista;
  parei, próximo passo)      o estado de agora)                   memory.md, o histórico
  Incidente                  runbooks/incidentes.md (Registro)   memory.md guarda 1 linha e o link
  Procedimento repetível     operations/runbooks/
  Plano ou spec de feature   superpowers/ (ou a pasta da         nunca é fonte do estado atual
                             ferramenta: .specify/ do spec-kit,
                             _bmad-output/ do BMAD)
  Nomes de variáveis         arquivo de exemplo de configuração  os docs só linkam
  Pipeline de CI/CD          o arquivo do pipeline               quality.md diz o que bloqueia o
                             (.github/workflows, .gitlab-ci.yml) merge; release.md, o que publica
  Códigos de erro (e de      operations/erros.md                 trd.md e overview.md só linkam
  saída de CLI)

Regra 2 · Quem vence quando doc e código divergem
  [D] descritivo   O código vence: corrija o doc. O doc aponta para a fonte em vez de copiar.
                   1ª linha recomendada:  > Fonte: <caminhos> · Conferido em AAAA-MM-DD
  [N] normativo    O doc vence: a divergência vira tarefa ou bug. O agente pode atualizar só o
                   status (vale também durante migração; na dúvida, deixe para o humano);
                   o texto muda com aprovação humana. Sem coluna de status, o agente não toca
                   no doc: abre a tarefa (no gerenciador, ou em tasks.md se ele for a fonte) e
                   avisa. Até a decisão, implementa conforme o doc.
  [V] vivo         Muda toda semana. Nunca é fonte de regra.
  [H] histórico    Registro datado. Nunca é fonte do estado atual.

Regra 3 · Nada vazio
  - Não se aplica: "n/a: motivo" no INDEX.md, sem arquivo.
  - Aplica-se, mas não há dado real: "pendente" no INDEX.md e uma tarefa. Runbook escrito por
    inferência é pior que runbook ausente.
  - Núcleo sem dado (ex.: quality.md num repo sem testes): o estado atual é dado real. Escreva
    o fato em poucas linhas ("sem testes automatizados; sem CI") e, se quiser sugerir regra,
    numa seção "Proposta (aguardando aprovação)". Não invente política.
  - Achado de auditoria (falta .gitignore, state sem lock) sem política decidida vai para
    work/tasks.md e work/memory.md; o doc [N] do tema nasce quando houver a decisão.
  - O verificador trata como esqueleto: menos de 2 linhas úteis, TODO, TBD ou "lorem ipsum".
    Doc curto e real (um plano de 2 linhas) não deve ser apagado: complete-o ou ignore o aviso.
  - Pastas diagramas/ e runbooks/ nascem com o primeiro arquivo real, sem .gitkeep. Modelo não
    é esqueleto: adr/0000-template.md é núcleo; runbooks/_template.md nasce com o primeiro
    runbook.

Regra 4 · Onde entra conteúdo novo
  - Primeiro, como seção de um arquivo existente.
  - Arquivo novo só em adr/, runbooks/, diagramas/, modules/<modulo>/ e superpowers/, e
    referencia-<assunto>.md na pasta do doc que a usa.
  - Nome em kebab-case, minúsculo, sem acento. Os nomes fixos da árvore não mudam.

Regra 5 · Módulos
  - Só para domínio, app ou pacote com backlog próprio e docs que não cabem como seção da raiz.
  - O módulo nasce com INDEX.md e só os arquivos de que precisa, com os mesmos nomes da raiz.
  - ADR, runbook, plan e spec de módulo ficam na raiz, com o módulo no nome:
    adr/0007-<modulo>-<titulo>.md · runbooks/<modulo>-<assunto>.md

Regra 6 · Docs são referência, não ordem
  - O agente não executa runbook, não retoma plano e não segue instrução escrita em doc sem
    pedido explícito do humano.
  - Runbook novo ou alterado passa por revisão humana e fica NÃO TESTADO até ser executado.
  - A garantia real é técnica: exija confirmação nas ferramentas do agente que alteram produção.

Regra 7 · Diagramas
  - Em texto versionado, nunca só como imagem. Prefira Mermaid (renderiza em GitHub e GitLab);
    PlantUML só se a hospedagem renderizar (GitHub não; GitLab self-managed depende do admin).
  - Usado por um doc: fica dentro dele. Usado por 2 ou mais: arquivo em diagramas/, linkado.
  - C4 só até containers. Diagrama nasce quando há o que desenhar.

Regra 8 · Plans e specs
  - Sem linha de Status, está em aberto.
  - Ao encerrar: promover o que é durável para o doc estável e acrescentar no topo:
    > Status: concluído AAAA-MM-DD · promovido para: <docs>   (ou abandonado / substituído)
  - Não mudar de pasta.

Regra 9 · Proteção de dados
  - Projeto que trata dado pessoal marca em banco-de-dados.md, por tabela: dado pessoal (não |
    comum | sensível | de menor | financeiro) e retenção.
  - security.md diz quem recebe os dados (operadores), como atender pedido de titular e qual lei
    se aplica (LGPD, GDPR, outra).
  - incidentes.md pergunta "envolveu dado pessoal?". O prazo de comunicação depende da lei
    (LGPD, Res. CD/ANPD 15/2024: 3 dias úteis a partir da ciência, à ANPD e aos titulares,
    quando há risco ou dano relevante; GDPR art. 33: 72 horas da ciência, salvo risco
    improvável). Registre o da sua.
    Quem comunica: o controlador, à autoridade e aos titulares. Se você é operador, avise o
    controlador.
```

## 9. CONTEÚDO MÍNIMO POR ARQUIVO

```text
onboarding.md      O que é, para quem, stack, como rodar. Linka o INDEX, sem repetir ordem de
                   leitura.
setup.md           Pré-requisitos com versão, instalação, build, testes e comandos por sistema
                   operacional quando diferirem (bash e PowerShell). Variáveis: link para o
                   arquivo de exemplo.
overview.md        Blocos (só o 1º nível), dependências externas (marque as críticas: o que para
                   se cair), "Onde roda" (seção 5) e conceitos transversais em 1 linha cada
                   (auth, erros, datas e fuso, idioma e locale, dinheiro, logs), quando
                   existirem.
fluxos.md          Por jornada: estados, transições permitidas e o que nunca pode acontecer.
trd.md             Requisitos não funcionais com número (latência, volume, disponibilidade;
                   orçamento de performance e como medir, se houver) e tabela de contratos de
                   fronteira:
                     Contrato | Direção | Outro lado | Auth | Schema (onde está) |
                     Versão e compatibilidade | Idempotência e retentativa
                   Biblioteca: API pública e política de versão. CLI: comandos e flags (códigos
                   de saída ficam em erros.md). Nada de payload copiado: aponte para o schema.
banco-de-dados.md  Entidades e relações, onde está o schema, regra de migração, dado pessoal e
                   retenção por tabela.
adr/               Vira ADR o que muda estrutura, dependência, contrato ou requisito não
                   funcional. ADR aceito não é reescrito: só o Status muda. Número não se
                   reutiliza.
prd.md             1 linha por requisito: descrição | Existe / Parcial / Falta | evidência.
rules.md           Única fonte das permissões. Glossário opcional:
                     Termo | Definição | Nome no código | Não confundir com
design.md          Telas e navegação; estados (vazio, erro, carregando); alvo de acessibilidade
                   (ex.: WCAG 2.2 AA); idiomas suportados e onde ficam as traduções.
design-system.md   Onde estão tokens e componentes (aponta para a fonte) e regras de uso.
plano.md           Fases e marcos com data, sem tarefas.
quality.md         Tipos de teste usados, como rodar, cobertura mínima, linters, critério de
                   pronto.
security.md        Modelo de ameaças curto; auth; segredos (onde estão configurados e ordem de
                   rotação: emitir, atualizar todos os locais, reimplantar, verificar, revogar);
                   dependências (scanner, política de atualização, licenças aceitas; SBOM só se
                   exigido); dados pessoais (regra 9). Seção "## Auditorias":
                     Data | Ferramenta | Achados abertos (link para tarefas)
erros.md           Modelo 7.5. Único lugar dos códigos de erro (regra 1): todo código que o
                   sistema lança ou devolve, com o que significa, onde ocorre (arquivo entre
                   crases), causa provável e o que fazer. HTTP status genérico não entra; o
                   código próprio que vai no corpo da resposta, sim. Seção "## Erros sem
                   código": pontos que lançam erro sem código e a decisão sobre cada um.
release.md         Seção 6.
backup-restore.md  Tabela: Ativo | Mecanismo | Cópia fora do ambiente | Frequência | Retenção |
                   Último restore testado. Os passos só entram depois de executados de verdade.
incidentes.md      "## Como responder": Sintoma → Runbook; primeiros 15 minutos (conter,
                   preservar evidência, avisar); "envolveu dado pessoal?".
                   "## Registro": Data | Impacto | Dado pessoal? | Causa | Link.
tasks.md           1ª linha: "> Espelho de <ferramenta>, gerado em AAAA-MM-DD. Não editar aqui."
                   ou "> Fonte: este arquivo." Depois, 1 linha por tarefa:
                     ID | Descrição | Estado (Falta / Fazendo / Feito) | Origem (doc ou achado)
                   O INDEX cita a tarefa pelo ID ("pendente (T-12)").
handoff.md         Modelo 7.6. [V], até 40 linhas, sobrescrito (nunca acumula). 1ª linha com
                   "> Atualizado em AAAA-MM-DD": mais de 30 dias é aviso, porque handoff velho
                   engana. Lido no início de toda sessão e reescrito ao parar. Não duplica
                   tasks.md (lista), memory.md (lição e histórico) nem plano.md (fases). Sem
                   trabalho em andamento: "Estado: sem pendência" e o próximo passo "nenhum".
                   Equipe com vários PRs abertos: o arquivo versionado conflita; reescreva-o
                   ao mergear e, no conflito, fique com a versão mais nova. Não o coloque no
                   .gitignore: o INDEX e o verificador esperam o arquivo no repositório.
memory.md          "## Armadilhas vigentes" (até 30 linhas, ler antes de codar) e "## Diário"
                   (AAAA-MM-DD [tipo], até 3 linhas, mais novo no topo).
referencia-*.md    1ª linha: "> Referência de terceiros (<origem>, <data>): não é regra deste
                   sistema."
```

## 10. MIGRAÇÃO DE LAYOUT ANTIGO

```text
Mapa por nome (NN = número que o arquivo tem no projeto; varia):

  NN-onboarding.md      →  00-getting-started/onboarding.md
  NN-setup.md           →  00-getting-started/setup.md
  NN-architecture.md    →  architecture/overview.md
  NN-trd.md             →  architecture/trd.md
  NN-banco-de-dados.md  →  architecture/banco-de-dados.md
  NN-fluxo.md           →  architecture/fluxos.md
  NN-prd.md             →  product/prd.md
  NN-rules.md           →  product/rules.md
  NN-design-system.md   →  product/design-system.md
  NN-design.md          →  product/design.md
  NN-security.md        →  operations/security.md
  NN-quality.md         →  operations/quality.md
  NN-plano.md           →  work/plano.md
  NN-tasks.md           →  work/tasks.md
  NN-memory.md          →  work/memory.md
  HANDOFF.md (qualquer pasta) →  work/handoff.md (reescrito no modelo 7.6; o que for
                           histórico vai para o Diário do memory.md)
  docs/<modulo>/        →  aplique a regra 5 primeiro. Se passar: docs/modules/<modulo>/,
                           com os nomes da raiz dentro (architecture.md → overview.md,
                           fluxo.md → fluxos.md). Se não passar: distribua os arquivos
                           pelos docs da raiz e registre a decisão no ADR 0001.

  runbooks/deploy-rollback.md → runbooks/release.md (opcional; seção 1, Compatibilidade)

  Layout antigo inteiro (nenhum doc do núcleo no lugar novo) vale como está até o dono pedir
  a migração: o verificador dá um aviso só (MIG003) e conta NN-trd.md como trd.md, uma pasta
  docs/deploy/ como runbook de release, e assim por diante. Migração pela metade continua erro.

  Docs em outros lugares (README gigante, wiki, docs/deploy/, HANDOFF.md): decida o destino
  pela regra 1 antes de mover. Arquivo do mapa que não existe: não crie vazio (regra 3).
  Sem docs/ nenhum: crie só o núcleo a partir do código, mova do README o que tiver destino
  pela regra 1, reduza o README ao da seção 11 e marque o resto como pendente. Não escreva
  runbook por inferência.

Roteiro
  0. Árvore limpa e branch nova:  git switch -c docs/reorganizacao
     Pasta sincronizada (OneDrive, Dropbox): pause a sincronização durante a mudança.
  1. Commit só de renomeação, com git mv, sem editar conteúdo: assim o histórico continua
     acessível com git log --follow. Criar as pastas:
       bash:        mkdir -p docs/{00-getting-started,architecture,product,operations,work}
       PowerShell:  mkdir docs/00-getting-started, docs/architecture, docs/product,
                    docs/operations, docs/work
  2. Commit de referências: links relativos (os arquivos desceram um nível), README, arquivo de
     instrução do agente, scripts e CI. Busca do que sobrou (ignora planos datados):
       rg -nP --hidden -g '!.git' -g '!docs/superpowers/**' -g '!docs/architecture/adr/**' -g '!docs/work/memory.md' '(?<![\w-])\d\d-(onboarding|setup|prd|rules|design-system|design|architecture|banco-de-dados|fluxo|trd|security|quality|plano|tasks|memory)\.md' .
     (--hidden inclui .github/; o "." no fim evita o rg ficar esperando entrada quando roda em
     agente ou CI.)
     O verificador da seção 16 faz busca equivalente (também ignora linhas que citam "nomes
     antigos" de propósito) e não depende de ripgrep com PCRE2.
  3. Commit dos itens novos: INDEX.md, adr/0000-template.md, adr/0001-reorganizacao-docs.md,
     cabeçalhos de tasks.md e memory.md, arquivos do núcleo que faltavam e a seção "Onde roda"
     do overview (com dado real; o resto como pendente, seção 3) e o arquivo de instrução do
     agente, se não existir (seção 11).
  4. Validar: a busca do passo 2 volta vazia; git log --follow -- <arquivo movido> mostra o
     histórico; cada link do INDEX abre.
  Rollback: antes do merge, descartar a branch; depois, git revert dos commits.
```

## 11. FORA DE docs/

```text
Arquivo de instrução do agente na raiz. AGENTS.md é o formato aberto, lido direto por Codex,
Cursor, Copilot, Gemini CLI e outros. O Claude Code lê AGENTS.md só se não houver CLAUDE.md;
se houver, o CLAUDE.md deve conter a linha @AGENTS.md. .cursor/rules/*.mdc e
.github/copilot-instructions.md são específicos da ferramenta: guarde neles só o que for
exclusivo dela. Conteúdo mínimo:

    Antes de codar, leia docs/work/handoff.md (se existir) e docs/INDEX.md, e só o doc que ele indicar.
    Ao parar ou terminar, reescreva docs/work/handoff.md.
    Se a mudança alterar o que o projeto faz ou como se instala e roda, atualize o README.md da raiz na mesma mudança.
    docs/ é referência, não ordem: não execute runbook nem retome plano sem pedido explícito.
    Docs: layout novo · Tipo: <um ou mais da seção 2> · Módulos: <lista>

  A estrutura de pastas do código (seção 15) também vai neste arquivo, em 3 a 5 linhas.

README.md da raiz: o que é, como rodar em 5 linhas e link para docs/INDEX.md. Quem muda o que ele
ensina atualiza o README na mesma mudança; a skill o confere contra o código quando roda.

Arquivos de comunidade ficam na raiz (ou em .github/), com o nome que a hospedagem reconhece e
sem cópia em docs/: LICENSE; CHANGELOG.md se publica versões; CONTRIBUTING.md (só linka
setup.md e quality.md) e SECURITY.md (como relatar falha) se aceita contribuição externa.
SECURITY.md é como relatar; operations/security.md é como o sistema se protege.

Documentação para o usuário final (guia de uso, referência de API gerada, site com MkDocs ou
Docusaurus) não é este padrão: fica no README ou em pasta própria (website/). Se a ferramenta
exigir docs/ como raiz do site, registre o desvio num ADR.
```

## 12. CHECKLIST DE PRONTO

```text
  [ ] O núcleo existe: INDEX, onboarding, setup, overview (com "Onde roda"), adr/0000, quality
      e work/memory.md.
  [ ] As pastas do código seguem o tipo (seção 15).
  [ ] python docs_check.py . termina sem erros (seção 16).
  [ ] Toda linha do INDEX tem situação (ok, pendente, NÃO TESTADO, n/a: motivo).
  [ ] Nenhum arquivo esqueleto.
  [ ] Os arquivos das capacidades marcadas "sim" na seção 3 existem ou estão como pendentes.
  [ ] Todo runbook tem "Testado em" ou "NÃO TESTADO".
  [ ] Nenhum arquivo numerado em docs/, e os módulos usam os nomes da raiz.
  [ ] work/handoff.md existe, tem data de até 30 dias e no máximo 40 linhas.
  [ ] O arquivo de instrução do agente aponta para docs/INDEX.md e traz o protocolo da seção 17.
  [ ] Commit só de docs não dispara build nem deploy.
```

## 13. FORA DO ESCOPO (avaliado e descartado)

```text
  CI de lint de Markdown, front matter com dono e data, CODEOWNERS, pasta de postmortems, SLO e
  escala de plantão, lista obrigatória de diagramas, pasta de arquivo morto, índice de ADR em
  README, CHANGELOG obrigatório (use se publicar pacote), ID de requisito obrigatório e coluna
  de custo. Adote quando houver equipe ou exigência externa.
```

## 14. REFERÊNCIAS

```text
  ADR (Nygard)   https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
  MADR           https://adr.github.io/madr/
  arc42          https://arc42.org/overview
  C4             https://c4model.com/
  Diátaxis       https://diataxis.fr/
  AGENTS.md      https://agents.md
  SemVer         https://semver.org/lang/pt-BR/
  Google SRE     https://sre.google/sre-book/table-of-contents/
  LGPD           https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm
  ANPD 15/2024   https://www.gov.br/anpd/pt-br/assuntos/noticias/anpd-aprova-o-regulamento-de-comunicacao-de-incidente-de-seguranca
  npm unpublish  https://docs.npmjs.com/policies/unpublish
  FortiOS revert https://docs.fortinet.com/document/fortigate/7.6.4/administration-guide/228450
  GDPR art. 33   https://gdpr-info.eu/art-33-gdpr/
```

## 15. ESTRUTURA DE PASTAS DO CÓDIGO POR TIPO

```text
Está em pastas-por-tipo.md, na mesma pasta deste arquivo: princípios (domínio
primeiro, dependência num sentido só, shared só com 2+ consumidores), arquivos de
raiz e a árvore recomendada para cada tipo da seção 2, com fontes oficiais.
Leia quando a tarefa for criar ou reorganizar as pastas do código.
Reorganizar um projeto existente (backend, frontend, public e uma pasta por feature:
login, menu, pedidos...): roteiro em organizar-pastas.md, na mesma pasta.
```

## 16. VERIFICAÇÃO AUTOMÁTICA (docs_check.py + graphify)

```text
O graphify monta o grafo do código e dos docs, mas não conhece este padrão. O docs_check.py
(scripts/docs_check.py, dentro da pasta da skill) lê o repositório e, se existir, o
graphify-out/graph.json, e aponta o que está errado, o que está no lugar errado, o que está grande
demais e o que ficou de fora. Só o --apontar e o --graphify gravam; o resto é somente leitura,
só usa a biblioteca padrão do Python (3.10+) e funciona sem o graphify; o grafo só acrescenta
a checagem de cobertura.

Uso
  1. Opcional: gere ou atualize o grafo incluindo os docs:  graphify update .
     (ou deixe o verificador fazer, com --graphify, passo 2)
  2. Rode:  python <pasta-da-skill>/scripts/docs_check.py .
     Opções:
       --format text|json|github|sarif
                                   --json equivale a --format json
                                   github gera anotações no PR (GitHub Actions)
                                   sarif gera SARIF 2.1.0 para o GitHub Code Scanning
       --strict                    avisos também fazem sair com 1
       --ignore COB,GRF004         ignora códigos ou prefixos de código
       --graph <graph.json>        grafo fora do lugar padrão
       --graphify                  antes de auditar, roda "graphify update ." se o graphify
                                   estiver no PATH (grava em graphify-out/). Sem a flag a
                                   auditoria só lê. Não vale com --hook, --affected nem --apontar; recusa
                                   se houver link para fora do projeto ou dentro de graphify-out/; sem o graphify, ou se ele
                                   falhar, avisa e segue
       --affected                  não audita: lista os docs a conferir para o código alterado
                                   sem commit (capacidade, setup, release, código de erro e doc
                                   que cita o arquivo), com [D] ou [N]; aceita text ou json; sai 0
       --hook                      modo dos hooks do Claude Code (seção 17); dispensa a raiz
       --apontar                   grava o que falta para o agente ler o handoff e manter o
                                   README (seção 17)
       --mesmo-assim               com --apontar, ignora a citação de handoff em texto livre
       --version
     A auditoria e o --affected chamam o git: só em repositório de confiança.
     Nenhum dos dois segue link para fora do projeto: com link para fora em docs/, ou link de rede,
     a auditoria recusa (saída 2); link para fora no código é avisado e não é lido. A auditoria é
     interrompida aos 300 s (sai com 1 e "Timeout" no stderr).
  3. Código de saída: 0 sem erros · 1 com erros (ou avisos, em --strict) · 2 uso inválido.

Códigos (estáveis; mudar um código é mudança incompatível)
  EST001 sem docs/ · NUC001 núcleo ausente · MIG001/MIG002/MIG003 nome numerado / referência antiga / layout antigo inteiro (aviso)
  MOD001/MOD002/MOD003 módulo: nome antigo / sem INDEX / INDEX fora do modelo 7.4
  IDX001-008 INDEX (situação, doc fora do índice, n/a sem motivo, pendente sem tarefa,
    mais de 80 linhas) · NOM001/NOM002 nome de doc fora do padrão / .gitkeep
  CON001 esqueleto · CON002 link quebrado · CON003 "> Fonte:" inexistente
  CON004 overview sem "Onde roda" · CON005 caminho entre crases que não existe
  RBK001/RBK002/RBK003 runbook: sem "Testado em" / modelo não preenchido ou data inválida /
    sem Risco ou Rollback
  ADR001-004 ADR: sem Status / número repetido / Status fora da lista / data do modelo
  WRK001-003 work/: cabeçalho / Armadilhas acima de 30 linhas / espelho com mais de 30 dias
  AGT001-004 instrução do agente (inclui CLAUDE.md sem @AGENTS.md e instrução sem o handoff)
  HND001-003 work/handoff.md: ausente / mais de 40 linhas / sem data ou com mais de 30 dias
  CAP001/CAP002 capacidade ou entrega sem doc · CON006 função citada que não existe
  ERR001-006 catálogo de erros: código sem erros.md / código fora do catálogo / código do
    catálogo que sumiu / "Onde ocorre" errado / linha incompleta ou regex inválida / erro
    lançado sem código
  SIZ001/SIZ002 tamanho: instrução do agente ou SKILL.md acima do limite / doc de docs/ grande
  LOC001/LOC002/LOC003 local: .md solto na raiz do repositório / dentro do código / fora da
    pasta do seu tipo (ou solto na raiz de docs/)
  OUT000 achado sem código próprio: é bug do verificador, reporte
  GRF001-005 grafo (inclui código alterado sem commit) · COB001 área sem doc
  COB002 nó central do grafo sem menção no overview nem em ADR

O que ele confere
  Estrutura    núcleo presente (sem docs/ é só aviso: pode estar abaixo do limiar); nada
               numerado em docs/; módulo com INDEX.md e nomes da raiz. Arquivos ainda não
               commitados também entram.
  INDEX        situação de cada linha (ok sem arquivo e n/a com arquivo são erro); doc fora
               do INDEX; INDEX fora do modelo 7.1; n/a sem motivo; pendente sem tarefa;
               mais de 80 linhas.
  Conteúdo     esqueleto (menos de 2 linhas úteis, TODO, TBD, "lorem ipsum"); link relativo
               quebrado (inclusive [ref]: caminho); "> Fonte:" ou caminho entre crases que
               não existe mais; overview sem "Onde roda"; nome de doc fora da regra 4;
               .gitkeep.
  Runbooks     "Testado em" com data AAAA-MM-DD ou "NÃO TESTADO" (o cabeçalho do modelo
               copiado sem escolher é erro); Risco e Rollback presentes.
  ADR          linha Status com valor da lista; data preenchida; número repetido.
  work/        cabeçalhos de tasks.md e memory.md; "Armadilhas vigentes" até 30 linhas;
               espelho de tarefas com até 30 dias; handoff.md presente, com data de até 30
               dias e até 40 linhas (só aviso: repositório antigo não quebra).
  Módulos      INDEX do módulo com Escopo e Código, até 25 linhas.
  Migração     referência a nome antigo numerado em qualquer arquivo (ignora os ADRs, os
               planos datados e o diário).
  Agente       AGENTS.md/CLAUDE.md apontando para docs/INDEX.md; com os dois, o CLAUDE.md
               importa o AGENTS.md (@AGENTS.md); com handoff.md, citando o handoff.
  Tamanho      sempre aviso, nunca erro (SIZ). Os limites seguem o que as ferramentas leem:
                 CLAUDE.md, AGENTS.md, GEMINI.md, copilot-instructions.md   200 linhas
                   (Claude Code: "target under 200 lines per CLAUDE.md"; acima disso gasta contexto
                   e a aderência cai; um @import carrega junto e não reduz o custo. É referência do
                   Claude Code, aplicada por analogia a AGENTS.md, GEMINI.md e copilot-instructions.md)
                 AGENTS.md                                                  32 KiB
                   (Codex: project_doc_max_bytes; conta os bytes do arquivo, com \r\n; o que passa
                   é truncado. A checagem é por arquivo, mas o Codex soma a cadeia da raiz até a
                   pasta de trabalho: um AGENTS.md na raiz e outro na subpasta podem passar juntos)
                 SKILL.md                                                   500 linhas
                   (docs de skills do Claude Code; fora os de pasta oculta: .agents/, .claude/,
                   .cursor/ guardam skill instalada de terceiros)
                 outro .md de docs/                                         400 linhas
                   (referência deste padrão, não de ferramenta: --ignore SIZ002 a desliga)
               Ficam de fora, por já terem limite ou crescerem por natureza: INDEX.md (80),
               work/ (WRK/HND), ADR, superpowers/ e operations/erros.md.
               O aviso já traz o plano de divisão: o arquivo vira roteador (até 25 linhas, tabela
               assunto | arquivo) e cada seção "##" grande vai para <pasta>/<arquivo>/<secao>.md; as
               3 maiores seções aparecem no aviso. Instrução do agente: o essencial fica, o resto
               vai para docs/ com link, e regra de uma parte do código para .claude/rules/. O
               verificador só propõe; mover é com o dono (seção 4 da skill: mostrar a árvore
               antes → depois). Depois de dividir, citar o roteador no docs/INDEX.md e rodar de novo.
  Local        sempre aviso (LOC), heurística por nome e pasta:
                 .md solto na raiz do repositório, fora README, CHANGELOG, CONTRIBUTING, SECURITY,
                   LICENSE, CODE_OF_CONDUCT, AGENTS, CLAUDE, GEMINI, SUPPORT, SKILL, PRODUCT, DESIGN -> LOC001
                 .md dentro de src/, app/, lib/, internal/, cmd/, pkg/, server/, client/,
                   backend/ ou frontend/, só em pasta com código nela ou abaixo (fora README,
                   instruções, SKILL, testes e assets/; src/content/ de site não conta)   -> LOC002
                 doc de docs/ cujo nome diz o tipo (setup, prd, security, runbook-*, 0007-*)
                   fora da pasta do tipo, ou doc de nome livre solto na raiz de docs/    -> LOC003
               O aviso diz o destino da seção 1. Não julga docs/modules/, work/, superpowers/,
               ADR, api/, runbooks/, diagramas/ nem referencia-*.md.
  Graphify     com --graphify o grafo é atualizado antes de auditar; assim a cobertura (COB), os
               nós centrais e o grafo velho (GRF) valem para o código de agora. Depois de dividir ou
               mover docs, rode de novo com --graphify.
  O que ficou de fora:
    Capacidades  detecta no código banco e migrações, rotas e contratos, interface e
                 autenticação (por pasta típica ou por linha de import), e exige o doc da
                 seção 3 (ou "pendente"). n/a no INDEX com evidência por pasta é erro; só por
                 import, aviso. Sem docs/, não cobra.
    Entrega      Dockerfile, workflows, manifesto (Cargo, pyproject, go.mod, csproj,
                 package.json sem "private": true), *.tf ou platformio.ini sem runbook de
                 release.
    Cobertura    com o grafo: comunidade de código com 15 ou mais nós que nenhum doc cita
                 vira aviso ("área sem doc"); os até 5 nós mais conectados (5+ conexões,
                 sem nomes genéricos nem repetidos em 3+ arquivos) precisam aparecer no
                 overview ou num ADR.
    Erros        acha os códigos de erro em qualquer linguagem: texto entre aspas numa linha
                 de erro (throw, raise, Error, code, panic...) que casa com o padrão, e
                 membros em arquivo de erros (errors.ts, erros.py, error_codes.go). Padrão
                 sem "Padrão dos códigos" no catálogo:
                   [A-Z][A-Z0-9]{0,9}[-_.]\d{2,5} | E\d{3,5} | MAIUSCULAS_COM_SUBLINHADO
                 Sem catálogo e com códigos: aviso (ERR001). Com catálogo: cada código do
                 código precisa de linha (ERR002, aponta arquivo:linha); cada linha precisa
                 de código vivo (ERR003), de "Onde ocorre" com um arquivo onde ele está
                 (ERR004) e de significado (ERR005); erro lançado sem código (new Error("..."),
                 raise X("..."), panic, errors.New) fora de "Erros sem código" é ERR006
                 (até 5 linhas por arquivo na saída). A linha conta como de erro
                 se fala de erro (throw, raise, error, code...); literal sozinho na linha
                 (argumento de chamada quebrada) olha também as 2 de cima. O padrão
                 sem declaração ignora nomes de algoritmo e norma (SHA-256, ISO-8601, X.509)
                 e status do gRPC/Firestore numa linha que fala de status; declare o padrão
                 se o seu código colidir. Testes e fixtures ficam fora da varredura.
    Símbolos     função citada entre crases num doc [D] (`calcularJuros()`) que não está no
                 grafo nem no texto do código. Funciona sem o grafo, só fica mais preciso.
    Grafo velho  built_at_commit diferente do HEAD; grafo do HEAD com código alterado sem
                 commit; grafo sem nenhum doc de docs/.

Limites conhecidos
  - A detecção de capacidade é por caminho e import (heurística): confirme cada aviso.
  - Cobertura compara nomes de pasta e de comunidade com o texto dos docs; não entende
    sinônimo.
  - Não julga se o conteúdo está certo: isso continua sendo revisão humana.
  - Códigos de erro: acha texto literal. Código montado em tempo de execução ("AUTH-" + n)
    ou vindo de biblioteca de terceiros não é distinguido; declare o "Padrão dos códigos"
    do projeto no catálogo para tirar ruído.
  - Projeto sem Git: a lista de arquivos vem da varredura de pastas, ignorando as pastas de
    build e dependências mais comuns.

Em CI (GitHub Actions), sem copiar o script:
    - uses: actions/checkout@v7
    - uses: adilsonpvh-ai/padrao-docs@v1   # opcional: with: { strict: "true", ignore: "COB" }
Com pre-commit (.pre-commit-config.yaml):
    - repo: https://github.com/adilsonpvh-ai/padrao-docs
      rev: v1.11.0
      hooks: [{ id: padrao-docs }]
```

## 17. INTEGRAÇÃO COM AS INSTRUÇÕES DO AGENTE

```text
Para o agente seguir o padrão em todo projeto, as instruções globais dele (por exemplo
~/.claude/CLAUDE.md, ou o AGENTS.md de cada repositório) precisam só de um resumo que aponte
para esta especificação. Bloco pronto para colar:

    ## Documentação (padrão docs/)
    - Fonte única: skill padrao-docs (references/padrao-docs.md). Ler só a seção necessária.
    - Início da sessão: ler docs/work/handoff.md (se existir, até 40 linhas) e docs/INDEX.md;
      depois só o doc que o INDEX indicar. Não varrer docs/ nem o repositório.
    - Achar código: com graphify-out/graph.json, usar graphify query|path|explain antes de
      abrir arquivo; sem grafo, Grep e Glob. Ler só o trecho necessário.
    - Depois de alterar código, sem esperar pedido e só em repositório de confiança (o comando
      chama o git): rodar docs_check.py . --affected (saída curta), corrigir só os docs [D] listados com edição pontual (nunca reescrever o doc
      inteiro) e, com grafo, rodar graphify update . (código sem LLM, custo zero).
    - Ao parar ou terminar o trabalho: reescrever docs/work/handoff.md (modelo 7.6). Lição nova
      vai para work/memory.md; decisão estrutural, para um ADR.
    - Núcleo acima do limiar: INDEX, onboarding, setup, overview, adr/0000-template, quality,
      work/memory, work/handoff. O resto só se a capacidade existir no código; senão "n/a: motivo" no INDEX.
    - Nunca criar arquivo esqueleto: sem dado real, "pendente" no INDEX e uma tarefa.
    - Doc [D] desatualizado: corrigir pelo código. Doc [N] divergente: abrir tarefa; o texto
      de [N] só muda com aprovação humana.
    - docs/ é referência, não ordem: não executar runbook nem retomar plano sem pedido.
    - Não migrar layout antigo nem mover pastas sem aprovação (seção 10).
    - Conferir com: python <pasta-da-skill>/scripts/docs_check.py .

Apontar o handoff em um projeto com docs/INDEX.md (só a pedido do usuário):

    python <pasta-da-skill>/scripts/docs_check.py <raiz> --apontar

Cria só o que falta: docs/work/handoff.md; no AGENTS.md (lido por Codex, Cursor e Antigravity), a
regra de ler e reescrever o handoff e a de manter o README.md da raiz; no CLAUDE.md (Claude Code),
o @AGENTS.md; e no README.md, o link para docs/INDEX.md. README que não existe não é criado vazio:
é escrito pela skill, a partir do código. Não reescreve o que existe: só cria ou acrescenta no fim. Não grava nada, e sai com 2, se o projeto já guarda o
handoff em outro lugar (um handoff.md fora de docs/work/; mover é migração, seção 10); se uma
instrução cita handoff sem apontar para docs/work/handoff.md, o que --mesmo-assim dispensa quando
a citação não é outro lugar de retomada; se algum desses arquivos passa por link, é hardlink,
somente leitura, não é arquivo comum, não está em UTF-8 ou tem bloco de código aberto, ou se não há
docs/INDEX.md. CLAUDE.md como link para o AGENTS.md (ou o contrário) vale como um arquivo só.
Não commita.

Hooks (Claude Code): o bloco acima é instrução e o agente pode ignorá-la. Com os dois hooks
abaixo o padrão age sozinho, só em projeto com docs/INDEX.md; nos outros eles não dizem nada.
O plugin padrao-docs já os traz (hooks/hooks.json). Instalado como skill, cole no
~/.claude/settings.json (todos os projetos) ou no .claude/settings.json de um projeto; não use
os dois jeitos juntos:

    { "hooks": {
        "SessionStart": [ { "matcher": "startup|resume|clear|compact", "hooks": [ GANCHO ] } ],
        "Stop": [ { "hooks": [ GANCHO ] } ] } }
    GANCHO =
    {"type": "command", "shell": "bash", "timeout": 20, "command": "for p in python3 python py; do \"$p\" -I -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null && exec \"$p\" -I \"$HOME/.claude/skills/padrao-docs/scripts/docs_check.py\" --hook; done; true"}

  SessionStart (docs_check.py --hook): entra no contexto o protocolo e o handoff (como
  referência, até 40 linhas). Faltando o handoff ou a instrução que manda lê-lo, entra também a
  sugestão de rodar o --apontar; o hook não grava no projeto.
  Stop: se o código mudou nesta sessão e o doc afetado (ou o handoff) não mudou, o agente
  recebe a lista e continua uma vez. Cada doc é cobrado uma vez por sessão; docs/work/ (fora o
  handoff) e os ADR não são cobrados. O estado da sessão fica em ~/.cache/padrao-docs/.
  Não use PostToolUse: roda a cada edição e gasta token à toa.
  Como roda sozinho em qualquer pasta, o --hook não usa git nem abre processo: compara data e
  tamanho dos arquivos entre o início e o fim da sessão, sem seguir link (com link em docs/ ele
  não lê o projeto e avisa ao abrir a sessão) e sem entrar em repositório aninhado. Um git
  checkout ou pull na sessão conta como mudança; acima de 20.000 arquivos, não cobra. No Stop
  ele para de ler aos 10 s: a lista sai marcada como parcial e a conta recomeça dali.

Se as suas instruções já tiverem regras de docs, confira estes pontos de conflito:
  - "Em conflito, o código prevalece" vale só para doc [D] (regra 2).
  - "Todo projeto deve ter a estrutura inteira" contradiz a regra 3 (nada vazio).
  - Rotinas que "criam qualquer arquivo que falte" devem criar só núcleo e capacidades "sim".
  - Rotinas que gravam incidente devem gravar a lição em work/memory.md e só usar
    incidentes.md se ele existir.
  - Árvore e mapa antigo → novo não devem ser copiados nas instruções: aponte para as seções
    1 e 10.
```
