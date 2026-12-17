"""Carrega e valida perfil/dados.json."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

TIPOS = ("celular", "navegador", "terminal", "icone")
MAX_ESTACOES = 12
MAX_COLUNAS_TERMINAL = 36


@dataclass(frozen=True)
class Estacao:
    nome: str
    tipo: str
    o_que_e: str
    resultado: str
    tecnologia: str
    link: str | None = None
    print_arquivo: str | None = None
    terminal_linhas: list[str] | None = None
    icone: str | None = None
    futura: bool = False


@dataclass(frozen=True)
class Perfil:
    nome: str
    status: str
    local: str
    sobre: str
    ferramentas: list[str]
    links: dict[str, str]
    estacoes: list[Estacao] = field(default_factory=list)


def _estacao(bruta: dict) -> Estacao:
    e = Estacao(**bruta)
    if e.tipo not in TIPOS:
        raise ValueError(f"estação {e.nome!r}: tipo {e.tipo!r} inválido (use {', '.join(TIPOS)})")
    if e.tipo in ("celular", "navegador") and not e.print_arquivo:
        raise ValueError(f"estação {e.nome!r}: tipo {e.tipo} precisa de print_arquivo")
    if e.tipo == "terminal" and not e.terminal_linhas:
        raise ValueError(f"estação {e.nome!r}: tipo terminal precisa de terminal_linhas")
    for linha in e.terminal_linhas or []:
        if len(linha) > MAX_COLUNAS_TERMINAL:
            raise ValueError(f"estação {e.nome!r}: linha de terminal com mais de {MAX_COLUNAS_TERMINAL} caracteres: {linha!r}")
    return e


def carregar_dados(caminho: Path) -> Perfil:
    bruto = json.loads(Path(caminho).read_text(encoding="utf-8"))
    estacoes = [_estacao(e) for e in bruto.pop("estacoes")]
    if len(estacoes) > MAX_ESTACOES:
        raise ValueError(f"{len(estacoes)} estações: o máximo é {MAX_ESTACOES} para os nomes não se sobreporem")
    return Perfil(estacoes=estacoes, **bruto)
