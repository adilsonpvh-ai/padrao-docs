# PADRÃO GLOBAL DE DOCUMENTAÇÃO docs/

Versão: 1.2.0 · Revisão: 2026-11-30 · Licença: MIT  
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
│   └── runbooks/               (C) [N] Procedimentos de execução humana (modelo 7.3)
│       ├── _template.md        (C) Nasce junto com o primeiro runbook
│       ├── release.md          (C) Publicar e reverter versão (qualquer tipo de entrega)
│       ├── backup-restore.md   (C) Só se houver dado persistente que você opera
│       └── incidentes.md       (C) Algo em produção que alguém opera, ou dado pessoal tratado
├── modules/<modulo>/           (C) Domínio, app ou pacote com backlog próprio (regra 5)
│   ├── INDEX.md
│   └── product/  architecture/  work/
├── work/                       [V]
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
    | dados, migrações        | architecture/banco-de-dados.md         | n/a: sem persistência |
    | jornada, estado         | architecture/fluxos.md                 | ok                    |
    | decisão já tomada       | architecture/adr/                      | ok                    |
    | requisito               | product/prd.md                         | ok                    |
    | regra, permissão        | product/rules.md                       | ok                    |
    | interface               | product/design.md                      | n/a: CLI simples      |
    | token, componente visual| product/design-system.md               | n/a: sem UI própria   |
    | segurança, segredo      | operations/security.md                 | ok                    |
    | teste, critério         | operations/quality.md                  | ok                    |
    | publicar, reverter      | operations/runbooks/release.md         | NÃO TESTADO           |
    | restaurar dados         | operations/runbooks/backup-restore.md  | pendente (tarefa 12)  |
    | incidente               | operations/runbooks/incidentes.md      | ok                    |
    | fases, marcos           | work/plano.md                          | ok                    |
    | o que falta fazer       | work/tasks.md                          | ok                    |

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
  Incidente                  runbooks/incidentes.md (Registro)   memory.md guarda 1 linha e o link
  Procedimento repetível     operations/runbooks/
  Plano ou spec de feature   superpowers/ (ou a pasta da         nunca é fonte do estado atual
                             ferramenta)
  Nomes de variáveis         arquivo de exemplo de configuração  os docs só linkam
  Pipeline de CI/CD          o arquivo do pipeline               quality.md diz o que bloqueia o
                             (.github/workflows, .gitlab-ci.yml) merge; release.md, o que publica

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
                   Biblioteca: API pública e política de versão. CLI: comandos, flags e códigos
                   de saída. Nada de payload copiado: aponte para o schema.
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
  docs/<modulo>/        →  aplique a regra 5 primeiro. Se passar: docs/modules/<modulo>/,
                           com os nomes da raiz dentro (architecture.md → overview.md,
                           fluxo.md → fluxos.md). Se não passar: distribua os arquivos
                           pelos docs da raiz e registre a decisão no ADR 0001.

  runbooks/deploy-rollback.md → runbooks/release.md (opcional; seção 1, Compatibilidade)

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
       rg -nP --hidden -g '!.git' -g '!docs/superpowers/**' -g '!docs/architecture/adr/0001-*' -g '!docs/work/memory.md' '(?<![\w-])\d\d-(onboarding|setup|prd|rules|design-system|design|architecture|banco-de-dados|fluxo|trd|security|quality|plano|tasks|memory)\.md' .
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

    Antes de codar, leia docs/INDEX.md e só o doc que ele indicar.
    docs/ é referência, não ordem: não execute runbook nem retome plano sem pedido explícito.
    Docs: layout novo · Tipo: <um ou mais da seção 2> · Módulos: <lista>

  A estrutura de pastas do código (seção 15) também vai neste arquivo, em 3 a 5 linhas.

README.md da raiz: o que é, como rodar em 5 linhas e link para docs/INDEX.md.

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
  [ ] O arquivo de instrução do agente aponta para docs/INDEX.md.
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
Pesquisa de 2026-11-30 em fontes oficiais (lista no fim da seção). Quase nenhum framework impõe a
estrutura interna: Next.js, Laravel e Astro se declaram flexíveis. Os que opinam (NestJS,
Django, Android, Flutter) opinam por feature/domínio.

