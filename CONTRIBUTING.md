# Como contribuir

Obrigado pelo interesse. Toda ajuda conta: relatar um falso positivo do verificador já
melhora o projeto.

## Jeitos de ajudar

- **Achou um falso positivo ou falso negativo no `docs_check.py`?** Abra uma issue com o
  modelo "Bug no verificador": código do achado (`IDX001`...), o trecho que disparou e o que
  você esperava. Não cole nada privado do seu projeto; um exemplo mínimo basta.
- **Quer mudar uma regra do padrão?** Abra uma issue com o modelo "Proposta de mudança no
  padrão" antes do PR. Regras mexem em todo projeto que usa a skill.
- **Primeira contribuição?** Procure as issues com a etiqueta
  [`good first issue`](https://github.com/adilsonpvh-ai/padrao-docs/labels/good%20first%20issue).
- **Seu tipo de projeto falta na seção 15?** Proponha a árvore em
  `skills/padrao-docs/references/pastas-por-tipo.md`, com a fonte oficial.

## Rodando localmente

Precisa só de Python 3.10 ou mais novo, sem dependências.

```bash
git clone https://github.com/adilsonpvh-ai/padrao-docs
cd padrao-docs
python -m unittest discover -s tests -v
python skills/padrao-docs/scripts/docs_check.py tests/fixtures/conforme
```

## Regras do pull request

1. Um assunto por PR.
2. Mudou o verificador: inclua um teste em `tests/test_docs_check.py` (o caso que falhava
   antes e passa agora).
3. Mudou a seção 7 da especificação: rode `python tools/gerar_templates.py` para regenerar os
   modelos; um teste falha se divergirem.
4. Códigos de achado, caminhos da árvore `docs/` e códigos de saída só mudam em versão maior.
5. Escreva em português do Brasil; termos técnicos em inglês podem ficar como estão.
6. Registre a mudança em `CHANGELOG.md`, na seção da próxima versão.

O CI roda a suíte em Linux, Windows e macOS, com Python 3.10 e 3.13.

## Segurança

Vulnerabilidade não vai em issue pública: veja [SECURITY.md](SECURITY.md).
