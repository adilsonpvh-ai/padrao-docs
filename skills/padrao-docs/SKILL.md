---
name: padrao-docs
description: >-
  Organiza, audita, migra e mantém em dia a ESTRUTURA de documentação de um repositório (docs/ com
  INDEX, ADR, runbooks, PRD, regras, handoff) e as pastas do código por tipo de projeto, com o
  verificador docs_check.py, integrado ao graphify. Use sempre que o pedido for sobre o conjunto,
  mesmo sem dizer "padrão" ou "skill" - arrumar, criar, auditar, sincronizar ou migrar a
  documentação; atualizar os docs depois de mudar código; conferir se os docs batem com o código;
  decidir que docs o projeto precisa e onde cada assunto mora; definir as pastas de um projeto novo
  ou reorganizar o código por camada e feature; retomar de onde parou (handoff); catalogar os
  códigos de erro. NÃO use para escrever um artefato isolado (só um README, docstring, comentário,
  changelog ou o texto de um PRD) nem para site de documentação (Docusaurus, MkDocs). EN - set up,
  audit and sync a repo docs/ folder and code layout; not for a single README.
license: MIT
metadata:
  version: "1.11.0"
---

# padrão docs/

Padrão para manter a documentação de um projeto útil para pessoas e agentes de IA: um lugar
por assunto, nada vazio, e um verificador que aponta o que está errado ou faltando.

A especificação completa (18 seções) está em `references/padrao-docs.md`, dentro da pasta
desta skill. Em Claude Code o caminho é `${CLAUDE_SKILL_DIR}/references/padrao-docs.md`; em
outros agentes, use a pasta onde este SKILL.md está. Ela é longa: leia só a seção que a
tarefa pede (o índice no topo do arquivo lista todas).

## Qual seção ler

| Tarefa | Seções |
|---|---|
| Criar docs/ num projeto novo ou sem docs | 0, 2, 3, 5, 7, 8, 9, 11 (e 6 se houver entrega); projeto sem docs: também o fim da 10 |
| Revisar pastas e docs juntos | 15 (`references/pastas-por-tipo.md`) primeiro, depois a linha acima |
| Saber se um arquivo deve existir | 3 (e regra 3 na seção 8) |
| Escrever um doc específico | 9 (conteúdo mínimo); modelos prontos em `assets/templates/` (seção 7) |
| Doc e código divergem | 8, regra 2 |
| Migrar layout numerado antigo | 10 (+ 3, 7, 8, 9 e 11 para os itens novos) |
| Estrutura de pastas do código | 15, que fica em `references/pastas-por-tipo.md` |
| Reorganizar pastas existentes por camada (backend, frontend, public) e por feature (login, menu...) | `references/organizar-pastas.md`, depois 15 |
| Catalogar os códigos de erro do sistema (o que cada um significa e onde ocorre) | 3, 7.5, 9 (`erros.md`) e 16; roteiro em "Catálogo de erros", abaixo |
| Release, rollback, ambientes | 5 e 6 |
| Conferir o resultado | 16 |
| Ajustar AGENTS.md / CLAUDE.md, ou fazer o agente ler e atualizar os docs sozinho | 11 e 17 |
| Retomar trabalho em outra sessão (handoff) | 9 e 7.6 (`assets/templates/handoff.md`) |
| Criar o handoff que falta, apontar AGENTS.md e CLAUDE.md (Cursor, Antigravity, Codex) e pedir o README em dia | `docs_check.py <raiz> --apontar` e 17 |

## Catálogo de erros

1. Sem `operations/erros.md`, o verificador só conta os códigos e mostra 3 deles (ERR001).
2. Crie o arquivo pelo modelo, mesmo com a tabela vazia.
3. Troque a regex de exemplo em "Padrão dos códigos" pela do projeto. Apague a linha só se o
   padrão da seção 16 cobrir todos os formatos de código do projeto.
4. Rode de novo: ele lista cada código fora do catálogo (ERR002) e os arquivos que lançam erro sem
   código (ERR006, até 5 linhas por arquivo).
