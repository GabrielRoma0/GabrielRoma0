import re, unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from perfil.dados import carregar_dados
from perfil.blocos import botao_svg, sobre_svg, topo_svg

DADOS = Path(__file__).resolve().parents[1] / "dados.json"
NS = {"s": "http://www.w3.org/2000/svg"}
SOBRE = ("Estagiário em IA aplicada e automação. Quando não sei fazer algo, vou atrás: "
         "pesquiso, estudo e testo até funcionar. Gosto de IA em que dá pra confiar, "
         "com fonte, com teste e no ar.")


def perfil():
    return carregar_dados(DADOS)


def sem_xmlns(svg):
    return re.sub(r'xmlns(:\w+)?="[^"]*"', "", svg)


class TestTopo(unittest.TestCase):
    def test_topo_tem_nome_e_status(self):
        svg = topo_svg(perfil(), 940)
        for t in ("Gabriel Romão", "Todos os sistemas no ar", "IA aplicada e automação · FIAP · São Paulo"):
            self.assertIn(t, svg)
        self.assertIn("@keyframes", svg)

    def test_topo_playfair_so_no_nome(self):
        svg = topo_svg(perfil(), 940)
        self.assertEqual(svg.count("font-family:'Playfair'"), 1)
        raiz = ET.fromstring(svg)
        com_playfair = [t for t in raiz.iter("{http://www.w3.org/2000/svg}text") if "Playfair" in (t.get("font-family") or "")]
        self.assertEqual([t.text for t in com_playfair], ["Gabriel Romão"])


class TestSobre(unittest.TestCase):
    def _linhas(self, largura):
        raiz = ET.fromstring(sobre_svg(perfil(), largura))
        return raiz, raiz.findall(".//s:text[@class='sobre']", NS)

    def test_sobre_texto_exato(self):
        for largura in (940, 420):
            _, linhas = self._linhas(largura)
            self.assertEqual(" ".join(t.text for t in linhas), SOBRE)

    def test_ferramentas_todas(self):
        raiz = ET.fromstring(sobre_svg(perfil(), 940))
        etiquetas = [t.text for t in raiz.findall(".//s:text[@class='ferramenta']", NS)]
        self.assertEqual(etiquetas, perfil().ferramentas)

    def test_sobre_empilha_no_celular(self):
        raiz, linhas = self._linhas(420)
        titulo = raiz.find(".//s:text[@class='titulo-ferramentas']", NS)
        self.assertGreater(float(titulo.get("y")), float(linhas[-1].get("y")))

    def test_etiquetas_dentro_da_largura(self):
        for largura in (940, 420):
            raiz = ET.fromstring(sobre_svg(perfil(), largura))
            for r in raiz.findall(".//s:rect[@class='etiqueta']", NS):
                self.assertLessEqual(float(r.get("x")) + float(r.get("width")), largura - 20)


class TestBotao(unittest.TestCase):
    def test_botao_primario_ambar(self):
        self.assertIn('fill="#e8a33d"', botao_svg("LinkedIn ↗", True))
        sec = botao_svg("Portfólio ↗", False)
        self.assertIn("stroke=", sec)

    def test_botao_secundario_legivel_no_tema_claro(self):
        # o texto é claro, então o botão precisa do próprio fundo escuro (o GitHub claro é branco)
        sec = botao_svg("Portfólio ↗", False)
        self.assertNotIn('fill="none"', sec)
        self.assertIn('fill="#0e0e0e"', sec)

    def test_blocos_sem_url_externa(self):
        for svg in (topo_svg(perfil(), 940), sobre_svg(perfil(), 420), botao_svg("Demo do Mapiii ↗", False)):
            self.assertNotRegex(sem_xmlns(svg), r"https?://")
            ET.fromstring(svg)


if __name__ == "__main__":
    unittest.main()
