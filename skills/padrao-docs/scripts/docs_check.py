#!/usr/bin/env python3
"""Verificador do padrão docs/ (skill padrao-docs, references/padrao-docs.md, seção 16).

Uso:
    python docs_check.py <raiz-do-repo> [--graph graphify-out/graph.json]
                         [--format text|json|github] [--strict] [--ignore COD,COD]

Licença MIT. https://github.com/adilsonpvh-ai/padrao-docs

Somente leitura: não cria nem altera nada no repositório.
Saída: código 0 sem erros, 1 com erros (ou com avisos, em --strict), 2 para uso inválido.
Usa só a biblioteca padrão. Com o graph.json do graphify, também acha áreas
do código que nenhum doc cita e confere se o grafo está atualizado.
"""
from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import urllib.parse
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
from datetime import date
from itertools import islice
from pathlib import Path

IGNORAR = {".git", "node_modules", "dist", "build", ".next", "out", "target", "vendor",
           ".venv", "venv", "__pycache__", "graphify-out", ".turbo", "coverage", "bin", "obj"}
EXT_CODIGO = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".go", ".rs", ".cs",
              ".java", ".kt", ".php", ".rb", ".vue", ".svelte", ".dart", ".swift",
              ".c", ".cpp", ".h", ".ps1", ".sh", ".tf", ".sql", ".prisma", ".proto"}
NOMES_ANTIGOS = ("onboarding|setup|prd|rules|design-system|design|architecture|"
                 "banco-de-dados|fluxo|trd|security|quality|plano|tasks|memory")
RE_NUMERADO = re.compile(rf"(?<![\w-])\d\d-({NOMES_ANTIGOS})\.md\b")
NUCLEO = ["INDEX.md", "00-getting-started/onboarding.md", "00-getting-started/setup.md",
          "architecture/overview.md", "operations/quality.md",
          "architecture/adr/0000-template.md", "work/memory.md"]
# Nomes que valem pelo doc do padrão em outro layout (mapa da seção 10); o padrão é o próprio nome
EQUIVALENTES = {"architecture/overview.md": ("overview", "architecture"),
                "architecture/fluxos.md": ("fluxos", "fluxo"),
                "operations/runbooks/release.md": ("release", "deploy-rollback", "deploy"),
                "operations/erros.md": ("erros", "errors", "codigos-de-erro", "error-codes")}
RE_PREFIXO_NUM = re.compile(r"^\d\d-")
# Pastas cujo .md não vale pelo doc do padrão (achar_doc) nem é nome numerado antigo (MIG001)
FORA_DE_EQUIVALENTE = ("modules/", "architecture/adr/", "superpowers/", "work/", "api/")
RE_NUMERADO_ANTIGO = re.compile(rf"^\d\d-({NOMES_ANTIGOS})\.md$")

# Capacidade -> (doc exigido, padrões de caminho, padrões de import/uso)
CAPACIDADES = {
    "dados": ("architecture/banco-de-dados.md",
              r"(^|/)(migrations?|prisma|db|database|alembic|seeds?)/|schema\.prisma$|\.sql$",
              r"\b(prisma|sequelize|typeorm|drizzle-orm|mongoose|knex|pg|mysql2?|sqlite3?|"
              r"sqlalchemy|django\.db|peewee|EntityFrameworkCore|gorm|diesel|sqlx|redis)\b"),
    "contratos": ("architecture/trd.md",
                  r"(^|/)(api|routes?|controllers?|handlers?|webhooks?|endpoints?|proto)/|\.proto$|openapi",
                  r"\b(express|fastify|@nestjs|koa|hono|fastapi|flask|django\.urls|gin-gonic|"
                  r"labstack/echo|axum|actix|MapGet|ApiController|graphql)\b"),
    "ui": ("product/design.md",
           r"\.(tsx|jsx|vue|svelte)$|(^|/)(components?|pages|views|screens|app/.+/page)",
           r"\b(react|vue|svelte|@angular|flutter|swiftui|jetpack|electron|tauri)\b"),
    "seguranca": ("operations/security.md",
                  # inventário Ansible e configs de equipamento também guardam acesso e segredo
                  r"(^|/)(auth|security|middleware|inventories|group_vars|host_vars)/|\.conf$",
                  r"\b(next-auth|@auth/|jsonwebtoken|jose|bcrypt|argon2|passport|clerk|"
                  r"supabase|firebase-admin|oauth|Authorize\])\b"),
}
SINAIS_RELEASE = ["Dockerfile", "docker-compose.yml", "compose.yaml", "vercel.json",
                  "netlify.toml", "fly.toml", ".github/workflows", ".gitlab-ci.yml",
                  "app.json", "eas.json", "pubspec.yaml", "Cargo.toml", "pyproject.toml", "go.mod",
                  "*.csproj", "*.tf", "platformio.ini"]


__version__ = "1.6.1"

# Código estável por checagem: serve para --ignore, para CI e para tradução futura.
# (regra, início do texto do problema) -> código. Mudar um código é mudança incompatível.
CODIGOS = [
    ("estrutura", "Pasta docs/ não existe", "EST001"),
    ("migração", "Arquivo com nome numerado", "MIG001"),
    ("migração", "Referência ao nome antigo", "MIG002"),
    ("migração", "Layout numerado antigo", "MIG003"),
    ("regra 5", "Módulo usa nome antigo", "MOD001"),
    ("regra 5", "Módulo sem INDEX", "MOD002"),
    ("núcleo", "Arquivo do núcleo ausente", "NUC001"),
    ("regra 3", "INDEX diz ok", "IDX001"),
    ("regra 3", "INDEX diz n/a", "IDX002"),
    ("modelo 7.1", "Situação fora do padrão", "IDX003"),
    ("modelo 7.1", "Doc não citado", "IDX004"),
    ("modelo 7.1", "INDEX não segue", "IDX005"),
    ("regra 3", "Parece esqueleto", "CON001"),
    ("links", "Link relativo quebrado", "CON002"),
    ("regra 2", "'Fonte:' aponta", "CON003"),
    ("regra 6", "Runbook sem", "RBK001"),
    ("modelo 7.2", "ADR sem linha", "ADR001"),
    ("modelo 7.2", "Número de ADR repetido", "ADR002"),
    ("seção 9", "Cabeçalho do padrão ausente", "WRK001"),
    ("seção 11", "Sem arquivo de instrução", "AGT001"),
    ("seção 11", "Instrução do agente não aponta", "AGT002"),
    ("seção 3", "Código tem", "CAP001"),
    ("seção 3", "Há sinais de entrega", "CAP002"),
    ("graphify", "graph.json inválido", "GRF001"),
    ("graphify", "graph.json fora do formato", "GRF001"),
    ("graphify", "Grafo gerado no commit", "GRF002"),
    ("graphify", "Nenhum doc de docs/", "GRF003"),
    ("graphify", "Sem grafo", "GRF004"),
    ("cobertura", "Área do código", "COB001"),
    # 1.2.0
    ("regra 3", "n/a sem motivo", "IDX006"),
    ("regra 3", "pendente sem tarefa", "IDX007"),
    ("modelo 7.1", "INDEX com", "IDX008"),
    ("seção 5", "overview sem", "CON004"),
    ("regra 2", "Caminho citado não existe", "CON005"),
    ("regra 3", ".gitkeep", "NOM002"),
    ("regra 4", "Nome fora do padrão", "NOM001"),
    ("regra 6", "Cabeçalho do modelo copiado", "RBK002"),
    ("regra 6", "'Testado em' sem data", "RBK002"),
    ("modelo 7.3", "Runbook sem", "RBK003"),
    ("modelo 7.2", "Status fora da lista", "ADR003"),
    ("modelo 7.2", "Data do modelo", "ADR004"),
    ("seção 9", "'Armadilhas vigentes' com", "WRK002"),
    ("seção 9", "Espelho de tarefas", "WRK003"),
    ("modelo 7.4", "INDEX de módulo", "MOD003"),
    ("seção 11", "CLAUDE.md não importa", "AGT003"),
    # 1.4.0
    ("regra 2", "Função citada não existe", "CON006"),
    ("cobertura", "Nó central", "COB002"),
    ("graphify", "Grafo é do HEAD", "GRF005"),
    # 1.6.0: catálogo de erros
    ("catálogo de erros", "Código tem", "ERR001"),
    ("catálogo de erros", "Código de erro fora do catálogo", "ERR002"),
    ("catálogo de erros", "Código do catálogo não aparece", "ERR003"),
    ("catálogo de erros", "'Onde ocorre' não aponta", "ERR004"),
    ("catálogo de erros", "Linha do catálogo incompleta", "ERR005"),
    ("catálogo de erros", "Padrão dos códigos inválido", "ERR005"),  # código próprio só na 2.0
    ("catálogo de erros", "Erro lançado sem código", "ERR006"),
]


