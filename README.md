<p align="center">
  <img src="assets/banner.svg" alt="padrão docs/: documentação e pastas organizadas para qualquer projeto" width="100%">
</p>

<p align="center">
  <a href="https://github.com/adilsonpvh-ai/padrao-docs/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/adilsonpvh-ai/padrao-docs/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/marketplace/actions/padrao-docs"><img alt="GitHub Marketplace" src="https://img.shields.io/badge/Marketplace-padrao--docs-2ea44f?logo=github"></a>
  <a href="https://github.com/adilsonpvh-ai/padrao-docs/releases"><img alt="Versão" src="https://img.shields.io/github/v/release/adilsonpvh-ai/padrao-docs?label=vers%C3%A3o"></a>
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

<p align="center">
  <img src="assets/demo.svg" alt="Saída do verificador: 6 erros e 2 avisos num projeto sem padrão, 0 erros depois de organizado" width="720">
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

### Quando NÃO usar

- **Projeto pequeno**: um script ou utilitário sem entrega, sem dados e sem segredo. Um bom `README.md` basta.
- **Site de documentação público** (Docusaurus, MkDocs, GitHub Pages): este padrão é para docs internos do repositório.
- **Docs de API geradas** (OpenAPI, TypeDoc, Sphinx autodoc): elas continuam onde a ferramenta gera; o `trd.md` só aponta para lá.
- **Equipe que já segue outro padrão** (arc42, Diátaxis completo) e está satisfeita com ele.
- **Pedido isolado** ("escreve um README", "gera a docstring"): a skill não entra; ela cuida da estrutura, não de um texto avulso.

## A estrutura

```text
docs/
├── INDEX.md                  roteador: "vou mexer em X → leia Y" + situação de cada doc
├── 00-getting-started/       onboarding.md, setup.md
├── architecture/             overview.md, trd.md, banco-de-dados.md, fluxos.md, adr/, diagramas/
├── product/                  prd.md, rules.md, design-system.md, design.md
├── operations/               quality.md, security.md, runbooks/ (release, backup-restore, incidentes)
├── modules/<modulo>/         domínio grande, com os mesmos nomes da raiz
├── work/                     handoff.md, memory.md, plano.md, tasks.md
└── superpowers/              planos e specs datados de ferramentas de agente
```

Só o **núcleo** existe em todo projeto. O resto aparece quando o código tem a capacidade: banco de dados gera `banco-de-dados.md`, API pública gera `trd.md`, deploy gera `runbooks/release.md`, e assim por diante.

Funciona para app web, API, site estático, biblioteca, CLI, mobile, desktop, infraestrutura como código e redes (inclusive FortiGate), pipeline de dados e ML, scripts e firmware. A especificação também traz a **estrutura de pastas do código** recomendada para cada tipo, com fontes oficiais.

### Antes → depois

Um app Next.js com docs no layout numerado antigo, migrado pela skill num teste real (3 commits, histórico preservado com `git mv`):

<table>
<tr><th>Antes (15 erros no verificador)</th><th>Depois (0 erros)</th></tr>
<tr>
<td>

```text
docs/
├── 01-onboarding.md
├── 02-setup.md
├── 03-prd.md
├── 04-architecture.md
├── 05-rules.md
├── 15-memory.md
└── hotelaria/
    └── plano.md
```

</td>
<td>

```text
docs/
├── INDEX.md          situação de cada doc
├── 00-getting-started/  onboarding, setup
├── architecture/     overview, trd, banco-de-dados
│   └── adr/          0000-template, 0001-reorganizacao
├── product/          prd, rules (texto intacto)
├── operations/       quality
└── work/             memory, plano, tasks
```

</td>
</tr>
</table>

O que não tinha dado real (runbooks, security, fluxos) ficou como `pendente` no INDEX, com tarefa. As regras do `rules.md` que o código ainda não cumpria viraram tarefas; o texto não foi reescrito.

## Instalação

Instale como skill para chamar com **`/padrao-docs`**. O mesmo comando instala e atualiza.

macOS, Linux ou Git Bash:

```bash
mkdir -p ~/.claude/skills && curl -fsSL https://github.com/adilsonpvh-ai/padrao-docs/archive/refs/heads/main.tar.gz | tar -xz -C ~/.claude/skills --strip-components=2 padrao-docs-main/skills/padrao-docs
```

