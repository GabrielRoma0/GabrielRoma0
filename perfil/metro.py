"""Linha do metrô animada: o trem passa de estação em estação e uma telinha sobe em cada uma."""
from __future__ import annotations

import random
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

from perfil import estilo as E
from perfil.dados import Estacao, Perfil
from perfil.fontes import css_fonte_embutida
from perfil.molduras import moldura

RAIZ = Path(__file__).resolve().parent
PRINTS = RAIZ / "prints"
FONTES = RAIZ / "fontes"
DESTAQUE_PARADO = "Mapiii"  # estação mostrada quando a animação está desligada


def tempos(n: int, viagem: float = 0.9, parada: float = 4.5) -> dict:
    slot = viagem + parada
    return {"slot": slot, "ciclo": n * slot, "inicio_parada": viagem}


def _quebra(texto: str, colunas: int, max_linhas: int = 2) -> list[str]:
    linhas = textwrap.wrap(texto, max(colunas, 8))
    if len(linhas) <= max_linhas:
        return linhas
    corte = linhas[:max_linhas]
    ultima = corte[-1]
    if len(ultima) >= colunas:
        ultima = ultima[: colunas - 1].rstrip()
    corte[-1] = ultima.rstrip(" ,.;:·") + "…"
    return corte


def _pct(t: float, ciclo: float) -> str:
    return f"{100 * t / ciclo:.3f}%"


def _fontes(textos: str, terminal: str) -> str:
    regras = [css_fonte_embutida("Inter", FONTES / "Inter.ttf", textos, p) for p in (400, 600, 800)]
    if terminal:
        regras.append(css_fonte_embutida("JetBrains Mono", FONTES / "JetBrainsMono.ttf", terminal, 400))
    return "".join(regras)


def _telinha(i: int, n: int, est: Estacao, cx: float, top: float, cw: float, ch: float,
             apontar: tuple[float, float, str]) -> str:
    """Cartão com moldura + textos. `apontar` = (x, y, lado) da setinha."""
    dev, dw = moldura(est, cx + 12, top + 10, PRINTS)
    tx = cx + 12 + dw + 12
    colunas = int((cw - (tx - cx) - 12) / 5.4)
    o_que_e = "".join(f'<text class="o-que-e" x="{tx}" y="{top + 72 + k * 13.5}" font-size="10.5" '
                      f'fill="{E.TEXTO}" opacity=".85">{escape(l)}</text>'
                      for k, l in enumerate(_quebra(est.o_que_e, colunas, 3)))
    resultado = "".join(f'<text x="{tx}" y="{top + 120 + k * 13}" font-size="10.5" font-weight="600" '
                        f'fill="{E.DESTAQUE}">{escape(l)}</text>'
                        for k, l in enumerate(_quebra(est.resultado, colunas)))
    px, py, lado = apontar
    if lado == "baixo":
        seta = f'<path d="M{px - 8} {py} L{px} {py + 10} L{px + 8} {py}Z" fill="{E.TELINHA}"/>'
    else:
        seta = f'<path d="M{px} {py - 8} L{px - 10} {py} L{px} {py + 8}Z" fill="{E.TELINHA}"/>'
    return (f'<g id="telinha-{i}" class="tl tl{i}">'
            f'<rect class="cartao" x="{cx:.1f}" y="{top}" width="{cw}" height="{ch}" rx="14" '
            f'fill="{E.TELINHA}" stroke="{E.BORDA}"/>{dev}{seta}'
            f'<text x="{cx + cw - 14:.1f}" y="{top + 22}" text-anchor="end" font-size="9.5" font-weight="600" '
            f'fill="{E.SECUNDARIO}" letter-spacing="1">{i + 1:02d}/{n:02d}</text>'
            f'<text x="{tx}" y="{top + 52}" font-size="16" font-weight="800" fill="{E.TEXTO}">{escape(est.nome)}</text>'
            f'{o_que_e}{resultado}'
            f'<text x="{tx}" y="{top + 156}" font-size="9.5" fill="{E.SECUNDARIO}">{escape(est.tecnologia)}</text></g>')