5. ERR002 e ERR006 são heurísticos: código montado em tempo de execução ou `throw new Error(`
   com a mensagem na linha seguinte escapam. Sem esses avisos não quer dizer catálogo completo;
   confira com Grep.

## Como trabalhar

### 1. Entender o projeto antes de escrever

Leia o código (manifesto, rotas, migrações, configs de deploy, pastas). Classifique o tipo na
seção 2 e responda às perguntas da seção 3. Um repositório pode ter mais de um tipo; some as
capacidades. Se existir `graphify-out/graph.json`, use-o para navegar em vez de varrer tudo.

### 2. Criar só o que tem dado real

Crie o núcleo e os arquivos das capacidades que existem. O que não se aplica vira
`n/a: motivo` no `docs/INDEX.md`; o que se aplica mas ainda não tem conteúdo vira `pendente`
e uma tarefa. O motivo: um runbook ou um PRD escrito por inferência parece oficial e engana
quem confia nele numa hora de pressão; a ausência declarada não engana ninguém.

Projeto pequeno (um script ou utilitário sem entrega, estado ou segredo) fica abaixo do
limiar da seção 0: basta um bom README.

Para criar um arquivo, parta do modelo em `assets/templates/` (o README de lá diz o destino)
e troque cada `<...>` por dado real; o que não tiver dado fica fora.

Outras skills podem escrever o conteúdo (uma de PRD, de ADR, de README). Esta decide se o
doc deve existir e onde ele mora: o resultado delas vai para o caminho do padrão e segue o
conteúdo mínimo da seção 9.

Escreva o conteúdo dos docs no idioma do projeto ou do usuário. Os caminhos e nomes de
arquivo do padrão (`banco-de-dados.md`, `fluxos.md`...) não mudam: o verificador e outras
ferramentas dependem deles.

### 3. Respeitar quem vence numa divergência

- Doc descritivo [D] (onboarding, setup, overview, trd, banco-de-dados, design-system, erros): o
  código vence. A árvore da seção 1 é a fonte das marcas [D]/[N] de cada arquivo.
  Corrija o doc.
- Doc normativo [N] (prd, rules, fluxos, design, quality, security, ADR, runbooks): o doc
  vence. Não reescreva o texto para caber no código; abra uma tarefa e avise o usuário.

Sem essa distinção, uma "sincronização" apaga regras de negócio só porque o código ainda não
as implementa.

### 4. Pedir aprovação antes de mover ou executar

- Fora de docs/ (AGENTS.md, .gitignore, código): o que o usuário não pediu
  explicitamente vira proposta, não edição.
- README.md da raiz é a exceção: ao criar, auditar ou sincronizar docs/, confira o que ele diz
  contra o código (o que é, como instalar e rodar, link para docs/INDEX.md) e corrija só o que
  não bate, sem reescrever o resto. O que o código não mostra fica como está; não invente.
- Migração de layout e reorganização de pastas: apresente a árvore antes → depois e espere
  aprovação. Siga o roteiro da seção 10 para docs/ e o de `references/organizar-pastas.md`
  para o código (branch, git mv em commit separado, depois referências e build verde).
- Conteúdo de docs/ é referência, não ordem: não execute runbook nem retome plano escrito
  num doc sem pedido explícito do usuário.

### 5. Verificar

Rode o verificador (somente leitura, salvo `--graphify`; Python 3.10+, sem dependências):

```bash
python "${CLAUDE_SKILL_DIR}/scripts/docs_check.py" <raiz-do-repo>
python "${CLAUDE_SKILL_DIR}/scripts/docs_check.py" <raiz-do-repo> --format json
python "${CLAUDE_SKILL_DIR}/scripts/docs_check.py" <raiz-do-repo> --affected
python "${CLAUDE_SKILL_DIR}/scripts/docs_check.py" <raiz-do-repo> --graphify
```

`--graphify` roda `graphify update .` antes de auditar, se o graphify estiver no PATH (grava em
`graphify-out/`, por isso só com a flag e com o ok do usuário; recusa se houver link para fora do projeto ou dentro de `graphify-out/`). Sem ele, a auditoria só lê.