@dataclass
class Achado:
    sev: str      # erro | aviso
    regra: str
    arquivo: str
    problema: str
    correcao: str
    linha: int | None = None
    codigo: str = ""

    def __post_init__(self) -> None:
        if not self.codigo:
            self.codigo = next((c for r, ini, c in CODIGOS
                                if r == self.regra and self.problema.startswith(ini)), "OUT000")


MAX_BYTES = 2_000_000  # arquivo maior que isso (dump, lockfile) não é lido na busca de nomes antigos


def ler(p: Path) -> str:
    try:  # utf-8-sig: arquivo salvo com BOM (Notepad, PowerShell 5.1) não quebra o "^>"
        return p.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


RE_LINHA_IMPORT = re.compile(
    r"^\s*(import|from|using|use|require|#include|@import)\b|\brequire\(|\bimport\(")


def imports(p: Path, n: int = 60) -> str:
    """Só as linhas de import das primeiras n linhas: comentário e texto não contam como uso."""
    try:
        with p.open(encoding="utf-8-sig", errors="replace") as f:
            return "".join(l for l in islice(f, n) if RE_LINHA_IMPORT.search(l))
    except OSError:
        return ""


def arquivos_repo(raiz: Path) -> list[str]:
    """Caminhos relativos (com /) de todos os arquivos, sem pastas ignoradas."""
    try:  # prefere o Git: rastreados + não rastreados que não estão no .gitignore
        r = subprocess.run(["git", "-C", str(raiz), "ls-files", "-z", "--cached", "--others",
                            "--exclude-standard"], capture_output=True, timeout=60)
        if r.returncode == 0 and r.stdout.strip():
            # -z: nomes com acento vêm crus, sem as aspas do core.quotepath
            return [l for l in r.stdout.decode("utf-8", "replace").split("\0")
                    if l and not any(seg in IGNORAR for seg in l.split("/"))]
    except (OSError, subprocess.SubprocessError):
        pass
    out = []
    for pasta, subpastas, arqs in os.walk(raiz):  # poda node_modules etc. antes de descer
        subpastas[:] = [s for s in subpastas if s not in IGNORAR]
        for a in arqs:
            out.append((Path(pasta) / a).relative_to(raiz).as_posix())
    return out


class Caminhos:
    """Arquivos e pastas reais do repositório, para checar link e caminho sem tocar no disco.

    Nunca resolve caminho absoluto, URL ou UNC escrito num doc: um "//host/x" vindo de texto
    de terceiros faria o Windows abrir conexão SMB. Comparação sensível a maiúsculas, como no
    Linux e no GitHub.
    """

    def __init__(self, arquivos):
        self.arqs = set(arquivos)
        self.pastas = {posixpath.dirname(a) for a in self.arqs}
        for p in list(self.pastas):
            while p:
                p = posixpath.dirname(p)
                self.pastas.add(p)

    def existe(self, alvo: str, base: str = "") -> bool | None:
        """True/False para caminho relativo; None quando não é caminho local verificável."""
        alvo = urllib.parse.unquote(alvo.strip())
        if (not alvo or re.match(r"^[a-zA-Z][\w+.-]*:", alvo) or alvo.startswith(("/", "\\"))
                or "\\" in alvo):
            return None
        rel = posixpath.normpath(posixpath.join(base, alvo))
        if rel == ".." or rel.startswith("../"):
            return None
        rel = "" if rel == "." else rel.rstrip("/")
        return rel in self.arqs or rel in self.pastas


def situacao(celula: str) -> str:
    c = celula.strip().lower()
    for chave, nome in (("n/a", "na"), ("pendente", "pendente"), ("não testado", "nao_testado"),
                        ("nao testado", "nao_testado"), ("ok", "ok")):
        if c.startswith(chave):
            return nome
    return "desconhecida"


def ler_index(texto: str) -> list[tuple[list[str], str, str]]:
    """Linhas da tabela do INDEX: (caminhos citados, situação, linha original)."""
    linhas = []
    for l in texto.splitlines():
        if not l.strip().startswith("|") or set(l.strip()) <= set("|-: "):
            continue
        cel = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cel) < 2:
            continue
        # caminho só na coluna "Leia" (penúltima): "publicar/reverter" na 1ª não é caminho
        caminhos = re.findall(r"[\w./-]+(?:\.md|/)", cel[-2])
        if caminhos:
            linhas.append((caminhos, situacao(cel[-1]), l.strip()))
    return linhas


def achar_doc(docs: Path, padrao: str) -> Path | None:
    """O doc no caminho do padrão ou, noutro layout, o equivalente em qualquer pasta de docs/
    (com ou sem número na frente): o conteúdo existe, só mora em outro lugar."""
    if (docs / padrao).exists():
        return docs / padrao
    if padrao == "INDEX.md":  # INDEX de produto ou de módulo não é o INDEX de docs/
        return None
    aceitos = EQUIVALENTES.get(padrao, (Path(padrao).stem.lower(),))
    for p in sorted(docs.rglob("*.md")) if docs.is_dir() else []:
        rel = p.relative_to(docs).as_posix()
        # módulo tem os próprios overview/fluxos (regra 5); ADR, planos, diário e API têm outro
        # assunto (docs/api/errors.md são códigos HTTP): só valem se o padrão mora ali
        if any(rel.startswith(d) and not padrao.startswith(d) for d in FORA_DE_EQUIVALENTE):
            continue
        if RE_PREFIXO_NUM.sub("", p.stem.lower()) in aceitos:
            return p
    return None


