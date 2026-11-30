<p align="center">
  <img src="assets/banner.svg" alt="padrão docs/: documentação e pastas organizadas para qualquer projeto" width="100%">
</p>

<p align="center">
  <a href="https://github.com/adilsonpvh-ai/padrao-docs/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/adilsonpvh-ai/padrao-docs/actions/workflows/ci.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="Licença MIT" src="https://img.shields.io/badge/licen%C3%A7a-MIT-34d399"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-38bdf8">
  <img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-0b1f3a">
  <img alt="Agent Skills" src="https://img.shields.io/badge/Agent%20Skills-npx%20skills-123c69">
  <img alt="Idioma" src="https://img.shields.io/badge/idioma-pt--BR-ffd166">
</p>

<p align="center">
  <b>Uma skill para agentes de IA que organiza a pasta <code>docs/</code> e as pastas do código de qualquer projeto,<br>
  e um verificador que aponta o que está errado ou faltando.</b><br>
  <a href="#english">English summary below</a>
</p>

---

## Por que usar

A documentação de um projeto costuma falhar de três jeitos: arquivos vazios criados "para depois", o mesmo assunto em três lugares e docs que ninguém sabe se ainda valem. Para agentes de IA o problema é pior, porque eles confiam no que leem.

Este padrão resolve isso com poucas regras:

| Regra | O que significa |
|---|---|
| **Um lugar por assunto** | Tarefa no gerenciador de tarefas, decisão em ADR, lição em `memory.md`, permissão em `rules.md`. |
| **Nada vazio** | O que não se aplica vira `n/a: motivo` no `INDEX.md`. Arquivo só nasce com dado real. |
| **Descritivo × normativo** | Doc que descreve o código segue o código. Doc que define regra vence o código, e a divergência vira tarefa. |
| **Docs são referência, não ordem** | O agente não executa runbook nem retoma plano sem pedido explícito. |
| **Conferível** | O `docs_check.py` verifica a estrutura e a coerência com o código e usa o grafo do [graphify](https://github.com/safishamsi/graphify) para achar áreas do código sem documentação. |

## A estrutura

```text
docs/
├── INDEX.md                  roteador: "vou mexer em X → leia Y" + situação de cada doc
├── 00-getting-started/       onboarding.md, setup.md
├── architecture/             overview.md, trd.md, banco-de-dados.md, fluxos.md, adr/, diagramas/
├── product/                  prd.md, rules.md, design-system.md, design.md
├── operations/               quality.md, security.md, runbooks/ (release, backup-restore, incidentes)
├── modules/<modulo>/         domínio grande, com os mesmos nomes da raiz
├── work/                     memory.md, plano.md, tasks.md
└── superpowers/              planos e specs datados de ferramentas de agente
```

Só o **núcleo** existe em todo projeto. O resto aparece quando o código tem a capacidade: banco de dados gera `banco-de-dados.md`, API pública gera `trd.md`, deploy gera `runbooks/release.md`, e assim por diante.

Funciona para app web, API, site estático, biblioteca, CLI, mobile, desktop, infraestrutura como código e redes (inclusive FortiGate), pipeline de dados e ML, scripts e firmware. A especificação também traz a **estrutura de pastas do código** recomendada para cada tipo, com fontes oficiais.

## Instalação

<table>
<tr><th>Claude Code (plugin)</th><th>Qualquer agente (npx skills)</th><th>Manual</th></tr>
<tr>
<td>

```text
/plugin marketplace add adilsonpvh-ai/padrao-docs
/plugin install padrao-docs@padrao-docs
```

</td>
<td>

```bash
npx skills add adilsonpvh-ai/padrao-docs -g
```

Funciona com Claude Code, Codex, Cursor e outros agentes compatíveis.

</td>
<td>

```bash
git clone https://github.com/adilsonpvh-ai/padrao-docs
mkdir -p ~/.claude/skills
cp -r padrao-docs/skills/padrao-docs ~/.claude/skills/
```

</td>
</tr>
</table>

## Como usar

Depois de instalada, a skill entra sozinha quando o pedido envolve documentação ou organização do projeto. Exemplos:

> organiza a pasta docs desse projeto, ta uma bagunça

> vou começar uma API em Go com Postgres, como organizo as pastas e os docs?

> meu docs tem 01-onboarding.md até 15-memory.md, quero migrar para o padrão novo

> confere se a documentação está completa e batendo com o código

O agente lê o código, classifica o tipo de projeto, cria só o que tem dado real e pede aprovação antes de mover arquivos.

## Verificador

O `docs_check.py` é somente leitura e usa só a biblioteca padrão do Python 3.10+.

```bash
python skills/padrao-docs/scripts/docs_check.py /caminho/do/projeto
python skills/padrao-docs/scripts/docs_check.py /caminho/do/projeto --json   # para CI
```

```text
[ERRO ] regra 5     docs/modules/hotel/architecture/fluxo.md
         Módulo usa nome antigo.
         -> Renomear para overview.md / fluxos.md.
[ERRO ] seção 3     docs/architecture/banco-de-dados.md
         Código tem 'dados' (prisma/schema.prisma), mas INDEX marca n/a.
         -> Criar o doc com dado real ou marcar pendente no INDEX.
[AVISO] cobertura   src/cobranca
         Área do código 'Cobranca Recorrente' (16 nós) não é citada em nenhum doc.
         -> Citar em overview.md (Blocos) ou no doc do tema; ou ignorar se for detalhe.

2 erro(s), 1 aviso(s).
```

| Confere | Exemplos |
|---|---|
| Estrutura | núcleo presente, nada numerado, módulos com `INDEX.md` |
| INDEX | `ok` sem arquivo, `n/a` com arquivo, doc fora do índice |
| Conteúdo | esqueleto, link quebrado, `> Fonte:` apontando para código que sumiu |
| Runbooks e ADR | "Testado em" ou "NÃO TESTADO", linha `Status`, número repetido |
| O que ficou de fora | banco, rotas, interface e auth sem doc; entrega sem runbook de release |
| Com graphify | áreas do código que nenhum doc cita; grafo desatualizado |

Código de saída: `0` sem erros, `1` com erros, `2` uso inválido.

## O que tem aqui

```text
.claude-plugin/              marketplace.json, plugin.json, icon.png
skills/padrao-docs/
├── SKILL.md                 instruções da skill
├── references/padrao-docs.md especificação completa (18 seções)
└── scripts/docs_check.py    verificador
tests/                       testes automáticos (python -m unittest discover -s tests)
```

## Contribuir

Issues e pull requests são bem-vindos. Antes de abrir um PR:

```bash
python -m unittest discover -s tests -v
```

O CI roda a mesma suíte em Linux, Windows e macOS, com Python 3.10 e 3.13.

## Licença

[MIT](LICENSE).

---

<a id="english"></a>

## English summary

**padrao-docs** is an agent skill (Claude Code plugin and [Agent Skills](https://skills.sh) package) that defines a practical standard for a project's `docs/` folder and source-code folder layout, for any kind of software: web apps, APIs, libraries, CLIs, mobile, desktop, infrastructure as code and networking, data/ML pipelines, scripts and firmware.

Core ideas:

- **One place per topic**: tasks in your issue tracker, decisions in ADRs, lessons in `work/memory.md`.
- **Nothing empty**: a file only exists when there is real data; otherwise `docs/INDEX.md` marks it `n/a: reason`.
- **Descriptive vs. normative docs**: descriptive docs follow the code; normative docs (requirements, rules, ADRs, runbooks) win, and any divergence becomes a task.
- **Docs are reference, not commands**: agents never run a runbook or resume a plan without being asked.
- **Checkable**: `docs_check.py` (read-only, Python 3.10+, no dependencies) validates the structure and its consistency with the code and, with a [graphify](https://github.com/safishamsi/graphify) graph, reports code areas no doc mentions.

Install:

```text
/plugin marketplace add adilsonpvh-ai/padrao-docs
/plugin install padrao-docs@padrao-docs
```

or `npx skills add adilsonpvh-ai/padrao-docs -g`.

The specification and the skill instructions are written in **Brazilian Portuguese**. Agents read them fine in any language; the file and folder names are stable and language-neutral enough to use as-is.
