# Organizar as pastas do código: camadas e features

Roteiro para reorganizar um projeto que já existe: separar backend, frontend e arquivos
públicos, e dentro de cada um agrupar por feature (login numa pasta, menu noutra, pedidos
noutra). Complementa a seção 15 (`pastas-por-tipo.md`), que diz a árvore-alvo por tipo; este
arquivo diz como chegar lá sem quebrar o projeto.

## 1. Três camadas, e o que cada uma é de fato

| Camada | O que é | O que nunca vai nela |
|---|---|---|
| `backend/` (ou `apps/api/`) | Código que roda no servidor: rotas HTTP, regra de negócio, banco, filas, integrações | Componentes de tela |
| `frontend/` (ou `apps/web/`) | Código que roda no navegador ou no app: telas, componentes, estado, chamadas à API | Segredo, conexão direta com banco |
| `public/` | Arquivos estáticos servidos como estão: imagens, ícones, fontes, `robots.txt`, `favicon` | Código-fonte, `.env`, backup, qualquer coisa privada: tudo ali é baixável por qualquer pessoa |

`public/` não é uma terceira camada de código: é uma pasta de arquivos estáticos, e fica onde o
framework espera (na raiz do frontend em Vite, Next.js e Astro; em `public/` do Laravel).

Separe `backend/` e `frontend/` em pastas só quando forem implantados separados (uma API e um
SPA, por exemplo). Escolha a forma pelo tamanho:

| Situação | Árvore |
|---|---|
| API e frontend separados, um repositório simples | `backend/` · `frontend/` (com `frontend/public/`) |
| Vários apps ou pacotes compartilhados | Monorepo: `apps/api/` · `apps/web/` · `packages/<lib>/` (seção 15) |
| Full-stack num framework só (Next.js, Laravel, Django, Nuxt) | Não force `backend/`/`frontend/`: o framework já separa. Use `features/<feature>/` com a parte de servidor dentro da feature (`features/auth/server/`, `actions/`) |

## 2. Dentro de cada camada: uma pasta por feature

Feature é um assunto que o usuário reconhece: login, cadastro, menu, pedidos, relatórios,
pagamentos. Tudo o que serve a esse assunto fica junto, para que mudar o login mexa numa pasta
só.

```text
frontend/src/
  app/ ou pages/          só rotas e composição (seção 15, princípio 3)
  features/
    auth/                 login, logout, recuperar senha, sessão
      components/         LoginForm.tsx, RecuperarSenhaForm.tsx
      hooks/              useSessao.ts
      api/                chamadas ao backend desta feature
      schema.ts  types.ts
      auth.test.ts
    pedidos/
      components/  hooks/  api/  schema.ts
  components/
    ui/                   botão, input, modal: usados por 2+ features
    layout/               cabeçalho, rodapé, menu principal, barra lateral
  lib/                    cliente http, datas, formatação (por conteúdo)
public/                   logo.svg, favicon.ico, imagens

backend/src/
  features/  (ou modules/)
    auth/                 rota, controller, service, repositório, schema, testes
      auth.routes.ts  auth.service.ts  auth.repository.ts  auth.schema.ts  auth.test.ts
    pedidos/
      pedidos.routes.ts  pedidos.service.ts  pedidos.repository.ts  pedidos.test.ts
  shared/                 middlewares, erro padrão, logger (2+ features)
  infra/                  conexão com banco, fila, e-mail, storage
  main.ts                 sobe o servidor e registra as rotas das features
```

Os nomes internos seguem a stack (NestJS usa `x.module.ts`, FastAPI `router.py`, Go
`internal/<feature>/`): veja a seção 15. O princípio é o mesmo.

### Onde fica o menu

- Menu ou navegação geral do app (barra lateral, cabeçalho): `components/layout/`. Ele é de
  todas as features, não de uma.
- Menu que só existe dentro de uma área (o submenu de relatórios): na feature dela,
  `features/relatorios/components/MenuRelatorios.tsx`.