def checar_docs(raiz: Path, todos: list[str]) -> tuple[list[Achado], dict]:
    A: list[Achado] = []
    docs = raiz / "docs"
    ctx = {"index": {}, "docs_texto": ""}
    if not docs.is_dir():
        # abaixo do limiar (seção 0) o README basta: aviso, não erro
        A.append(Achado("aviso", "estrutura", "docs/", "Pasta docs/ não existe.",
                        "Se o projeto passou do limiar da seção 0, criar o núcleo a partir do código."))
        return A, ctx
    mds = sorted(p for p in docs.rglob("*.md"))
    ctx["docs_texto"] = "\n".join(ler(p) for p in mds)
    reais = Caminhos(list(todos) + [p.relative_to(raiz).as_posix() for p in mds])

    # Nomes numerados e módulos fora do lugar (seção 10). Layout antigo inteiro (nenhum doc do
    # núcleo no lugar novo) é válido até o dono pedir a migração: um aviso só, sem cascata.
    # só nome do mapa da seção 10 fora de ADR/planos/diário/módulo: 12-reuniao.md não é layout antigo
    numerados = [p for p in mds if RE_NUMERADO_ANTIGO.match(p.name)
                 and not p.relative_to(docs).as_posix().startswith(FORA_DE_EQUIVALENTE)]
    # INDEX e template de ADR não existem no layout antigo: criá-los (o NUC001 manda) não o desfaz
    legado = bool(numerados) and not any(
        (docs / n).exists() for n in NUCLEO if n not in ("INDEX.md", "architecture/adr/0000-template.md"))
    if legado:
        A.append(Achado("aviso", "migração", "docs/",
                        f"Layout numerado antigo ({len(numerados)} arquivos). Vale como está: "
                        "os docs equivalentes contam para núcleo e capacidades.",
                        "Migrar só se o dono do projeto pedir (seção 10)."))
    for p in mds:
        rel = p.relative_to(raiz).as_posix()
        if p in numerados and not legado:
            A.append(Achado("erro", "migração", rel, "Arquivo com nome numerado do layout antigo.",
                            "Mover com git mv conforme o mapa da seção 10."))
        if "/modules/" in "/" + rel and p.name in ("architecture.md", "fluxo.md"):
            A.append(Achado("erro", "regra 5", rel, "Módulo usa nome antigo.",
                            "Renomear para overview.md / fluxos.md."))
    for m in (docs / "modules").glob("*/") if (docs / "modules").is_dir() else []:
        if m.is_dir() and not (m / "INDEX.md").exists():
            A.append(Achado("erro", "regra 5", m.relative_to(raiz).as_posix() + "/",
                            "Módulo sem INDEX.md.", "Criar pelo modelo 7.4."))

    # Núcleo
    for n in NUCLEO:
        if not achar_doc(docs, n):
            A.append(Achado("erro", "núcleo", f"docs/{n}", "Arquivo do núcleo ausente.",
                            "Criar com dado real do projeto (seção 9)."))

    # INDEX: situação x existência; docs órfãos
    idx_txt = ler(docs / "INDEX.md")
    citados = set()
    linhas_idx = ler_index(idx_txt)
    modelo_ok = any(s != "desconhecida" for _, s, _ in linhas_idx)
    if idx_txt and not modelo_ok:  # INDEX antigo: um aviso só, sem cascata
        A.append(Achado("aviso", "modelo 7.1", "docs/INDEX.md",
                        "INDEX não segue o modelo 7.1 (sem coluna Situação reconhecível).",
                        "Reescrever pela tabela do modelo 7.1."))
        linhas_idx = []
    for caminhos, sit, linha in linhas_idx:
        for c in caminhos:
            c = c[5:] if c.startswith("docs/") else c  # aceita "docs/x.md" na coluna
            existe = reais.existe(c, "docs")
            if existe is None:  # URL ou caminho absoluto: não é doc deste repositório
                continue
            citados.add(c.rstrip("/"))
            ctx["index"][c.rstrip("/")] = sit
            if sit == "ok" and not existe:
                A.append(Achado("erro", "regra 3", f"docs/{c}", "INDEX diz ok, mas o arquivo não existe.",
                                "Criar o arquivo ou mudar a situação para pendente/n/a."))
            if sit == "na" and existe:
                A.append(Achado("erro", "regra 3", f"docs/{c}", "INDEX diz n/a, mas o arquivo existe.",
                                "Remover o arquivo ou corrigir a situação."))
            if sit == "desconhecida":
                A.append(Achado("aviso", "modelo 7.1", "docs/INDEX.md",
                                f"Situação fora do padrão: {linha[:80]}",
                                "Usar ok | pendente (tarefa) | NÃO TESTADO | n/a: motivo."))
    for p in (mds if modelo_ok else []):
        rel = p.relative_to(docs).as_posix()
        if (rel in ("INDEX.md", "README.md") or p.name.startswith("_")
                or rel.startswith(("superpowers/", "architecture/adr/"))):
            continue
        pasta = rel.rsplit("/", 1)[0] if "/" in rel else ""
        if rel not in citados and pasta not in citados and not rel.startswith("modules/"):
            A.append(Achado("aviso", "modelo 7.1", f"docs/{rel}", "Doc não citado no INDEX.md.",
                            "Acrescentar uma linha na tabela do INDEX ou fundir em outro doc."))

    # Esqueletos, links quebrados, Fonte: obsoleta
    for p in mds:
        rel = p.relative_to(raiz).as_posix()
        t = ler(p)
        uteis = [l for l in t.splitlines() if l.strip() and not l.lstrip().startswith(("#", ">", "|-"))]
        # TODO/TBD só em maiúsculas: "todo" é palavra comum em português
        # README de 2 linhas e modelos (_template.md, 0000-template.md) não são esqueleto (regra 3)
        modelo = p.name.startswith("_") or p.name.startswith("0000-")
        if p.name != "README.md" and not modelo and (
                len(uteis) < 2 or re.search(r"\b(TODO|TBD)\b(?!\.)", t) or re.search(r"lorem ipsum", t, re.I)):
            A.append(Achado("aviso", "regra 3", rel, "Parece esqueleto (pouco conteúdo ou TODO/TBD).",
                            "Completar com dado real. Se não houver, marcar pendente no INDEX; "
                            "não apague conteúdo real só por ser curto."))
        sem_codigo = re.sub(r"```.*?```|`[^`\n]*`", "", t, flags=re.S)  # exemplo em bloco não é link
        base = posixpath.dirname(rel)
        alvos = re.findall(r"\]\(\s*<?([^)#\s>]+)>?(?:#[^)]*)?\)", sem_codigo)
        # link em estilo referência:  [nome]: ./caminho.md
        alvos += re.findall(r"^\s{0,3}\[[^\]]+\]:\s*<?([^\s#>]+)", sem_codigo, re.M)
        for alvo in alvos:
            if reais.existe(alvo, base) is False:
                A.append(Achado("erro", "links", rel, f"Link relativo quebrado: {alvo}",
                                "Corrigir o caminho (maiúsculas contam; na migração os arquivos "
                                "desceram um nível)."))
        m = re.search(r"^>\s*Fonte:\s*(.+?)(?:·|$)", t, re.M)
        if m:
            fonte = re.sub(r"\w[\w+.-]*://\S+", "", m.group(1))  # URL não é caminho do repositório
            for f in re.findall(r"[\w./*-]+", fonte):
                if "*" in f or "/" not in f:
                    continue
                if reais.existe(f) is False:
                    A.append(Achado("erro", "regra 2", rel, f"'Fonte:' aponta para caminho inexistente: {f}",
                                    "Doc [D] desatualizado: reler o código e corrigir."))

    # Runbooks, ADR, tasks/memory
    rb = docs / "operations" / "runbooks"
    for p in rb.glob("*.md") if rb.is_dir() else []:
        if p.name.startswith("_"):
            continue
        if not re.search(r"Testado em:|NÃO TESTADO", ler(p)):
            A.append(Achado("erro", "regra 6", p.relative_to(raiz).as_posix(),
                            "Runbook sem 'Testado em' nem 'NÃO TESTADO'.", "Usar o cabeçalho do modelo 7.3."))
    adr = docs / "architecture" / "adr"
    nums = Counter()
    for p in adr.glob("*.md") if adr.is_dir() else []:
        mm = re.match(r"(\d{4})-", p.name)
        if not mm:
            continue
        nums[mm.group(1)] += 1
        if mm.group(1) != "0000" and not re.search(r"^[\s>*_#-]*Status\b[\s*_]*:?", ler(p), re.M | re.I):
            A.append(Achado("erro", "modelo 7.2", p.relative_to(raiz).as_posix(),
                            "ADR sem linha 'Status:'.", "Acrescentar Status conforme o modelo 7.2."))
    for n, q in nums.items():
        if q > 1:
            A.append(Achado("erro", "modelo 7.2", "docs/architecture/adr/",
                            f"Número de ADR repetido: {n}", "Renumerar o mais novo; número não se reutiliza."))
    for nome, padrao in (("work/tasks.md", r"^>\s*(Espelho de|Fonte: este arquivo)"),
                         ("work/memory.md", r"^##\s*Armadilhas vigentes")):
        p = docs / nome
        if p.exists() and not re.search(padrao, ler(p), re.M):
            A.append(Achado("aviso", "seção 9", f"docs/{nome}", "Cabeçalho do padrão ausente.",
                            "Aplicar o conteúdo mínimo da seção 9."))

    # Arquivo de instrução do agente
    inst = [f for f in ("AGENTS.md", "CLAUDE.md", ".github/copilot-instructions.md") if (raiz / f).exists()]
    if not inst:
        A.append(Achado("aviso", "seção 11", "AGENTS.md", "Sem arquivo de instrução do agente.",
                        "Criar AGENTS.md (ou CLAUDE.md) com as 3 linhas da seção 11."))
    elif not any("docs/INDEX.md" in ler(raiz / f) for f in inst):
        A.append(Achado("aviso", "seção 11", inst[0], "Instrução do agente não aponta para docs/INDEX.md.",
                        "Acrescentar: 'Antes de codar, leia docs/INDEX.md'."))

    # Referências ao layout antigo fora do ADR 0001 e de planos datados
    for rel in ([] if legado else todos):  # no layout antigo, citar 01-x.md é citar o arquivo certo
        # ADR (o da migração pode ter qualquer número), planos datados e diário são histórico
        if rel.startswith(("docs/architecture/adr/", "docs/superpowers/")) or rel.endswith("work/memory.md"):
            continue
        if Path(rel).suffix.lower() not in EXT_CODIGO | {".md", ".json", ".yml", ".yaml", ".txt"}:
            continue
        try:
            if (raiz / rel).stat().st_size > MAX_BYTES:
                continue
        except OSError:
            continue
        for i, l in enumerate(ler(raiz / rel).splitlines(), 1):
            # citar "os nomes antigos" de propósito (histórico) não é referência quebrada
            if RE_NUMERADO.search(l) and not re.search(r"antig[oa]s?\b", l, re.I):
                A.append(Achado("erro", "migração", rel, "Referência ao nome antigo numerado.",
                                "Trocar pelo caminho novo (mapa da seção 10).", linha=i))
    A += checar_index_extra(idx_txt)
    A += checar_conteudo_extra(raiz, docs, mds, reais)
    A += checar_runbooks_extra(raiz, docs)
    A += checar_adr_extra(raiz, docs)
    A += checar_work_e_modulos(raiz, docs)
    A += checar_agente_extra(raiz)
    return A, ctx


