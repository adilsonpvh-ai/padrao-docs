# Segurança

## O que este projeto executa

- A auditoria sem flags, o `--affected` e o `--hook` não gravam nem apagam nada no repositório analisado.
- Só o `--apontar`, chamado por você, grava: cria `docs/work/handoff.md`, `AGENTS.md` e `CLAUDE.md` que faltarem, ou acrescenta no fim deles e do `README.md`. Ele recusa se algum passar por link (`CLAUDE.md` e `AGENTS.md` ligados um ao outro valem como um arquivo).
- O `--graphify`, só quando você o passa, roda `graphify update .` na raiz do projeto (programa achado numa pasta absoluta do `PATH`, como o `git`; no Windows, só `.exe`) com limite de 120 s e grava em `graphify-out/`. Se houver link para fora do projeto (inclusive `graphify-out` apontando para fora) ou link dentro de `graphify-out/` (`graph.json` ligado a outro arquivo), o `--graphify` se recusa a rodar, porque o `graphify` o seguiria. Fora isso o `graphify` lê o repositório por conta própria: use só em repositório de confiança. O `--hook`, o `--affected` e o `--apontar` o recusam.
- A auditoria e o `--affected` não seguem link para fora do projeto e a auditoria para aos 300 s, mas chamam o `git`: use-os só em repositório de confiança, não numa pasta recebida pronta (zip, cópia) de quem você não conhece.
- O `--hook` roda sozinho, por isso não usa `git`, não abre processo nem conexão, não segue link e só lê dentro do projeto. Ele grava o estado da sessão em `~/.cache/padrao-docs/`.
- Caminhos escritos dentro dos docs (links, `> Fonte:`, caminhos entre crases) nunca são abertos como caminho absoluto, URL ou caminho de rede (`\servidor`): só são comparados com a lista de arquivos do próprio repositório.
- A GitHub Action só roda esse script; as entradas chegam por variável de ambiente, sem interpolação no comando.
- A skill instrui o agente a não executar runbooks nem planos escritos em docs sem pedido explícito.

## Como relatar uma falha

Use **Security → Report a vulnerability** neste repositório (aviso privado do GitHub). Se a opção não aparecer, abra uma issue pedindo um contato privado, **sem** detalhes da falha.

Inclua: versão (`python docs_check.py --version`), sistema operacional, o menor repositório de exemplo que reproduz o problema e o que você esperava.
