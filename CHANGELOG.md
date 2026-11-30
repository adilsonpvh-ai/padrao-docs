# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e versões em [SemVer](https://semver.org/lang/pt-BR/).

## [1.0.0] - 2026-11-30

### Adicionado
- Skill `padrao-docs` com a especificação completa (18 seções): árvore `docs/`, tipos de projeto, capacidades, modelos (INDEX, ADR, runbook, módulo), regras, migração de layout numerado e estrutura de pastas do código por tipo.
- `docs_check.py`: verificador somente leitura, sem dependências, com integração opcional ao grafo do graphify.
- Plugin e marketplace para Claude Code; instalação também por `npx skills` ou cópia manual.
- Testes automáticos e CI em Linux, Windows e macOS (Python 3.10 e 3.13).
