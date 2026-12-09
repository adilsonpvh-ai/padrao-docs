# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e versões em [SemVer](https://semver.org/lang/pt-BR/).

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
