#!/usr/bin/env python3
"""Balanceador de equações químicas — Walysson Lima.

Você escreve a equação do jeito que escreve no caderno:

    python3 balanceador.py "H2 + O2 -> H2O"
    python3 balanceador.py "C6H12O6 + O2 -> CO2 + H2O"

e ele devolve os menores coeficientes inteiros, com a conferência
átomo por átomo. Sem chute e sem arredondamento: a conta é feita
com frações exatas (módulo fractions), do jeito que a álgebra pede.

Uso interativo: python3 balanceador.py   (digite 'sair' pra encerrar)

No terminal, a apresentação segue o design system da Web Wild: lava
amarelo/laranja nos títulos e destaques, quadriculado discreto no
cabeçalho. Fora de um TTY (pipe, arquivo, script) ou com NO_COLOR
definido, a saída é texto puro, sem nenhum código ANSI.
"""

import os
import re
import sys
from fractions import Fraction
from math import gcd


class ErroEquacao(ValueError):
    """Equação mal escrita ou impossível de balancear."""


# ---------------------------------------------------------------- fórmula

def contar_atomos(formula):
    """Conta os átomos de uma fórmula: 'Ca(OH)2' -> {'Ca': 1, 'O': 2, 'H': 2}.

    Pilha de contadores: o parêntese multiplica o grupo de dentro.
    Símbolo é sensível a maiúscula — Co é cobalto, CO é carbono+oxigênio.
    """
    pilha = [{}]
    i = 0
    while i < len(formula):
        c = formula[i]
        if c == "(":
            pilha.append({})
            i += 1
        elif c == ")":
            if len(pilha) == 1:
                raise ErroEquacao(f"parêntese fechando sem abrir em '{formula}'")
            grupo = pilha.pop()
            i += 1
            mult, i = _ler_numero(formula, i)
            for simbolo, qtd in grupo.items():
                pilha[-1][simbolo] = pilha[-1].get(simbolo, 0) + qtd * mult
        elif c.isupper():
            simbolo = c
            i += 1
            if i < len(formula) and formula[i].islower():
                simbolo += formula[i]
                i += 1
            qtd, i = _ler_numero(formula, i)
            pilha[-1][simbolo] = pilha[-1].get(simbolo, 0) + qtd
        else:
            raise ErroEquacao(f"caractere inesperado '{c}' em '{formula}'")
    if len(pilha) != 1:
        raise ErroEquacao(f"parêntese sem fechar em '{formula}'")
    if not pilha[0]:
        raise ErroEquacao("fórmula vazia")
    return pilha[0]


def _ler_numero(texto, i):
    inicio = i
    while i < len(texto) and texto[i].isdigit():
        i += 1
    return (int(texto[inicio:i]) if i > inicio else 1), i


# ---------------------------------------------------------------- equação

def _separar_lado(lado):
    """'2H2 + O2' -> ['H2', 'O2'] (coeficiente que você escreveu é ignorado)."""
    especies = []
    for parte in lado.split("+"):
        parte = parte.strip()
        if not parte:
            raise ErroEquacao("tem um '+' sobrando na equação")
        # tira coeficiente inicial e estado físico tipo (s), (l), (g), (aq)
        parte = re.sub(r"^\d+\s*", "", parte)
        parte = re.sub(r"\((?:s|l|g|aq)\)$", "", parte)
        if not parte:
            raise ErroEquacao("espécie vazia na equação")
        especies.append(parte)
    return especies


def analisar(equacao):
    """'H2 + O2 -> H2O' -> (['H2', 'O2'], ['H2O']). Aceita ->, → ou =."""
    texto = equacao.replace("→", "->").replace("=", "->")
    if texto.count("->") != 1:
        raise ErroEquacao("escreva a equação com uma seta: reagentes -> produtos")
    esquerda, direita = texto.split("->")
    reagentes = _separar_lado(esquerda)
    produtos = _separar_lado(direita)
    if len(reagentes) + len(produtos) < 2:
        raise ErroEquacao("equação curta demais pra balancear")
    return reagentes, produtos


# ------------------------------------------------------- álgebra (exata)

def _espaco_nulo(matriz):
    """Vetor do núcleo da matriz via eliminação de Gauss com frações.

    Cada coluna é uma espécie, cada linha um elemento. Queremos
    coeficientes x (não todos zero) com matriz · x = 0, onde reagente
    entra positivo e produto entra negativo.
    """
    linhas = [linha[:] for linha in matriz]
    n_linhas = len(linhas)
    n_colunas = len(linhas[0]) if linhas else 0
    pivos = []
    r = 0
    for c in range(n_colunas):
        pivo = next((i for i in range(r, n_linhas) if linhas[i][c] != 0), None)
        if pivo is None:
            continue
        linhas[r], linhas[pivo] = linhas[pivo], linhas[r]
        divisor = linhas[r][c]
        linhas[r] = [v / divisor for v in linhas[r]]
        for i in range(n_linhas):
            if i != r and linhas[i][c] != 0:
                fator = linhas[i][c]
                linhas[i] = [a - fator * b for a, b in zip(linhas[i], linhas[r])]
        pivos.append(c)
        r += 1
        if r == n_linhas:
            break

    livres = [c for c in range(n_colunas) if c not in pivos]
    if not livres:
        raise ErroEquacao("essa equação não balanceia — confira as fórmulas")
    if len(livres) > 1:
        raise ErroEquacao(
            "essa equação tem mais de um balanceamento possível "
            "(provavelmente são duas reações misturadas)")

    livre = livres[0]
    x = [Fraction(0)] * n_colunas
    x[livre] = Fraction(1)
    for i, c in enumerate(pivos):
        x[c] = -linhas[i][livre]
    return x


