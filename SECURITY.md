# Segurança

## O que este projeto executa

- `docs_check.py` só **lê** arquivos do repositório analisado. Não grava, não apaga e não acessa a rede.
- Caminhos escritos dentro dos docs (links, `> Fonte:`, caminhos entre crases) nunca são abertos como caminho absoluto, URL ou caminho de rede (`\servidor`): só são comparados com a lista de arquivos do próprio repositório.
- A GitHub Action só roda esse script; as entradas chegam por variável de ambiente, sem interpolação no comando.
- A skill instrui o agente a não executar runbooks nem planos escritos em docs sem pedido explícito.

## Como relatar uma falha

Use **Security → Report a vulnerability** neste repositório (aviso privado do GitHub). Se a opção não aparecer, abra uma issue pedindo um contato privado, **sem** detalhes da falha.

Inclua: versão (`python docs_check.py --version`), sistema operacional, o menor repositório de exemplo que reproduz o problema e o que você esperava.
