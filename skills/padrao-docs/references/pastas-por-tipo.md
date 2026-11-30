# Estrutura de pastas do código por tipo

Seção 15 do padrão (`padrao-docs.md`), em arquivo próprio porque só é lida quando a tarefa é organizar as pastas do código.

```text
Pesquisa de 2026-11-30 em fontes oficiais (lista no fim da seção). Quase nenhum framework impõe a
estrutura interna: Next.js, Laravel e Astro se declaram flexíveis. Os que opinam (NestJS,
Django, Android, Flutter) opinam por feature/domínio.

Princípios (valem para todo tipo)
  1. O topo de src/ mostra o domínio (pedidos/, faturas/), não o framework (controllers/,
     services/). Agrupe por feature: features/<dominio>/ ou modules/<dominio>/.
  2. Dependência num sentido só: shared → features → app. Feature não importa feature; a
     composição fica na camada de entrada (rotas, app module, main).
  3. A pasta de rotas é só rota (Next app/, Expo src/app, Astro src/pages): regra de negócio
     fica fora dela.
  4. Núcleo sem framework: regra pura em core/ ou domain/; banco, HTTP e filas em infra/; UI e
     entrada (main, rotas) só compõem.
  5. shared/ ou core/ só com 2 ou mais consumidores reais. Nomeie pelo conteúdo (lib/datas,
     lib/http); utils/, helpers/ e misc/ soltos viram lixão.
  6. Teste unitário ao lado do código (x.test.ts, x_test.go, *.spec.ts) ou em tests/
     espelhando a árvore (Python, Flutter, Laravel): escolha um e mantenha. E2E em e2e/ ou
     tests/e2e/.
  7. src/ quando a raiz tem muita configuração (JS/TS, Python lib); Go e Rust seguem o próprio
     layout.
  8. Privado por padrão: internal/ (Go), _pasta (Next), sem barrel files (index.ts que
     reexporta tudo).
  9. Pasta nasce com o primeiro arquivo; não crie pastas vazias "para depois".
  10. Consistência vale mais que a estrutura ideal: escolha uma e registre num ADR. O ADR é a
      fonte; o AGENTS.md/CLAUDE.md e os "Blocos" do overview.md só resumem e linkam.

Arquivos de raiz (todo tipo)
  Essenciais: README.md · .gitignore · manifesto (package.json, pyproject.toml, go.mod,
  Cargo.toml, *.sln) · lockfile versionado · .env.example (nunca o .env) · config de lint e
  formatação · AGENTS.md/CLAUDE.md.
  Se aplicável: .github/workflows/ (ou CI equivalente) · Dockerfile + .dockerignore + compose.yaml · LICENSE (se público ou
  distribuído) · CHANGELOG.md (se publica versões) · .editorconfig · .nvmrc/.tool-versions.
  Só com equipe ou open source: CODEOWNERS, CONTRIBUTING.md, SECURITY.md, templates de issue e
  PR (em .github/).

Árvores por tipo (topo; o resto segue os princípios)

  App web full-stack (Next.js)
    src/app/                  só rotas: page, layout, route, (grupos), _privadas
    src/features/<dominio>/   components, actions/api, hooks, schema, types, testes juntos
    src/components/ui/        componentes compartilhados (2+ features)
    src/lib/                  clientes (db, http, auth), por conteúdo
    public/  e2e/  scripts/  docs/
    Laravel: app/ (Http, Models...), routes/, database/migrations/, resources/, tests/.
    Django: um app por domínio (models, views, migrations, tests).
    .NET: src/<App>.Core (regra pura) · src/<App>.Infrastructure (EF, repositórios) ·
    src/<App>.Web (controllers, composição) · tests/.

  API / serviço / worker
    NestJS: src/<dominio>/{dto, x.controller.ts, x.service.ts, x.module.ts} · src/main.ts · test/
    FastAPI: app/{main.py, dependencies.py, <dominio>/{router,schemas,service,models}.py} · tests/
    Go: go.mod · cmd/<binario>/main.go (api, worker) · internal/<dominio>/ (sem pkg/)
    Worker reutiliza o mesmo núcleo do domínio; não duplica regra.

  Site estático / SPA
    Astro: src/pages/ (única pasta obrigatória) · src/components/ · src/layouts/ · public/
    SPA (Vite): src/{app, features, components, hooks, lib, stores, types, assets} · public/
    Landing pequena: por tipo (pages/components) basta; features/ só com domínio real.

  Mobile
    Expo: src/app/ (só rotas) · src/components/ · src/hooks/ · assets/ · app.json · eas.json
    Flutter: lib/ui/<feature>/{view_models,widgets} · lib/ui/core/ · lib/domain/models/ ·
    lib/data/{repositories,services} · lib/main_<ambiente>.dart · test/ espelhando lib/
    Nativo: módulos app → feature → data/core; não modularize cedo (cada módulo custa config).

  Monorepo (Turborepo/pnpm)
    apps/<app>/       o que é implantado (web, api, worker)
    packages/<lib>/   bibliotecas internas e configs (ui, config-eslint, config-typescript)
    package.json (private, só tooling) · pnpm-workspace.yaml · turbo.json · lockfile · docs/
    Sem pacotes aninhados; dependência instalada no pacote que usa; nada de packages/utils.

  Biblioteca / SDK / pacote
    Python: pyproject.toml · src/<pacote>/ · tests/ (src layout evita testar a cópia errada)
    Rust: Cargo.toml · src/lib.rs · tests/ (integração) · examples/ · benches/
    Go: go.mod e código na raiz · internal/ para o que não é API pública · *_test.go junto
    npm: package.json com exports, type e files · src/ (fonte TS) · dist/ gerado, fora do git
    .NET: *.sln · src/<Projeto>/ · tests/ · Directory.Build.props (convenção de comunidade)

  CLI
    Casca fina sobre uma biblioteca testável sem subprocess.
    Python: src/<pacote>/cli.py + __main__.py · [project.scripts] no pyproject.toml
    Go: main.go na raiz (1 comando) ou cmd/<prog>/ + internal/ (vários)
    Rust: src/main.rs fino + src/lib.rs · src/bin/ para vários binários
    npm: campo bin, arquivo com #!/usr/bin/env node

  App desktop
    Tauri: src/ (frontend) · src-tauri/{Cargo.toml, tauri.conf.json, src/main.rs mínimo,
    src/lib.rs, capabilities/, icons/}
    Electron: src/main.ts (processo main) · src/preload.ts · src/renderer/ · out/ gerado
    .NET (WPF/WinUI/Avalonia): src/App · src/App.Core · tests/
    Certificado de assinatura nunca no repositório.

  Infra como código e redes
    Repo com mais de uma ferramenta: um prefixo por ferramenta (terraform/, ansible/,
    configs/). Ambientes: só os que existem (envs/prod sozinho é válido).
    Raiz: .gitignore cobrindo .terraform/, *.tfstate*, *.tfvars e planos salvos ·
    requirements.yml (coleções Ansible, versões fixadas) · .terraform.lock.hcl versionado.
    Terraform: modules/<nome>/{main.tf, variables.tf, outputs.tf, README.md} ·
    envs/<ambiente>/{main.tf, providers.tf, terraform.tf, backend.tf} · .terraform.lock.hcl
    versionado. Nunca no git: terraform.tfstate*, .terraform/, planos salvos, .tfvars com
    segredo. State remoto, criptografado, com lock; um state por ambiente.
    Ansible: inventories/<ambiente>/{hosts, group_vars/, host_vars/} ·
    roles/<role>/{tasks,handlers,templates,files,vars,defaults,meta}/ · site.yml ·
    ansible.cfg · segredos em ansible-vault com prefixo vault_.
    Configs de FortiGate e switches (sem padrão oficial): configs/<site>/<equipamento>.conf
    (backup SANITIZADO: sem hash de senha, PSK de VPN nem chave privada) · templates/
    (Jinja2) · scripts/.

  Pipeline de dados / ML
    Cookiecutter Data Science: data/{raw,external,interim,processed} (raw imutável, fora do
    git) · notebooks/ (N.N-autor-descricao) · <modulo>/ (código real) · models/ · reports/
    dbt: models/{staging,intermediate,marts}/ · seeds/ · snapshots/ · macros/ · tests/
    Airflow: dags/ (só definição: sem I/O nem Variable.get() no topo) · plugins/ · include/ ·
    tests/ (testa DagBag.import_errors)
    Notebook não é código de produção: a lógica vai para o módulo.

  Script / automação
    scripts/ com um arquivo por tarefa (verbo-substantivo) · lib/ ou common.ps1 para funções
    compartilhadas · tests/ (Pester, bats, pytest)
    PowerShell reutilizável: <Modulo>/<Modulo>.psm1 + <Modulo>.psd1, Export-ModuleMember.
    Python avulso: metadados inline (bloco # /// script, PEP 723) em vez de pyproject.toml.
    Sempre: $ErrorActionPreference = 'Stop' ou set -euo pipefail; credencial nunca no código.
    3 ou mais scripts compartilhando funções: vire módulo ou CLI.

  Embarcado / firmware
    PlatformIO: platformio.ini · src/ · include/ · lib/<Lib>/{include,src} · test/test_<nome>/
    ESP-IDF: CMakeLists.txt · main/ · components/<c>/ · sdkconfig.defaults versionado
    (build/ fora do git; sdkconfig é opcional, prefira versionar só o defaults)
    Zephyr: CMakeLists.txt · prj.conf · app.overlay · src/ · build/ fora da árvore
    Extras: boards/, partitions.csv, hardware/ na raiz (esquemático). Pinagem em
    docs/architecture/trd.md. Versão do SDK e da toolchain fixada. Chaves de assinatura e
    Wi-Fi fora do repositório.

Fontes
  Next.js       https://nextjs.org/docs/app/getting-started/project-structure
  bulletproof   https://github.com/alan2207/bulletproof-react/blob/master/docs/project-structure.md
  NestJS        https://docs.nestjs.com/modules
  FastAPI       https://fastapi.tiangolo.com/tutorial/bigger-applications/
  Go            https://go.dev/doc/modules/layout
  .NET          https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures
  Astro         https://docs.astro.build/en/basics/project-structure/
  Expo          https://docs.expo.dev/router/basics/core-concepts/
  Flutter       https://docs.flutter.dev/app-architecture/case-study
  Android       https://developer.android.com/topic/modularization/patterns
  Turborepo     https://turborepo.dev/docs/crafting-your-repository/structuring-a-repository
  Python src    https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/
  Cargo         https://doc.rust-lang.org/cargo/guide/project-layout.html
  npm           https://docs.npmjs.com/cli/v11/configuring-npm/package-json
  Tauri         https://v2.tauri.app/start/project-structure/
  Terraform     https://developer.hashicorp.com/terraform/language/style
  Ansible       https://docs.ansible.com/ansible/latest/tips_tricks/sample_setup.html
  CCDS          https://cookiecutter-data-science.drivendata.org/
  dbt           https://docs.getdbt.com/best-practices/how-we-structure/1-guide-overview
  Airflow       https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html
  PowerShell    https://learn.microsoft.com/en-us/powershell/scripting/developer/module/how-to-write-a-powershell-script-module
  PEP 723       https://packaging.python.org/en/latest/specifications/inline-script-metadata/
  PlatformIO    https://docs.platformio.org/en/latest/advanced/unit-testing/structure/hierarchy.html
  ESP-IDF       https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-guides/build-system.html
  Zephyr        https://docs.zephyrproject.org/latest/develop/application/index.html
  Sem fonte oficial (convenção de comunidade): layout .NET com Directory.Build.props, árvore
  do Electron Forge, pastas do Airflow, layout de configs de FortiGate.
```
