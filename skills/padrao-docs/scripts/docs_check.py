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


__version__ = "1.1.0"

# Código estável por checagem: serve para --ignore, para CI e para tradução futura.
# (regra, início do texto do problema) -> código. Mudar um código é mudança incompatível.
CODIGOS = [
    ("estrutura", "Pasta docs/ não existe", "EST001"),
    ("migração", "Arquivo com nome numerado", "MIG001"),
    ("migração", "Referência ao nome antigo", "MIG002"),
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

    # Nomes numerados e módulos fora do lugar (seção 10)
    for p in mds:
        rel = p.relative_to(raiz).as_posix()
        if re.match(r"\d\d-", p.name):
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
        if not (docs / n).exists():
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
        for alvo in re.findall(r"\]\(\s*<?([^)#\s>]+)>?(?:#[^)]*)?\)", sem_codigo):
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
    for rel in todos:
        # ADR da migração, planos datados e diário (memory.md) são histórico: citam nomes antigos
        if rel.startswith(("docs/architecture/adr/0001", "docs/superpowers/")) or rel.endswith("work/memory.md"):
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
    return A, ctx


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
        if (docs / doc).exists() or sit == "pendente":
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
    tem_release = any((docs / "operations/runbooks" / n).exists()
                      for n in ("release.md", "deploy-rollback.md"))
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
