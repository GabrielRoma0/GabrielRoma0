"""Gera assets/*.svg e README.md a partir de perfil/dados.json.

Uso, na raiz do repositório:
    python -m perfil.gerar
"""
from __future__ import annotations

import sys
from pathlib import Path

from perfil.blocos import botao_svg, sobre_svg, topo_svg
from perfil.dados import carregar_dados
from perfil.metro import metro_svg
from perfil.readme import BOTOES, readme_md

RAIZ = Path(__file__).resolve().parents[1]
ASSETS = ["topo.svg", "topo-celular.svg", "metro.svg", "metro-celular.svg",
          "sobre.svg", "sobre-celular.svg"] + [b[0] for b in BOTOES]


def gerar(dados: Path, destino: Path) -> list[Path]:
    perfil = carregar_dados(dados)
    pasta = destino / "assets"
    pasta.mkdir(parents=True, exist_ok=True)
    conteudo = {
        "topo.svg": topo_svg(perfil, 940), "topo-celular.svg": topo_svg(perfil, 420),
        "metro.svg": metro_svg(perfil, "horizontal"), "metro-celular.svg": metro_svg(perfil, "vertical"),
        "sobre.svg": sobre_svg(perfil, 940), "sobre-celular.svg": sobre_svg(perfil, 420),
    }
    for arquivo, _, texto, primario in BOTOES:
        conteudo[arquivo] = botao_svg(texto, primario)
    escritos = []
    for nome in ASSETS:
        caminho = pasta / nome
        caminho.write_text(conteudo[nome], encoding="utf-8")
        escritos.append(caminho)
    for antigo in pasta.glob("*.svg"):
        if antigo.name not in ASSETS:
            antigo.unlink()
    readme = destino / "README.md"
    readme.write_text(readme_md(perfil), encoding="utf-8")
    return escritos + [readme]


if __name__ == "__main__":
    for p in gerar(RAIZ / "perfil" / "dados.json", RAIZ):
        print(f"{p.stat().st_size:>8}  {p.relative_to(RAIZ)}")
    sys.exit(0)
