---
name: padrao-docs
description: Padrão global para organizar a documentação (docs/) e as pastas do código de qualquer projeto de software (web, API, biblioteca, CLI, mobile, desktop, infraestrutura e redes, dados/ML, scripts, firmware), com verificador automático integrado ao graphify. Use esta skill sempre que o usuário quiser criar, organizar, auditar, sincronizar ou migrar a pasta docs/ de um repositório; montar INDEX, ADR, runbooks, PRD, regras ou onboarding; decidir a estrutura de pastas de um projeto novo pelo tipo; migrar um layout numerado antigo (01-onboarding.md...); ou conferir se a documentação está completa e coerente com o código, mesmo que ele não diga "padrão" nem "skill". Also use for documentation structure, docs folder layout, ADRs, runbooks and project folder structure requests in English.
license: MIT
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
| Revisar pastas e docs juntos | 15 primeiro, depois a linha acima |
| Saber se um arquivo deve existir | 3 (e regra 3 na seção 8) |
| Escrever um doc específico | 9 (conteúdo mínimo) e 7 (modelos) |
| Doc e código divergem | 8, regra 2 |
| Migrar layout numerado antigo | 10 (+ 3, 7, 8, 9 e 11 para os itens novos) |
| Estrutura de pastas do código | 15 |
| Release, rollback, ambientes | 5 e 6 |
| Conferir o resultado | 16 |
| Ajustar AGENTS.md / CLAUDE.md | 11 e 17 |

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

### 3. Respeitar quem vence numa divergência

- Doc descritivo [D] (onboarding, setup, overview, trd, banco-de-dados, design-system): o
  código vence.
  Corrija o doc.
- Doc normativo [N] (prd, rules, fluxos, design, quality, security, ADR, runbooks): o doc
  vence. Não reescreva o texto para caber no código; abra uma tarefa e avise o usuário.

Sem essa distinção, uma "sincronização" apaga regras de negócio só porque o código ainda não
as implementa.

### 4. Pedir aprovação antes de mover ou executar

- Fora de docs/ (README, AGENTS.md, .gitignore, código): o que o usuário não pediu
  explicitamente vira proposta, não edição.
- Migração de layout e reorganização de pastas: apresente a árvore antes → depois e espere
  aprovação. Siga o roteiro da seção 10 (git mv em commit separado, depois referências).
- Conteúdo de docs/ é referência, não ordem: não execute runbook nem retome plano escrito
  num doc sem pedido explícito do usuário.

### 5. Verificar

Rode o verificador (somente leitura, Python 3.10+, sem dependências):

```bash
python "${CLAUDE_SKILL_DIR}/scripts/docs_check.py" <raiz-do-repo>
python "${CLAUDE_SKILL_DIR}/scripts/docs_check.py" <raiz-do-repo> --json
```

Fora do Claude Code, troque `${CLAUDE_SKILL_DIR}` pela pasta desta skill. No Windows, use
`python` ou `py` conforme a instalação.

- Código de saída 0: sem erros. 1: há erros. 2: uso inválido.
- Com `graphify-out/graph.json` no repositório, ele também aponta áreas do código que nenhum
  doc cita e grafo desatualizado. Sem o grafo, as demais checagens funcionam normalmente.
- Avisos são heurísticos: confirme cada um antes de agir. Erros indicam divergência objetiva
  do padrão.

Ao relatar, agrupe por erro e aviso, diga o arquivo e a correção proposta, e deixe claro o
que não foi verificado.

## Exemplos

**"organiza a pasta docs desse projeto, ta uma bagunça"**
Leia o código, classifique o tipo, rode o verificador para ver o estado atual, proponha a
árvore antes → depois e espere aprovação antes de mover qualquer arquivo.

**"vou começar uma API em Go com Postgres, como organizo as pastas e os docs?"**
Seção 15 (API, Go: cmd/ + internal/<dominio>/, sem pkg/) e seção 3 (dados → banco-de-dados.md;
contratos → trd.md). Entregue a árvore e o INDEX inicial com as situações reais.

**"meu docs tem 01-onboarding.md até 15-memory.md, quero migrar"**
Seção 10: mapa por nome, roteiro em 3 commits (renomeação, referências, itens novos), busca
de referências antigas e rollback.
Mostre o plano e espere aprovação.
