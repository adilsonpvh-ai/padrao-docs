# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e versões em [SemVer](https://semver.org/lang/pt-BR/).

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
