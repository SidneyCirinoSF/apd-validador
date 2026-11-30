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

Este módulo começa pelas **funções puras de formatação**: recebem dados e devolvem
``str``, sem ``print`` nem ``input``. São elas que ``tests/test_cli.py`` testa.
"""

from __future__ import annotations

from collections.abc import Sequence

from apd.automato import APD
from apd.modelos import (
    MARCADOR_FIM,
    Acao,
    ErroLexico,
    Falha,
    Passo,
    Resultado,
    Token,
)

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
