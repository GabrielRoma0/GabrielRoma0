"""Monta o README.md a partir dos dados."""
from __future__ import annotations

from html import escape

from perfil.dados import Perfil

BOTOES = [  # (arquivo, chave em links, texto, primário)
    ("botao-linkedin.svg", "linkedin", "LinkedIn ↗", True),
    ("botao-demo.svg", "demo", "Demo do Mapiii ↗", False),
    ("botao-video.svg", "video", "Vídeo do Mapiii ↗", False),
    ("botao-portfolio.svg", "portfolio", "Portfólio ↗", False),
]


def _bloco(nome: str, alt: str) -> str:
    return (f'<picture>\n  <source media="(max-width: 700px)" srcset="assets/{nome}-celular.svg">\n'
            f'  <img src="assets/{nome}.svg" width="100%" alt="{escape(alt)}">\n</picture>')


def readme_md(perfil: Perfil) -> str:
    est = perfil.estacoes
    alt_metro = ("Linha do metrô com as estações " + ", ".join(e.nome for e in est)
                 + ". Um trem passa por cada uma e mostra o projeto.")
    projetos = [e for e in est if e.link and "github.com" in e.link]
    links = " · ".join(f'<a href="{e.link}">{escape(e.nome)}</a>' for e in projetos)
    botoes = "\n".join(
        f'<a href="{perfil.links[chave]}"><img src="assets/{arquivo}" height="38" alt="{escape(texto.rstrip(" ↗"))}"></a>'
        for arquivo, chave, texto, _ in BOTOES)
    return "\n".join([
        "<!-- Gerado por `python -m perfil.gerar` a partir de perfil/dados.json. Edite os dados, não este arquivo. -->",
        '<div align="center">',
        "",
        _bloco("topo", f"{perfil.nome}. {perfil.status}. {perfil.local}"),
        "",
        _bloco("metro", alt_metro),
        "",
        f'<p class="estacoes"><sub>{links}</sub></p>',
        "",
        _bloco("sobre", f"Sobre: {perfil.sobre} Ferramentas: {', '.join(perfil.ferramentas)}."),
        "",
        botoes,
        "",
        "</div>",
        "",
    ])
