"""Diagnóstico das rejeições do APD, derivado somente da função de transição δ.

Um APD M = (Q, Σ, Γ, δ, q0, Z0, F) rejeita a entrada em dois casos:

* **trava**: na configuração (q, aw, Xβ), δ(q, a, X) é indefinida (e também não
  existe δ(q, ε, X)), então não há movimento ⊢ possível; ou
* **para fora de F**: a fita foi toda consumida e o estado q não é de aceitação.

Quando isso acontece, o núcleo (``APD.executar``, em apd/automato.py) chama
``diagnosticar(apd, configuracao, token)``, que devolve uma ``Falha`` com o motivo e
uma mensagem pronta em português, apontando linha e coluna do símbolo que não pôde
ser lido (docs/ARQUITETURA.md §9).

O ponto central é que o diagnóstico é **deduzido de δ** e da configuração em que o
APD parou; não há nenhuma regra específica de XML ou de expressões. Por exemplo,
"fechamento incompatível" significa "existe uma transição que lê ``a`` e
desempilha, mas para outro topo", e o fechamento esperado é "o símbolo que
desempilharia o topo atual". Por isso o mesmo código explica os erros de qualquer
APD carregado: ele depende só de M, não da linguagem.

Do APD, este módulo usa apenas a API pública: ``transicao()``,
``tabela_transicoes()``, ``alfabeto_entrada``, ``estados_finais``,
``simbolo_inicial_pilha`` e ``rotulos_pilha``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from apd.modelos import MARCADOR_FIM, Configuracao, Falha, TipoFalha, Token

if TYPE_CHECKING:  # só para o editor/verificador de tipos; não roda de verdade
    from apd.automato import APD

__all__ = ["diagnosticar"]

_SIMBOLO_EPSILON = "ε"


def diagnosticar(apd: APD, configuracao: Configuracao, token: Token | None) -> Falha:
    """Explica por que o APD rejeitou a entrada na ``configuracao`` (q, w, Xβ) dada.

    O APD trava quando δ(q, a, X) é indefinida para o estado q, o símbolo lido a
    (``token.simbolo``; ``token=None`` quando a fita acabou) e o topo X
    (``configuracao.pilha[0]``). As regras são aplicadas nesta ordem, e a primeira
    que valer decide o tipo da falha:

    1. a fita acabou (``token is None``) e q ∉ F → ``ESTADO_NAO_FINAL``;
    2. a ∉ Σ → ``SIMBOLO_FORA_DO_ALFABETO``;
    3. a é o marcador de fim ``$`` e X ≠ Z0 → ``PILHA_NAO_VAZIA`` (ainda há
       símbolos abertos e nunca fechados);
    4. existe δ(q, a, Y) que desempilha para algum Y ≠ X, ou seja, ``a`` é um
       fechamento, mas não do topo atual:

       a. se X = Z0 → ``FECHAMENTO_SEM_ABERTURA`` (nada foi aberto);
       b. senão → ``FECHAMENTO_INCOMPATIVEL``, citando o fechamento esperado, que
          também vem de δ: o símbolo b tal que δ(q, b, X) desempilha;

    5. qualquer outro caso → ``SEM_TRANSICAO``.

    Com a pilha vazia não existe topo X e, logo, nenhuma δ(q, a, X) aplicável:
    depois das regras 1 e 2 o resultado é direto ``SEM_TRANSICAO``.

    A ``Falha`` devolvida carrega a mesma ``configuracao`` e o mesmo ``token``
    recebidos.
    """
    q = configuracao.estado

    # Regra 1: (q, ε, γ) com q ∉ F; a fita acabou fora de um estado de aceitação.
    if token is None and q not in apd.estados_finais:
        mensagem = (f"A entrada terminou no estado {q}, que não é de aceitação "
                    f"(F = {_conjunto(apd.estados_finais)}).")
        return Falha(TipoFalha.ESTADO_NAO_FINAL, mensagem, configuracao, token)

    # Regra 2: a ∉ Σ; nenhuma δ(q, a, X) pode existir para um símbolo fora de Σ.
    if token is not None and token.simbolo not in apd.alfabeto_entrada:
        mensagem = (f"Símbolo '{token.simbolo}' {_posicao(token)} não pertence ao "
                    f"alfabeto de entrada Σ.")
        return Falha(TipoFalha.SIMBOLO_FORA_DO_ALFABETO, mensagem, configuracao, token)

    # Sem topo X não há δ(q, a, X) a consultar (e pilha[0] nem existe).
    if not configuracao.pilha:
        return Falha(TipoFalha.SEM_TRANSICAO,
                     "Não existe transição: a pilha está vazia.", configuracao, token)

    topo = configuracao.pilha[0]
    z0 = apd.simbolo_inicial_pilha

    if token is not None:
        simbolo = token.simbolo

        # Regra 3: o $ chegou com algo acima de Z0, ou seja, aberto e nunca fechado.
        if simbolo == MARCADOR_FIM and topo != z0:
            pendentes = len(configuracao.pilha) - 1  # não conta o Z0 do fundo
            unidade = "símbolo pendente" if pendentes == 1 else "símbolos pendentes"
            mensagem = (f"Pilha não vazia ao fim da entrada: '{_rotulo(apd, topo)}' foi "
                        f"aberto e nunca fechado ({pendentes} {unidade}).")
            return Falha(TipoFalha.PILHA_NAO_VAZIA, mensagem, configuracao, token)

        # Regra 4: δ sabe desempilhar com a, mas só para outro topo Y ≠ X.
        if _desempilha_com_outro_topo(apd, q, simbolo, topo):
            if topo == z0:
                mensagem = (f"'{simbolo}' {_posicao(token)} fecha algo que nunca foi "
                            f"aberto: a pilha está vazia.")
                return Falha(TipoFalha.FECHAMENTO_SEM_ABERTURA, mensagem,
                             configuracao, token)
            esperado = _fechamento_esperado(apd, q, topo)
            if esperado is None:
                complemento = "nenhum fechamento é possível com este topo."
            else:
                complemento = f"era esperado '{esperado}'."
            mensagem = (f"'{simbolo}' {_posicao(token)} é incompatível com o topo da "
                        f"pilha '{_rotulo(apd, topo)}': {complemento}")
            return Falha(TipoFalha.FECHAMENTO_INCOMPATIVEL, mensagem, configuracao, token)

    # Regra 5: δ(q, a, X) simplesmente não está definida (a = ε se a fita acabou).
    lido = _SIMBOLO_EPSILON if token is None else token.simbolo
    mensagem = f"Não existe transição δ({q}, {lido}, {topo})."
    return Falha(TipoFalha.SEM_TRANSICAO, mensagem, configuracao, token)


# ---------------------------------------------------------------------- auxiliares


def _rotulo(apd: APD, simbolo: str) -> str:
    """Texto amigável de um símbolo de Γ (ex.: ``DIV`` → ``<div>``).

    Usa ``apd.rotulos_pilha`` quando há rótulo; sem rótulo, mostra o próprio símbolo.
    """
    return apd.rotulos_pilha.get(simbolo, simbolo)


def _posicao(token: Token) -> str:
    """Posição do token no texto original, no formato ``(linha 4, coluna 7)``."""
    return f"(linha {token.linha}, coluna {token.coluna})"


def _desempilha_com_outro_topo(apd: APD, estado: str, simbolo: str, topo: str) -> bool:
    """Diz se existe δ(q, a, Y) = (p, ε) para algum Y diferente do topo X atual.

    Em termos da linguagem, ``a`` é um "fechamento": há uma transição que, lendo
    ``a`` no estado q, só desempilha (γ = ε). Se ela existe para outro topo Y mas
    δ(q, a, X) não existe, o APD travou porque ``a`` fecha algo diferente de X.
    """
    return any(
        t.origem == estado and t.le == simbolo and t.topo != topo and t.empilha == ()
        for t in apd.tabela_transicoes()
    )


def _fechamento_esperado(apd: APD, estado: str, topo: str) -> str | None:
    """Símbolo b que fecharia o topo X: o primeiro com δ(q, b, X) = (p, ε).

    Percorre δ na ordem de ``tabela_transicoes()`` (a do JSON) e ignora
    ε-transições (b = ε não é um símbolo que o usuário possa escrever). Devolve
    ``None`` se nenhum símbolo desempilha X a partir de q.
    """
    for t in apd.tabela_transicoes():
        if t.origem == estado and t.topo == topo and t.le is not None and t.empilha == ():
            return t.le
    return None


def _conjunto(elementos: set[str]) -> str:
    """Notação de conjunto ``{a, b}``, ordenada com ``sorted()`` para ser estável.

    O conjunto vazio é escrito ∅ (ex.: F = ∅), como em ``APD.tupla_formal``.
    """
    if not elementos:
        return "∅"
    return "{" + ", ".join(sorted(elementos)) + "}"
