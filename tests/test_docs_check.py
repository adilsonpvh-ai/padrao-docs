"""Testes do docs_check.py. Rodar na raiz do repositório:  python -m unittest discover -s tests -v

Cada teste monta um repositório Git descartável numa pasta temporária e chama o script pela
linha de comando, como um usuário faria.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import defaultdict
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "padrao-docs" / "scripts" / "docs_check.py"
TEM_GIT = shutil.which("git") is not None

LINHAS = "linha um\nlinha dois\nlinha tres\n"
INDEX_OK = """# Docs
| Vou mexer em | Leia | Situação |
|---|---|---|
| qualquer código | work/memory.md | ok |
| o que é | 00-getting-started/onboarding.md | ok |
| rodar | 00-getting-started/setup.md | ok |
| onde roda | architecture/overview.md | ok |
| teste | operations/quality.md | ok |
| decisão | architecture/adr/ | ok |
| publicar/reverter | operations/runbooks/release.md | n/a: script local |
"""


def git(raiz: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(raiz), *args], check=True, capture_output=True)


def escrever(raiz: Path, arquivos: dict) -> None:
    for rel, texto in arquivos.items():
        p = raiz / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")


def conforme() -> dict:
    """Núcleo mínimo que deve passar sem erros."""
    return {
        "AGENTS.md": "Antes de codar, leia docs/INDEX.md\n",
        "docs/INDEX.md": INDEX_OK,
        "docs/README.md": "# Docs\n[Comece aqui](INDEX.md)\n",
        "docs/00-getting-started/onboarding.md": LINHAS,
        "docs/00-getting-started/setup.md": LINHAS,
        "docs/architecture/overview.md": "## Onde roda\n| Componente | Onde roda |\n|---|---|\n| app | servidor |\n",
        "docs/architecture/adr/0000-template.md": "# NNNN\nStatus: Proposto\nx\ny\n",
        "docs/operations/quality.md": LINHAS,
        "docs/work/memory.md": "## Armadilhas vigentes\na\nb\nc\n",
    }


@unittest.skipUnless(TEM_GIT, "git não instalado")
class DocsCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="docs-check-"))
        self.raiz = self.tmp / "repo"
        self.raiz.mkdir()
        git(self.raiz, "init", "-q")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def rodar(self, raiz=None):
        r = subprocess.run([sys.executable, str(SCRIPT), str(raiz or self.raiz), "--json"],
                           capture_output=True, text=True, encoding="utf-8")
        return r.returncode, (json.loads(r.stdout) if r.stdout.strip() else {})

    def achados(self, dados, sev=None):
        return [a for a in dados.get("achados", []) if sev is None or a["sev"] == sev]

    def tem(self, dados, regra, trecho, sev="erro"):
        def texto(a):
            onde = a["arquivo"] + (f":{a['linha']}" if a.get("linha") else "")
            return onde + " " + a["problema"] + " " + a["codigo"]
        return any(a["regra"] == regra and trecho in texto(a) for a in self.achados(dados, sev))

    def rodar_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), str(self.raiz), *args],
                              capture_output=True, text=True, encoding="utf-8")

    # --- projeto conforme e limiar -------------------------------------------------------

    def test_projeto_conforme_sai_sem_erros(self):
        escrever(self.raiz, conforme())
        codigo, dados = self.rodar()
        self.assertEqual(codigo, 0, self.achados(dados, "erro"))
        self.assertEqual(dados["erros"], 0)

    def test_sem_docs_e_so_aviso(self):
        escrever(self.raiz, {"README.md": "script pequeno\n"})
        codigo, dados = self.rodar()
        self.assertEqual(codigo, 0)
        self.assertTrue(self.tem(dados, "estrutura", "docs/", sev="aviso"))

    def test_pasta_inexistente_sai_com_2(self):
        r = subprocess.run([sys.executable, str(SCRIPT), str(self.tmp / "nao-existe")],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 2)

    # --- erros que devem ser detectados ---------------------------------------------------

    def test_erros_plantados(self):
        arqs = conforme()
        del arqs["docs/operations/quality.md"]
        arqs.update({
            "docs/03-prd.md": LINHAS,
            "docs/modules/hotel/architecture/fluxo.md": LINHAS,
            "docs/architecture/adr/0001-a.md": "Status: Aceito\nx\ny\n",
            "docs/architecture/adr/0001-b.md": "sem linha de estado\nx\ny\n",
            "docs/operations/runbooks/backup-restore.md": "passos\na\nb\nc\n",
            "docs/architecture/overview.md": "> Fonte: src/sumiu.ts · Conferido em 2026-01-01\n"
                                             "Ver [setup](./setup.md)\nlinha\nlinha\n",
            "README.md": "veja docs/05-rules.md\n",
        })
        escrever(self.raiz, arqs)
        codigo, dados = self.rodar()
        self.assertEqual(codigo, 1)
        esperados = [
            ("núcleo", "operations/quality.md"),
            ("migração", "docs/03-prd.md"),
            ("migração", "README.md:1"),
            ("regra 5", "hotel/architecture/fluxo.md"),
            ("regra 5", "Módulo sem INDEX.md"),
            ("modelo 7.2", "0001-b.md"),
            ("modelo 7.2", "Número de ADR repetido"),
            ("regra 6", "backup-restore.md"),
            ("regra 2", "src/sumiu.ts"),
            ("links", "./setup.md"),
        ]
        for regra, trecho in esperados:
            with self.subTest(regra=regra, trecho=trecho):
                self.assertTrue(self.tem(dados, regra, trecho), self.achados(dados, "erro"))

    def test_index_ok_sem_arquivo_e_na_com_arquivo(self):
        arqs = conforme()
        arqs["docs/INDEX.md"] = INDEX_OK + "| contrato | architecture/trd.md | ok |\n" \
                                          "| fluxo | architecture/fluxos.md | n/a: sem jornada |\n"
        arqs["docs/architecture/fluxos.md"] = LINHAS
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertTrue(self.tem(dados, "regra 3", "trd.md"))
        self.assertTrue(self.tem(dados, "regra 3", "fluxos.md"))

    def test_capacidade_presente_com_na_e_erro(self):
        arqs = conforme()
        arqs["docs/INDEX.md"] = INDEX_OK + "| dados | architecture/banco-de-dados.md | n/a: sem banco |\n"
        arqs["prisma/schema.prisma"] = "model X { id Int @id }\n"
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertTrue(self.tem(dados, "seção 3", "banco-de-dados.md"))

    def test_referencia_em_arquivo_oculto_e_nao_commitado(self):
        arqs = conforme()
        arqs[".github/workflows/ci.yml"] = "run: cat docs/03-prd.md\n"
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertTrue(self.tem(dados, "migração", ".github/workflows/ci.yml"))

    def test_pacote_npm_publicavel_pede_release(self):
        arqs = conforme()
        arqs["docs/INDEX.md"] = INDEX_OK.replace(
            "| publicar/reverter | operations/runbooks/release.md | n/a: script local |\n", "")
        arqs["package.json"] = '{"name": "lib-x", "version": "1.0.0"}\n'
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertTrue(self.tem(dados, "seção 3", "release.md", sev="aviso"))

    # --- falsos positivos que já aconteceram em projetos reais -------------------------------

    def test_sem_falsos_positivos_conhecidos(self):
        arqs = conforme()
        arqs.update({
            "docs/architecture/adr/0001-negrito.md": "# 1\n- **Status:** aceita\nx\ny\n",
            "docs/architecture/adr/0002-madr.md": "# 2\n## Status\nAceito\nx\ny\n",
            "docs/architecture/adr/0003-depois.md": "# 3\n**Status**: aceito\nx\ny\n",
            "docs/00-getting-started/onboarding.md": "Não recriar os nomes antigos 01-onboarding.md.\n"
                                                    "Isso vale para todo o time.\nlinha\n",
            "docs/work/memory.md": "## Armadilhas vigentes\nEm 2026 o layout era 01-onboarding.md\nb\nc\n",
            "docs/superpowers/plans/2026-11-28-setup.md": "plano\na\nb\n",
            "docs/operations/runbooks/_template.md": "# modelo\n",
            "docs/operations/runbooks/release.md": "> Testado em: 2026-11-01\na\nb\nc\n",
        })
        arqs["docs/INDEX.md"] = INDEX_OK.replace("n/a: script local", "ok")
        escrever(self.raiz, arqs)
        codigo, dados = self.rodar()
        self.assertEqual(codigo, 0, self.achados(dados, "erro"))
        avisos = " ".join(a["arquivo"] + a["problema"] for a in self.achados(dados, "aviso"))
        self.assertNotIn("_template.md", avisos)
        self.assertNotIn("README.md", avisos)
        self.assertNotIn("onboarding.md", avisos)

    # --- integração com o grafo do graphify ------------------------------------------------

    def test_grafo_velho_e_area_sem_doc(self):
        escrever(self.raiz, conforme())
        git(self.raiz, "add", "-A")
        git(self.raiz, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init")
        nos = [{"id": f"n{i}", "label": f"n{i}", "file_type": "code", "community": 1,
                "community_name": "Cobranca Recorrente", "source_file": f"src/cobranca/f{i}.ts"}
               for i in range(16)]
        grafo = {"nodes": nos, "links": [], "built_at_commit": "0" * 40}
        escrever(self.raiz, {"graphify-out/graph.json": json.dumps(grafo)})
        _, dados = self.rodar()
        self.assertTrue(self.tem(dados, "graphify", "HEAD", sev="aviso"))
        self.assertTrue(self.tem(dados, "graphify", "Nenhum doc", sev="aviso"))
        self.assertTrue(self.tem(dados, "cobertura", "Cobranca Recorrente", sev="aviso"))


    # --- regressões da auditoria de pré-publicação -----------------------------------------

    def test_fonte_com_url_nao_acessa_rede_nem_da_erro(self):
        arqs = conforme()
        arqs["docs/architecture/overview.md"] = ("> Fonte: https://github.com/acme/app/tree/main/src · "
                                                 "Conferido em 2026-01-01\n" + LINHAS)
        arqs["docs/INDEX.md"] = INDEX_OK + "| externo | //servidor/share/x.md | ok |\n"
        escrever(self.raiz, arqs)
        import time
        t0 = time.time()
        codigo, dados = self.rodar()
        self.assertLess(time.time() - t0, 10, "demorou: tentou resolver caminho de rede?")
        self.assertEqual(codigo, 0, self.achados(dados, "erro"))

    def test_grafo_malformado_nao_derruba(self):
        escrever(self.raiz, conforme())
        for conteudo in ("[]", "null", '{"nodes": ["a"]}', '{"nodes": [{"source_file": ["x"]}]}',
                         '{"nodes": [], "built_at_commit": 123}'):
            with self.subTest(conteudo=conteudo):
                escrever(self.raiz, {"graphify-out/graph.json": conteudo})
                codigo, dados = self.rodar()
                self.assertIn(codigo, (0, 1))
                self.assertIn("achados", dados)

    def test_links_em_bloco_de_codigo_espaco_e_maiusculas(self):
        arqs = conforme()
        arqs["docs/architecture/meu guia.md"] = LINHAS
        arqs["docs/architecture/overview.md"] = (
            "Veja [guia](meu%20guia.md) e [setup](../00-getting-started/setup.md).\n"
            "Exemplo: `[x](nao-existe.md)`\n```md\n[y](tambem-nao.md)\n```\n"
            "Errado: [Setup](../00-getting-started/Setup.md)\nlinha\n")
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        quebrados = [a["problema"] for a in self.achados(dados, "erro") if a["regra"] == "links"]
        self.assertEqual(len(quebrados), 1, quebrados)
        self.assertIn("Setup.md", quebrados[0])

    def test_bom_utf8(self):
        arqs = conforme()
        escrever(self.raiz, arqs)
        (self.raiz / "docs/work/tasks.md").write_text("> Fonte: este arquivo.\na\nb\nc\n", encoding="utf-8-sig")
        (self.raiz / "docs/architecture/overview.md").write_text(
            "> Fonte: src/nao-existe.ts · Conferido em 2026-01-01\n" + LINHAS, encoding="utf-8-sig")
        _, dados = self.rodar()
        self.assertTrue(self.tem(dados, "regra 2", "src/nao-existe.ts"))
        self.assertFalse(self.tem(dados, "seção 9", "tasks.md", sev="aviso"))

    def test_nome_com_acento_entra_na_analise(self):
        arqs = conforme()
        arqs["docs/INDEX.md"] = INDEX_OK + "| dados | architecture/banco-de-dados.md | n/a: sem banco |\n"
        arqs["db/migrações/001_criação.sql"] = "create table x (id int);\n"
        escrever(self.raiz, arqs)
        git(self.raiz, "add", "-A")
        _, dados = self.rodar()
        self.assertTrue(self.tem(dados, "seção 3", "banco-de-dados.md"))

    def test_import_em_comentario_e_so_aviso(self):
        arqs = conforme()
        arqs["docs/INDEX.md"] = INDEX_OK + "| interface | product/design.md | n/a: sem tela |\n"
        arqs["tools/gerar.py"] = "# antes usava react, agora não\nprint('ok')\n"
        arqs["scripts/backup.sh"] = "echo iniciando\n"
        escrever(self.raiz, arqs)
        codigo, dados = self.rodar()
        self.assertEqual(codigo, 0, self.achados(dados, "erro"))


    # --- 1.1.0: códigos, opções de saída e bugs da análise de 2026-11-30 --------------------

    def test_todo_achado_tem_codigo_conhecido(self):
        arqs = conforme()
        del arqs["docs/operations/quality.md"]
        arqs.update({"docs/03-prd.md": LINHAS, "README.md": "veja docs/05-rules.md\n",
                     "docs/operations/runbooks/backup-restore.md": "a\nb\nc\n"})
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        codigos = [a["codigo"] for a in dados["achados"]]
        self.assertTrue(codigos)
        self.assertNotIn("OUT000", codigos)
        mig = [a for a in dados["achados"] if a["codigo"] == "MIG002"]
        self.assertEqual((mig[0]["arquivo"], mig[0]["linha"]), ("README.md", 1))

    def test_strict_ignore_e_formato_github(self):
        arqs = conforme()
        arqs["docs/architecture/extra.md"] = LINHAS  # fora do INDEX: aviso IDX004
        escrever(self.raiz, arqs)
        self.assertEqual(self.rodar_cli().returncode, 0)
        self.assertEqual(self.rodar_cli("--strict").returncode, 1)
        self.assertEqual(self.rodar_cli("--strict", "--ignore", "idx").returncode, 0)
        gh = self.rodar_cli("--format", "github").stdout
        self.assertIn("::warning file=docs/architecture/extra.md,title=IDX004::", gh)

    def test_versao_igual_em_todos_os_lugares(self):
        raiz_repo = SCRIPT.parents[3]
        v = subprocess.run([sys.executable, str(SCRIPT), "--version"], capture_output=True,
                           text=True).stdout.split()[-1]
        plugin = json.loads((raiz_repo / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        market = json.loads((raiz_repo / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        spec = (SCRIPT.parents[1] / "references/padrao-docs.md").read_text(encoding="utf-8")
        self.assertEqual(plugin["version"], v)
        self.assertEqual(market["metadata"]["version"], v)
        self.assertIn(f"Versão: {v}", spec)
        self.assertIn(f"## [{v}]", (raiz_repo / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_palavra_fora_de_import_nao_e_capacidade(self):
        arqs = conforme()
        arqs["tools/checar.py"] = ('import re\nPADRAO = r"prisma|express|react|jsonwebtoken"\n'
                                   "# usamos postgres e react no outro projeto\n")
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertFalse(any(a["codigo"] == "CAP001" for a in dados["achados"]), dados["achados"])

    def test_import_real_ainda_detecta(self):
        arqs = conforme()
        arqs["src/servidor.ts"] = "import express from 'express'\nconst app = express()\n"
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertTrue(self.tem(dados, "seção 3", "trd.md", sev="aviso"))

    def test_com_grafo_ainda_ve_arquivo_que_o_grafo_nao_indexou(self):
        arqs = conforme()
        arqs["docs/INDEX.md"] = INDEX_OK + "| dados | architecture/banco-de-dados.md | n/a: sem banco |\n"
        arqs["prisma/schema.prisma"] = "model X { id Int @id }\n"
        arqs["graphify-out/graph.json"] = json.dumps({"nodes": [
            {"id": "a", "label": "a", "file_type": "code", "source_file": "src/a.ts"}], "links": []})
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertTrue(self.tem(dados, "seção 3", "banco-de-dados.md"), dados["achados"])

    def test_sem_docs_nao_cobra_capacidade(self):
        escrever(self.raiz, {"README.md": "x\n", "src/db.ts": "import { Pool } from 'pg'\n"})
        _, dados = self.rodar()
        self.assertEqual([a["codigo"] for a in dados["achados"]], ["EST001"])

    def test_cobertura_respeita_fronteira_de_palavra(self):
        arqs = conforme()
        arqs["docs/architecture/overview.md"] = "Blocos: schema.ts e src/outros.\nlinha\nlinha\n"
        escrever(self.raiz, arqs)
        nos = [{"id": f"n{i}", "label": f"n{i}", "file_type": "code", "community": 3,
                "community_name": "a.ts", "source_file": f"lib/a{i}.ts"} for i in range(16)]
        escrever(self.raiz, {"graphify-out/graph.json": json.dumps({"nodes": nos, "links": []})})
        _, dados = self.rodar()
        self.assertTrue(any(a["codigo"] == "COB001" for a in dados["achados"]), dados["achados"])


    # --- 1.2.0: regras do padrão que o verificador passou a conferir -------------------------

    def codigos(self, dados):
        return {a["codigo"] for a in dados["achados"]}

    def test_onda2_violacoes_plantadas(self):
        arqs = conforme()
        arqs.update({
            "src/billing/fatura.ts": "export const x = 1\n",
            "docs/INDEX.md": INDEX_OK + "| dados | architecture/banco-de-dados.md | n/a |\n"
                                        "| contrato | architecture/trd.md | pendente |\n"
                             + "linha de enchimento\n" * 80,
            "docs/architecture/overview.md": "Visão geral sem a tabela.\nVer `src/billing/sumiu.ts` e "
                                             "`src/billing/fatura.ts`.\n",
            "docs/architecture/Restauração_BD.md": LINHAS,
            "docs/product/.gitkeep": "",
            "docs/operations/runbooks/release.md": "> Testado em: AAAA-MM-DD | NÃO TESTADO\na\nb\n",
            "docs/operations/runbooks/backup-restore.md": "> Testado em: nunca\nRisco: altera\n## Rollback\nx\n",
            "docs/architecture/adr/0001-x.md": "# 1\nStatus: Banana\nData: AAAA-MM-DD\nx\n",
            "docs/work/memory.md": "## Armadilhas vigentes\n" + "armadilha\n" * 31 + "## Diário\nx\n",
            "docs/work/tasks.md": "> Espelho de Task Master, gerado em 2020-01-01. Não editar aqui.\na\nb\n",
            "docs/modules/hotel/INDEX.md": "# Módulo hotel\n" + "linha\n" * 30,
            "CLAUDE.md": "Regras do projeto, sem importar o AGENTS.md.\n",
        })
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        esperados = {"IDX006", "IDX007", "IDX008", "CON004", "CON005", "NOM001", "NOM002",
                     "RBK002", "RBK003", "ADR003", "ADR004", "WRK002", "WRK003", "MOD003", "AGT003"}
        self.assertFalse(esperados - self.codigos(dados), sorted(esperados - self.codigos(dados)))
        cam = [a for a in dados["achados"] if a["codigo"] == "CON005"]
        self.assertEqual([a["problema"] for a in cam], ["Caminho citado não existe: src/billing/sumiu.ts"])
        rbk2 = sorted(a["arquivo"] for a in dados["achados"] if a["codigo"] == "RBK002")
        self.assertEqual(rbk2, ["docs/operations/runbooks/backup-restore.md",
                                "docs/operations/runbooks/release.md"])

    def test_onda2_sem_falso_positivo(self):
        arqs = conforme()
        arqs.update({
            "docs/INDEX.md": INDEX_OK + "| contrato | architecture/trd.md | pendente (T-3) |\n",
            "docs/architecture/overview.md": "## Onde roda\nVer `pkg/externo/x.go` (outro repo) e "
                                             "`docs/INDEX.md`.\n",
            "docs/architecture/adr/0001-a.md": "# 1\n## Status\nAceito\nData: 2026-01-02\n",
            "docs/architecture/adr/0002-b.md": "# 2\n- **Status:** substituído por 0003\nx\n",
            "docs/operations/runbooks/release.md": "> EXECUÇÃO HUMANA · Risco: altera\n"
                                                   "> Testado em: 2026-11-01\n## Passos\n1. x\n## Rollback\ny\n",
            "docs/work/tasks.md": f"> Espelho de Issues, gerado em {date.today().isoformat()}. Não editar.\na\n",
            "docs/modules/hotel/INDEX.md": "# Módulo hotel\nEscopo: reservas\nCódigo: src/hotel/**\n",
            "CLAUDE.md": "@AGENTS.md\n",
        })
        arqs["docs/INDEX.md"] = arqs["docs/INDEX.md"].replace("n/a: script local", "ok")
        escrever(self.raiz, arqs)
        codigo, dados = self.rodar()
        novos = {"IDX006", "IDX007", "IDX008", "CON004", "CON005", "NOM001", "NOM002", "RBK002",
                 "RBK003", "ADR003", "ADR004", "WRK002", "WRK003", "MOD003", "AGT003"}
        self.assertFalse(novos & self.codigos(dados), dados["achados"])
        self.assertEqual(codigo, 0, self.achados(dados, "erro"))

    def test_caminho_citado_sem_falso_positivo_de_campo(self):
        # casos reais vistos em projetos: tarefa futura, menção proposital, .env ignorado, incidentes
        arqs = conforme()
        arqs.update({
            "src/app.py": "x = 1\n",
            ".gitignore": "src/.env\n",
            "docs/work/tasks.md": "> Fonte: este arquivo.\nT-1 criar `src/novo.py`\nT-2 x\n",
            "docs/00-getting-started/setup.md": "Não recriar `src/legado.py`.\nCopie para `src/.env`.\n"
                                               "Rode `src/app.py`.\n",
            "docs/operations/runbooks/incidentes.md": "> Testado em: NÃO TESTADO\n## Como responder\n"
                                                      "x\n## Registro\ny\n",
        })
        escrever(self.raiz, arqs)
        (self.raiz / "src/.env").write_text("SEGREDO=1\n", encoding="utf-8")
        _, dados = self.rodar()
        self.assertFalse({"CON005", "RBK003"} & self.codigos(dados), dados["achados"])

    def test_link_em_estilo_referencia(self):
        arqs = conforme()
        arqs["docs/architecture/overview.md"] = ("## Onde roda\nVer [setup][s].\n\n"
                                                 "[s]: ../00-getting-started/nao-existe.md\n")
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertTrue(self.tem(dados, "links", "nao-existe.md"))

    # --- regras antigas que não tinham teste positivo -----------------------------------------

    def test_regras_antigas_cobertas(self):
        arqs = conforme()
        arqs.update({
            "docs/architecture/solto.md": LINHAS,                         # IDX004
            "docs/architecture/vazio.md": "# Título\nTODO\n",             # CON001
            "docs/work/tasks.md": "sem cabeçalho\na\nb\n",                # WRK001
        })
        arqs["docs/INDEX.md"] = INDEX_OK + "| solto | architecture/vazio.md | talvez |\n"  # IDX003
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertFalse({"IDX003", "IDX004", "CON001", "WRK001"} - self.codigos(dados), dados["achados"])

    def test_index_antigo_e_instrucao_do_agente(self):
        arqs = conforme()
        arqs["docs/INDEX.md"] = "# Docs\n| Pasta | Conteúdo |\n|---|---|\n| product/ | prd.md |\n"
        arqs["AGENTS.md"] = "Leia o README antes.\n"
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertTrue({"IDX005", "AGT002"} <= self.codigos(dados), dados["achados"])
        (self.raiz / "AGENTS.md").unlink()
        _, dados = self.rodar()
        self.assertIn("AGT001", self.codigos(dados))


    # --- 1.5.1: layout antigo inteiro vale como está ------------------------------------------

    def test_layout_antigo_inteiro_e_um_aviso_so(self):
        escrever(self.raiz, {
            "AGENTS.md": "Antes de codar, leia docs/01-onboarding.md\n",
            "README.md": "Veja docs/03-architecture.md e docs/11-trd.md\n",
            "docs/01-onboarding.md": LINHAS, "docs/05-setup.md": LINHAS,
            "docs/03-architecture.md": LINHAS, "docs/06-quality.md": LINHAS,
            "docs/08-memory.md": LINHAS, "docs/11-trd.md": LINHAS,
            "docs/deploy/coolify.md": LINHAS,
            "src/api/rota.ts": "import express from 'express'\n",
            "Dockerfile": "FROM node\n",
        })
        _, dados = self.rodar()
        cods = [a["codigo"] for a in dados["achados"]]
        self.assertEqual(cods.count("MIG003"), 1, dados["achados"])
        self.assertFalse({"MIG001", "MIG002"} & set(cods), dados["achados"])
        nuc = {a["arquivo"] for a in dados["achados"] if a["codigo"] == "NUC001"}
        # só falta o que não tem equivalente no layout antigo
        self.assertEqual(nuc, {"docs/INDEX.md", "docs/architecture/adr/0000-template.md"})
        self.assertFalse(self.tem(dados, "seção 3", "trd.md", sev="aviso"), dados["achados"])
        self.assertFalse(self.tem(dados, "seção 3", "release.md", sev="aviso"), dados["achados"])

    def test_migracao_pela_metade_continua_erro(self):
        arqs = conforme()
        arqs["docs/11-trd.md"] = LINHAS
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        cods = {a["codigo"] for a in dados["achados"]}
        self.assertIn("MIG001", cods)
        self.assertNotIn("MIG003", cods)

    # --- 1.6.0: catálogo de erros --------------------------------------------------------------

    CODIGO_COM_ERROS = {
        "src/auth/sessao.ts": "export function validar(t) {\n"
                              "  if (!t) throw new AppError('AUTH-001', 'Sessão expirada');\n}\n",
        "src/pedidos/fechar.ts": "if (bloqueado) throw new AppError('PED-010');\n"
                                 "throw new Error('falhou sem código');\n",
        "src/errors.ts": "export enum Erro {\n  USUARIO_BLOQUEADO = 1001,\n}\n"
                         "const MENSAGENS = {\n};\n",
        "src/hash.ts": "const h = digest('SHA-256'); if (!h) throw new Error('hash falhou');\n",
        "src/legado.py": "raise ValueError('sem código, mas justificado')\n",
        "tests/sessao.test.ts": "expect(() => x()).toThrow('AUTH-999');\n",
    }

    def test_codigo_de_erro_sem_catalogo(self):
        arqs = conforme()
        arqs.update(self.CODIGO_COM_ERROS)
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        err = [a for a in dados["achados"] if a["codigo"] == "ERR001"]
        self.assertEqual(len(err), 1, dados["achados"])
        self.assertIn("3 código(s) de erro", err[0]["problema"])  # AUTH-001, PED-010, USUARIO_BLOQUEADO
        self.assertNotIn("ERR006", {a["codigo"] for a in dados["achados"]})  # sem catálogo não cobra

    def test_catalogo_confere_codigo_local_e_significado(self):
        arqs = conforme()
        arqs.update(self.CODIGO_COM_ERROS)
        arqs["docs/INDEX.md"] = INDEX_OK + "| código de erro | operations/erros.md | ok |\n"
        arqs["docs/operations/erros.md"] = (
            "# Catálogo de erros\n\n"
            "| Código | O que significa | Onde ocorre | Causa provável | O que fazer |\n"
            "|---|---|---|---|---|\n"
            "| AUTH-001 | Sessão expirada | `src/auth/sessao.ts` (validar) | token velho | entrar |\n"
            "| PED-010 | Pedido bloqueado | `src/outro.ts` | x | y |\n"
            "| USUARIO_BLOQUEADO |  | `src/errors.ts` | x | y |\n"
            "| PAG-002 | Pagamento recusado | `src/pag.ts` | x | y |\n\n"
            "## Erros sem código\n| Onde | O que lança | Decisão |\n|---|---|---|\n"
            "| `src/legado.py` | ValueError | uso interno |\n")
        arqs["src/pedidos/novo.ts"] = "throw new AppError('PED-404');\n"
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        por = defaultdict(list)
        for a in dados["achados"]:
            if a["codigo"].startswith("ERR"):
                por[a["codigo"]].append(a)
        self.assertNotIn("ERR001", por)
        self.assertEqual([(a["arquivo"], a["linha"]) for a in por["ERR002"]], [("src/pedidos/novo.ts", 1)])
        self.assertEqual(len(por["ERR003"]), 1)
        self.assertIn("PAG-002", por["ERR003"][0]["problema"])
        self.assertEqual(len(por["ERR004"]), 1)
        self.assertIn("src/pedidos/fechar.ts:1", por["ERR004"][0]["problema"])
        self.assertEqual(len(por["ERR005"]), 1)
        self.assertIn("USUARIO_BLOQUEADO", por["ERR005"][0]["problema"])
        # erro sem código: fechar.ts e hash.ts sim; legado.py está justificado; teste não entra
        self.assertEqual(sorted(a["arquivo"] for a in por["ERR006"]), ["src/hash.ts", "src/pedidos/fechar.ts"])
        self.assertFalse(any("SHA-256" in a["problema"] or "AUTH-999" in a["problema"]
                             for a in dados["achados"]), dados["achados"])

    def test_catalogo_com_padrao_proprio(self):
        arqs = conforme()
        arqs["src/api.go"] = 'return fmt.Errorf("x"); err := NewErr("ERR123")\nlog("PED-010 error")\n'
        arqs["docs/INDEX.md"] = INDEX_OK + "| código de erro | operations/erros.md | ok |\n"
        arqs["docs/operations/erros.md"] = (
            "# Catálogo\nPadrão dos códigos: `ERR\\d{3}`\n\n"
            "| Código | O que significa | Onde ocorre |\n|---|---|---|\n"
            "| ERR123 | Falha na API | `src/api.go` |\n")
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        cods = {a["codigo"] for a in dados["achados"]}
        self.assertFalse({"ERR001", "ERR002", "ERR003", "ERR004", "ERR005"} & cods, dados["achados"])

    # --- 1.6.1: achados da revisão -------------------------------------------------------------

    def test_criar_index_nao_desfaz_layout_antigo(self):
        escrever(self.raiz, {
            "AGENTS.md": "Antes de codar, leia docs/INDEX.md\n",
            "docs/INDEX.md": "| Vou mexer em | Leia | Situação |\n|---|---|---|\n"
                             "| o que é | 01-onboarding.md | ok |\n",
            "docs/01-onboarding.md": LINHAS, "docs/05-setup.md": LINHAS,
            "docs/03-architecture.md": LINHAS, "docs/06-quality.md": LINHAS,
            "docs/08-memory.md": LINHAS, "src/a.ts": "export const a = 1\n",
        })
        _, dados = self.rodar()
        cods = [a["codigo"] for a in dados["achados"]]
        self.assertEqual(cods.count("MIG003"), 1, dados["achados"])
        self.assertFalse({"MIG001", "MIG002"} & set(cods), dados["achados"])

    def test_numero_fora_do_mapa_ou_em_plano_nao_e_layout_antigo(self):
        arqs = conforme()
        arqs["docs/work/12-reuniao.md"] = LINHAS
        arqs["docs/superpowers/plans/01-onboarding.md"] = LINHAS
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertFalse({"MIG001", "MIG003"} & {a["codigo"] for a in dados["achados"]}, dados["achados"])

    def test_doc_da_api_nao_vira_catalogo(self):
        arqs = conforme()
        arqs["docs/api/errors.md"] = "| Code | Meaning | Where |\n|---|---|---|\n| 404 | x | `src/a.ts` |\n"
        arqs["src/a.ts"] = "throw new AppError('AUTH-001')\n"
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        cods = {a["codigo"] for a in dados["achados"]}
        self.assertIn("ERR001", cods)
        self.assertFalse({"ERR002", "ERR003"} & cods, dados["achados"])

    def test_catalogo_sem_falso_positivo_nem_negativo(self):
        arqs = conforme()
        arqs.update({
            "src/auth/sessao.ts": "export function f() {\n  throw new AppError(\n    'AUTH-001',\n"
                                  "    'Sessão expirada')\n}\n",
            "src/cfg.py": "H = {'API_KEY_NAME': k.encode()}\nmodo = env('DB_FAILOVER_MODE')  # failover\n",
            "src/grpc_errors.ts": "enum S {\n  INVALID_ARGUMENT = 3,\n}\n",
            "src/db.js": "const ssl = x ? { rejectUnauthorized: false } : false;\n"
                         "const poolMax = envInt('DB_POOL_MAX', 20);\n",
            "src/firestore-errors.ts": "if (['UNAVAILABLE', 'ABORTED'].includes(code.toUpperCase())) {}\n",
            "src/ps.ts": "throw new AppError('PS-100')\n",
            "src/ferro.py": "BARRA_DE_FERRO = 1\n",
            "src/FooTest.java": 'throw new Exception("AUTH-777");\n',
            "src/legado.py": "raise ValueError('interno')\n",
            "src/outro.py": "raise ValueError('sem código')\n",
            "docs/INDEX.md": INDEX_OK + "| código de erro | operations/erros.md | ok |\n",
            "docs/operations/erros.md": (
                "# Catálogo\n\n| **Código** | O que significa | Onde ocorre |\n|---|---|---|\n"
                "| AUTH-001 | Sessão expirada | `./src/auth/sessao.ts:3` |\n"
                "| PS-100 | Pagamento | `src/` |\n\n"
                "```\n| Código | exemplo | `x.ts` |\n~~~\n```exemplo\n| FAKE-001 | x | `x.ts` |\n```\n\n"
                "| Código | O que significa | Onde ocorre |\n|---|---|---|\n"
                "| AUTH-001 | Repetido de propósito: a tabela depois da cerca é lida | `src/auth/` |\n\n"
                "### Erros sem código (uso interno)\n| Onde |\n|---|\n| `src/legado.py` |\n\n"
                "## Outra seção\nCita `src/outro.py` por outro motivo.\n"),
        })
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        err = [a for a in dados["achados"] if a["codigo"].startswith("ERR")]
        self.assertEqual([(a["codigo"], a["arquivo"]) for a in err],
                         [("ERR006", "src/outro.py")], err)

    def test_padrao_invalido_e_err005(self):  # código próprio só em versão maior (CONTRIBUTING)
        arqs = conforme()
        arqs["docs/INDEX.md"] = INDEX_OK + "| código de erro | operations/erros.md | ok |\n"
        arqs["docs/operations/erros.md"] = "# Catálogo\nPadrão dos códigos: `ERR(`\n"
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertIn("ERR005", {a["codigo"] for a in dados["achados"]})

    # --- 1.3.0: modelos prontos e seção 15 em arquivo próprio --------------------------------

    def test_templates_iguais_a_secao_7(self):
        r = subprocess.run([sys.executable, str(RAIZ_REPO / "tools" / "gerar_templates.py"), "--check"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_templates_copiados_nao_geram_erro(self):
        tpl = SCRIPT.parents[1] / "assets" / "templates"
        arqs = conforme()
        arqs["docs/architecture/adr/0000-template.md"] = (tpl / "adr-0000-template.md").read_text(encoding="utf-8")
        arqs["docs/operations/runbooks/_template.md"] = (tpl / "runbook-template.md").read_text(encoding="utf-8")
        escrever(self.raiz, arqs)
        codigo, dados = self.rodar()
        self.assertEqual(codigo, 0, self.achados(dados, "erro"))
        self.assertFalse({"CON001", "RBK002", "ADR004"} & self.codigos(dados), dados["achados"])

    def test_index_do_modelo_e_reconhecido(self):
        tpl = SCRIPT.parents[1] / "assets" / "templates"
        arqs = conforme()
        arqs["docs/INDEX.md"] = (tpl / "INDEX.md").read_text(encoding="utf-8")
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        # o modelo cita arquivos que este projeto não tem (IDX001 esperado), mas é bem formado
        self.assertFalse({"IDX003", "IDX005", "IDX006", "IDX007"} & self.codigos(dados), dados["achados"])

    def test_secao_15_aponta_para_arquivo_que_existe(self):
        ref = SCRIPT.parents[1] / "references"
        spec = (ref / "padrao-docs.md").read_text(encoding="utf-8")
        self.assertIn("## 15. ESTRUTURA DE PASTAS DO CÓDIGO POR TIPO", spec)
        self.assertIn("pastas-por-tipo.md", spec)
        pastas = (ref / "pastas-por-tipo.md").read_text(encoding="utf-8")
        self.assertIn("Infra como código e redes", pastas)
        self.assertEqual(pastas.count("```") % 2, 0)

    def test_roteiro_organizar_pastas_ligado(self):
        ref = SCRIPT.parents[1] / "references"
        roteiro = (ref / "organizar-pastas.md").read_text(encoding="utf-8")
        self.assertEqual(roteiro.count("```") % 2, 0)
        # a skill e a spec precisam apontar para o roteiro, senão ele nunca é lido
        self.assertIn("organizar-pastas.md", (ref / "padrao-docs.md").read_text(encoding="utf-8"))
        self.assertIn("organizar-pastas.md", (SCRIPT.parents[1] / "SKILL.md").read_text(encoding="utf-8"))


    # --- 1.4.0: grafo real do graphify, funções citadas, nós centrais, árvore suja ----------

    def copiar_grafo_real(self):
        """Projeto + graph.json gerados pelo graphify 0.9 de verdade (tests/fixtures/grafo-real*)."""
        origem = RAIZ_REPO / "tests" / "fixtures" / "grafo-real"
        for p in origem.rglob("*"):
            if p.is_file():
                destino = self.raiz / p.relative_to(origem)
                destino.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, destino)
        return RAIZ_REPO / "tests" / "fixtures" / "grafo-real.json"

    def rodar_com_grafo(self, grafo):
        r = subprocess.run([sys.executable, str(SCRIPT), str(self.raiz), "--format", "json",
                            "--graph", str(grafo)], capture_output=True, text=True, encoding="utf-8")
        return r.returncode, json.loads(r.stdout)

    def test_grafo_real_do_graphify_e_lido(self):
        grafo = self.copiar_grafo_real()
        codigo, dados = self.rodar_com_grafo(grafo)
        self.assertNotIn("GRF001", self.codigos(dados))  # formato reconhecido
        self.assertEqual(codigo, 0, self.achados(dados, "erro"))

    def test_funcao_citada_que_sumiu(self):
        grafo = self.copiar_grafo_real()
        ov = self.raiz / "docs/architecture/overview.md"
        ov.write_text(ov.read_text(encoding="utf-8") +
                      "Juros: `calcularJuros()`; emissão: `Fatura.total()`; multa: `calcularMulta()`.\n"
                      "Não recriar `gerarBoleto()`.\n", encoding="utf-8")
        _, dados = self.rodar_com_grafo(grafo)
        con6 = [a["problema"] for a in dados["achados"] if a["codigo"] == "CON006"]
        self.assertEqual(con6, ["Função citada não existe no código: calcularMulta()"])

    def test_funcao_de_biblioteca_usada_no_codigo_nao_e_acusada(self):
        arqs = conforme()
        arqs["src/tela.tsx"] = "import { useState } from 'react'\nexport function Tela() { useState(0) }\n"
        arqs["docs/00-getting-started/setup.md"] = "O estado usa `useState()`.\nlinha\n"
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertNotIn("CON006", self.codigos(dados))

    def test_no_central_sem_mencao(self):
        arqs = conforme()
        nos = [{"id": "hub", "label": "processarPagamento()", "file_type": "code",
                "source_file": "src/pagamento/nucleo.ts"}]
        nos += [{"id": f"f{i}", "label": f"f{i}()", "file_type": "code", "source_file": "src/x.ts"}
                for i in range(6)]
        links = [{"source": f"f{i}", "target": "hub", "relation": "calls"} for i in range(6)]
        arqs["graphify-out/graph.json"] = json.dumps({"nodes": nos, "links": links})
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertTrue(any(a["codigo"] == "COB002" and "processarPagamento" in a["problema"]
                            for a in dados["achados"]), dados["achados"])
        ov = self.raiz / "docs/architecture/overview.md"
        ov.write_text(ov.read_text(encoding="utf-8") + "Núcleo: processarPagamento.\n", encoding="utf-8")
        _, dados = self.rodar()
        self.assertNotIn("COB002", self.codigos(dados))

    def test_no_central_generico_ou_repetido_nao_conta(self):
        # caso real: init() em cada página do frontend, com 30+ conexões cada
        arqs = conforme()
        nos, links = [], []
        for p in range(3):
            nos.append({"id": f"init{p}", "label": "init()", "file_type": "code",
                        "source_file": f"web/pages/p{p}.js"})
            nos.append({"id": f"montar{p}", "label": "montarTela()", "file_type": "code",
                        "source_file": f"web/pages/p{p}.js"})
            for i in range(6):
                nos.append({"id": f"x{p}{i}", "label": f"x{p}{i}()", "file_type": "code",
                            "source_file": f"web/pages/p{p}.js"})
                links += [{"source": f"x{p}{i}", "target": f"init{p}"},
                          {"source": f"x{p}{i}", "target": f"montar{p}"}]
        arqs["graphify-out/graph.json"] = json.dumps({"nodes": nos, "links": links})
        escrever(self.raiz, arqs)
        _, dados = self.rodar()
        self.assertNotIn("COB002", self.codigos(dados), dados["achados"])

    def test_grafo_do_head_com_codigo_alterado(self):
        arqs = conforme()
        arqs["src/app.py"] = "x = 1\n"
        escrever(self.raiz, arqs)
        git(self.raiz, "add", "-A")
        git(self.raiz, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init")
        head = subprocess.run(["git", "-C", str(self.raiz), "rev-parse", "HEAD"], capture_output=True,
                              text=True).stdout.strip()
        grafo = self.tmp / "graph.json"
        grafo.write_text(json.dumps({"nodes": [], "links": [], "built_at_commit": head}), encoding="utf-8")
        _, dados = self.rodar_com_grafo(grafo)
        self.assertNotIn("GRF005", self.codigos(dados))
        (self.raiz / "src/app.py").write_text("x = 2\n", encoding="utf-8")
        _, dados = self.rodar_com_grafo(grafo)
        self.assertIn("GRF005", self.codigos(dados))


RAIZ_REPO = SCRIPT.parents[3]


if __name__ == "__main__":
    unittest.main()