def balancear(equacao):
    """Devolve (reagentes, produtos, coeficientes) já balanceado.

    >>> balancear("H2 + O2 -> H2O")[2]
    [2, 1, 2]
    """
    reagentes, produtos = analisar(equacao)
    especies = reagentes + produtos
    contagens = [contar_atomos(e) for e in especies]

    elementos = []
    for contagem in contagens:
        for simbolo in contagem:
            if simbolo not in elementos:
                elementos.append(simbolo)

    # elemento que só aparece de um lado nunca vai fechar a conta
    for simbolo in elementos:
        nos_reagentes = any(simbolo in c for c in contagens[:len(reagentes)])
        nos_produtos = any(simbolo in c for c in contagens[len(reagentes):])
        if not (nos_reagentes and nos_produtos):
            lado = "reagentes" if nos_reagentes else "produtos"
            raise ErroEquacao(
                f"o elemento {simbolo} só aparece nos {lado} — "
                "átomo não some nem aparece do nada")

    matriz = []
    for simbolo in elementos:
        linha = []
        for j, contagem in enumerate(contagens):
            qtd = Fraction(contagem.get(simbolo, 0))
            linha.append(qtd if j < len(reagentes) else -qtd)
        matriz.append(linha)

    x = _espaco_nulo(matriz)
    if any(v <= 0 for v in x):
        raise ErroEquacao("essa equação não balanceia com coeficientes positivos")

    # frações -> menores inteiros: multiplica pelo mmc dos denominadores
    mmc = 1
    for v in x:
        mmc = mmc * v.denominator // gcd(mmc, v.denominator)
    coeficientes = [int(v * mmc) for v in x]
    divisor = 0
    for v in coeficientes:
        divisor = gcd(divisor, v)
    coeficientes = [v // divisor for v in coeficientes]
    return reagentes, produtos, coeficientes


def formatar(reagentes, produtos, coeficientes):
    def lado(especies, coefs):
        return " + ".join(
            f"{coef if coef > 1 else ''}{esp}" for esp, coef in zip(especies, coefs))
    n = len(reagentes)
    return f"{lado(reagentes, coeficientes[:n])} -> {lado(produtos, coeficientes[n:])}"


def conferencia(reagentes, produtos, coeficientes):
    """Linhas 'elemento: esquerda = direita' pra conferir no olho."""
    n = len(reagentes)
    totais = []
    for especies, coefs in ((reagentes, coeficientes[:n]),
                            (produtos, coeficientes[n:])):
        total = {}
        for esp, coef in zip(especies, coefs):
            for simbolo, qtd in contar_atomos(esp).items():
                total[simbolo] = total.get(simbolo, 0) + qtd * coef
        totais.append(total)
    linhas = []
    for simbolo in totais[0]:
        linhas.append(f"  {simbolo:<3} {totais[0][simbolo]:>3} = {totais[1][simbolo]:<3} ✓")
    return linhas


def resolver(equacao):
    reagentes, produtos, coeficientes = balancear(equacao)
    saida = [formatar(reagentes, produtos, coeficientes)]
    saida += conferencia(reagentes, produtos, coeficientes)
    return "\n".join(saida)


# ------------------------------------------- apresentação (Web Wild)

# Tokens do design system Web Wild traduzidos pra ANSI truecolor:
# lava #ff5e00 -> #ffb300 -> #ffe600, muted #a8a8b8,
# lava suave #ffd27a, perigo #ff8a8a, sucesso #22c55e.
_LAVA = ((255, 94, 0), (255, 179, 0), (255, 230, 0))
_MUTED = (168, 168, 184)
_LAVA_SUAVE = (255, 210, 122)
_PERIGO = (255, 138, 138)
_SUCESSO = (34, 197, 94)
_RESET = "\033[0m"


def _cor_ativa(stream):
    """Cor só em TTY de verdade, sem NO_COLOR e fora de TERM=dumb."""
    if "NO_COLOR" in os.environ or os.environ.get("TERM") == "dumb":
        return False
    try:
        return bool(stream.isatty())
    except (AttributeError, ValueError):
        return False


def _rgb(cor, texto, negrito=False, discreto=False):
    estilo = ("1;" if negrito else "") + ("2;" if discreto else "")
    r, g, b = cor
    return f"\033[{estilo}38;2;{r};{g};{b}m{texto}{_RESET}"


def _gradiente_lava(texto):
    """Título no gradiente lava da Web Wild, caractere a caractere."""
    letras = [c for c in texto if not c.isspace()]
    total = max(len(letras) - 1, 1)
    saida, posicao = [], 0
    for c in texto:
        if c.isspace():
            saida.append(c)
            continue
        trecho = posicao / total * (len(_LAVA) - 1)
        i = min(int(trecho), len(_LAVA) - 2)
        fracao = trecho - i
        cor = tuple(round(a + (b - a) * fracao)
                    for a, b in zip(_LAVA[i], _LAVA[i + 1]))
        saida.append(_rgb(cor, c, negrito=True))
        posicao += 1
    return "".join(saida)


def _quadriculado(cor):
    """O quadriculado do site, em caracteres e sem exagero."""
    linha = "+ · " * 10 + "+"
    if not cor:
        return linha
    return "".join(
        _rgb(_LAVA[1], c, discreto=True) if c == "+"
        else _rgb(_MUTED, c, discreto=True)
        for c in linha)


def _cabecalho(cor):
    titulo = "Balanceador químico"
    assinatura = "Web Wild"
    subtitulo = "frações exatas, conferência átomo por átomo"
    if cor:
        titulo = _gradiente_lava(titulo)
        assinatura = _rgb(_LAVA_SUAVE, assinatura)
        subtitulo = _rgb(_MUTED, subtitulo)
    return "\n".join((
        _quadriculado(cor),
        titulo,
        f"{assinatura} · {subtitulo}",
        _quadriculado(cor),
    ))


def _destacar_equacao(linha):
    """Coeficientes e seta em lava; o resto no texto padrão."""
    linha = re.sub(r"(^| \+ )(\d+)",
                   lambda m: m.group(1) + _rgb(_LAVA[1], m.group(2),
                                                negrito=True),
                   linha)
    linha = linha.replace(" -> ", " " + _rgb(_LAVA[0], "->",
                                              negrito=True) + " ")
    linha = linha.replace(" + ", " " + _rgb(_MUTED, "+") + " ")
    return linha


def _destacar_conferencia(linha):
    return re.sub(
        r"^(\s*)(\S+)(\s+\d+\s*=\s*\d+\s*)(✓)$",
        lambda m: (m.group(1) + _rgb(_LAVA_SUAVE, m.group(2))
                   + _rgb(_MUTED, m.group(3))
                   + _rgb(_SUCESSO, m.group(4))),
        linha)


def _apresentar(texto, cor):
    """Resultado com destaque no terminal; texto puro fora dele."""
    if not cor:
        return texto
    linhas = texto.split("\n")
    linhas[0] = _destacar_equacao(linhas[0])
    linhas[1:] = [_destacar_conferencia(linha) for linha in linhas[1:]]
    return "\n".join(linhas)


def _erro(mensagem, cor):
    rotulo = _rgb(_PERIGO, "erro:", negrito=True) if cor else "erro:"
    return f"{rotulo} {mensagem}"


def _ajuda(cor):
    linhas = [
        "Uso:",
        '  python3 balanceador.py "H2 + O2 -> H2O"',
        '  python3 balanceador.py "C6H12O6 + O2 -> CO2 + H2O"',
        "  python3 balanceador.py            # modo interativo",
        "",
        "Aceita parênteses (Ca(OH)2), estado físico (H2(g)) e =, → ou ->.",
        "NO_COLOR=1 desliga as cores; em pipe a saída já sai em texto puro.",
    ]
    if cor:
        linhas[0] = _rgb(_LAVA[1], linhas[0], negrito=True)
    return "\n".join(linhas)


def main(argv):
    if argv[1:] in (["-h"], ["--help"]):
        cor = _cor_ativa(sys.stdout)
        if sys.stdout.isatty():
            print(_cabecalho(cor), "\n")
        print(_ajuda(cor))
        return 0

    if len(argv) > 1:
        cor = _cor_ativa(sys.stdout)
        try:
            resultado = resolver(" ".join(argv[1:]))
        except ErroEquacao as erro:
            print(_erro(erro, _cor_ativa(sys.stderr)), file=sys.stderr)
            return 1
        if sys.stdout.isatty():
            print(_cabecalho(cor), "\n")
        print(_apresentar(resultado, cor))
        return 0

    cor = _cor_ativa(sys.stdout)
    if sys.stdout.isatty():
        print(_cabecalho(cor))
        print("Digite a equação (ex.: H2 + O2 -> H2O).")
        print("Digite 'sair' pra encerrar.\n")
    else:
        print("Balanceador químico — digite a equação (ex.: H2 + O2 -> H2O).")
        print("Digite 'sair' pra encerrar.\n")
    prompt = _rgb(_LAVA[1], "equação>", negrito=True) + " " if cor else "equação> "
    while True:
        try:
            entrada = input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if entrada.lower() in ("sair", "exit", "quit"):
            break
        if not entrada:
            continue
        try:
            print(_apresentar(resolver(entrada), cor), "\n")
        except ErroEquacao as erro:
            print(_erro(erro, cor), "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