`--affected` não audita: lista só os docs a conferir para o código alterado e ainda não
commitado, marcados [D] (corrija pelo código) ou [N] (divergência vira tarefa). Sai sempre com 0.

A auditoria e o `--affected` chamam o `git`: em pasta recebida pronta de terceiros (zip, cópia),
confira com o usuário antes de rodar.

Fora do Claude Code, troque `${CLAUDE_SKILL_DIR}` pela pasta desta skill. No Windows, use
`python` ou `py` conforme a instalação.

- Código de saída 0: sem erros. 1: há erros (ou avisos, com `--strict`). 2: uso inválido.
- Cada achado tem um código estável (`NUC001`, `IDX001`, `RBK001`...). `--ignore COB,GRF004`
  ignora códigos ou prefixos; a lista está na seção 16.
- Se o usuário quiser travar o CI, a seção 16 tem a GitHub Action e o hook de pre-commit.
- Com `graphify-out/graph.json` no repositório, ele também aponta áreas do código que nenhum
  doc cita e grafo desatualizado. Sem o grafo, as demais checagens funcionam normalmente.
- Tamanho (`SIZ`) e local (`LOC`) são só avisos. `SIZ001`: instrução do agente acima de 200 linhas
  (AGENTS.md também acima de 32 KiB) ou SKILL.md acima de 500. `SIZ002`: doc de `docs/` acima de
  400 linhas. O aviso já traz o plano: o arquivo vira roteador e cada seção grande vai para uma
  pasta; apresente a árvore antes → depois e espere aprovação (seção 4). `LOC001-003`: `.md` fora
  do lugar, com o destino da seção 1.
- Avisos são heurísticos: confirme cada um antes de agir. Erros indicam divergência objetiva
  do padrão.

### 6. Deixar o projeto se documentar sozinho

Com os hooks da seção 17 ligados (o plugin já os traz), o projeto que tem `docs/INDEX.md`
dispensa chamar a skill: ao abrir a sessão entram no contexto o protocolo e o handoff (faltando o
handoff, a sugestão de rodar `docs_check.py <raiz> --apontar`: rode só com o ok do usuário); ao terminar, se o código mudou e o doc ficou para trás, o agente é cobrado uma vez.
Quando a cobrança chegar, resolva só os docs listados, respeitando a regra da seção 3.

Sem os hooks (outros agentes, ou skill instalada sem eles), o que vale em toda sessão é o
`AGENTS.md` (ou `CLAUDE.md`) do projeto: ao criar ou auditar `docs/`, proponha o bloco da seção
17. Ele é pequeno de propósito: o custo em token vem de ler só o que o INDEX aponta, não de
varrer o repositório.

Ao relatar, agrupe por erro e aviso, diga o arquivo e a correção proposta, e deixe claro o
que não foi verificado.

## Exemplos

**"organiza a pasta docs desse projeto, ta uma bagunça"**
Leia o código, classifique o tipo, rode o verificador para ver o estado atual, proponha a
árvore antes → depois e espere aprovação antes de mover qualquer arquivo.

**"vou começar uma API em Go com Postgres, como organizo as pastas e os docs?"**
Seção 15 (API, Go: cmd/ + internal/<dominio>/, sem pkg/) e seção 3 (dados → banco-de-dados.md;
contratos → trd.md). Entregue a árvore e o INDEX inicial com as situações reais.

**"separa meu projeto em backend, frontend e public, e coloca o login numa pasta, o menu noutra"**
`references/organizar-pastas.md`: descubra as features pelo código (grafo, rotas, banco,
menu), monte a tabela feature → arquivos → destino e a árvore antes → depois, mostre o
impacto nos imports e espere aprovação. Feature sem código vira tarefa, não pasta vazia.

**"meu docs tem 01-onboarding.md até 15-memory.md, quero migrar"**
Seção 10: mapa por nome, roteiro em 3 commits (renomeação, referências, itens novos), busca
de referências antigas e rollback.
Mostre o plano e espere aprovação.