# --- Checagens da 1.2.0: cada função cobre um tema e só lê ----------------------------------

DATA = r"\d{4}-\d{2}-\d{2}"
STATUS_ADR = re.compile(r"propost|aceit|accept|depreciad|deprecat|substitu|supersed|rejeit|reject", re.I)
MAX_INDEX = 80          # "1 página": acima disso o INDEX deixou de ser roteador
MAX_ARMADILHAS = 30     # seção 9: "Armadilhas vigentes" curado, até 30 linhas
MAX_INDEX_MODULO = 25   # modelo 7.4
DIAS_ESPELHO = 30       # espelho de tasks.md mais velho que isso não reflete o gerenciador
# .env fica de fora: é local e ignorado pelo Git de propósito
EXT_CAMINHO = {e.lstrip(".") for e in EXT_CODIGO} | {"md", "json", "yml", "yaml", "toml", "conf"}
RE_CITA_AUSENTE = re.compile(r"antig[oa]s?\b|n[ãa]o\s+(re)?cri|n[ãa]o\s+existe|removid|apagad|"
                             r"exclu[ií]d|legado|substitu[ií]d|renomead|criar\b|será\s+criad", re.I)


def linha_de(texto: str, padrao: str) -> int | None:
    m = re.search(padrao, texto, re.M)
    return texto.count("\n", 0, m.start()) + 1 if m else None


def checar_index_extra(idx_txt: str) -> list[Achado]:
    """n/a sem motivo, pendente sem tarefa e INDEX que deixou de caber numa página."""
    A: list[Achado] = []
    for i, l in enumerate(idx_txt.splitlines(), 1):
        if not l.strip().startswith("|"):
            continue
        sit = l.strip().strip("|").split("|")[-1].strip()
        if re.fullmatch(r"n/a\s*:?\s*", sit, re.I):
            A.append(Achado("aviso", "regra 3", "docs/INDEX.md", "n/a sem motivo.",
                            "Escrever o motivo: 'n/a: sem banco próprio'.", linha=i))
        elif re.fullmatch(r"pendente\s*", sit, re.I):
            A.append(Achado("aviso", "regra 3", "docs/INDEX.md", "pendente sem tarefa.",
                            "Citar a tarefa: 'pendente (T-12)'.", linha=i))
    total = len(idx_txt.splitlines())
    if total > MAX_INDEX:
        A.append(Achado("aviso", "modelo 7.1", "docs/INDEX.md",
                        f"INDEX com {total} linhas (mais de {MAX_INDEX}).",
                        "Manter só o roteador; detalhe vai para o doc do tema."))
    return A


def checar_conteudo_extra(raiz: Path, docs: Path, mds: list, reais: Caminhos) -> list[Achado]:
    """Onde roda no overview, caminho entre crases que sumiu, nomes de arquivo e .gitkeep."""
    A: list[Achado] = []
    ov = docs / "architecture" / "overview.md"
    if ov.exists() and not re.search(r"onde roda", ler(ov), re.I):
        A.append(Achado("aviso", "seção 5", "docs/architecture/overview.md",
                        "overview sem a seção 'Onde roda'.",
                        "Acrescentar a tabela da seção 5 (componente, onde roda, ambientes, dados)."))
    pastas_topo = {a.split("/")[0] for a in reais.arqs if "/" in a}
    for p in mds:
        rel = p.relative_to(raiz).as_posix()
        if rel.startswith(("docs/superpowers/", "docs/architecture/adr/", "docs/work/")) or \
                "/work/" in rel:
            continue  # histórico e trabalho vivo: citam arquivo antigo ou que ainda vai nascer
        t = ler(p)
        linhas = t.splitlines()
        for m in re.finditer(r"`([^`\s<>*{}$]+)`", t):
            c = m.group(1).strip("./")
            if ("/" not in c or "://" in c or c.split("/")[0] not in pastas_topo
                    or c.rsplit(".", 1)[-1].lower() not in EXT_CAMINHO):
                continue  # só caminho com pasta que existe no repo e extensão conhecida
            n = t.count("\n", 0, m.start()) + 1
            if RE_CITA_AUSENTE.search(linhas[n - 1] if n <= len(linhas) else ""):
                continue  # "não recriar `docs/X.md`": cita de propósito o que não existe
            # o Git não lista arquivo ignorado (.env.local, build): confere também o disco
            if reais.existe(c) is False and not (raiz / c).exists():
                A.append(Achado("aviso", "regra 2", rel, f"Caminho citado não existe: {c}",
                                "Atualizar o doc: o arquivo foi movido ou apagado.", linha=n))
    for p in docs.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(raiz).as_posix()
        if p.name == ".gitkeep":
            A.append(Achado("aviso", "regra 3", rel, ".gitkeep em docs/.",
                            "Remover: a pasta nasce com o primeiro arquivo real."))
        elif (p.suffix == ".md" and p.name not in ("INDEX.md", "README.md")
              and not p.name.startswith("_") and not rel.startswith("docs/superpowers/")
              and re.search(r"[^a-z0-9.\-]", p.stem)):
            A.append(Achado("aviso", "regra 4", rel, "Nome fora do padrão (acento, maiúscula, espaço ou _).",
                            "Renomear em kebab-case minúsculo, sem acento."))
    return A


def checar_runbooks_extra(raiz: Path, docs: Path) -> list[Achado]:
    """Cabeçalho do modelo 7.3 copiado sem preencher, data inválida, falta de Risco e Rollback."""
    A: list[Achado] = []
    rb = docs / "operations" / "runbooks"
    for p in sorted(rb.glob("*.md")) if rb.is_dir() else []:
        if p.name.startswith("_"):
            continue
        rel, t = p.relative_to(raiz).as_posix(), ler(p)
        m = re.search(r"^.*Testado em:\s*(.*)$", t, re.M)
        if m:
            valor, n = m.group(1).strip(), linha_de(t, r"Testado em:")
            if "AAAA" in valor or ("|" in valor and "NÃO TESTADO" in valor.upper()):
                A.append(Achado("erro", "regra 6", rel, "Cabeçalho do modelo copiado sem preencher.",
                                "Escolher um: 'Testado em: 2026-11-30' ou 'NÃO TESTADO'.", linha=n))
            elif not re.match(DATA, valor) and "NÃO TESTADO" not in valor.upper():
                A.append(Achado("erro", "regra 6", rel, f"'Testado em' sem data válida: {valor[:30]}",
                                "Usar AAAA-MM-DD da execução real, ou 'NÃO TESTADO'.", linha=n))
        # incidentes.md é "Como responder" + "Registro", não um procedimento com rollback
        faltam = [] if p.name == "incidentes.md" else [
            n for n, rx in (("Risco:", r"Risco\s*:"), ("## Rollback", r"^#+\s*Rollback"))
            if not re.search(rx, t, re.M | re.I)]
        if faltam:
            A.append(Achado("aviso", "modelo 7.3", rel, f"Runbook sem {' e '.join(faltam)}.",
                            "Completar pelo modelo 7.3."))
    return A


