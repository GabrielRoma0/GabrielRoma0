import dataclasses, re, unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from perfil.dados import carregar_dados
from perfil.metro import metro_svg, tempos

DADOS = Path(__file__).resolve().parents[1] / "dados.json"
NS = {"s": "http://www.w3.org/2000/svg"}


def perfil_real():
    return carregar_dados(DADOS)


def _sem_xmlns(svg):
    return re.sub(r'xmlns(:\w+)?="[^"]*"', "", svg)


class TestTempos(unittest.TestCase):
    def test_tempos_10_estacoes(self):
        t = tempos(10)
        self.assertAlmostEqual(t["slot"], 5.4)
        self.assertAlmostEqual(t["ciclo"], 54.0)
        self.assertAlmostEqual(t["inicio_parada"], 0.9)


class TestMetroHorizontal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.svg = metro_svg(perfil_real(), "horizontal")
        cls.raiz = ET.fromstring(cls.svg)

    def test_svg_valido(self):
        self.assertTrue(self.raiz.get("viewBox").startswith("0 0 940"))

    def test_nomes_embaixo_mesmo_estilo(self):
        nomes = self.raiz.findall(".//s:text[@class='nome-estacao']", NS)
        self.assertEqual(len(nomes), 10)
        self.assertEqual({(n.get("font-size"), n.get("font-weight")) for n in nomes}.__len__(), 1)

    def test_telinha_dentro_do_svg(self):
        cartoes = self.raiz.findall(".//s:rect[@class='cartao']", NS)
        self.assertEqual(len(cartoes), 10)
        for c in (cartoes[0], cartoes[-1]):
            x, w = float(c.get("x")), float(c.get("width"))
            self.assertGreaterEqual(x, 4)
            self.assertLessEqual(x + w, 940 - 4)

    def test_sem_url_externa(self):
        self.assertNotRegex(_sem_xmlns(self.svg), r"https?://")

    def test_reduced_motion(self):
        self.assertIn("@media (prefers-reduced-motion: reduce)", self.svg)

    def test_reduced_motion_mantem_o_trem_andando(self):
        # com "Reduzir movimento" ligado o trem continua andando; só saem pulso e subida da telinha
        bloco = self.svg.split("@media (prefers-reduced-motion: reduce)")[1]
        self.assertNotIn("*{animation:none", bloco)
        self.assertNotIn(".trem{transform", bloco)
        self.assertIn(".anel{animation:none", bloco)
        self.assertIn("@keyframes tl-suave", bloco)

    def test_tamanho(self):
        self.assertLess(len(self.svg.encode("utf-8")), 500_000)

    def test_sem_foreign_object(self):
        self.assertNotIn("foreignObject", self.svg)


class TestTextoLongo(unittest.TestCase):
    def test_texto_longo_quebra_em_2_linhas(self):
        p = perfil_real()
        longa = dataclasses.replace(p.estacoes[1], o_que_e="palavra " * 25)
        p = dataclasses.replace(p, estacoes=[p.estacoes[0], longa] + p.estacoes[2:])
        raiz = ET.fromstring(metro_svg(p, "horizontal"))
        grupo = raiz.find(".//s:g[@id='telinha-1']", NS)
        linhas = grupo.findall(".//s:text[@class='o-que-e']", NS)
        self.assertLessEqual(len(linhas), 3)
        self.assertTrue(linhas[-1].text.endswith("…"))

    def test_textos_reais_sem_corte(self):
        raiz = ET.fromstring(metro_svg(perfil_real(), "horizontal"))
        for t in raiz.findall(".//s:text[@class='o-que-e']", NS):
            self.assertFalse(t.text.endswith("…"), t.text)

    def test_caracteres_especiais(self):
        p = perfil_real()
        esp = dataclasses.replace(p.estacoes[1], nome="P&D <x>", resultado='a "b" & c')
        p = dataclasses.replace(p, estacoes=[p.estacoes[0], esp] + p.estacoes[2:])
        ET.fromstring(metro_svg(p, "horizontal"))


if __name__ == "__main__":
    unittest.main()


class TestMetroVertical(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.svg = metro_svg(perfil_real(), "vertical")
        cls.raiz = ET.fromstring(cls.svg)

    def test_viewbox_estreito(self):
        self.assertTrue(self.raiz.get("viewBox").startswith("0 0 420"))

    def test_10_estacoes_e_telinhas(self):
        self.assertEqual(len(self.raiz.findall(".//s:text[@class='nome-estacao']", NS)), 10)
        cartoes = self.raiz.findall(".//s:rect[@class='cartao']", NS)
        self.assertEqual(len(cartoes), 10)
        for c in cartoes:
            self.assertLessEqual(float(c.get("x")) + float(c.get("width")), 420 - 4)

    def test_trem_desce(self):
        self.assertIn("translate(0.0px,", self.svg)
        self.assertIn("scaleY", self.svg)

    def test_sem_url_externa_e_tamanho(self):
        self.assertNotRegex(_sem_xmlns(self.svg), r"https?://")
        self.assertLess(len(self.svg.encode("utf-8")), 500_000)
        self.assertIn("@media (prefers-reduced-motion: reduce)", self.svg)

    def test_textos_reais_sem_corte(self):
        for t in self.raiz.findall(".//s:text[@class='o-que-e']", NS):
            self.assertFalse(t.text.endswith("…"), t.text)
