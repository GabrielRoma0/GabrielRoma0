import base64, io, re, unittest
from pathlib import Path
from fontTools.ttLib import TTFont
from perfil.fontes import css_fonte_embutida

FONTES = Path(__file__).resolve().parents[1] / "fontes"


def _fonte(css):
    b64 = re.search(r"base64,([A-Za-z0-9+/=]+)", css).group(1)
    return base64.b64decode(b64)


class TestFontes(unittest.TestCase):
    def test_subset_contem_glifos_usados(self):
        css = css_fonte_embutida("Inter", FONTES / "Inter.ttf", "São Romão · R", 600)
        cmap = TTFont(io.BytesIO(_fonte(css))).getBestCmap()
        for ch in "ãR·":
            self.assertIn(ord(ch), cmap, ch)

    def test_subset_pequeno(self):
        css = css_fonte_embutida("Playfair", FONTES / "PlayfairDisplay.ttf", "Gabriel Romão", 900)
        self.assertLess(len(_fonte(css)), 30_000)

    def test_peso_fixado_sem_eixo_variavel(self):
        css = css_fonte_embutida("Playfair", FONTES / "PlayfairDisplay.ttf", "Gabriel", 900)
        self.assertNotIn("fvar", TTFont(io.BytesIO(_fonte(css))))

    def test_formato_css(self):
        css = css_fonte_embutida("Inter", FONTES / "Inter.ttf", "abc", 400)
        self.assertTrue(css.startswith("@font-face{"))
        self.assertIn("data:font/woff2;base64,", css)
        self.assertIn("font-weight:400", css)


if __name__ == "__main__":
    unittest.main()


class TestDeterminismo(unittest.TestCase):
    def test_subset_nao_grava_hora_atual(self):
        # sem isso, cada geração muda todos os SVGs e suja o histórico
        css = css_fonte_embutida("Inter", FONTES / "Inter.ttf", "xyz determinismo", 400)
        gerado = TTFont(io.BytesIO(_fonte(css)))["head"].modified
        original = TTFont(FONTES / "Inter.ttf")["head"].modified
        self.assertEqual(gerado, original)
