#!/usr/bin/env python3
"""Gera skills/padrao-docs/assets/templates/ a partir da seção 7 da especificação.

A seção 7 é a fonte única dos modelos; os arquivos em templates/ são só a versão pronta
para copiar. Rode depois de mudar a seção 7:

    python tools/gerar_templates.py          # regrava os arquivos
    python tools/gerar_templates.py --check  # só confere (usado pelos testes e pelo CI)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SKILL = RAIZ / "skills" / "padrao-docs"
SPEC = SKILL / "references" / "padrao-docs.md"
DESTINO = SKILL / "assets" / "templates"


# Nomes planos e curtos: pasta funda estoura o limite de caminho do Windows quando a skill
# fica dentro de um cache de plugins. O destino no projeto vai no README gerado.
NOMES = {
    "docs/INDEX.md": "INDEX.md",
    "docs/architecture/adr/0000-template.md": "adr-0000-template.md",
    "docs/operations/runbooks/_template.md": "runbook-template.md",
    "docs/modules/<modulo>/INDEX.md": "modulo-INDEX.md",
    "docs/operations/erros.md": "erros.md",
}


def modelos() -> dict[str, str]:
    """{arquivo em templates/: conteúdo}, extraído dos blocos 7.N da seção 7, mais o README."""
    texto = SPEC.read_text(encoding="utf-8")
    sec = texto.split("## 7. MODELOS", 1)[1].split("\n## 8.", 1)[0]
    out: dict[str, str] = {}
    mapa = []
    partes = re.split(r"^7\.(\d+) (\S+).*$", sec, flags=re.M)
    for num, caminho, corpo in zip(partes[1::3], partes[2::3], partes[3::3]):
        linhas = [l[4:] if l.startswith("    ") else l.strip() for l in corpo.splitlines()]
        nome = NOMES[caminho]  # KeyError aqui = modelo novo na seção 7 sem nome definido
        out[nome] = "\n".join(linhas).replace("```", "").strip("\n") + "\n"
        mapa.append(f"| `{nome}` | `{caminho}` | 7.{num} |")
    out["README.md"] = ("# Modelos\n\nGerados da seção 7 de `references/padrao-docs.md` por "
                        "`tools/gerar_templates.py`. Não edite aqui: edite a seção 7.\n\n"
                        "Copie só o que o projeto precisa (regra 3) e preencha com dado real.\n\n"
                        "| Arquivo | Destino no projeto | Seção |\n|---|---|---|\n"
                        + "\n".join(mapa) + "\n")
    return out


def main() -> int:
    checar = "--check" in sys.argv
    divergentes = []
    for rel, conteudo in modelos().items():
        alvo = DESTINO / rel
        atual = alvo.read_text(encoding="utf-8") if alvo.exists() else None
        if atual != conteudo:
            divergentes.append(rel)
            if not checar:
                alvo.parent.mkdir(parents=True, exist_ok=True)
                alvo.write_text(conteudo, encoding="utf-8", newline="\n")
    if checar and divergentes:
        print("templates/ diverge da seção 7: " + ", ".join(divergentes))
        print("Rode: python tools/gerar_templates.py")
        return 1
    print(("ok" if checar else "gerado") + f": {len(modelos())} modelos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
