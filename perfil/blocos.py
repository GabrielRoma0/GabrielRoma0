"""Topo (nome e status), Sobre com Ferramentas e botões."""
from __future__ import annotations

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

from perfil import estilo as E
from perfil.dados import Perfil
from perfil.fontes import css_fonte_embutida

FONTES = Path(__file__).resolve().parent / "fontes"
CELULAR = 700  # abaixo disso, versão de celular


def _svg(largura: int, altura: int, rotulo: str, estilo: str, corpo: str, fundo: bool = True) -> str:
    base = f'<rect width="{largura}" height="{altura}" rx="14" fill="{E.FUNDO}"/>' if fundo else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
            f'viewBox="0 0 {largura} {altura}" role="img" aria-label="{escape(rotulo, {chr(34): "&quot;"})}" '
            f'font-family="Inter, sans-serif"><title>{escape(rotulo)}</title><style>{estilo}</style>'
            f'{base}{corpo}</svg>')


def _inter(texto: str, pesos=(400, 600, 800)) -> str:
    return "".join(css_fonte_embutida("Inter", FONTES / "Inter.ttf", texto, p) for p in pesos)


def topo_svg(perfil: Perfil, largura: int) -> str:
    celular = largura < CELULAR
    tam = 46 if celular else 68
    x = 24 if celular else 40
    y_nome = 74 if celular else 100
    y_traco = y_nome + 18
    y_status = y_traco + 32
    if celular:
        status = (f'<text x="{x + 16}" y="{y_status}" font-size="13" font-weight="600" fill="{E.TEXTO}">'
                  f'{escape(perfil.status)}</text>'
                  f'<text x="{x}" y="{y_status + 22}" font-size="12.5" fill="{E.SECUNDARIO}">{escape(perfil.local)}</text>')
        altura = y_status + 44
    else:
        status = (f'<text x="{x + 16}" y="{y_status}" font-size="14" fill="{E.SECUNDARIO}">'
                  f'<tspan font-weight="600" fill="{E.TEXTO}">{escape(perfil.status)}</tspan>'
                  f'  ·  {escape(perfil.local)}</text>')
        altura = y_status + 34
    estilo = (css_fonte_embutida("Playfair", FONTES / "PlayfairDisplay.ttf", perfil.nome, 900)
              + _inter(perfil.status + perfil.local + " ·", (400, 600))
              + "@keyframes pisca{0%,100%{opacity:1}50%{opacity:.25}}"
              ".ponto{animation:pisca 2s ease-in-out infinite}"
              "@media (prefers-reduced-motion: reduce){.ponto{animation:none}}")
    corpo = (f'<text x="{x}" y="{y_nome}" font-family="Playfair, serif" font-weight="900" font-size="{tam}" '
             f'fill="{E.TEXTO}">{escape(perfil.nome)}</text>'
             f'<rect x="{x}" y="{y_traco}" width="56" height="4" rx="2" fill="{E.DESTAQUE}"/>'
             f'<circle class="ponto" cx="{x + 5}" cy="{y_status - 4.5}" r="5" fill="{E.DESTAQUE}"/>{status}')
    return _svg(largura, altura, f"{perfil.nome}. {perfil.status}. {perfil.local}", estilo, corpo)


def _largura_etiqueta(texto: str) -> float:
    return round(len(texto) * 6.9 + 26, 1)


def sobre_svg(perfil: Perfil, largura: int) -> str:
    celular = largura < CELULAR
    m = 24 if celular else 40
    if celular:
        col_sobre, col_ferr, x_ferr = largura - 2 * m, largura - 2 * m, m
    else:
        col_sobre = int((largura - 2 * m) * 0.52)
        x_ferr = m + col_sobre + 48
        col_ferr = largura - m - x_ferr
    titulo = f'font-size="11" font-weight="800" letter-spacing="2.2" fill="{E.DESTAQUE}"'
    partes = [f'<text x="{m}" y="44" {titulo}>SOBRE</text>']
    y = 74
    for linha in textwrap.wrap(perfil.sobre, int(col_sobre / 7.6)):
        partes.append(f'<text class="sobre" x="{m}" y="{y}" font-size="14.5" fill="{E.TEXTO}">{escape(linha)}</text>')
        y += 24
    fim_sobre = y

    y_titulo = fim_sobre + 26 if celular else 44
    partes.append(f'<text class="titulo-ferramentas" x="{x_ferr}" y="{y_titulo}" {titulo}>FERRAMENTAS</text>')
    cx, cy = x_ferr, y_titulo + 16
    for f in perfil.ferramentas:
        w = _largura_etiqueta(f)
        if cx + w > x_ferr + col_ferr:
            cx, cy = x_ferr, cy + 38
        partes.append(f'<rect class="etiqueta" x="{cx}" y="{cy}" width="{w}" height="28" rx="14" '
                      f'fill="none" stroke="{E.BORDA}" stroke-width="1.5"/>'
                      f'<text class="ferramenta" x="{cx + w / 2:.1f}" y="{cy + 18.5}" text-anchor="middle" '
                      f'font-size="12" font-weight="600" fill="{E.TEXTO}">{escape(f)}</text>')
        cx += w + 8
    altura = int(max(fim_sobre, cy + 28) + 30)
    textos = perfil.sobre + "".join(perfil.ferramentas) + "SOBRE FERRAMENTAS"
    return _svg(largura, altura, f"Sobre: {perfil.sobre} Ferramentas: {', '.join(perfil.ferramentas)}.",
                _inter(textos), "".join(partes))


def botao_svg(texto: str, primario: bool) -> str:
    w = round(len(texto) * 7.2 + 32)
    h = 38
    if primario:
        fundo = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{h / 2 - 1}" fill="{E.DESTAQUE}"/>'
        cor = E.FUNDO
    else:
        fundo = (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{h / 2 - 1}" fill="{E.FUNDO}" '
                 f'stroke="{E.BORDA}" stroke-width="1.5"/>')
        cor = E.TEXTO
    corpo = (f'{fundo}<text x="{w / 2}" y="{h / 2 + 4.5}" text-anchor="middle" font-size="12.5" '
             f'font-weight="600" fill="{cor}">{escape(texto)}</text>')
    return _svg(w, h, texto.replace("↗", "").strip(), _inter(texto, (600,)), corpo, fundo=False)