def checar_adr_extra(raiz: Path, docs: Path) -> list[Achado]:
    """Status fora da lista e data do modelo não preenchida (o 0000-template é ignorado)."""
    A: list[Achado] = []
    adr = docs / "architecture" / "adr"
    for p in sorted(adr.glob("[0-9][0-9][0-9][0-9]-*.md")) if adr.is_dir() else []:
        if p.name.startswith("0000-"):
            continue
        rel, t = p.relative_to(raiz).as_posix(), ler(p)
        m = re.search(r"^[\s>*_#-]*Status\b[\s*_]*:?\s*(.*)$", t, re.M | re.I)
        valor = (m.group(1) if m else "").strip(" *_")
        if m and not valor:  # estilo MADR: valor na linha seguinte
            resto = t[m.end():].lstrip("\n")
            valor = resto.splitlines()[0] if resto else ""
        if m and not STATUS_ADR.search(valor):
            A.append(Achado("aviso", "modelo 7.2", rel, f"Status fora da lista: {valor[:30] or '(vazio)'}",
                            "Usar Proposto, Aceito, Depreciado ou Substituído por NNNN.",
                            linha=linha_de(t, r"Status")))
        if re.search(r"^[\s>*_-]*Data\b[\s*_]*:.*AAAA", t, re.M | re.I):
            A.append(Achado("aviso", "modelo 7.2", rel, "Data do modelo não preenchida.",
                            "Preencher com a data da decisão (AAAA-MM-DD).", linha=linha_de(t, r"AAAA")))
    return A


def checar_work_e_modulos(raiz: Path, docs: Path) -> list[Achado]:
    """Armadilhas acima do teto, espelho de tasks velho e INDEX de módulo fora do modelo 7.4."""
    A: list[Achado] = []
    mem = ler(docs / "work" / "memory.md")
    m = re.search(r"^##\s*Armadilhas vigentes\s*$(.*?)(?=^##\s|\Z)", mem, re.M | re.S)
    if m:
        n = sum(1 for l in m.group(1).splitlines() if l.strip())
        if n > MAX_ARMADILHAS:
            A.append(Achado("aviso", "seção 9", "docs/work/memory.md",
                            f"'Armadilhas vigentes' com {n} linhas (máximo {MAX_ARMADILHAS}).",
                            "Curar: o que não é armadilha atual vai para o Diário."))
    tasks = ler(docs / "work" / "tasks.md")
    m = re.search(rf"^>\s*Espelho de.*?({DATA})", tasks, re.M)
    if m:
        try:
            idade = (date.today() - date.fromisoformat(m.group(1))).days
        except ValueError:
            idade = 0
        if idade > DIAS_ESPELHO:
            A.append(Achado("aviso", "seção 9", "docs/work/tasks.md",
                            f"Espelho de tarefas gerado há {idade} dias.",
                            "Regenerar a partir do gerenciador de tarefas."))
    mods = docs / "modules"
    for idx in sorted(mods.glob("*/INDEX.md")) if mods.is_dir() else []:
        rel, t = idx.relative_to(raiz).as_posix(), ler(idx)
        faltam = [c for c in ("Escopo:", "Código:") if c.lower() not in t.lower()]
        if faltam:
            A.append(Achado("aviso", "modelo 7.4", rel, f"INDEX de módulo sem {' e '.join(faltam)}",
                            "Seguir o modelo 7.4."))
        if len(t.splitlines()) > MAX_INDEX_MODULO:
            A.append(Achado("aviso", "modelo 7.4", rel,
                            f"INDEX de módulo com mais de {MAX_INDEX_MODULO} linhas.",
                            "Manter só escopo, código, herança, arquivos próprios e conflito."))
    return A


def checar_agente_extra(raiz: Path) -> list[Achado]:
    """Com CLAUDE.md e AGENTS.md juntos, o Claude Code só lê o AGENTS.md se ele for importado."""
    if (raiz / "CLAUDE.md").exists() and (raiz / "AGENTS.md").exists():
        if not re.search(r"^\s*@AGENTS\.md\b", ler(raiz / "CLAUDE.md"), re.M):
            return [Achado("aviso", "seção 11", "CLAUDE.md", "CLAUDE.md não importa o AGENTS.md.",
                           "Acrescentar a linha '@AGENTS.md' no CLAUDE.md.")]
    return []


def detectar_capacidades(raiz: Path, codigo: list[str]) -> dict[str, tuple[list[str], bool]]:
    """Capacidade -> (evidências, achou por caminho?). Por caminho é sinal forte; por import, fraco."""
    ev: dict[str, list[str]] = defaultdict(list)
    forte: dict[str, bool] = defaultdict(bool)
    topos: dict[str, str] = {}  # cabeçalho lido uma vez por arquivo
    for nome, (_, re_cam, re_imp) in CAPACIDADES.items():
        rc, ri = re.compile(re_cam, re.I), re.compile(re_imp)
        for rel in codigo:
            if len(ev[nome]) >= 3:
                break
            if rc.search(rel):
                ev[nome].append(rel)
                forte[nome] = True
                continue
            if Path(rel).suffix.lower() in (".sh", ".ps1", ".sql", ".tf"):
                continue  # script de shell e SQL não importam framework
            if rel not in topos:
                topos[rel] = imports(raiz / rel)
            if ri.search(topos[rel]):
                ev[nome].append(rel)
    return {k: (v, forte[k]) for k, v in ev.items() if v}


def checar_capacidades(raiz: Path, todos: list[str], codigo: list[str], ctx: dict) -> list[Achado]:
    A = []
    docs = raiz / "docs"
    for nome, (ev, forte) in detectar_capacidades(raiz, codigo).items():
        doc = CAPACIDADES[nome][0]
        sit = ctx["index"].get(doc)
        if achar_doc(docs, doc) or sit == "pendente":
            continue
        problema = (f"Código tem '{nome}' ({', '.join(ev)}), mas INDEX marca n/a."
                    if sit == "na" else f"Código tem '{nome}' ({', '.join(ev)}) e não há {doc}.")
        # erro só com evidência objetiva (pasta/arquivo típico); import é heurística
        sev = "erro" if sit == "na" and forte else "aviso"
        A.append(Achado(sev, "seção 3", f"docs/{doc}", problema,
                        "Criar o doc com dado real ou marcar pendente no INDEX."))
    rel_set = set(todos)
    release = [s for s in SINAIS_RELEASE
               if (s.startswith("*") and any(r.endswith(s[1:]) for r in rel_set))
               or any(r == s or r.startswith(s + "/") for r in rel_set)]
    pkg = ler(raiz / "package.json")
    if pkg and not re.search(r'"private"\s*:\s*true', pkg):  # pacote npm publicável
        release.append("package.json")
    # runbook de release noutro layout: NN-release.md, docs/deploy.md ou uma pasta docs/deploy/
    tem_release = bool(achar_doc(docs, "operations/runbooks/release.md")) or any(
        (docs / d).is_dir() for d in ("deploy", "release", "operations/runbooks/release"))
    if release and not tem_release and ctx["index"].get("operations/runbooks/release.md") != "pendente":
        A.append(Achado("aviso", "seção 3", "docs/operations/runbooks/release.md",
                        f"Há sinais de entrega ({', '.join(release[:3])}) e não há runbook de release.",
                        "Criar release.md (seção 6) ou marcar pendente."))
    return A


