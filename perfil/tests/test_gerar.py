import hashlib, re, shutil, tempfile, unittest
from pathlib import Path
from perfil.dados import carregar_dados
from perfil.gerar import ASSETS, gerar
from perfil.readme import readme_md

DADOS = Path(__file__).resolve().parents[1] / "dados.json"


def perfil():
    return carregar_dados(DADOS)


class TestReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md = readme_md(perfil())

    def test_readme_ordem_dos_blocos(self):
        marcas = ["assets/topo.svg", "assets/metro.svg", 'class="estacoes"', "assets/sobre.svg", "assets/botao-linkedin.svg"]
        posicoes = [self.md.index(m) for m in marcas]
        self.assertEqual(posicoes, sorted(posicoes))

    def test_readme_picture_celular(self):
        for bloco in ("topo", "metro", "sobre"):
            self.assertIn(f'<source media="(max-width: 700px)" srcset="assets/{bloco}-celular.svg">', self.md)

    def test_readme_links_estacoes(self):
        for e in perfil().estacoes:
            if e.link and "github.com" in e.link:
                self.assertIn(f'<a href="{e.link}">', self.md)

    def test_readme_alt_descritivo(self):
        alt = re.search(r'<img src="assets/metro.svg"[^>]*alt="([^"]+)"', self.md).group(1)
        for e in perfil().estacoes:
            self.assertIn(e.nome, alt)

    def test_readme_sem_servico_terceiro(self):
        for s in ("capsule-render", "readme-typing-svg", "shields.io", "skillicons", "github-readme-stats"):
            self.assertNotIn(s, self.md)

    def test_readme_sem_email(self):
        self.assertNotRegex(self.md, r"mailto:|[\w.+-]+@[\w-]+\.\w+")


class TestGerar(unittest.TestCase):
    def test_gerar_idempotente_e_limpa_antigos(self):
        def rodar(destino):
            gerar(DADOS, destino)
            return {p.relative_to(destino).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sorted(destino.rglob("*")) if p.is_file()}
        d = Path(tempfile.mkdtemp())
        (d / "assets").mkdir()
        (d / "assets" / "papeis.svg").write_text("<svg/>")
        (d / "assets" / "foto.png").write_bytes(b"x")
        a = rodar(d)
        b = rodar(d)
        self.assertEqual(a, b)
        svgs = sorted(k for k in a if k.endswith(".svg"))
        self.assertEqual(svgs, sorted(f"assets/{n}" for n in ASSETS))
        self.assertIn("assets/foto.png", a)
        self.assertIn("README.md", a)
        for n in ASSETS:
            self.assertLess((d / "assets" / n).stat().st_size, 500_000, n)
        shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