Windows (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
curl.exe -fsSL -o "$env:TEMP\padrao-docs.tar.gz" https://github.com/adilsonpvh-ai/padrao-docs/archive/refs/heads/main.tar.gz
& "$env:SystemRoot\System32\tar.exe" -xzf "$env:TEMP\padrao-docs.tar.gz" -C "$HOME\.claude\skills" --strip-components=2 padrao-docs-main/skills/padrao-docs
```

Outros agentes (Codex, Cursor e compatíveis): `npx skills add adilsonpvh-ai/padrao-docs -g`.

> **Plugin do Claude Code:** `/plugin install padrao-docs@padrao-docs` continua disponível, mas o Claude Code sempre põe o nome do plugin na frente, e o comando vira `/padrao-docs:padrao-docs`. Para ter `/padrao-docs`, rode `/plugin uninstall padrao-docs@padrao-docs` e instale como skill. Não deixe os dois ativos: a skill aparece duas vezes.

## Como usar

Depois de instalada, a skill entra sozinha quando o pedido envolve documentação ou organização do projeto. Exemplos:

> organiza a pasta docs desse projeto, ta uma bagunça

> vou começar uma API em Go com Postgres, como organizo as pastas e os docs?

> meu docs tem 01-onboarding.md até 15-memory.md, quero migrar para o padrão novo

> confere se a documentação está completa e batendo com o código

> separa meu projeto em backend, frontend e public, e coloca o login numa pasta, o menu noutra

O agente lê o código, classifica o tipo de projeto, cria só o que tem dado real e pede aprovação antes de mover arquivos.

## Automático, sem chamar a skill

Em projeto com `docs/INDEX.md`, dois hooks do Claude Code fazem o padrão agir sozinho:

- **Ao abrir a sessão:** entram no contexto o protocolo e o `docs/work/handoff.md`.
- **Ao terminar:** se o código mudou e o doc ficou para trás, o agente é cobrado uma vez.

Falta o handoff ou a instrução que manda lê-lo? `python skills/padrao-docs/scripts/docs_check.py <projeto> --apontar` cria só o que falta: `docs/work/handoff.md`; no `AGENTS.md` (Codex, Cursor, Antigravity), a regra de atualizar o handoff e o `README.md`; o `@AGENTS.md` no `CLAUDE.md`; e o link para `docs/INDEX.md` no README. O hook sugere o comando, mas não grava nada no projeto.

Nos outros projetos eles não dizem nada. O plugin já traz os hooks. Instalado como skill, cole o trecho da [seção 17](skills/padrao-docs/references/padrao-docs.md#17-integração-com-as-instruções-do-agente) no `~/.claude/settings.json`. Para desligar, remova o trecho ou o plugin.

## Verificador

O `docs_check.py` só lê o repositório (salvo `--apontar` e `--graphify`, que gravam) e usa só a biblioteca padrão do Python 3.10+. A auditoria e o `--affected` chamam o `git`, e o `--graphify` chama o `graphify`: rode-os em repositório de confiança, não numa pasta recebida pronta (zip, cópia) de quem você não conhece. O `--hook` não usa `git`.

```bash
python skills/padrao-docs/scripts/docs_check.py /caminho/do/projeto
python skills/padrao-docs/scripts/docs_check.py /caminho/do/projeto --format json
python skills/padrao-docs/scripts/docs_check.py /caminho/do/projeto --strict --ignore COB
python skills/padrao-docs/scripts/docs_check.py /caminho/do/projeto --affected
python skills/padrao-docs/scripts/docs_check.py /caminho/do/projeto --graphify
```

`--affected` lista só os docs a conferir para o código alterado e ainda não commitado. `--graphify` roda `graphify update .` antes de auditar, se o graphify estiver instalado; é a única flag da auditoria que grava (em `graphify-out/`), e nunca roda no hook nem no CI. Ele se recusa a rodar se houver link para fora do projeto ou dentro de `graphify-out/`.

```text
[ERRO ] CAP001 docs/architecture/banco-de-dados.md
         Código tem 'dados' (prisma/schema.prisma), mas INDEX marca n/a.
         -> Criar o doc com dado real ou marcar pendente no INDEX.
[ERRO ] MOD001 docs/modules/hotel/architecture/fluxo.md
         Módulo usa nome antigo.
         -> Renomear para overview.md / fluxos.md.
[AVISO] COB001 src/cobranca
         Área do código 'Cobranca Recorrente' (16 nós) não é citada em nenhum doc.
         -> Citar em overview.md (Blocos) ou no doc do tema; ou ignorar se for detalhe.

2 erro(s), 1 aviso(s).
```

Cada achado tem um código estável (`CAP001`, `MOD001`...). `--ignore` aceita códigos ou prefixos, `--strict` faz avisos falharem e `--format github` anota direto no pull request.

| Confere | Exemplos |
|---|---|
| Estrutura | núcleo presente, nada numerado, módulos com `INDEX.md` no modelo, nomes de arquivo, `.gitkeep` |
| INDEX | `ok` sem arquivo, `n/a` com arquivo ou sem motivo, `pendente` sem tarefa, doc fora do índice, índice longo demais |
| Conteúdo | esqueleto, link quebrado, `> Fonte:` ou caminho entre crases que sumiu, overview sem "Onde roda" |
| Runbooks e ADR | data real ou "NÃO TESTADO", modelo copiado sem preencher, Risco e Rollback, `Status` válido, número repetido |
| work/ e agente | `handoff.md` recente (até 40 linhas), "Armadilhas vigentes" curta, espelho de tarefas recente, `CLAUDE.md` importando `AGENTS.md` e citando o handoff |
| Tamanho | `CLAUDE.md`/`AGENTS.md` acima de 200 linhas, `AGENTS.md` acima de 32 KiB (o Codex trunca), `SKILL.md` acima de 500, doc de `docs/` acima de 400; o aviso propõe o arquivo como roteador e as seções para pastas |
| Local | `.md` solto na raiz, dentro de `src/` e afins (só onde há código ao lado), ou em `docs/` fora da pasta do seu tipo (`runbook-deploy.md`, `0007-x.md`, `security.md`; `docs/api/` é livre) |
| O que ficou de fora | banco, rotas, interface e auth sem doc; entrega sem runbook de release |
| Código × docs | função citada no doc que não existe mais no código (`calcularJuros()`) |
| Com graphify | áreas do código que nenhum doc cita; funções centrais sem menção no overview ou em ADR; grafo desatualizado ou com código alterado sem commit |

Código de saída: `0` sem erros, `1` com erros (ou avisos, com `--strict`), `2` uso inválido.

### Relatório SARIF para GitHub Code Scanning

Na raiz deste repositório, gere um relatório de exemplo com o projeto incompleto. O comando retorna `1` porque encontrou erros e grava o relatório mesmo assim.

```bash
python skills/padrao-docs/scripts/docs_check.py tests/fixtures/sem-nucleo --format sarif > docs.sarif
```

O formato SARIF 2.1.0 usa o código do achado como `ruleId` e inclui a correção sugerida. Em monorepos, os caminhos partem da raiz do Git. A linha aparece quando o verificador consegue identificá-la. Achados sobre arquivos ausentes podem ficar sem anotação no diff.

Para enviar o relatório ao GitHub, habilite o Code Scanning e dê ao job as permissões `contents: read` e `security-events: write`. No exemplo abaixo, o checkout já contém o script. Ajuste o caminho se a skill estiver instalada em outra pasta. O envio roda mesmo quando a verificação falha, e a falha continua visível no job.

```yaml
- name: Verificar documentação
  id: docs
  run: python skills/padrao-docs/scripts/docs_check.py . --format sarif > docs.sarif
- name: Enviar relatório
  if: ${{ !cancelled() && steps.docs.outcome != 'skipped' && hashFiles('docs.sarif') != '' }}
  uses: github/codeql-action/upload-sarif@v4
  with:
    sarif_file: docs.sarif
    category: padrao-docs
```

## No CI dos seus projetos

**GitHub Actions** (os problemas aparecem como anotação no pull request):

```yaml
# .github/workflows/docs.yml
name: docs
on: [pull_request]
jobs:
  padrao-docs:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: adilsonpvh-ai/padrao-docs@v1
        with:
          strict: "false"   # "true" faz avisos falharem
          ignore: ""        # ex.: "COB,GRF004"
```

**pre-commit**:

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/adilsonpvh-ai/padrao-docs
    rev: v1.11.0
    hooks:
      - id: padrao-docs
```

## Atualizar

| Instalado por | Comando |
|---|---|
| Skill (`/padrao-docs`) | Rode de novo o comando de instalação |
| npx skills | `npx skills update` |
| Plugin do Claude Code | `/plugin marketplace update padrao-docs` |

Para saber quando sai versão nova: no GitHub, **Watch → Custom → Releases**. O que mudou fica no [CHANGELOG](CHANGELOG.md). Caminhos da árvore `docs/`, códigos de achado e códigos de saída só mudam em versão maior (2.0.0).

## Perguntas frequentes

**Preciso do graphify?**
Não. O verificador funciona sem ele; com o `graphify-out/graph.json` no repositório ele só acrescenta a checagem de áreas do código sem documentação. Com o graphify instalado, `--graphify` o atualiza antes de auditar.

**Funciona sem o Claude Code?**
Sim. A skill segue o formato aberto de Agent Skills (`npx skills add` instala para Codex, Cursor e outros), e o verificador é um script Python comum.

**Ele vai apagar ou mover meus docs?**
Não sem você aprovar. A skill mostra a árvore antes → depois e espera. O verificador só grava no projeto se você rodar o `--apontar`.

**Por que os nomes de arquivo são em português?**
Porque o padrão nasceu em projetos brasileiros e os nomes são identificadores fixos: o verificador e as instruções do agente dependem deles. O conteúdo de cada doc pode estar em qualquer idioma.

**Posso usar só o verificador, sem a skill?**
Pode: `uses: adilsonpvh-ai/padrao-docs@v1` no CI, o hook de pre-commit, ou `python skills/padrao-docs/scripts/docs_check.py .`.

**Tenho um aviso que não se aplica ao meu projeto.**
Use `--ignore CODIGO` (ou o prefixo, como `COB`). Se achar que a regra está errada, abra uma issue com a saída `--format json`.

## Como se compara

| | padrao-docs | Diátaxis | arc42 | spec-kit | Só README |
|---|---|---|---|---|---|
| Foco | docs internos do repositório, para pessoas e agentes | tipos de doc para o usuário final | arquitetura | spec → plano → tarefas de uma feature | visão geral |
| Diz quais arquivos criar | sim, pelo que o código tem | não (é um mapa) | 12 seções fixas | só da feature | — |
| Ausência declarada (`n/a: motivo`) | sim | não | não | não | não |
| Doc normativo × código | regra explícita | não | não | a spec manda | não |
| Verificador automático | sim, com CI | não | não | não | não |
| Pastas do código por tipo | sim | não | não | não | não |

Combinam bem: o spec-kit cuida da feature em andamento (`.specify/`), o padrão cuida de onde o que é durável mora depois.

## O que tem aqui

```text
.claude-plugin/              marketplace.json, plugin.json, icon.png
action.yml                   GitHub Action
.pre-commit-hooks.yaml       hook de pre-commit
skills/padrao-docs/
├── SKILL.md                 instruções da skill
├── references/
│   ├── padrao-docs.md       especificação (seções 0 a 17)
│   ├── pastas-por-tipo.md   seção 15: pastas do código por tipo de projeto
│   └── organizar-pastas.md  reorganizar por camada (backend, frontend, public) e por feature
├── assets/templates/        modelos prontos (INDEX, ADR, runbook, módulo)
└── scripts/docs_check.py    verificador
tools/gerar_templates.py     regenera os modelos a partir da seção 7
tests/                       testes automáticos (python -m unittest discover -s tests)
└── fixtures/conforme/       projeto de exemplo que passa no verificador
```

## Contribuir

Issues e pull requests são bem-vindos: veja o [CONTRIBUTING.md](CONTRIBUTING.md) e as issues [`good first issue`](https://github.com/adilsonpvh-ai/padrao-docs/labels/good%20first%20issue). Antes de abrir um PR:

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
- **Checkable**: `docs_check.py` (read-only except `--apontar` and `--graphify`, Python 3.10+, no dependencies) validates the structure and its consistency with the code and, with a [graphify](https://github.com/safishamsi/graphify) graph, reports code areas no doc mentions.

Install as a skill to run it as `/padrao-docs` (the same command updates it):

```bash
mkdir -p ~/.claude/skills && curl -fsSL https://github.com/adilsonpvh-ai/padrao-docs/archive/refs/heads/main.tar.gz | tar -xz -C ~/.claude/skills --strip-components=2 padrao-docs-main/skills/padrao-docs
```

Other agents: `npx skills add adilsonpvh-ai/padrao-docs -g`. The Claude Code plugin (`/plugin install padrao-docs@padrao-docs`) still works, but Claude Code always prefixes plugin skills, so it shows up as `/padrao-docs:padrao-docs`.

CI: `uses: adilsonpvh-ai/padrao-docs@v1` (GitHub Action with pull request annotations) or the `padrao-docs` pre-commit hook.

**Language.** The specification, the skill instructions and the checker messages are in **Brazilian Portuguese**. The file names in `docs/` (`banco-de-dados.md` = database, `fluxos.md` = flows, `plano.md` = plan, `incidentes.md` = incidents, `rules.md`, `prd.md`) are fixed identifiers: keep them as they are, because the checker and other tools rely on them. Agents read the specification fine in any language, and the skill tells them to write the *content* of your docs in your project's language. Findings have stable codes (`NUC001`, `IDX001`...), handy for CI and for searching in English.

**When not to use it:** tiny scripts (a README is enough), public documentation websites (Docusaurus, MkDocs), generated API docs, or single-artifact requests such as "write a README" or "add docstrings".