def checar_grafo(raiz: Path, grafo: Path, ctx: dict) -> tuple[list[Achado], list[str]]:
    """Usa o graph.json do graphify: atualidade, docs no grafo e áreas sem doc."""
    A: list[Achado] = []
    try:
        g = json.loads(ler(grafo))
    except json.JSONDecodeError as e:
        A.append(Achado("erro", "graphify", str(grafo), f"graph.json inválido: {e}", "Rodar graphify de novo."))
        return A, []
    if not isinstance(g, dict) or not isinstance(g.get("nodes", []), list):
        A.append(Achado("erro", "graphify", str(grafo), "graph.json fora do formato do graphify.",
                        "Rodar 'graphify update .' de novo."))
        return A, []
    nos = []
    for n in g.get("nodes", []):  # descarta nó malformado em vez de quebrar
        if isinstance(n, dict) and isinstance(n.get("source_file", ""), str):
            n = dict(n)
            n["source_file"] = n.get("source_file", "").replace("\\", "/")  # graphify no Windows
            nos.append(n)
    try:
        head = subprocess.run(["git", "-C", str(raiz), "rev-parse", "HEAD"], capture_output=True,
                              text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        head = ""
    feito = str(g.get("built_at_commit") or "")
    if head and feito and not head.startswith(feito) and not feito.startswith(head):
        A.append(Achado("aviso", "graphify", "graphify-out/graph.json",
                        f"Grafo gerado no commit {feito[:8]}, HEAD é {head[:8]}.",
                        "Rodar 'graphify update .' antes de confiar na análise."))
    elif head and feito:
        sujos = codigo_alterado(raiz)
        if sujos:
            A.append(Achado("aviso", "graphify", "graphify-out/graph.json",
                            f"Grafo é do HEAD, mas há código alterado sem commit ({', '.join(sujos[:3])}).",
                            "Rodar 'graphify update .' depois de salvar as mudanças."))
    ctx["simbolos_grafo"] = {nome_simbolo(str(n.get("label", ""))) for n in nos
                             if n.get("file_type") == "code"}
    A += checar_nos_centrais(raiz, g, nos)
    if not any(str(n.get("source_file", "")).startswith("docs/") for n in nos):
        A.append(Achado("aviso", "graphify", "graphify-out/graph.json",
                        "Nenhum doc de docs/ está no grafo.",
                        "Gerar o grafo incluindo docs (sem --code-only) para cruzar docs e código."))
    # Áreas do código (comunidades) que nenhum doc cita
    por_com: dict[str, list[str]] = defaultdict(list)
    for n in nos:
        if n.get("file_type") == "code" and n.get("source_file"):
            por_com[str(n.get("community_name") or n.get("community"))].append(n["source_file"])
    texto = ctx.get("docs_texto", "").lower()
    codigo_usado = []
    for com, arqs in por_com.items():
        codigo_usado += arqs
        if len(arqs) < 15 or all(a.startswith(".") for a in arqs):  # .claude/, .github/ não são produto
            continue
        pastas = Counter("/".join(a.split("/")[:2]) for a in arqs if "/" in a)
        pasta = pastas.most_common(1)[0][0] if pastas else ""
        if pasta.startswith("."):
            continue
        termos = [pasta.lower(), pasta.split("/")[-1].lower()]
        # no grafo só de AST o nome da comunidade é um arquivo ("a.ts"): não serve de termo
        if Path(com).suffix.lower() not in EXT_CODIGO:
            termos.append(com.lower())
        # fronteira de palavra: "a.ts" não pode casar dentro de "schema.ts"
        citado = any(len(t) > 3 and re.search(rf"(?<![\w./-]){re.escape(t)}(?![\w-])", texto)
                     for t in termos if t)
        if not citado:
            A.append(Achado("aviso", "cobertura", pasta or com,
                            f"Área do código '{com}' ({len(arqs)} nós) não é citada em nenhum doc.",
                            "Citar em overview.md (Blocos) ou no doc do tema; ou ignorar se for detalhe."))
    return A, sorted(set(codigo_usado))


# --- 1.4.0: cruzamentos mais finos entre docs, código e o grafo ------------------------------

DOCS_DESCRITIVOS = {"onboarding.md", "setup.md", "overview.md", "trd.md", "banco-de-dados.md",
                    "design-system.md", "erros.md"}   # [D]: o código vence, então citação velha é erro do doc
MIN_GRAU_CENTRAL = 5                      # abaixo disso o "nó central" é ruído
MAX_CENTRAIS = 5
NOMES_GENERICOS = {"init", "main", "setup", "run", "render", "start", "stop", "load", "handle",
                   "handler", "create", "update", "delete", "constructor", "default", "index",
                   "build", "execute", "process", "apply", "call", "toString", "configure"}
NOMES_GENERICOS = {n.lower() for n in NOMES_GENERICOS}


def nome_simbolo(label: str) -> str:
    """'calcularJuros()' -> 'calcularJuros'; '.total()' -> 'total'; 'Fatura.emitir()' -> 'emitir'."""
    return label.strip().rstrip("()").rsplit(".", 1)[-1]


def codigo_alterado(raiz: Path) -> list[str]:
    """Arquivos de código modificados e ainda não commitados (docs/ não conta)."""
    try:
        r = subprocess.run(["git", "-C", str(raiz), "status", "--porcelain", "-z"],
                           capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return []
    out = []
    for item in r.stdout.decode("utf-8", "replace").split("\0"):
        rel = item[3:] if len(item) > 3 else ""
        if rel and not rel.startswith("docs/") and Path(rel).suffix.lower() in EXT_CODIGO:
            out.append(rel)
    return out


def checar_nos_centrais(raiz: Path, g: dict, nos: list) -> list[Achado]:
    """Os nós mais conectados do código são a espinha do sistema: overview ou um ADR deve citá-los."""
    grau: Counter = Counter()
    for e in g.get("links", []) if isinstance(g.get("links"), list) else []:
        if isinstance(e, dict):
            grau[str(e.get("source"))] += 1
            grau[str(e.get("target"))] += 1
    docs = raiz / "docs"
    texto = ler(docs / "architecture" / "overview.md") + "\n".join(
        ler(p) for p in sorted((docs / "architecture" / "adr").glob("*.md"))
        if (docs / "architecture" / "adr").is_dir())
    if not texto.strip():
        return []
    # nome que se repete em vários arquivos (init() de cada página) é convenção, não espinha
    arquivos_por_nome: dict[str, set] = defaultdict(set)
    for n in nos:
        if n.get("file_type") == "code":
            arquivos_por_nome[nome_simbolo(str(n.get("label", ""))).lower()].add(n.get("source_file"))
    candidatos = []
    for n in nos:
        nome = nome_simbolo(str(n.get("label", "")))
        if (n.get("file_type") != "code" or n.get("external") or len(nome) < 4
                or Path(nome).suffix.lower() in EXT_CODIGO  # nó de arquivo ("fatura.ts") não conta
                or nome.lower() in NOMES_GENERICOS or len(arquivos_por_nome[nome.lower()]) >= 3):
            continue
        if grau[str(n.get("id"))] >= MIN_GRAU_CENTRAL:
            candidatos.append((grau[str(n.get("id"))], nome, n.get("source_file", "")))
    A, vistos = [], set()
    for g_, nome, arq in sorted(candidatos, reverse=True):
        if nome in vistos or len(vistos) >= MAX_CENTRAIS:
            continue
        vistos.add(nome)
        stem = Path(arq).stem
        if not re.search(rf"\b{re.escape(nome)}\b", texto) and not (len(stem) > 3 and stem in texto):
            A.append(Achado("aviso", "cobertura", arq or nome,
                            f"Nó central '{nome}' ({g_} conexões) não aparece no overview nem num ADR.",
                            "Citar nos Blocos do overview.md, ou registrar a decisão num ADR."))
    return A


def checar_simbolos(raiz: Path, codigo: list[str], ctx: dict) -> list[Achado]:
    """Função citada entre crases num doc [D] que não existe mais no grafo nem no código."""
    docs = raiz / "docs"
    citados = []  # (rel, linha, simbolo)
    for p in sorted(docs.rglob("*.md")):
        if p.name not in DOCS_DESCRITIVOS:
            continue
        rel, t = p.relative_to(raiz).as_posix(), ler(p)
        linhas = t.splitlines()
        for m in re.finditer(r"`((?:[A-Za-z_$][\w$]*\.)*([A-Za-z_$][\w$]{3,}))\(\)`", t):
            n = t.count("\n", 0, m.start()) + 1
            if not RE_CITA_AUSENTE.search(linhas[n - 1]):
                citados.append((rel, n, m.group(2)))
    if not citados:
        return []
    existentes = set(ctx.get("simbolos_grafo", set()))
    for rel in codigo:  # confirma no texto do código: chamada de biblioteca também conta
        try:
            if (raiz / rel).stat().st_size <= MAX_BYTES:
                existentes.update(re.findall(r"[A-Za-z_$][\w$]*", ler(raiz / rel)))
        except OSError:
            continue
    return [Achado("aviso", "regra 2", rel, f"Função citada não existe no código: {s}()",
                   "Doc [D] desatualizado: atualizar o nome ou remover a citação.", linha=n)
            for rel, n, s in citados if s not in existentes]


# --- 1.6.0: catálogo de erros (operations/erros.md, modelo 7.5) ------------------------------
DOC_ERROS = "operations/erros.md"
# Sem "Padrão dos códigos" no catálogo: AUTH-001, PAG.12, E1001, USUARIO_NAO_ENCONTRADO
RE_COD_PADRAO = r"[A-Z][A-Z0-9]{0,9}[-_.]\d{2,5}|E\d{3,5}|[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+"
RE_LITERAL = re.compile(r"[\"'`]([A-Za-z0-9_.\-]{2,48})[\"'`]")
# Linha que fala de erro em qualquer linguagem; fora dela, texto em maiúsculas não é código de erro
RE_LINHA_ERRO = re.compile(r"throw|raise|error|exception|errno|erro|\berr\b|\bcode\b|_code\b|(?-i:[a-z]Code\b)|\bc[oó]digo|"
                           r"panic|reject|abort|\bfail(?!over)|falha|bail", re.I)  # encode, failover não
JANELA_ERRO = 2  # linhas acima do literal que contam: throw new AppError(\n  'AUTH-001',
RE_LITERAL_SOZINHO = re.compile(r"\s*[\"'`][^\"'`]*[\"'`]\s*[,)]?\s*$")
# errors.ts, erros.py, AppErrors.cs, error-codes.ts; não ferro.py nem terror.ts
RE_ARQ_ERROS = re.compile(r"(^|_)(erros?|errors?|errs?)($|_)", re.I)
# membro de enum com valor literal (X = 1001, X: 'X', X("msg"), X,); "const X = {" é variável
RE_MEMBRO = re.compile(r"^\s*(?:case\s+)?([A-Z][A-Z0-9_]{2,})\s*(?:[:=]\s*[\"'\d-]|\(|,|$)")
# Só no padrão da seção 16: nome de algoritmo/norma (siglas curtas como ES-001 ficam: podem ser
# código do projeto) e códigos de terceiros que o sistema só trata
RE_NAO_E_CODIGO = re.compile(
    r"(SHA|AES|RSA|ISO|UTF|HMAC|MD5|CRC|RFC|TLS|SSL|HTTP|IPV|ECDSA|PBKDF)[-_.]?\d+|X\.509|EAI_[A-Z]+")
# status do gRPC/Firestore: só não é código próprio quando a linha fala de gRPC/status
RE_GRPC = re.compile(
    r"CANCELLED|UNKNOWN|INVALID_ARGUMENT|DEADLINE_EXCEEDED|NOT_FOUND|ALREADY_EXISTS"
    r"|PERMISSION_DENIED|RESOURCE_EXHAUSTED|FAILED_PRECONDITION|ABORTED|OUT_OF_RANGE"
    r"|UNIMPLEMENTED|INTERNAL|UNAVAILABLE|DATA_LOSS|UNAUTHENTICATED")
RE_LINHA_GRPC = re.compile(r"grpc|status|firestore|firebase", re.I)
RE_LANCA_SEM_COD = re.compile(
    r"\bnew\s+\\?[\w\\.]*(?:Error|Exception)\s*\(\s*f?[\"'`]"            # JS, TS, Java, C#, PHP
    r"|\braise\s+(?:\w+(?:Error|Exception)\s*[(,]\s*)?f?[\"']"          # Python, Ruby
    r"|\b(?:panic|bail|anyhow)!?\(\s*\"|\berrors\.New\(\s*\"|\bfmt\.Errorf\(\s*\"")  # Go, Rust
RE_TESTE = re.compile(r"(^|/)(tests?|__tests__|spec|specs|fixtures?|mocks?)/|"
                      r"[._-](test|spec)\.\w+$|(^|/)test_[^/]+$|[a-z0-9](Tests?|Spec)\.\w+$")
MAX_LINHAS_CITADAS = 5


def codigos_de_erro(raiz: Path, codigo: list[str], padrao: str
                    ) -> tuple[dict[str, list[tuple[str, int]]], dict[str, list[int]]]:
    """Código de erro -> [(arquivo, linha)] e arquivo -> linhas que lançam erro sem código."""
    rc = re.compile(padrao)
    if padrao == RE_COD_PADRAO:  # padrão declarado pelo projeto vale como está, sem exclusões
        rc = re.compile(rf"(?!(?:{RE_NAO_E_CODIGO.pattern})$)(?:{padrao})")
    cods: dict[str, list[tuple[str, int]]] = defaultdict(list)
    sem: dict[str, list[int]] = defaultdict(list)
    for rel in codigo:
        if RE_TESTE.search(rel):
            continue  # teste cita código de erro para conferir, não para lançar
        try:
            if (raiz / rel).stat().st_size > MAX_BYTES:
                continue
        except OSError:
            continue
        partes = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", Path(rel).stem)  # AppErrors -> App_Errors
        de_erros = bool(RE_ARQ_ERROS.search(re.sub(r"[-.]", "_", partes)))
        texto = ler(raiz / rel).splitlines()
        for i, l in enumerate(texto, 1):
            achou = []
            # linhas de cima só contam para literal sozinho na linha (argumento de chamada quebrada);
            # senão um "reject"/"failed" vizinho faria de DB_POOL_MAX um código de erro
            sozinho = RE_LITERAL_SOZINHO.match(l)
            janela = "\n".join(texto[max(0, i - 1 - (JANELA_ERRO if sozinho else 0)):i])
            def externo(c: str) -> bool:  # status do gRPC/Firestore num contexto que fala deles
                return (padrao == RE_COD_PADRAO and bool(RE_GRPC.fullmatch(c))
                        and bool(RE_LINHA_GRPC.search("\n".join([rel] + texto[max(0, i - 3):i]))))
            if de_erros or RE_LINHA_ERRO.search(janela):
                achou = [m for m in RE_LITERAL.findall(l) if rc.fullmatch(m) and not externo(m)]
            if de_erros and (m := RE_MEMBRO.match(l)) and rc.fullmatch(m.group(1)) and not externo(m.group(1)):
                achou.append(m.group(1))  # enum numérico: USUARIO_NAO_ENCONTRADO = 1001
            for c in dict.fromkeys(achou):
                cods[c].append((rel, i))
            if not achou and RE_LANCA_SEM_COD.search(l):
                sem[rel].append(i)
    return cods, sem


def ler_catalogo(texto: str) -> tuple[str | None, list[tuple[int, str, str, str]]]:
    """Regex declarada e linhas (nº, código, significado, onde) das tabelas com coluna Código."""
    m = re.search(r"Padr[ãa]o dos c[óo]digos:\s*`([^`]+)`", texto)
    linhas, cols, cerca = [], None, ""
    for n, l in enumerate(texto.splitlines(), 1):
        # tabela de exemplo dentro de bloco de código não é catálogo; fecha só com cerca igual
        if f := re.match(r" {0,3}(`{3,}|~{3,})(.*)", l):  # 4+ espaços é código indentado
            if not cerca:
                cerca = f.group(1)
            elif f.group(1)[0] == cerca[0] and len(f.group(1)) >= len(cerca) and not f.group(2).strip():
                cerca = ""
                continue
        if cerca or not l.lstrip().startswith("|"):
            cols = None  # tabela acabou
            continue
        cel = [c.strip() for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))]  # \| é texto
        baixo = [c.lower().strip("*_` ") for c in cel]
        if baixo and baixo[0] in ("código", "codigo", "code"):
            sig = next((i for i, c in enumerate(baixo) if "signific" in c or "meaning" in c), None)
            onde = next((i for i, c in enumerate(baixo) if "onde" in c or "where" in c), None)
            cols = (sig, onde)
            continue
        if cols is None or not set(l.strip()) - set("|-: "):
            continue
        def celula(i: int | None) -> str:
            return cel[i] if i is not None and i < len(cel) else ""
        linhas.append((n, cel[0].strip("`* "), celula(cols[0]), celula(cols[1])))
    return (m.group(1) if m else None), linhas