def _horizontal(perfil: Perfil) -> tuple[str, str, int, int]:
    est = perfil.estacoes
    n = len(est)
    W = 940
    x0, x1 = 46.0, 894.0
    xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
    cw, ch, top = 360.0, 172.0, 24.0
    linha_y = top + ch + 44
    H = int(linha_y + 50)
    partes = []

    random.seed(7)
    sx, predios = 0, []
    while sx < W:
        w, h = random.randint(18, 46), random.randint(30, 90)
        predios.append(f'<rect x="{sx}" y="{linha_y - h}" width="{w - 3}" height="{h}"/>')
        sx += w
    partes.append(f'<g fill="{E.PREDIOS}">{"".join(predios)}</g>')

    for i, (x, e) in enumerate(zip(xs, est)):
        cx = min(max(x - cw / 2, 4.0), W - cw - 4)
        partes.append(_telinha(i, n, e, cx, top, cw, ch, (x, top + ch - 1, "baixo")))

    ultimo_real = n - 2 if est[-1].futura else n - 1
    partes.append(f'<line x1="{x0}" y1="{linha_y}" x2="{xs[ultimo_real]}" y2="{linha_y}" stroke="{E.TRILHO}" '
                  f'stroke-width="6" stroke-linecap="round"/>')
    if est[-1].futura:
        partes.append(f'<line x1="{xs[-2]}" y1="{linha_y}" x2="{xs[-1]}" y2="{linha_y}" stroke="{E.DESTAQUE}" '
                      f'stroke-width="6" stroke-dasharray="2 9" stroke-linecap="round" opacity=".5"/>')
    for j in range(ultimo_real):
        partes.append(f'<rect class="rastro rs{j}" x="{xs[j]:.1f}" y="{linha_y - 3}" width="{xs[j + 1] - xs[j]:.1f}" '
                      f'height="6" rx="3" fill="{E.DESTAQUE}"/>')
    partes.append(f'<g class="trem"><rect x="0" y="{linha_y - 20}" width="44" height="11" rx="5.5" fill="{E.TEXTO}"/>'
                  + "".join(f'<rect x="{6 + 12 * k}" y="{linha_y - 17}" width="8" height="4" rx="1" fill="{E.FUNDO}"/>'
                            for k in range(3)) + '</g>')
    for i, (x, e) in enumerate(zip(xs, est)):
        partes.append(f'<circle class="anel an{i}" cx="{x:.1f}" cy="{linha_y}" r="10" fill="none" '
                      f'stroke="{E.DESTAQUE}" stroke-width="2"/>')
        partes.append(f'<circle class="estacao es{i}" cx="{x:.1f}" cy="{linha_y}" r="8" fill="{E.FUNDO}" '
                      f'stroke="{E.TEXTO}" stroke-width="3"{" stroke-dasharray=\"3 3\"" if e.futura else ""}/>')
        partes.append(f'<text class="nome-estacao" x="{x:.1f}" y="{linha_y + 32}" text-anchor="middle" font-size="12" '
                      f'font-weight="600" fill="{E.SECUNDARIO if e.futura else E.TEXTO}">{escape(e.nome)}</text>')

    css = _animacao(n, [(x - 22, 0.0) for x in xs], ultimo_real, est, "translateX")
    return "".join(partes), css, W, H


