"""Fontes embutidas no SVG: peso fixado, subset dos caracteres usados, woff2 em base64."""
from __future__ import annotations

import base64
import io
from functools import lru_cache
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer


@lru_cache(maxsize=None)
def _woff2(arquivo: Path, texto: str, peso: int) -> bytes:
    fonte = TTFont(arquivo, recalcTimestamp=False)
    if "fvar" in fonte:
        eixos = {a.axisTag: a for a in fonte["fvar"].axes}
        fixos = {"wght": peso}
        if "opsz" in eixos:
            fixos["opsz"] = eixos["opsz"].defaultValue
        fonte = instancer.instantiateVariableFont(fonte, fixos)
    opcoes = subset.Options()
    opcoes.flavor = "woff2"
    opcoes.layout_features = ["kern", "liga"]
    sub = subset.Subsetter(opcoes)
    sub.populate(text="".join(sorted(set(texto + " "))))
    sub.subset(fonte)
    saida = io.BytesIO()
    fonte.recalcTimestamp = False  # mesma entrada, mesmos bytes: regenerar não suja o git
    fonte.flavor = "woff2"
    fonte.save(saida)
    return saida.getvalue()


def css_fonte_embutida(familia: str, arquivo: Path, texto: str, peso: int = 400) -> str:
    dados = base64.b64encode(_woff2(Path(arquivo), texto, peso)).decode("ascii")
    return (f"@font-face{{font-family:'{familia}';font-weight:{peso};"
            f"src:url(data:font/woff2;base64,{dados}) format('woff2')}}")
