import json, re, tempfile, unittest
from pathlib import Path
from perfil.dados import carregar_dados

DADOS = Path(__file__).resolve().parents[1] / "dados.json"
ORDEM = ["FIAP", "LevelUp", "Validador CNPJ", "GS2-DSA", "ConnectSat",
         "ChargeGrid", "Mapiii", "Kanban", "Estágio", "Sua equipe"]
SOBRE = ("Estagiário em IA aplicada e automação. Quando não sei fazer algo, vou atrás: "
         "pesquiso, estudo e testo até funcionar. Gosto de IA em que dá pra confiar, "
         "com fonte, com teste e no ar.")
FERRAMENTAS = ["Python", "TypeScript", "React", "LLMs e RAG", "Claude", "ChatGPT",
               "Hugging Face", "Ollama", "Workfront", "Fusion", "Supabase", "Git"]


def _com(alterar):
    bruto = json.loads(DADOS.read_text(encoding="utf-8"))
    alterar(bruto)
    tmp = Path(tempfile.mkdtemp()) / "dados.json"
    tmp.write_text(json.dumps(bruto, ensure_ascii=False), encoding="utf-8")
    return tmp


class TestDados(unittest.TestCase):
    def test_carrega_10_estacoes_na_ordem(self):
        self.assertEqual([e.nome for e in carregar_dados(DADOS).estacoes], ORDEM)

    def test_sobre_e_ferramentas_exatos(self):
        p = carregar_dados(DADOS)
        self.assertEqual(p.sobre, SOBRE)
        self.assertEqual(p.ferramentas, FERRAMENTAS)

    def test_sem_email(self):
        self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.\w+", DADOS.read_text(encoding="utf-8")))

    def test_tipo_invalido_falha(self):
        caminho = _com(lambda b: b["estacoes"][1].update(tipo="tv"))
        with self.assertRaisesRegex(ValueError, "tipo"):
            carregar_dados(caminho)

    def test_print_obrigatorio_para_celular_e_navegador(self):
        caminho = _com(lambda b: b["estacoes"][1].update(print_arquivo=None))
        with self.assertRaises(ValueError):
            carregar_dados(caminho)

    def test_terminal_exige_linhas(self):
        caminho = _com(lambda b: b["estacoes"][2].update(terminal_linhas=None))
        with self.assertRaises(ValueError):
            carregar_dados(caminho)

    def test_mais_de_12_estacoes_falha(self):
        caminho = _com(lambda b: b["estacoes"].extend([b["estacoes"][1]] * 3))
        with self.assertRaisesRegex(ValueError, "12"):
            carregar_dados(caminho)


if __name__ == "__main__":
    unittest.main()


class TestLinhasTerminal(unittest.TestCase):
    def test_linha_de_terminal_longa_falha(self):
        caminho = _com(lambda b: b["estacoes"][2]["terminal_linhas"].append("x" * 37))
        with self.assertRaisesRegex(ValueError, "36"):
            carregar_dados(caminho)