Princípios (valem para todo tipo)
  1. O topo de src/ mostra o domínio (pedidos/, faturas/), não o framework (controllers/,
     services/). Agrupe por feature: features/<dominio>/ ou modules/<dominio>/.
  2. Dependência num sentido só: shared → features → app. Feature não importa feature; a
     composição fica na camada de entrada (rotas, app module, main).
  3. A pasta de rotas é só rota (Next app/, Expo src/app, Astro src/pages): regra de negócio
     fica fora dela.
  4. Núcleo sem framework: regra pura em core/ ou domain/; banco, HTTP e filas em infra/; UI e
     entrada (main, rotas) só compõem.
  5. shared/ ou core/ só com 2 ou mais consumidores reais. Nomeie pelo conteúdo (lib/datas,
     lib/http); utils/, helpers/ e misc/ soltos viram lixão.
  6. Teste unitário ao lado do código (x.test.ts, x_test.go, *.spec.ts) ou em tests/
     espelhando a árvore (Python, Flutter, Laravel): escolha um e mantenha. E2E em e2e/ ou
     tests/e2e/.
  7. src/ quando a raiz tem muita configuração (JS/TS, Python lib); Go e Rust seguem o próprio
     layout.
  8. Privado por padrão: internal/ (Go), _pasta (Next), sem barrel files (index.ts que
     reexporta tudo).
  9. Pasta nasce com o primeiro arquivo; não crie pastas vazias "para depois".
  10. Consistência vale mais que a estrutura ideal: escolha uma e registre num ADR. O ADR é a
      fonte; o AGENTS.md/CLAUDE.md e os "Blocos" do overview.md só resumem e linkam.

Arquivos de raiz (todo tipo)
  Essenciais: README.md · .gitignore · manifesto (package.json, pyproject.toml, go.mod,
  Cargo.toml, *.sln) · lockfile versionado · .env.example (nunca o .env) · config de lint e
  formatação · AGENTS.md/CLAUDE.md.
  Se aplicável: .github/workflows/ (ou CI equivalente) · Dockerfile + .dockerignore + compose.yaml · LICENSE (se público ou
  distribuído) · CHANGELOG.md (se publica versões) · .editorconfig · .nvmrc/.tool-versions.
  Só com equipe ou open source: CODEOWNERS, CONTRIBUTING.md, SECURITY.md, templates de issue e
  PR (em .github/).

