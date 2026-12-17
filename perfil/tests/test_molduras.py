import unittest
from pathlib import Path
from perfil.dados import Estacao
from perfil.molduras import moldura

PRINTS = Path(__file__).resolve().parents[1] / "prints"


def est(**kw):
    base = dict(nome="X", tipo="icone", o_que_e="a", resultado="b", tecnologia="c", icone="seta")
    base.update(kw)
    return Estacao(**base)


class TestMolduras(unittest.TestCase):
    def test_celular_embute_imagem(self):
        svg, largura = moldura(est(tipo="celular", print_arquivo="mapiii.jpg"), 10, 10, PRINTS)
        self.assertIn('href="data:image/jpeg;base64,', svg)
        self.assertEqual(largura, 82)

    def test_navegador_embute_imagem(self):
        svg, largura = moldura(est(tipo="navegador", print_arquivo="kanban.jpg"), 10, 10, PRINTS)
        self.assertIn('href="data:image/jpeg;base64,', svg)
        self.assertEqual(largura, 174)

    def test_terminal_usa_linhas_reais(self):
        linhas = ["$ make test", "68 testes, 0 falha(s)."]
        svg, largura = moldura(est(tipo="terminal", terminal_linhas=linhas), 0, 0, PRINTS)
        for l in linhas:
            self.assertIn(l, svg)
        self.assertIn("JetBrains Mono", svg)
        self.assertEqual(largura, 174)

    def test_escapa_caracteres(self):
        svg, _ = moldura(est(tipo="terminal", terminal_linhas=["a & <b>"]), 0, 0, PRINTS)
        self.assertIn("a &amp; &lt;b&gt;", svg)

    def test_icone_sem_imagem(self):
        svg, largura = moldura(est(tipo="icone", icone="fiap"), 0, 0, PRINTS)
        self.assertNotIn("<image", svg)
        self.assertEqual(largura, 90)

    def test_clip_ids_unicos(self):
        a, _ = moldura(est(nome="A", tipo="celular", print_arquivo="mapiii.jpg"), 0, 0, PRINTS)
        b, _ = moldura(est(nome="B b", tipo="celular", print_arquivo="levelup.jpg"), 0, 0, PRINTS)
        import re
        ida = re.search(r'clipPath id="([^"]+)"', a).group(1)
        idb = re.search(r'clipPath id="([^"]+)"', b).group(1)
        self.assertNotEqual(ida, idb)
        self.assertNotIn(" ", idb)


if __name__ == "__main__":
    unittest.main()
