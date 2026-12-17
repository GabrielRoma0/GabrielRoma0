"""Molduras da telinha: celular, navegador, terminal e ícone."""
from __future__ import annotations

import base64
import re
from pathlib import Path
from xml.sax.saxutils import escape

from perfil import estilo as E
from perfil.dados import Estacao

ICONES = {
    # capelo de formatura
    "fiap": '<path d="M-22 -6 L0 -16 L22 -6 L0 4 Z" fill="{c}"/>'
            '<path d="M-13 0 V10 C-13 16 13 16 13 10 V0 L0 6 Z" fill="{c}"/>'
            '<path d="M19 -5 V8" stroke="{c}" stroke-width="2.5" stroke-linecap="round"/>',
    # engrenagem
    "engrenagem": '<g fill="{c}">' + "".join(
        f'<rect x="-4" y="-19" width="8" height="9" rx="2" transform="rotate({a})"/>' for a in range(0, 360, 45)
    ) + '</g><circle r="13" fill="{c}"/><circle r="5.5" fill="#1d1b18"/>',
    # seta
    "seta": '<path d="M-16 0 H14 M4 -10 L15 0 L4 10" stroke="{c}" stroke-width="4.5" fill="none" '
            'stroke-linecap="round" stroke-linejoin="round"/>',
}


def _id(nome: str) -> str:
    return "c-" + re.sub(r"[^a-z0-9]+", "-", nome.lower()).strip("-")


def _imagem(pasta: Path, arquivo: str) -> str:
    return "data:image/jpeg;base64," + base64.b64encode((pasta / arquivo).read_bytes()).decode("ascii")


def _barra(x: float, y: float) -> str:
    return "".join(f'<circle cx="{x + 9 + 8 * i}" cy="{y + 8}" r="2.5" fill="#555"/>' for i in range(3))


def moldura(estacao: Estacao, x: float, y: float, pasta_prints: Path) -> tuple[str, float]:
    t = estacao.tipo
    if t == "celular":
        cid = _id(estacao.nome)
        return (f'<rect x="{x}" y="{y}" width="78" height="146" rx="12" fill="#000" stroke="#3a3a3a" stroke-width="2"/>'
                f'<clipPath id="{cid}"><rect x="{x + 4}" y="{y + 4}" width="70" height="138" rx="9"/></clipPath>'
                f'<image href="{_imagem(pasta_prints, estacao.print_arquivo)}" x="{x + 4}" y="{y + 4}" width="70" '
                f'height="138" preserveAspectRatio="xMidYMin slice" clip-path="url(#{cid})"/>'), 82
    if t == "navegador":
        y0 = y + 17
        return (f'<rect x="{x}" y="{y0}" width="170" height="112" rx="7" fill="#000" stroke="#3a3a3a" stroke-width="1.5"/>'
                f'{_barra(x, y0)}<image href="{_imagem(pasta_prints, estacao.print_arquivo)}" x="{x + 3}" y="{y0 + 15}" '
                f'width="164" height="94" preserveAspectRatio="xMidYMid slice"/>'), 174
    if t == "terminal":
        y0 = y + 17
        linhas = "".join(
            f'<text x="{x + 8}" y="{y0 + 32 + i * 17}" font-family="JetBrains Mono" font-size="7.6" '
            f'fill="{E.DESTAQUE if i == 0 else "#cfcac0"}" xml:space="preserve">{escape(l)}</text>'
            for i, l in enumerate(estacao.terminal_linhas))
        return (f'<rect x="{x}" y="{y0}" width="170" height="112" rx="7" fill="#050505" stroke="#3a3a3a" stroke-width="1.5"/>'
                f'{_barra(x, y0)}<clipPath id="{_id(estacao.nome)}"><rect x="{x}" y="{y0}" width="170" height="112" rx="7"/></clipPath>'
                f'<g clip-path="url(#{_id(estacao.nome)})">{linhas}</g>'), 174
    icone = ICONES[estacao.icone].format(c=E.DESTAQUE)
    return (f'<rect x="{x}" y="{y + 30}" width="86" height="86" rx="16" fill="#1d1b18" stroke="{E.BORDA}"/>'
            f'<g transform="translate({x + 43} {y + 73})">{icone}</g>'), 90