- Itens do menu que dependem de permissão: a regra de quem vê o quê vem de
  `docs/product/rules.md`; o menu só lê.

### Regras que evitam a bagunça voltar

1. Feature não importa feature. Se `pedidos` precisa de algo de `auth`, ou é contrato
   público da feature (`features/auth/index.ts` exportando só o necessário), ou vai para
   `shared/`.
2. `shared/` e `components/ui/` só com 2 ou mais consumidores reais.
3. Pasta nasce com o primeiro arquivo; não crie pasta vazia "para a feature futura".
4. Nada de `utils/`, `helpers/` ou `misc/` soltos: nomeie pelo conteúdo.
5. Teste junto do código da feature (ou em `tests/` espelhando a árvore, se a stack pede).

## 3. Descobrir as features do projeto

Não invente features: tire do código. Fontes, da mais forte para a mais fraca:

1. Grafo do graphify (`graphify-out/graph.json`): as comunidades (`community_name`) já são
   grupos de arquivos que se chamam entre si; costumam bater com features.
2. Rotas: segmentos de URL (`/login`, `/pedidos/:id`, `/admin/usuarios`) e rotas da API.
3. Banco: tabelas e modelos (`usuarios`, `pedidos`, `faturas`).
4. Itens do menu e títulos de tela.
5. Prefixos repetidos em nomes de arquivo (`LoginForm`, `loginService`, `login.css`).
6. `docs/product/prd.md`, se existir: funcionalidades prometidas.

Monte a tabela antes de propor qualquer movimento:

| Feature | Evidência | Arquivos hoje | Destino |
|---|---|---|---|
| auth | rota `/login`, tabela `usuarios`, `LoginForm.tsx` | `src/pages/Login.tsx`, `src/services/authService.ts` | `frontend/src/features/auth/`, `backend/src/features/auth/` |

Arquivo que serve a 2+ features vai para `shared/` ou `components/ui/`. Arquivo que não se
encaixa em nenhuma fica onde está e entra na lista de dúvidas para o usuário.

"Criar as features" quer dizer criar a pasta e mover para ela o código que já existe. Feature
que está no PRD mas não tem código vira tarefa, não pasta vazia.

## 4. Executar sem quebrar

Mover pastas é a mudança que mais quebra projeto: imports, aliases, rotas por arquivo, configs
de build, CI e deploy apontam para caminhos.

1. Mostre ao usuário a tabela de features, a árvore antes → depois e o impacto (quantos
   imports mudam, configs afetadas: `tsconfig` paths, `vite.config`, `next.config`,
   Dockerfile, CI, rotas por arquivo). Espere aprovação.
2. Rollback: trabalhe num branch (`git switch -c refactor/pastas-por-feature`). Voltar é
   `git switch -` e apagar o branch; nada vai para a branch principal sem o build verde.
3. Commit 1, só movimento: `git mv` (preserva o histórico). Nada de editar conteúdo junto.
4. Commit 2, referências: imports, aliases, configs, Dockerfile, CI. Prefira a ferramenta
   da linguagem (rename do editor/TS server, `gopls`, `rope`) a busca e troca de texto.
5. Rode typecheck, lint, testes e build. Erro que se repete 2 vezes: pare e ache a causa.
6. Commit 3, docs: `docs/architecture/overview.md` (seção "Blocos"), um ADR com a decisão de
   organizar por feature (seção 7) e `docs/work/memory.md`. Atualize o grafo
   (`graphify update .`) e rode o verificador (seção 16).
7. Projeto grande: uma feature por vez, cada uma com seus 3 commits e build verde.

## 5. Quando não reorganizar

- Projeto pequeno (poucos arquivos, uma tela): por tipo (`pages/`, `components/`) já serve.
- Framework com estrutura fixa (rotas por arquivo em `app/` ou `pages/`, `public/` na raiz):
  a rota fica onde o framework exige e só importa da feature.
- Véspera de entrega ou sem testes nem build para conferir: proponha, não execute.
