"""Interface de terminal (CLI): mostra, passo a passo, a computação do APD.

A CLI **não decide nada**. Ela só faz o caminho de docs/ARQUITETURA.md §1:

    texto ──► tokenizar ──► fita ──► APD.executar(fita) ──► Resultado ──► tela

e **reexibe** o ``Resultado``. Quem aplica δ(q, a, X) = (p, γ) é o núcleo
(``apd/automato.py``); aqui não existe pilha própria nem consulta a δ.

Ligação com a teoria:

* cada linha da tabela de passos é um movimento ⊢ entre duas **configurações
  instantâneas** (q, w, γ): as colunas Estado e Topo vêm da configuração *antes*
  e a coluna Pilha mostra a pilha *depois*;
* a tabela inteira é a computação (q0, w, Z0) ⊢* (qf, ε, Z0) quando a entrada é
  aceita, ou a computação até o ponto em que o APD trava, quando é rejeitada;
* a pilha é escrita com o **topo à esquerda** (``P DIV Z0``), a mesma leitura da
  notação Xβ e da convenção ``pilha[0]`` = topo (ARQUITETURA.md §4).

O módulo tem duas partes:

1. **funções puras de formatação**: recebem dados e devolvem ``str``, sem
   ``print`` nem ``input``; são elas que ``tests/test_cli.py`` testa;
2. **interação**: opções de linha de comando (``main``), menu interativo e os
   modos de exibição (completo, passo a passo com Enter e animado).

Códigos de saída de ``main``: 0 = aceita; 1 = rejeitada ou erro léxico;
2 = erro de uso, arquivo inexistente ou definição de autômato inválida.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from apd.automato import APD
from apd.carregador import carregar_apd, listar_automatos
from apd.modelos import (
    MARCADOR_FIM,
    Acao,
    DefinicaoInvalidaError,
    ErroLexico,
    Falha,
    Passo,
    Resultado,
    Token,
)
from apd.tokenizador import tokenizar

# --------------------------------------------------------------------------- cores

CORES = {
    "verde": "\033[32m",
    "vermelho": "\033[31m",
    "amarelo": "\033[33m",
    "magenta": "\033[35m",
    "ciano": "\033[36m",
    "cinza": "\033[90m",
    "negrito": "\033[1m",
}
"""Sequências ANSI usadas na tela (ver ``colorir``)."""

RESET = "\033[0m"
"""Sequência ANSI que volta à cor normal do terminal."""

COR_DA_ACAO = {
    Acao.EMPILHA: "verde",
    Acao.DESEMPILHA: "vermelho",
    Acao.MANTEM: "amarelo",
    Acao.SUBSTITUI: "magenta",
}
"""Cor de cada efeito de δ sobre a pilha: verde cresce, vermelho diminui."""

_EPSILON = "ε"
_SEPARADOR_FITA = "  "
_LARGURA_MAXIMA_FITA = 72
_MARGEM_PILHA = "   "

CABECALHO_TABELA = ("Passo", "Estado", "Lê", "Topo", "Transição", "Ação",
                    "Pilha (topo → fundo)")
"""As 7 colunas da tabela de passos."""


def colorir(texto: str, cor: str, usar_cor: bool) -> str:
    """Envolve ``texto`` na sequência ANSI de ``cor`` (e no reset), se ``usar_cor``.

    Com ``usar_cor=False`` devolve o texto intacto: nenhuma sequência ``\\033[``
    aparece na saída (opção ``--sem-cor`` ou saída redirecionada para arquivo).
    """
    if not usar_cor:
        return texto
    return f"{CORES[cor]}{texto}{RESET}"


# --------------------------------------------------------------------------- pilha


def formatar_pilha_linha(pilha: tuple[str, ...]) -> str:
    """Escreve a pilha γ numa linha, com o topo à esquerda: ``("P", "DIV", "Z0")``
    vira ``"P DIV Z0"``. A pilha vazia é a palavra vazia ε."""
    return " ".join(pilha) if pilha else _EPSILON


def desenhar_pilha(pilha: tuple[str, ...], usar_cor: bool = False) -> str:
    """Desenha a pilha γ como caixas empilhadas: o topo (``pilha[0]``) em cima,
    marcado com ``← topo``, e o fundo (Z0) embaixo."""
    simbolos = list(pilha) or ["(vazia)"]
    largura = max(7, max(len(simbolo) for simbolo in simbolos) + 4)
    linhas = [f"{_MARGEM_PILHA}┌{'─' * largura}┐"]
    for indice, simbolo in enumerate(simbolos):
        if indice > 0:
            linhas.append(f"{_MARGEM_PILHA}├{'─' * largura}┤")
        esquerda = (largura - len(simbolo)) // 2
        caixa = " " * esquerda + simbolo + " " * (largura - len(simbolo) - esquerda)
        if indice == 0 and pilha:
            linhas.append(f"{_MARGEM_PILHA}│{colorir(caixa, 'negrito', usar_cor)}│ ← topo")
        else:
            linhas.append(f"{_MARGEM_PILHA}│{caixa}│")
    linhas.append(f"{_MARGEM_PILHA}└{'─' * largura}┘")
    return "\n".join(linhas)


def _pilha_com_topo_destacado(pilha: tuple[str, ...], usar_cor: bool) -> str:
    """``formatar_pilha_linha`` com o topo em negrito (quando há cor)."""
    if not pilha:
        return _EPSILON
    topo = colorir(pilha[0], "negrito", usar_cor)
    return " ".join((topo, *pilha[1:]))


def _topo(pilha: tuple[str, ...]) -> str:
    """O símbolo X no topo da pilha Xβ (ou ε, se a pilha estiver vazia)."""
    return pilha[0] if pilha else _EPSILON


# --------------------------------------------------------------------------- fita


def desenhar_fita(fita: Sequence[Token], posicao: int, usar_cor: bool = False) -> str:
    """Desenha a fita de entrada e, na linha de baixo, o cabeçote ``^``.

    O ``^`` fica embaixo de ``fita[posicao]``, o próximo símbolo a ser lido (na
    configuração (q, w, γ), é o primeiro símbolo de w). Os símbolos já lidos ficam
    em cinza. Se a fita não couber na tela, mostra só um trecho em volta do
    cabeçote, com ``…`` nas pontas cortadas.
    """
    simbolos = [token.simbolo for token in fita]
    inicio, fim = _janela_da_fita(simbolos, posicao)

    plano = "… " if inicio > 0 else ""
    colorido = plano
    coluna_cabecote = None
    for indice in range(inicio, fim):
        if indice > inicio:
            plano += _SEPARADOR_FITA
            colorido += _SEPARADOR_FITA
        if indice == posicao:
            coluna_cabecote = len(plano)
        plano += simbolos[indice]
        colorido += _colorir_simbolo_da_fita(simbolos[indice], indice, posicao, usar_cor)
    if fim < len(simbolos):
        plano += "  …"
        colorido += "  …"

    if coluna_cabecote is None:  # fita inteira lida: o cabeçote passou do fim
        coluna_cabecote = len(plano) + len(_SEPARADOR_FITA) if plano else 0
    return f"{colorido}\n{' ' * coluna_cabecote}^"


def _colorir_simbolo_da_fita(simbolo: str, indice: int, posicao: int,
                             usar_cor: bool) -> str:
    """Cinza para o que já foi lido, negrito para o símbolo sob o cabeçote."""
    if indice < posicao:
        return colorir(simbolo, "cinza", usar_cor)
    if indice == posicao:
        return colorir(simbolo, "negrito", usar_cor)
    return simbolo


def _janela_da_fita(simbolos: list[str], posicao: int) -> tuple[int, int]:
    """Escolhe o trecho ``[inicio, fim)`` da fita que cabe na linha, em volta do
    cabeçote. Se a fita inteira couber, devolve ``(0, len(simbolos))``."""
    def largura(inicio: int, fim: int) -> int:
        return len(_SEPARADOR_FITA.join(simbolos[inicio:fim])) + 6  # "… " e "  …"

    if len(_SEPARADOR_FITA.join(simbolos)) <= _LARGURA_MAXIMA_FITA:
        return 0, len(simbolos)
    inicio = min(posicao, len(simbolos) - 1)
    fim = inicio + 1
    cresceu = True
    while cresceu:
        cresceu = False
        if fim < len(simbolos) and largura(inicio, fim + 1) <= _LARGURA_MAXIMA_FITA:
            fim += 1
            cresceu = True
        if inicio > 0 and largura(inicio - 1, fim) <= _LARGURA_MAXIMA_FITA:
            inicio -= 1
            cresceu = True
    return inicio, fim


def formatar_cabecalho_execucao(nome_automato: str, fita: Sequence[Token],
                                usar_cor: bool = False) -> str:
    """Cabeçalho de uma execução: o nome do autômato e a fita w inteira (com o ``$``)."""
    quantidade = len(fita)
    palavra = "símbolo" if quantidade == 1 else "símbolos"
    simbolos = " ".join(token.simbolo for token in fita)
    return "\n".join([
        f"{colorir('Autômato:', 'ciano', usar_cor)} {nome_automato}",
        f"{colorir('Fita:', 'ciano', usar_cor)}     {simbolos}        "
        f"({quantidade} {palavra})",
    ])


# --------------------------------------------------------------------------- passos


def _simbolo_lido(token: Token | None) -> str:
    """O símbolo a de δ(q, a, X): o do token, ou ε numa ε-transição."""
    return _EPSILON if token is None else token.simbolo


def _descrever_travamento(falha: Falha) -> str:
    """Explica a configuração em que o APD travou: δ não está definida ali."""
    configuracao = falha.configuracao
    if falha.token is None:
        return f"parou em {configuracao.estado}: {falha.tipo.value}"
    return (f"nenhuma transição para ({configuracao.estado}, "
            f"{falha.token.simbolo}, {_topo(configuracao.pilha)})")


def _celulas_do_passo(passo: Passo) -> list[str]:
    """As 7 células de um movimento (q, aw, Xβ) ⊢ (p, w, γβ).

    Estado e Topo são da configuração **antes**; Pilha é a da configuração
    **depois** (topo à esquerda).
    """
    return [
        str(passo.numero),
        passo.antes.estado,
        _simbolo_lido(passo.token),
        _topo(passo.antes.pilha),
        str(passo.transicao),
        passo.acao.value,
        formatar_pilha_linha(passo.depois.pilha),
    ]


def _celulas_do_travamento(falha: Falha) -> list[str]:
    """A linha "travou": ``-`` no número e o texto no lugar da transição."""
    lido = "fim" if falha.token is None else falha.token.simbolo
    return ["-", falha.configuracao.estado, lido, _topo(falha.configuracao.pilha),
            _descrever_travamento(falha)]


def _larguras(linhas: list[Sequence[str]]) -> list[int]:
    """Largura de cada coluna: o maior conteúdo dela."""
    larguras = [0] * len(CABECALHO_TABELA)
    for linha in linhas:
        for indice, celula in enumerate(linha):
            larguras[indice] = max(larguras[indice], len(celula))
    return larguras


def _alinhar(celulas: Sequence[str], larguras: list[int]) -> list[str]:
    """Completa cada célula com espaços até a largura da coluna.

    O número do passo fica alinhado à direita; a última célula não é completada
    (assim a linha não termina com espaços).
    """
    alinhadas = []
    for indice, (celula, largura) in enumerate(zip(celulas, larguras)):
        if indice == len(celulas) - 1:
            alinhadas.append(celula)
        elif indice == 0:
            alinhadas.append(celula.rjust(largura))
        else:
            alinhadas.append(celula.ljust(largura))
    return alinhadas


def _juntar(celulas: Sequence[str]) -> str:
    """Junta as células com ``│``, como em ``    1 │ q0     │ <div>``."""
    return celulas[0] + " │ " + " │ ".join(celulas[1:])


def _separador(larguras: list[int]) -> str:
    """Linha ``──────┼────────┼...`` embaixo do cabeçalho."""
    meio = ["─" * (largura + 2) for largura in larguras[1:-1]]
    return "┼".join(["─" * (larguras[0] + 1), *meio, "─" * (larguras[-1] + 1)])


def formatar_tabela_passos(resultado: Resultado, usar_cor: bool = False) -> str:
    """Tabela da computação: uma linha por movimento ⊢ registrado em
    ``resultado.passos``.

    Colunas: Passo │ Estado │ Lê │ Topo │ Transição │ Ação │ Pilha. Na rejeição,
    uma última linha mostra a configuração em que o APD travou e a falta de δ ali.
    As larguras são calculadas pelo maior conteúdo de cada coluna.
    """
    linhas = [_celulas_do_passo(passo) for passo in resultado.passos]
    travamento = None if resultado.falha is None else _celulas_do_travamento(resultado.falha)
    larguras = _larguras([CABECALHO_TABELA, *linhas, *([travamento[:4]] if travamento else [])])

    saida = [colorir(_juntar(_alinhar(CABECALHO_TABELA, larguras)), "ciano", usar_cor),
             colorir(_separador(larguras), "ciano", usar_cor)]
    for passo, celulas in zip(resultado.passos, linhas):
        alinhadas = _alinhar(celulas, larguras)
        alinhadas[5] = colorir(alinhadas[5], COR_DA_ACAO[passo.acao], usar_cor)
        alinhadas[6] = _pilha_com_topo_destacado(passo.depois.pilha, usar_cor)
        saida.append(_juntar(alinhadas))
    if travamento is not None:
        saida.append(colorir(_juntar(_alinhar(travamento, larguras)), "vermelho", usar_cor))
    return "\n".join(saida)


def _descrever_leitura(token: Token | None) -> str:
    """O que o cabeçote lê: o símbolo, o trecho original e a posição no texto."""
    if token is None:
        return f"{_EPSILON} (não consome entrada)"
    if token.simbolo == MARCADOR_FIM:
        return f"$ (fim da entrada; linha {token.linha}, coluna {token.coluna})"
    trecho = ""
    if token.lexema and token.lexema != token.simbolo:
        lexema = token.lexema if len(token.lexema) <= 30 else token.lexema[:29] + "…"
        trecho = f' "{lexema}"'
    return f"{token.simbolo}{trecho} (linha {token.linha}, coluna {token.coluna})"


def _descrever_acao(passo: Passo) -> str:
    """Lê γ em δ(q, a, X) = (p, γ) em voz alta: EMPILHA P, DESEMPILHA DIV..."""
    transicao = passo.transicao
    if passo.acao is Acao.EMPILHA:
        return f"EMPILHA {transicao.empilha[0]}"
    if passo.acao is Acao.DESEMPILHA:
        return f"DESEMPILHA {transicao.topo}"
    if passo.acao is Acao.MANTEM:
        return "MANTÉM (a pilha não muda)"
    return f"SUBSTITUI {transicao.topo} por {formatar_pilha_linha(transicao.empilha)}"


def _titulo_de_bloco(texto: str, usar_cor: bool) -> str:
    """Linha ``── Passo 2 de 6 ─────...`` que separa os blocos do modo passo a passo."""
    titulo = f"── {texto} "
    return colorir(titulo + "─" * max(3, 58 - len(titulo)), "ciano", usar_cor)


def _fita_com_cabecote(fita: Sequence[Token], posicao: int, usar_cor: bool) -> list[str]:
    """As duas linhas ``Fita:`` e ``^``, alinhadas pelo rótulo."""
    linha_fita, linha_cabecote = desenhar_fita(fita, posicao, usar_cor).split("\n")
    return [f"Fita:   {linha_fita}", f"        {linha_cabecote}"]


def formatar_passo_detalhado(passo: Passo, fita: Sequence[Token], total: int,
                             usar_cor: bool = False) -> str:
    """Um movimento (q, aw, Xβ) ⊢ (p, w, γβ) em detalhe (modos ``--passo`` e
    ``--atraso``).

    Mostra a fita com o cabeçote sobre a (configuração antes), o estado q, o
    topo X, a transição δ(q, a, X) = (p, γ) aplicada, o efeito na pilha e a pilha
    γβ desenhada depois do movimento.
    """
    antes = passo.antes
    acao = colorir(_descrever_acao(passo), COR_DA_ACAO[passo.acao], usar_cor)
    return "\n".join([
        _titulo_de_bloco(f"Passo {passo.numero} de {total}", usar_cor),
        *_fita_com_cabecote(fita, antes.posicao, usar_cor),
        f"Estado: {antes.estado}    Lê: {_descrever_leitura(passo.token)}    "
        f"Topo: {_topo(antes.pilha)}",
        f"Transição: {passo.transicao}    →  {acao}",
        "",
        "Pilha:",
        desenhar_pilha(passo.depois.pilha, usar_cor),
    ])


def formatar_travamento(resultado: Resultado, usar_cor: bool = False) -> str:
    """Bloco final do modo passo a passo numa rejeição: a configuração (q, aw, Xβ)
    em que δ(q, a, X) não está definida e, portanto, o APD trava."""
    falha = resultado.falha
    if falha is None:
        return ""
    configuracao = falha.configuracao
    return "\n".join([
        _titulo_de_bloco("O APD travou", usar_cor),
        *_fita_com_cabecote(resultado.entrada, configuracao.posicao, usar_cor),
        f"Estado: {configuracao.estado}    Lê: {_descrever_leitura(falha.token)}    "
        f"Topo: {_topo(configuracao.pilha)}",
        colorir(_descrever_travamento(falha), "vermelho", usar_cor),
    ])


# --------------------------------------------------------------------------- resultado


def apontar_erro(texto: str, linha: int, coluna: int, rotulo: str = "") -> str:
    """Mostra a linha ``linha`` do texto, com o número na margem, e um ``^`` embaixo
    da coluna ``coluna`` (ambas começam em 1, como nos ``Token``).

    As tabulações antes da coluna são copiadas para a linha do ``^``, que assim
    fica alinhado. Se a coluna passar do fim da linha (o ``$`` fica logo depois do
    último caractere), o ``^`` aparece logo depois do último caractere.
    """
    linhas = texto.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    conteudo = linhas[linha - 1] if 1 <= linha <= len(linhas) else ""
    antes_do_erro = conteudo[:max(coluna - 1, 0)]
    recuo = "".join("\t" if caractere == "\t" else " " for caractere in antes_do_erro)
    seta = f"^ {rotulo}" if rotulo else "^"
    return f"{linha:>6} │ {conteudo}\n{'':>6} │ {recuo}{seta}"


def encontrar_abertura_pendente(resultado: Resultado) -> Token | None:
    """Acha o token que empilhou o símbolo que ficou no topo, sem fechamento.

    Procura em ``resultado.passos`` (sem reaplicar δ) o último ``EMPILHA`` cuja
    pilha depois tem o topo pendente **e** a mesma altura da pilha final: foi esse
    movimento que pôs ali o símbolo que nunca saiu. Devolve ``None`` se não houver.
    """
    if resultado.falha is None or not resultado.falha.configuracao.pilha:
        return None
    pendente = resultado.falha.configuracao.pilha
    for passo in reversed(resultado.passos):
        depois = passo.depois.pilha
        if (passo.acao is Acao.EMPILHA and len(depois) == len(pendente)
                and depois[0] == pendente[0]):
            return passo.token
    return None


def _apontar_falha(resultado: Resultado, texto: str) -> list[str]:
    """Trechos do texto com ``^`` onde o APD travou.

    Quando ele trava no ``$`` (pilha não vazia ao fim da entrada), aponta o fim do
    texto e também onde foi aberto o símbolo que ficou pendente no topo.
    """
    token = resultado.falha.token
    if token is None:
        return []
    if token.simbolo != MARCADOR_FIM:
        return ["", apontar_erro(texto, token.linha, token.coluna)]
    trechos = ["", apontar_erro(texto, token.linha, token.coluna, "fim da entrada ($)")]
    abertura = encontrar_abertura_pendente(resultado)
    if abertura is not None:
        trechos.append(apontar_erro(texto, abertura.linha, abertura.coluna,
                                    f"'{abertura.simbolo}' aberto aqui"))
    return trechos


def formatar_resultado(resultado: Resultado, texto: str, usar_cor: bool = False) -> str:
    """Veredito da computação.

    ACEITA quando (q0, w, Z0) ⊢* (p, ε, α) com p ∈ F (aceitação por estado final).
    REJEITADA traz o motivo (``falha.tipo.value`` e ``falha.mensagem``, escritos pelo
    diagnóstico) e o trecho do texto com ``^`` na linha e na coluna do problema.
    """
    if resultado.aceita:
        estado = resultado.configuracao_final.estado
        linhas = [colorir(f"✔ ACEITA: a fita foi consumida e o estado {estado} ∈ F.",
                          "verde", usar_cor)]
        entrada = resultado.entrada
        if len(entrada) == 1 and entrada[0].simbolo == MARCADOR_FIM and resultado.passos:
            linhas.append(f"  Entrada vazia: a fita é só o marcador $ e "
                          f"{resultado.passos[0].transicao} já leva a F "
                          f"(a palavra vazia ε pertence à linguagem).")
        return "\n".join(linhas)

    falha = resultado.falha
    linhas = [colorir(f"✘ REJEITADA: {falha.tipo.value}", "vermelho", usar_cor),
              f"  {falha.mensagem}"]
    linhas += _apontar_falha(resultado, texto)
    return "\n".join(linhas)


def formatar_erro_lexico(erro: ErroLexico, texto: str, usar_cor: bool = False) -> str:
    """Erro do tokenizador: o texto nem virou fita de símbolos de Σ, então o APD
    não chegou a executar nenhum movimento."""
    return "\n".join([
        colorir(f"✘ ERRO LÉXICO: {erro}", "vermelho", usar_cor),
        "  O texto não pôde ser transformado em fita, então o APD nem começou.",
        "",
        apontar_erro(texto, erro.linha, erro.coluna),
    ])


def formatar_definicao(apd: APD) -> str:
    """A 7-tupla M = (Q, Σ, Γ, δ, q0, Z0, F) seguida da tabela δ numerada, na
    ordem do JSON."""
    transicoes = apd.tabela_transicoes()
    linhas = [apd.tupla_formal()]
    if apd.descricao:
        linhas.append(f"  ({apd.descricao})")
    linhas += ["", f"Tabela δ ({len(transicoes)} transições):"]
    linhas += [f"{numero:>3}  {transicao}" for numero, transicao in enumerate(transicoes, 1)]
    return "\n".join(linhas)


def formatar_menu(nome_automato: str | None, caminho: str | None, modo: str,
                  usar_cor: bool = False) -> str:
    """Tela do menu interativo: o título, o autômato e o modo atuais e as opções."""
    largura = 50
    titulo = ["Validador de estruturas aninhadas com APD", "M = (Q, Σ, Γ, δ, q0, Z0, F)"]
    caixa = [f"╔{'═' * largura}╗",
             *[f"║   {linha.ljust(largura - 3)}║" for linha in titulo],
             f"╚{'═' * largura}╝"]
    atual = f"{nome_automato}   [{caminho}]" if nome_automato else "(nenhum carregado)"
    return "\n".join([
        *[colorir(linha, "ciano", usar_cor) for linha in caixa],
        f"Autômato atual: {atual}",
        f"Modo de exibição: {modo}",
        "",
        *[f"  {numero}) {texto}" for numero, texto in OPCOES_DO_MENU],
    ])


# =========================================================================== interação

MODOS = ("completo", "passo a passo", "animado")
"""Modos de exibição da computação (opção 6 do menu, ``--passo`` e ``--atraso``)."""

ATRASO_PADRAO = 0.4
"""Segundos entre dois passos no modo animado, se ``--atraso`` não for dado."""

OPCOES_DO_MENU = (
    ("1", "Escolher autômato"),
    ("2", "Digitar uma cadeia"),
    ("3", "Carregar arquivo"),
    ("4", "Ver definição formal"),
    ("5", "Abrir interface gráfica"),
    ("6", "Alternar modo de exibição (completo / passo a passo / animado)"),
    ("0", "Sair"),
)

_RAIZ_PROJETO = Path(__file__).resolve().parent.parent


def preparar_terminal() -> None:
    """Liga as sequências ANSI no console do Windows e força UTF-8 (δ, ε, Σ, setas)."""
    if os.name == "nt":
        os.system("")                     # ativa o processamento de cores ANSI
    for fluxo in (sys.stdout, sys.stderr, sys.stdin):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def cores_ativas(sem_cor: bool) -> bool:
    """Usa cores só num terminal de verdade e sem ``--sem-cor`` (saída redirecionada
    para arquivo fica sem nenhuma sequência ``\\033[``)."""
    return not sem_cor and sys.stdout.isatty()


def _avisar(mensagem: str) -> None:
    """Mensagem de erro amigável (sem traceback), na saída de erro."""
    print(mensagem, file=sys.stderr)


# --------------------------------------------------------------------------- argparse


class _FormatadorDeAjuda(argparse.RawDescriptionHelpFormatter):
    """Formatador do ``--help`` com o rótulo "uso:" em português."""

    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, "uso: " if prefix is None else prefix)


class _ParserEmPortugues(argparse.ArgumentParser):
    """``ArgumentParser`` cujos erros de uso saem em português (código 2)."""

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: erro: {message}\n")


def _segundos(valor: str) -> float:
    """Tipo do ``--atraso``: um número de segundos maior ou igual a zero."""
    try:
        segundos = float(valor)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{valor}' não é um número de segundos") from None
    if segundos < 0:
        raise argparse.ArgumentTypeError("o atraso não pode ser negativo")
    return segundos


def criar_parser() -> argparse.ArgumentParser:
    """Opções de linha de comando de docs/ARQUITETURA.md §10."""
    parser = _ParserEmPortugues(
        prog="python -m apd",
        description="Valida estruturas aninhadas (tags XML/HTML e expressões) com um\n"
                    "Autômato com Pilha Determinístico. Sem opções, abre o menu.",
        epilog="exemplos:\n"
               '  python -m apd -a xml_tags -e "<div><p>oi</p></div>"\n'
               "  python -m apd -a expressoes -f exemplos/expressoes/valida_01.txt --passo\n"
               "  python -m apd -a expressoes --definicao\n\n"
               "códigos de saída: 0 aceita; 1 rejeitada ou erro léxico; "
               "2 erro de uso, arquivo ou autômato inválido",
        formatter_class=_FormatadorDeAjuda,
        add_help=False,
    )
    opcoes = parser.add_argument_group("opções")
    opcoes.add_argument("-a", "--automato", metavar="CAMINHO",
                        help="JSON do autômato ou só o nome (xml_tags, expressoes)")
    opcoes.add_argument("-e", "--entrada", metavar="TEXTO", help="texto a validar")
    opcoes.add_argument("-f", "--arquivo", metavar="CAMINHO",
                        help="lê o texto a validar de um arquivo (UTF-8)")
    opcoes.add_argument("--passo", action="store_true",
                        help="pausa a cada passo (Enter avança, q para)")
    opcoes.add_argument("--atraso", type=_segundos, metavar="SEGUNDOS",
                        help="animação: mostra um passo a cada SEGUNDOS")
    opcoes.add_argument("--definicao", action="store_true",
                        help="mostra M = (Q, Σ, Γ, δ, q0, Z0, F) e a tabela δ")
    opcoes.add_argument("--sem-cor", action="store_true", help="desliga as cores ANSI")
    opcoes.add_argument("--gui", action="store_true", help="abre a interface gráfica")
    opcoes.add_argument("-h", "--help", action="help", help="mostra esta ajuda e sai")
    return parser


def _conferir_combinacoes(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    """Erros de uso que o argparse sozinho não pega (saem com código 2)."""
    if args.entrada is not None and args.arquivo is not None:
        parser.error("use -e/--entrada ou -f/--arquivo, não os dois")
    if (args.entrada is not None or args.arquivo is not None) and args.automato is None:
        parser.error("-e/--entrada e -f/--arquivo precisam de -a/--automato "
                     "(ex.: -a xml_tags)")


def _modo_inicial(args: argparse.Namespace) -> str:
    """``--passo`` vence ``--atraso``; sem nenhum dos dois, a tabela completa."""
    if args.passo:
        return "passo a passo"
    if args.atraso is not None:
        return "animado"
    return "completo"


# --------------------------------------------------------------------------- arquivos


def resolver_automato(valor: str) -> Path:
    """Aceita o caminho do JSON ou só o nome (``xml_tags``, ``expressoes``),
    procurado em ``listar_automatos()``."""
    caminho = Path(valor)
    if caminho.is_file():
        return caminho
    for candidato in listar_automatos():
        if valor in (candidato.stem, candidato.name):
            return candidato
    return caminho  # carregar_apd explica que o arquivo não existe


def ler_arquivo(caminho: str | Path) -> str:
    """Lê o texto a validar em UTF-8 (aceita BOM); levanta ``ValueError`` com uma
    mensagem amigável se o arquivo não existir ou não puder ser lido."""
    try:
        return Path(caminho).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise ValueError(f"Arquivo '{caminho}' não encontrado.") from None
    except UnicodeDecodeError:
        raise ValueError(f"Arquivo '{caminho}' não está codificado em UTF-8.") from None
    except OSError as erro:
        raise ValueError(f"Arquivo '{caminho}' não pôde ser lido "
                         f"({erro.strerror or erro}).") from None


def _caminho_para_exibir(caminho: Path) -> str:
    """Caminho relativo à pasta atual, quando possível (``automatos/xml_tags.json``)."""
    try:
        return caminho.resolve().relative_to(Path.cwd()).as_posix()
    except ValueError:
        return caminho.as_posix()


def _nomes_disponiveis() -> str:
    """Nomes curtos aceitos em ``-a``, para a dica de erro."""
    return ", ".join(caminho.stem for caminho in listar_automatos()) or "nenhum"


# --------------------------------------------------------------------------- execução


def validar_texto(apd: APD, texto: str, modo: str = "completo",
                  atraso: float = ATRASO_PADRAO, usar_cor: bool = False) -> int:
    """tokenizar → ``APD.executar`` → exibe o ``Resultado``. Devolve 0 se aceita,
    1 se rejeitada ou com erro léxico.

    A CLI só reexibe ``resultado.passos``: quem aplica δ é o núcleo.
    """
    try:
        fita = tokenizar(texto, apd.tokenizador)
    except ErroLexico as erro:
        print(formatar_erro_lexico(erro, texto, usar_cor))
        return 1

    resultado = apd.executar(fita)
    print(formatar_cabecalho_execucao(apd.nome, fita, usar_cor))
    print()
    if modo == "completo":
        print(formatar_tabela_passos(resultado, usar_cor))
    else:
        exibir_passo_a_passo(resultado, modo, atraso, usar_cor)
    print()
    print(formatar_resultado(resultado, texto, usar_cor))
    return 0 if resultado.aceita else 1


def exibir_passo_a_passo(resultado: Resultado, modo: str, atraso: float,
                         usar_cor: bool) -> None:
    """Mostra um movimento ⊢ por vez: espera o Enter (``passo a passo``) ou
    ``atraso`` segundos (``animado``). Na rejeição, o último bloco é o travamento."""
    total = len(resultado.passos)
    blocos = [formatar_passo_detalhado(passo, resultado.entrada, total, usar_cor)
              for passo in resultado.passos]
    if resultado.falha is not None:
        blocos.append(formatar_travamento(resultado, usar_cor))

    for indice, bloco in enumerate(blocos):
        if indice > 0:
            print()
        print(bloco)
        if indice == len(blocos) - 1:
            break
        if modo == "animado":
            time.sleep(atraso)
        elif not _esperar_enter():
            print("(exibição interrompida: indo direto ao resultado)")
            break


def _esperar_enter() -> bool:
    """Pausa do ``--passo``: Enter continua; ``q`` (ou fim da entrada) para."""
    try:
        resposta = input("[Enter] próximo passo   [q] parar ")
    except EOFError:
        return False
    return resposta.strip().lower() != "q"


def abrir_gui() -> int:
    """Abre a interface gráfica (issue #8).

    ``apd.gui`` só é importado aqui dentro: assim a CLI funciona mesmo sem a GUI
    (ou sem tkinter) instalada.
    """
    try:
        from apd.gui import main as main_gui
    except ImportError as erro:
        if getattr(erro, "name", None) == "apd.gui":
            _avisar("A interface gráfica ainda não está disponível (issue #8).")
        else:
            _avisar(f"Não foi possível abrir a interface gráfica ({erro}).")
        return 2
    codigo = main_gui()
    return codigo if isinstance(codigo, int) else 0


def _executar_linha_de_comando(args: argparse.Namespace, modo: str, atraso: float,
                               usar_cor: bool) -> int:
    """Modo não interativo: ``-a`` com ``-e``, ``-f`` e/ou ``--definicao``."""
    try:
        caminho = resolver_automato(args.automato)
        apd = carregar_apd(caminho)
    except DefinicaoInvalidaError as erro:
        _avisar(f"Não foi possível carregar o autômato: {erro}")
        _avisar(f"Autômatos disponíveis: {_nomes_disponiveis()} "
                f"(ou o caminho de um arquivo .json).")
        return 2

    if args.definicao:
        print(formatar_definicao(apd))
    if args.entrada is None and args.arquivo is None:
        if args.definicao:
            return 0
        return menu_interativo(usar_cor, modo, atraso, caminho)

    if args.arquivo is not None:
        try:
            texto = ler_arquivo(args.arquivo)
        except ValueError as erro:
            _avisar(str(erro))
            return 2
    else:
        texto = args.entrada
    if args.definicao:
        print()
    return validar_texto(apd, texto, modo, atraso, usar_cor)


# --------------------------------------------------------------------------- menu


@dataclass
class Sessao:
    """O que o menu lembra entre uma opção e outra."""

    usar_cor: bool
    modo: str = "completo"
    atraso: float = ATRASO_PADRAO
    caminho: Path | None = None
    apd: APD | None = None


def _carregar_na_sessao(sessao: Sessao, caminho: Path, avisar: bool = True) -> None:
    """Carrega o APD do JSON; se a definição for inválida, mantém o anterior."""
    try:
        sessao.apd = carregar_apd(caminho)
    except DefinicaoInvalidaError as erro:
        print(f"Não foi possível carregar o autômato: {erro}")
        return
    sessao.caminho = caminho
    if avisar:
        print(f"Autômato carregado: {sessao.apd.nome}")


def _pausar() -> None:
    """Espera o Enter antes de redesenhar o menu."""
    input("\nPressione Enter para voltar ao menu ")


def _exige_automato(sessao: Sessao) -> bool:
    """As opções 2, 3 e 4 precisam de um autômato carregado."""
    if sessao.apd is None:
        print("Nenhum autômato carregado. Use a opção 1.")
        return False
    return True


def _opcao_escolher_automato(sessao: Sessao) -> None:
    """Opção 1: lista ``automatos/*.json`` pelo nome e troca o autômato atual."""
    caminhos = listar_automatos()
    if not caminhos:
        print("Nenhum autômato encontrado na pasta automatos/.")
        return
    for numero, caminho in enumerate(caminhos, 1):
        try:
            nome = carregar_apd(caminho).nome
        except DefinicaoInvalidaError:
            nome = f"{caminho.stem} (definição inválida)"
        print(f"  {numero}) {nome}   [{_caminho_para_exibir(caminho)}]")
    escolha = input("Número do autômato (Enter mantém o atual): ").strip()
    if not escolha:
        return
    if escolha.isdigit() and 1 <= int(escolha) <= len(caminhos):
        _carregar_na_sessao(sessao, caminhos[int(escolha) - 1])
    else:
        print(f"Número inválido: '{escolha}'.")


def _opcao_digitar_cadeia(sessao: Sessao) -> None:
    """Opção 2: valida uma cadeia de uma linha (Enter sozinho = entrada vazia)."""
    if not _exige_automato(sessao):
        return
    texto = input("Cadeia: ")
    print()
    validar_texto(sessao.apd, texto, sessao.modo, sessao.atraso, sessao.usar_cor)
    _pausar()


def _pasta_de_exemplos(sessao: Sessao) -> Path:
    """``exemplos/xml`` ou ``exemplos/expressoes``, conforme o tokenizador do APD."""
    nome = "xml" if sessao.apd.tokenizador == "xml" else "expressoes"
    for base in (Path("exemplos"), _RAIZ_PROJETO / "exemplos"):
        if (base / nome).is_dir():
            return base / nome
    return Path("exemplos") / nome


def _opcao_carregar_arquivo(sessao: Sessao) -> None:
    """Opção 3: valida um arquivo (bom para XML de várias linhas).

    Lista os exemplos do autômato atual; aceita o número da lista ou um caminho.
    """
    if not _exige_automato(sessao):
        return
    exemplos = sorted(arquivo for arquivo in _pasta_de_exemplos(sessao).glob("*")
                      if arquivo.is_file())
    for numero, arquivo in enumerate(exemplos, 1):
        print(f"  {numero}) {_caminho_para_exibir(arquivo)}")
    sugestao = _caminho_para_exibir(exemplos[0]) if exemplos else "exemplos/xml/valido_01.xml"
    escolha = input(f"Arquivo (número da lista ou caminho, ex.: {sugestao}): ").strip()
    if not escolha:
        return
    if escolha.isdigit() and 1 <= int(escolha) <= len(exemplos):
        escolha = exemplos[int(escolha) - 1]
    try:
        texto = ler_arquivo(escolha)
    except ValueError as erro:
        print(erro)
        return
    print(f"\nArquivo: {_caminho_para_exibir(Path(escolha))}")
    validar_texto(sessao.apd, texto, sessao.modo, sessao.atraso, sessao.usar_cor)
    _pausar()


def _opcao_ver_definicao(sessao: Sessao) -> None:
    """Opção 4: a 7-tupla e a tabela δ do autômato atual."""
    if not _exige_automato(sessao):
        return
    print(formatar_definicao(sessao.apd))
    _pausar()


def _opcao_abrir_gui(sessao: Sessao) -> None:
    """Opção 5: abre a GUI; se ela não existir, avisa e volta ao menu."""
    abrir_gui()


def _opcao_alternar_modo(sessao: Sessao) -> None:
    """Opção 6: completo → passo a passo → animado → completo."""
    sessao.modo = MODOS[(MODOS.index(sessao.modo) + 1) % len(MODOS)]
    print(f"Modo de exibição: {_descrever_modo(sessao)}")


def _descrever_modo(sessao: Sessao) -> str:
    """Nome do modo atual; no animado, com o atraso entre os passos."""
    if sessao.modo == "animado":
        return f"animado ({sessao.atraso:g} s por passo)"
    return sessao.modo


_ACOES_DO_MENU = {
    "1": _opcao_escolher_automato,
    "2": _opcao_digitar_cadeia,
    "3": _opcao_carregar_arquivo,
    "4": _opcao_ver_definicao,
    "5": _opcao_abrir_gui,
    "6": _opcao_alternar_modo,
}


AUTOMATO_INICIAL = "xml_tags"
"""Nome (sem .json) do autômato com que o menu abre quando não se passa ``-a``."""


def escolher_automato_inicial(automatos: Sequence[Path]) -> Path | None:
    """Autômato com que o menu começa: ``AUTOMATO_INICIAL`` se estiver na lista;
    senão, o primeiro da lista (ou ``None`` se não houver nenhum)."""
    for caminho in automatos:
        if caminho.stem == AUTOMATO_INICIAL:
            return caminho
    return automatos[0] if automatos else None


def menu_interativo(usar_cor: bool, modo: str = "completo", atraso: float = ATRASO_PADRAO,
                    caminho_inicial: Path | None = None) -> int:
    """Menu em laço até "0) Sair". Começa com o autômato dado em ``-a`` ou, sem ele,
    com o de tags XML (``AUTOMATO_INICIAL``), o foco da demonstração. ``Ctrl+C`` ou fim
    da entrada também saem, sem traceback."""
    sessao = Sessao(usar_cor, modo, atraso)
    try:
        automatos = listar_automatos()
        inicial = caminho_inicial or escolher_automato_inicial(automatos)
        if inicial is not None:
            _carregar_na_sessao(sessao, inicial, avisar=False)
        while True:
            nome = sessao.apd.nome if sessao.apd else None
            caminho = _caminho_para_exibir(sessao.caminho) if sessao.caminho else None
            print()
            print(formatar_menu(nome, caminho, _descrever_modo(sessao), usar_cor))
            opcao = input("\nOpção: ").strip()
            if opcao == "0":
                break
            acao = _ACOES_DO_MENU.get(opcao)
            if acao is None:
                print(f"Opção inválida: '{opcao}'. Escolha um número de 0 a 6.")
                continue
            acao(sessao)
    except (KeyboardInterrupt, EOFError):
        print()
    print("Até mais!")
    return 0


# --------------------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada de ``python -m apd``; devolve o código de saída.

    Sem ``-a``/``-e``/``-f``/``--gui``, abre o menu interativo. Códigos: 0 aceita;
    1 rejeitada ou erro léxico; 2 erro de uso, arquivo inexistente ou
    ``DefinicaoInvalidaError``.
    """
    preparar_terminal()
    parser = criar_parser()
    args = parser.parse_args(argv)
    _conferir_combinacoes(parser, args)
    usar_cor = cores_ativas(args.sem_cor)
    modo = _modo_inicial(args)
    atraso = ATRASO_PADRAO if args.atraso is None else args.atraso
    try:
        if args.gui:
            return abrir_gui()
        if args.automato is None:
            return menu_interativo(usar_cor, modo, atraso)
        return _executar_linha_de_comando(args, modo, atraso, usar_cor)
    except KeyboardInterrupt:
        print("\nInterrompido.")
        return 130
