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
        "docs/architecture/overview.md": LINHAS,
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
        return any(a["regra"] == regra and trecho in (a["arquivo"] + " " + a["problema"])
                   for a in self.achados(dados, sev))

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


if __name__ == "__main__":
    unittest.main()