def caminho_citado(c: str) -> str:
    """`./src\\a.ts:12` -> src/a.ts; letra de drive (C:\\...) não é número de linha."""
    c = re.sub(r":\d+(?:-\d+)?$", "", c.strip()).replace("\\", "/")
    return posixpath.normpath(c) + ("/" if c.endswith("/") else "")


def mesmo_arquivo(real: str, citado: str) -> bool:
    """O arquivo real é o citado, termina nele ou está na pasta citada (src/)."""
    if citado.endswith("/"):
        return real.startswith(citado) or ("/" + citado) in "/" + real
    return real == citado or real.endswith("/" + citado)


def checar_erros(raiz: Path, codigo: list[str], ctx: dict) -> list[Achado]:
    """Seção 3 e modelo 7.5: todo código de erro do sistema no catálogo, com significado e local."""
    A: list[Achado] = []
    regra = "catálogo de erros"
    doc = achar_doc(raiz / "docs", DOC_ERROS)
    rel_doc = doc.relative_to(raiz).as_posix() if doc else f"docs/{DOC_ERROS}"
    texto = ler(doc) if doc else ""
    declarado, linhas = ler_catalogo(texto)
    padrao = RE_COD_PADRAO
    if declarado:
        try:
            re.compile(declarado)
            padrao = declarado
        except re.error as e:
            A.append(Achado("aviso", regra, rel_doc, f"Padrão dos códigos inválido ({e}): {declarado}",
                            "Corrigir a regex; até lá vale o padrão da seção 16."))
    no_codigo, sem = codigos_de_erro(raiz, codigo, padrao)

    if not doc:
        sit = ctx["index"].get(DOC_ERROS)
        if no_codigo and sit != "pendente":
            ex = ", ".join(f"{c} ({no_codigo[c][0][0]}:{no_codigo[c][0][1]})"
                           for c in sorted(no_codigo)[:3])
            extra = ", mas INDEX marca n/a" if sit == "na" else f" e não há {DOC_ERROS}"
            A.append(Achado("aviso", regra, rel_doc,
                            f"Código tem {len(no_codigo)} código(s) de erro ({ex}){extra}.",
                            "Criar o catálogo pelo modelo 7.5 ou marcar pendente no INDEX."))
        return A

    no_doc = set()
    for n, cod, sig, onde in linhas:
        no_doc.add(cod)
        citados = [caminho_citado(c) for c in re.findall(r"`([^`]+)`", onde)]
        if not sig or not citados:
            A.append(Achado("aviso", regra, rel_doc,
                            f"Linha do catálogo incompleta: {cod} sem "
                            + ("'O que significa'" if not sig else "arquivo entre crases em 'Onde ocorre'"),
                            "Preencher pelo modelo 7.5.", linha=n))
        locais = no_codigo.get(cod)
        if not locais:
            A.append(Achado("aviso", regra, rel_doc, f"Código do catálogo não aparece no código: {cod}",
                            "Doc [D]: remover a linha ou corrigir o código.", linha=n))
            continue
        arquivos = {a for a, _ in locais}
        if citados and not any(mesmo_arquivo(a, c) for a in arquivos for c in citados):
            onde_esta = ", ".join(f"{a}:{i}" for a, i in locais[:3])
            A.append(Achado("aviso", regra, rel_doc,
                            f"'Onde ocorre' não aponta onde {cod} está: {onde_esta}",
                            "Atualizar 'Onde ocorre' com os arquivos que lançam o código.", linha=n))
    for cod in sorted(set(no_codigo) - no_doc):
        (arq, i), total = no_codigo[cod][0], len(no_codigo[cod])
        A.append(Achado("aviso", regra, arq,
                        f"Código de erro fora do catálogo: {cod} ({total} local(is))",
                        f"Acrescentar a linha em {rel_doc}: o que significa, onde ocorre, causa e o que fazer.",
                        linha=i))
    # seção "Erros sem código" (## ou ###, com ou sem complemento) até o próximo título
    secao = re.search(r"^#{2,3}\s*Erros sem c[óo]digo\b[^\n]*$(.*?)(?=^#{1,3}\s|\Z)", texto, re.M | re.I | re.S)
    justificados = [caminho_citado(c) for c in re.findall(r"`([^`]+)`", secao.group(1))] if secao else []
    for arq, ns in sorted(sem.items()):
        if any(mesmo_arquivo(arq, c) for c in justificados):
            continue
        mostra = ", ".join(map(str, ns[:MAX_LINHAS_CITADAS])) + ("..." if len(ns) > MAX_LINHAS_CITADAS else "")
        A.append(Achado("aviso", regra, arq, f"Erro lançado sem código: {len(ns)} ponto(s), linhas {mostra}",
                        f"Dar um código e catalogar, ou registrar em 'Erros sem código' de {rel_doc}.",
                        linha=ns[0]))
    return A


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("raiz")
    ap.add_argument("--graph", help="graph.json do graphify (padrão: <raiz>/graphify-out/graph.json)")
    ap.add_argument("--format", choices=("text", "json", "github"), default="text",
                    help="text (padrão), json, ou github (anotações no PR do GitHub Actions)")
    ap.add_argument("--json", action="store_true", help="atalho para --format json")
    ap.add_argument("--strict", action="store_true", help="avisos também fazem sair com 1")
    ap.add_argument("--ignore", default="",
                    help="códigos ou prefixos a ignorar, separados por vírgula (ex.: COB,GRF004)")
    ap.add_argument("--version", action="version", version=f"docs_check {__version__}")
    a = ap.parse_args()
    if a.json:
        a.format = "json"
    if hasattr(sys.stdout, "reconfigure"):  # console do Windows não é UTF-8 por padrão
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    raiz = Path(a.raiz).resolve()
    if not raiz.is_dir():
        print(f"Pasta não encontrada: {raiz}", file=sys.stderr)
        return 2
    todos = arquivos_repo(raiz)
    achados, ctx = checar_docs(raiz, todos)
    grafo = Path(a.graph) if a.graph else raiz / "graphify-out" / "graph.json"
    codigo = [r for r in todos if Path(r).suffix.lower() in EXT_CODIGO and not r.startswith("docs/")]
    if grafo.exists():
        ag, codigo_grafo = checar_grafo(raiz, grafo, ctx)
        achados += ag
        # união: o graphify não indexa tudo (.prisma, .sql), e o Git pode não ver o que ele viu
        codigo = sorted(set(codigo) | {c for c in codigo_grafo if (raiz / c).is_file()})
    elif len(codigo) >= 20:  # em projeto pequeno o aviso de grafo é ruído
        achados.append(Achado("aviso", "graphify", "graphify-out/graph.json",
                              "Sem grafo: cobertura do código não verificada.",
                              "Rodar 'graphify update .' na raiz e repetir esta checagem."))
    if (raiz / "docs").is_dir():  # abaixo do limiar (sem docs/) não se cobra doc por capacidade
        achados += checar_capacidades(raiz, todos, codigo, ctx)
        achados += checar_simbolos(raiz, codigo, ctx)
        achados += checar_erros(raiz, codigo, ctx)

    ignorar = tuple(c.strip().upper() for c in a.ignore.split(",") if c.strip())
    if ignorar:
        achados = [x for x in achados if not x.codigo.startswith(ignorar)]
    achados.sort(key=lambda x: (x.sev != "erro", x.codigo, x.arquivo, x.linha or 0))
    erros = sum(1 for x in achados if x.sev == "erro")
    avisos = len(achados) - erros
    if a.format == "json":
        print(json.dumps({"versao": __version__, "erros": erros, "avisos": avisos,
                          "achados": [asdict(x) for x in achados]}, ensure_ascii=False, indent=1))
    elif a.format == "github":
        # o GitHub resolve "file=" a partir da raiz do checkout: prefixa a pasta verificada
        try:
            prefixo = Path(os.path.relpath(raiz, Path.cwd())).as_posix()
        except ValueError:  # outra unidade no Windows
            prefixo = "."
        prefixo = "" if prefixo == "." or prefixo.startswith("..") else prefixo + "/"
        for x in achados:
            local = f"file={prefixo}{x.arquivo}" + (f",line={x.linha}" if x.linha else "")
            msg = f"{x.problema} -> {x.correcao}".replace("%", "%25").replace("\n", "%0A")
            print(f"::{'error' if x.sev == 'erro' else 'warning'} {local},title={x.codigo}::{msg}")
        print(f"{erros} erro(s), {avisos} aviso(s).")
    else:
        for x in achados:
            onde = x.arquivo + (f":{x.linha}" if x.linha else "")
            print(f"[{x.sev.upper():5}] {x.codigo} {onde}\n         {x.problema}\n         -> {x.correcao}")
        print(f"\n{erros} erro(s), {avisos} aviso(s).")
    return 1 if erros or (a.strict and avisos) else 0


if __name__ == "__main__":
    sys.exit(main())