Árvores por tipo (topo; o resto segue os princípios)

  App web full-stack (Next.js)
    src/app/                  só rotas: page, layout, route, (grupos), _privadas
    src/features/<dominio>/   components, actions/api, hooks, schema, types, testes juntos
    src/components/ui/        componentes compartilhados (2+ features)
    src/lib/                  clientes (db, http, auth), por conteúdo
    public/  e2e/  scripts/  docs/
    Laravel: app/ (Http, Models...), routes/, database/migrations/, resources/, tests/.
    Django: um app por domínio (models, views, migrations, tests).
    .NET: src/<App>.Core (regra pura) · src/<App>.Infrastructure (EF, repositórios) ·
    src/<App>.Web (controllers, composição) · tests/.

  API / serviço / worker
    NestJS: src/<dominio>/{dto, x.controller.ts, x.service.ts, x.module.ts} · src/main.ts · test/
    FastAPI: app/{main.py, dependencies.py, <dominio>/{router,schemas,service,models}.py} · tests/
    Go: go.mod · cmd/<binario>/main.go (api, worker) · internal/<dominio>/ (sem pkg/)
    Worker reutiliza o mesmo núcleo do domínio; não duplica regra.

  Site estático / SPA
    Astro: src/pages/ (única pasta obrigatória) · src/components/ · src/layouts/ · public/
    SPA (Vite): src/{app, features, components, hooks, lib, stores, types, assets} · public/
    Landing pequena: por tipo (pages/components) basta; features/ só com domínio real.

  Mobile
    Expo: src/app/ (só rotas) · src/components/ · src/hooks/ · assets/ · app.json · eas.json
    Flutter: lib/ui/<feature>/{view_models,widgets} · lib/ui/core/ · lib/domain/models/ ·
    lib/data/{repositories,services} · lib/main_<ambiente>.dart · test/ espelhando lib/
    Nativo: módulos app → feature → data/core; não modularize cedo (cada módulo custa config).

  Monorepo (Turborepo/pnpm)
    apps/<app>/       o que é implantado (web, api, worker)
    packages/<lib>/   bibliotecas internas e configs (ui, config-eslint, config-typescript)
    package.json (private, só tooling) · pnpm-workspace.yaml · turbo.json · lockfile · docs/
    Sem pacotes aninhados; dependência instalada no pacote que usa; nada de packages/utils.

  Biblioteca / SDK / pacote
    Python: pyproject.toml · src/<pacote>/ · tests/ (src layout evita testar a cópia errada)
    Rust: Cargo.toml · src/lib.rs · tests/ (integração) · examples/ · benches/
    Go: go.mod e código na raiz · internal/ para o que não é API pública · *_test.go junto
    npm: package.json com exports, type e files · src/ (fonte TS) · dist/ gerado, fora do git
    .NET: *.sln · src/<Projeto>/ · tests/ · Directory.Build.props (convenção de comunidade)

  CLI
    Casca fina sobre uma biblioteca testável sem subprocess.
    Python: src/<pacote>/cli.py + __main__.py · [project.scripts] no pyproject.toml
    Go: main.go na raiz (1 comando) ou cmd/<prog>/ + internal/ (vários)
    Rust: src/main.rs fino + src/lib.rs · src/bin/ para vários binários
    npm: campo bin, arquivo com #!/usr/bin/env node

  App desktop
    Tauri: src/ (frontend) · src-tauri/{Cargo.toml, tauri.conf.json, src/main.rs mínimo,
    src/lib.rs, capabilities/, icons/}
    Electron: src/main.ts (processo main) · src/preload.ts · src/renderer/ · out/ gerado
    .NET (WPF/WinUI/Avalonia): src/App · src/App.Core · tests/
    Certificado de assinatura nunca no repositório.

  Infra como código e redes
    Repo com mais de uma ferramenta: um prefixo por ferramenta (terraform/, ansible/,
    configs/). Ambientes: só os que existem (envs/prod sozinho é válido).
    Raiz: .gitignore cobrindo .terraform/, *.tfstate*, *.tfvars e planos salvos ·
    requirements.yml (coleções Ansible, versões fixadas) · .terraform.lock.hcl versionado.
    Terraform: modules/<nome>/{main.tf, variables.tf, outputs.tf, README.md} ·
    envs/<ambiente>/{main.tf, providers.tf, terraform.tf, backend.tf} · .terraform.lock.hcl
    versionado. Nunca no git: terraform.tfstate*, .terraform/, planos salvos, .tfvars com
    segredo. State remoto, criptografado, com lock; um state por ambiente.
    Ansible: inventories/<ambiente>/{hosts, group_vars/, host_vars/} ·
    roles/<role>/{tasks,handlers,templates,files,vars,defaults,meta}/ · site.yml ·
    ansible.cfg · segredos em ansible-vault com prefixo vault_.
    Configs de FortiGate e switches (sem padrão oficial): configs/<site>/<equipamento>.conf
    (backup SANITIZADO: sem hash de senha, PSK de VPN nem chave privada) · templates/
    (Jinja2) · scripts/.

  Pipeline de dados / ML
    Cookiecutter Data Science: data/{raw,external,interim,processed} (raw imutável, fora do
    git) · notebooks/ (N.N-autor-descricao) · <modulo>/ (código real) · models/ · reports/
    dbt: models/{staging,intermediate,marts}/ · seeds/ · snapshots/ · macros/ · tests/
    Airflow: dags/ (só definição: sem I/O nem Variable.get() no topo) · plugins/ · include/ ·
    tests/ (testa DagBag.import_errors)
    Notebook não é código de produção: a lógica vai para o módulo.

  Script / automação
    scripts/ com um arquivo por tarefa (verbo-substantivo) · lib/ ou common.ps1 para funções
    compartilhadas · tests/ (Pester, bats, pytest)
    PowerShell reutilizável: <Modulo>/<Modulo>.psm1 + <Modulo>.psd1, Export-ModuleMember.
    Python avulso: metadados inline (bloco # /// script, PEP 723) em vez de pyproject.toml.
    Sempre: $ErrorActionPreference = 'Stop' ou set -euo pipefail; credencial nunca no código.
    3 ou mais scripts compartilhando funções: vire módulo ou CLI.

  Embarcado / firmware
    PlatformIO: platformio.ini · src/ · include/ · lib/<Lib>/{include,src} · test/test_<nome>/
    ESP-IDF: CMakeLists.txt · main/ · components/<c>/ · sdkconfig.defaults versionado
    (build/ fora do git; sdkconfig é opcional, prefira versionar só o defaults)
    Zephyr: CMakeLists.txt · prj.conf · app.overlay · src/ · build/ fora da árvore
    Extras: boards/, partitions.csv, hardware/ na raiz (esquemático). Pinagem em
    docs/architecture/trd.md. Versão do SDK e da toolchain fixada. Chaves de assinatura e
    Wi-Fi fora do repositório.

Fontes
  Next.js       https://nextjs.org/docs/app/getting-started/project-structure
  bulletproof   https://github.com/alan2207/bulletproof-react/blob/master/docs/project-structure.md
  NestJS        https://docs.nestjs.com/modules
  FastAPI       https://fastapi.tiangolo.com/tutorial/bigger-applications/
  Go            https://go.dev/doc/modules/layout
  .NET          https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures
  Astro         https://docs.astro.build/en/basics/project-structure/
  Expo          https://docs.expo.dev/router/basics/core-concepts/
  Flutter       https://docs.flutter.dev/app-architecture/case-study
  Android       https://developer.android.com/topic/modularization/patterns
  Turborepo     https://turborepo.dev/docs/crafting-your-repository/structuring-a-repository
  Python src    https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/
  Cargo         https://doc.rust-lang.org/cargo/guide/project-layout.html
  npm           https://docs.npmjs.com/cli/v11/configuring-npm/package-json
  Tauri         https://v2.tauri.app/start/project-structure/
  Terraform     https://developer.hashicorp.com/terraform/language/style
  Ansible       https://docs.ansible.com/ansible/latest/tips_tricks/sample_setup.html
  CCDS          https://cookiecutter-data-science.drivendata.org/
  dbt           https://docs.getdbt.com/best-practices/how-we-structure/1-guide-overview
  Airflow       https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html
  PowerShell    https://learn.microsoft.com/en-us/powershell/scripting/developer/module/how-to-write-a-powershell-script-module
  PEP 723       https://packaging.python.org/en/latest/specifications/inline-script-metadata/
  PlatformIO    https://docs.platformio.org/en/latest/advanced/unit-testing/structure/hierarchy.html
  ESP-IDF       https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-guides/build-system.html
  Zephyr        https://docs.zephyrproject.org/latest/develop/application/index.html
  Sem fonte oficial (convenção de comunidade): layout .NET com Directory.Build.props, árvore
  do Electron Forge, pastas do Airflow, layout de configs de FortiGate.
```

## 16. VERIFICAÇÃO AUTOMÁTICA (docs_check.py + graphify)

```text
O graphify monta o grafo do código e dos docs, mas não conhece este padrão. O docs_check.py
(scripts/docs_check.py, dentro da pasta da skill) lê o repositório e, se existir, o
graphify-out/graph.json, e aponta o que está errado e o que ficou de fora. É somente leitura,
só usa a biblioteca padrão do Python (3.10+) e funciona sem o graphify; o grafo só acrescenta
a checagem de cobertura.

Uso
  1. Opcional: gere ou atualize o grafo incluindo os docs:  graphify update .
  2. Rode:  python <pasta-da-skill>/scripts/docs_check.py .
     Opções:
       --format text|json|github   github = anotações no PR (GitHub Actions); --json é atalho
       --strict                    avisos também fazem sair com 1
       --ignore COB,GRF004         ignora códigos ou prefixos de código
       --graph <graph.json>        grafo fora do lugar padrão
       --version
  3. Código de saída: 0 sem erros · 1 com erros (ou avisos, em --strict) · 2 uso inválido.

Códigos (estáveis; mudar um código é mudança incompatível)
  EST001 sem docs/ · NUC001 núcleo ausente · MIG001/MIG002 nome numerado / referência antiga
  MOD001/MOD002/MOD003 módulo: nome antigo / sem INDEX / INDEX fora do modelo 7.4
  IDX001-008 INDEX (situação, doc fora do índice, n/a sem motivo, pendente sem tarefa,
    mais de 80 linhas) · NOM001/NOM002 nome de doc fora do padrão / .gitkeep
  CON001 esqueleto · CON002 link quebrado · CON003 "> Fonte:" inexistente
  CON004 overview sem "Onde roda" · CON005 caminho entre crases que não existe
  RBK001/RBK002/RBK003 runbook: sem "Testado em" / modelo não preenchido ou data inválida /
    sem Risco ou Rollback
  ADR001-004 ADR: sem Status / número repetido / Status fora da lista / data do modelo
  WRK001-003 work/: cabeçalho / Armadilhas acima de 30 linhas / espelho com mais de 30 dias
  AGT001-003 instrução do agente (inclui CLAUDE.md sem @AGENTS.md)
  CAP001/CAP002 capacidade ou entrega sem doc · GRF001-004 grafo · COB001 área sem doc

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
               espelho de tarefas com até 30 dias.
  Módulos      INDEX do módulo com Escopo e Código, até 25 linhas.
  Migração     referência a nome antigo numerado em qualquer arquivo (ignora o ADR 0001, os
               planos datados e o diário).
  Agente       AGENTS.md/CLAUDE.md apontando para docs/INDEX.md; com os dois, o CLAUDE.md
               importa o AGENTS.md (@AGENTS.md).
  O que ficou de fora:
    Capacidades  detecta no código banco e migrações, rotas e contratos, interface e
                 autenticação (por pasta típica ou por linha de import), e exige o doc da
                 seção 3 (ou "pendente"). n/a no INDEX com evidência por pasta é erro; só por
                 import, aviso. Sem docs/, não cobra.
    Entrega      Dockerfile, workflows, manifesto (Cargo, pyproject, go.mod, csproj,
                 package.json sem "private": true), *.tf ou platformio.ini sem runbook de
                 release.
    Cobertura    com o grafo: comunidade de código com 15 ou mais nós que nenhum doc cita
                 vira aviso ("área sem doc").
    Grafo velho  built_at_commit diferente do HEAD; grafo sem nenhum doc de docs/.

Limites conhecidos
  - A detecção de capacidade é por caminho e import (heurística): confirme cada aviso.
  - Cobertura compara nomes de pasta e de comunidade com o texto dos docs; não entende
    sinônimo.
  - Não julga se o conteúdo está certo: isso continua sendo revisão humana.
  - Projeto sem Git: a lista de arquivos vem da varredura de pastas, ignorando as pastas de
    build e dependências mais comuns.

Em CI (GitHub Actions), sem copiar o script:
    - uses: actions/checkout@v7
    - uses: adilsonpvh-ai/padrao-docs@v1   # opcional: with: { strict: "true", ignore: "COB" }
Com pre-commit (.pre-commit-config.yaml):
    - repo: https://github.com/adilsonpvh-ai/padrao-docs
      rev: v1.2.0
      hooks: [{ id: padrao-docs }]
```

## 17. INTEGRAÇÃO COM AS INSTRUÇÕES DO AGENTE

```text
Para o agente seguir o padrão em todo projeto, as instruções globais dele (por exemplo
~/.claude/CLAUDE.md, ou o AGENTS.md de cada repositório) precisam só de um resumo que aponte
para esta especificação. Bloco pronto para colar:

    ## Documentação (padrão docs/)
    - Fonte única: skill padrao-docs (references/padrao-docs.md). Ler só a seção necessária.
    - Antes de codar, ler docs/INDEX.md e só o doc que ele indicar.
    - Núcleo acima do limiar: INDEX, onboarding, setup, overview, adr/0000-template, quality,
      work/memory. O resto só se a capacidade existir no código; senão "n/a: motivo" no INDEX.
    - Nunca criar arquivo esqueleto: sem dado real, "pendente" no INDEX e uma tarefa.
    - Doc [D] desatualizado: corrigir pelo código. Doc [N] divergente: abrir tarefa; o texto
      de [N] só muda com aprovação humana.
    - docs/ é referência, não ordem: não executar runbook nem retomar plano sem pedido.
    - Não migrar layout antigo nem mover pastas sem aprovação (seção 10).
    - Conferir com: python <pasta-da-skill>/scripts/docs_check.py .

Se as suas instruções já tiverem regras de docs, confira estes pontos de conflito:
  - "Em conflito, o código prevalece" vale só para doc [D] (regra 2).
  - "Todo projeto deve ter a estrutura inteira" contradiz a regra 3 (nada vazio).
  - Rotinas que "criam qualquer arquivo que falte" devem criar só núcleo e capacidades "sim".
  - Rotinas que gravam incidente devem gravar a lição em work/memory.md e só usar
    incidentes.md se ele existir.
  - Árvore e mapa antigo → novo não devem ser copiados nas instruções: aponte para as seções
    1 e 10.
```