def _animacao(n: int, posicoes: list[tuple[float, float]], ultimo_real: int, est: list[Estacao], eixo: str) -> str:
    t = tempos(n)
    slot, ciclo, viagem = t["slot"], t["ciclo"], t["inicio_parada"]

    def pos(p):
        return f"translate({p[0]:.1f}px,{p[1]:.1f}px)"

    trem = [f"0%{{transform:{pos(posicoes[0])}}}"]
    for i in range(1, n):
        trem.append(f"{_pct(i * slot, ciclo)}{{transform:{pos(posicoes[i - 1])}}}")
        trem.append(f"{_pct(i * slot + viagem, ciclo)}{{transform:{pos(posicoes[i])}}}")
    trem.append(f"99.99%{{transform:{pos(posicoes[-1])}}}100%{{transform:{pos(posicoes[0])}}}")

    a = viagem
    css = [f"@keyframes trem{{{''.join(trem)}}}",
           f".trem{{animation:trem {ciclo}s linear infinite}}",
           # telinha: sobe na chegada e fica até o trem chegar na próxima estação
           f"@keyframes tl{{0%,{_pct(a, ciclo)}{{opacity:0;transform:translateY(22px)}}"
           f"{_pct(a + 0.35, ciclo)},{_pct(slot + a - 0.1, ciclo)}{{opacity:1;transform:none}}"
           f"{_pct(slot + a + 0.1, ciclo)},100%{{opacity:0;transform:translateY(8px)}}}}",
           f".tl{{opacity:0;animation:tl {ciclo}s cubic-bezier(.2,.7,.2,1) infinite}}",
           f"@keyframes es{{0%,{_pct(a, ciclo)}{{fill:{E.FUNDO}}}{_pct(a + 0.05, ciclo)},{_pct(slot, ciclo)}"
           f"{{fill:{E.DESTAQUE}}}{_pct(slot + 0.05, ciclo)},100%{{fill:{E.FUNDO}}}}}",
           f".estacao{{animation:es {ciclo}s linear infinite}}",
           f"@keyframes an{{0%,{_pct(a, ciclo)}{{opacity:0;transform:scale(1)}}{_pct(a + 0.05, ciclo)}"
           f"{{opacity:.8;transform:scale(1)}}{_pct(a + 1.4, ciclo)},100%{{opacity:0;transform:scale(2.3)}}}}",
           f".anel{{opacity:0;transform-box:fill-box;transform-origin:center;animation:an {ciclo}s ease-out infinite}}",
           ".rastro{transform-box:fill-box;transform-origin:0 50%;transform:scaleX(0)}"]
    if eixo == "translateY":
        css[-1] = ".rastro{transform-box:fill-box;transform-origin:50% 0;transform:scaleY(0)}"
    escala = "scaleY" if eixo == "translateY" else "scaleX"
    for i in range(n):
        css.append(f".tl{i},.es{i},.an{i}{{animation-delay:{i * slot:.2f}s}}")
    for j in range(ultimo_real):
        ini, fim = (j + 1) * slot, (j + 1) * slot + viagem
        css.append(f"@keyframes rs{j}{{0%,{_pct(ini, ciclo)}{{transform:{escala}(0)}}{_pct(fim, ciclo)},99.99%"
                   f"{{transform:{escala}(1)}}100%{{transform:{escala}(0)}}}}"
                   f".rs{j}{{animation:rs{j} {ciclo}s linear infinite}}")

    # animação desligada: trem parado no destaque, com a telinha dele aberta
    k = next((i for i, e in enumerate(est) if e.nome == DESTAQUE_PARADO), ultimo_real)
    css.append("@media (prefers-reduced-motion: reduce){*{animation:none!important}"
               f".trem{{transform:{pos(posicoes[k])}}}.tl{k}{{opacity:1}}.es{k}{{fill:{E.DESTAQUE}}}"
               + "".join(f".rs{j}{{transform:none}}" for j in range(min(k, ultimo_real))) + "}")
    return "".join(css)


def metro_svg(perfil: Perfil, orientacao: str) -> str:
    if orientacao == "horizontal":
        corpo, css, W, H = _horizontal(perfil)
    else:
        raise NotImplementedError(orientacao)
    import re
    visiveis = " ".join(re.findall(r">([^<>]+)<", corpo))
    terminal = "".join("".join(e.terminal_linhas or []) for e in perfil.estacoes)
    nomes = ", ".join(e.nome for e in perfil.estacoes)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="Linha do metrô com os projetos: {escape(nomes)}" font-family="Inter, sans-serif">'
            f'<title>Linha do metrô: {escape(nomes)}</title>'
            f'<style>{_fontes(visiveis, terminal)}{css}</style>'
            f'<rect width="{W}" height="{H}" rx="14" fill="{E.FUNDO}"/>{corpo}</svg>')
