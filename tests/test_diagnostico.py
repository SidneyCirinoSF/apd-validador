"""Testes do diagnóstico das rejeições (apd/diagnostico.py).

Os APDs são montados aqui mesmo, sem depender dos JSON de automatos/: um de
expressões com Σ = {(, ), [, ], {, }, x, $} e Γ = {Z0, PAR, COL, CHA}, e um pequeno
de XML com as tags ``div`` e ``p``. Cada teste chama ``diagnosticar`` diretamente com
a configuração em que o APD travou, conferindo o tipo da falha e a mensagem exata.
"""

from __future__ import annotations

import unittest

from apd.automato import APD
from apd.diagnostico import diagnosticar
from apd.modelos import Configuracao, TipoFalha, Token, Transicao

PARES = [("(", ")", "PAR"), ("[", "]", "COL"), ("{", "}", "CHA")]


def apd_expressoes(rotulos: bool = True) -> APD:
    """APD de expressões balanceadas; ``rotulos=False`` tira os rótulos de Γ."""
    gama = ["Z0"] + [y for _, _, y in PARES]
    t = []
    for abre, _, y in PARES:
        t += [Transicao("q0", abre, x, "q0", (y, x)) for x in gama]
    t += [Transicao("q0", fecha, y, "q0", ()) for _, fecha, y in PARES]
    t += [Transicao("q0", "x", x, "q0", (x,)) for x in gama]
    t.append(Transicao("q0", "$", "Z0", "qf", ("Z0",)))
    sigma = {s for a, f, _ in PARES for s in (a, f)} | {"x", "$"}
    rot = {"Z0": "fundo da pilha", "PAR": "(", "COL": "[", "CHA": "{"} if rotulos else None
    return APD("expr", {"q0", "qf"}, sigma, set(gama), t, "q0", "Z0", {"qf"},
               tokenizador="expressao", rotulos_pilha=rot)


def apd_xml() -> APD:
    """APD pequeno de XML com as tags ``div`` (DIV) e ``p`` (P)."""
    tags = [("<div>", "</div>", "DIV"), ("<p>", "</p>", "P")]
    gama = ["Z0", "DIV", "P"]
    t = []
    for abre, _, y in tags:
        t += [Transicao("q0", abre, x, "q0", (y, x)) for x in gama]
    t += [Transicao("q0", fecha, y, "q0", ()) for _, fecha, y in tags]
    t += [Transicao("q0", "#texto", x, "q0", (x,)) for x in gama]
    t.append(Transicao("q0", "$", "Z0", "qf", ("Z0",)))
    sigma = {s for a, f, _ in tags for s in (a, f)} | {"#texto", "$"}
    rot = {"Z0": "fundo da pilha", "DIV": "<div>", "P": "<p>"}
    return APD("xml", {"q0", "qf"}, sigma, set(gama), t, "q0", "Z0", {"qf"},
               tokenizador="xml", rotulos_pilha=rot)


def tok(simbolo: str, linha: int = 1, coluna: int = 1) -> Token:
    """Token cujo lexema é o próprio símbolo."""
    return Token(simbolo, simbolo, linha, coluna)


def config(*pilha: str, estado: str = "q0", posicao: int = 0) -> Configuracao:
    """Configuração (q, w, γ) com o topo em ``pilha[0]``."""
    return Configuracao(estado, posicao, tuple(pilha))


class TestFimDaFita(unittest.TestCase):
    """Regra 1: a fita acabou (token ``None``) fora de um estado final."""

    def test_estado_nao_final(self):
        falha = diagnosticar(apd_expressoes(), config("Z0"), None)
        self.assertEqual(falha.tipo, TipoFalha.ESTADO_NAO_FINAL)
        self.assertEqual(
            falha.mensagem,
            "A entrada terminou no estado q0, que não é de aceitação (F = {qf}).")

    def test_estados_finais_ordenados(self):
        apd = APD("dois finais", {"q0", "qb", "qa"}, {"$"}, {"Z0"},
                  [Transicao("q0", "$", "Z0", "qa", ("Z0",))], "q0", "Z0", {"qb", "qa"})
        falha = diagnosticar(apd, config("Z0"), None)
        self.assertIn("(F = {qa, qb}).", falha.mensagem)

    def test_fita_acabou_em_estado_final_vira_sem_transicao_com_epsilon(self):
        falha = diagnosticar(apd_expressoes(), config("Z0", estado="qf"), None)
        self.assertEqual(falha.tipo, TipoFalha.SEM_TRANSICAO)
        self.assertEqual(falha.mensagem, "Não existe transição δ(qf, ε, Z0).")


class TestForaDoAlfabeto(unittest.TestCase):
    """Regra 2: o símbolo lido não pertence a Σ."""

    def test_simbolo_fora_do_alfabeto(self):
        falha = diagnosticar(apd_xml(), config("DIV", "Z0"), tok("<table>", 3, 5))
        self.assertEqual(falha.tipo, TipoFalha.SIMBOLO_FORA_DO_ALFABETO)
        self.assertEqual(
            falha.mensagem,
            "Símbolo '<table>' (linha 3, coluna 5) não pertence ao alfabeto de entrada Σ.")

    def test_regra_2_vence_a_regra_3(self):
        """Sem $ em Σ, ler $ com topo ≠ Z0 é símbolo fora de Σ, não pilha não vazia."""
        apd = APD("sem fim", {"q0"}, {"(", ")"}, {"Z0", "PAR"},
                  [Transicao("q0", "(", "Z0", "q0", ("PAR", "Z0")),
                   Transicao("q0", ")", "PAR", "q0", ())],
                  "q0", "Z0", {"q0"})
        falha = diagnosticar(apd, config("PAR", "Z0"), tok("$", 1, 2))
        self.assertEqual(falha.tipo, TipoFalha.SIMBOLO_FORA_DO_ALFABETO)
        self.assertEqual(
            falha.mensagem,
            "Símbolo '$' (linha 1, coluna 2) não pertence ao alfabeto de entrada Σ.")


class TestPilhaNaoVazia(unittest.TestCase):
    """Regra 3: o marcador $ chegou com símbolos ainda empilhados acima de Z0."""

    def test_dois_pendentes(self):
        falha = diagnosticar(apd_expressoes(), config("COL", "PAR", "Z0"), tok("$", 1, 3))
        self.assertEqual(falha.tipo, TipoFalha.PILHA_NAO_VAZIA)
        self.assertEqual(
            falha.mensagem,
            "Pilha não vazia ao fim da entrada: '[' foi aberto e nunca fechado "
            "(2 símbolos pendentes).")

    def test_um_pendente_no_singular(self):
        falha = diagnosticar(apd_expressoes(), config("PAR", "Z0"), tok("$", 1, 2))
        self.assertEqual(falha.tipo, TipoFalha.PILHA_NAO_VAZIA)
        self.assertEqual(
            falha.mensagem,
            "Pilha não vazia ao fim da entrada: '(' foi aberto e nunca fechado "
            "(1 símbolo pendente).")


class TestFechamentos(unittest.TestCase):
    """Regra 4: existe δ(q, a, Y) que desempilha, mas para um Y diferente do topo."""

    def test_fechamento_sem_abertura(self):
        falha = diagnosticar(apd_expressoes(), config("Z0"), tok(")", 2, 1))
        self.assertEqual(falha.tipo, TipoFalha.FECHAMENTO_SEM_ABERTURA)
        self.assertEqual(
            falha.mensagem,
            "')' (linha 2, coluna 1) fecha algo que nunca foi aberto: a pilha está vazia.")

    def test_fechamento_incompativel(self):
        falha = diagnosticar(apd_expressoes(), config("COL", "PAR", "Z0"), tok(")", 1, 3))
        self.assertEqual(falha.tipo, TipoFalha.FECHAMENTO_INCOMPATIVEL)
        self.assertEqual(
            falha.mensagem,
            "')' (linha 1, coluna 3) é incompatível com o topo da pilha '[': "
            "era esperado ']'.")

    def test_esperado_vem_do_topo_e_nao_do_simbolo_lido(self):
        falha = diagnosticar(apd_expressoes(), config("PAR", "Z0"), tok("}", 1, 2))
        self.assertEqual(falha.tipo, TipoFalha.FECHAMENTO_INCOMPATIVEL)
        self.assertEqual(
            falha.mensagem,
            "'}' (linha 1, coluna 2) é incompatível com o topo da pilha '(': "
            "era esperado ')'.")

    def test_sem_rotulos_mostra_o_simbolo_de_gama(self):
        falha = diagnosticar(apd_expressoes(rotulos=False), config("COL", "Z0"),
                             tok(")", 1, 2))
        self.assertEqual(falha.tipo, TipoFalha.FECHAMENTO_INCOMPATIVEL)
        self.assertEqual(
            falha.mensagem,
            "')' (linha 1, coluna 2) é incompatível com o topo da pilha 'COL': "
            "era esperado ']'.")

    def test_topo_sem_fechamento_possivel(self):
        """Se nenhum símbolo desempilha o topo X, a mensagem diz isso em vez de inventar."""
        apd = APD("sem fecho", {"q0", "qf"}, {"(", "[", ")", "$"}, {"Z0", "PAR", "COL"},
                  [Transicao("q0", "(", "Z0", "q0", ("PAR", "Z0")),
                   Transicao("q0", "[", "Z0", "q0", ("COL", "Z0")),
                   Transicao("q0", ")", "PAR", "q0", ()),
                   Transicao("q0", "$", "Z0", "qf", ("Z0",))],
                  "q0", "Z0", {"qf"}, rotulos_pilha={"COL": "["})
        falha = diagnosticar(apd, config("COL", "Z0"), tok(")", 1, 2))
        self.assertEqual(falha.tipo, TipoFalha.FECHAMENTO_INCOMPATIVEL)
        self.assertEqual(
            falha.mensagem,
            "')' (linha 1, coluna 2) é incompatível com o topo da pilha '[': "
            "nenhum fechamento é possível com este topo.")

    def test_xml_fechamento_incompativel(self):
        falha = diagnosticar(apd_xml(), config("P", "DIV", "Z0"),
                             Token("</div>", "</div>", 1, 11))
        self.assertEqual(falha.tipo, TipoFalha.FECHAMENTO_INCOMPATIVEL)
        self.assertEqual(
            falha.mensagem,
            "'</div>' (linha 1, coluna 11) é incompatível com o topo da pilha '<p>': "
            "era esperado '</p>'.")

    def test_xml_fechamento_sem_abertura(self):
        falha = diagnosticar(apd_xml(), config("Z0"), tok("</p>", 2, 1))
        self.assertEqual(falha.tipo, TipoFalha.FECHAMENTO_SEM_ABERTURA)
        self.assertEqual(
            falha.mensagem,
            "'</p>' (linha 2, coluna 1) fecha algo que nunca foi aberto: a pilha está vazia.")


class TestSemTransicao(unittest.TestCase):
    """Regra 5 e pilha vazia: δ(q, a, X) não existe e nenhuma regra anterior explica."""

    def test_simbolo_de_sigma_que_nunca_desempilha(self):
        apd = APD("com y", {"q0", "qf"}, {"x", "y", "$"}, {"Z0"},
                  [Transicao("q0", "x", "Z0", "q0", ("Z0",)),
                   Transicao("q0", "$", "Z0", "qf", ("Z0",))],
                  "q0", "Z0", {"qf"})
        falha = diagnosticar(apd, config("Z0"), tok("y", 1, 1))
        self.assertEqual(falha.tipo, TipoFalha.SEM_TRANSICAO)
        self.assertEqual(falha.mensagem, "Não existe transição δ(q0, y, Z0).")

    def test_topo_cru_sem_rotulo(self):
        """Na regra 5 o topo aparece como em δ (``PAR``), não com o rótulo."""
        apd = APD("x só com Z0", {"q0", "qf"}, {"(", "x", "$"}, {"Z0", "PAR"},
                  [Transicao("q0", "(", "Z0", "q0", ("PAR", "Z0")),
                   Transicao("q0", "x", "Z0", "q0", ("Z0",)),
                   Transicao("q0", "$", "Z0", "qf", ("Z0",))],
                  "q0", "Z0", {"qf"}, rotulos_pilha={"PAR": "("})
        falha = diagnosticar(apd, config("PAR", "Z0"), tok("x", 1, 2))
        self.assertEqual(falha.tipo, TipoFalha.SEM_TRANSICAO)
        self.assertEqual(falha.mensagem, "Não existe transição δ(q0, x, PAR).")

    def test_pilha_vazia_nao_levanta_index_error(self):
        falha = diagnosticar(apd_expressoes(), config(), tok("(", 1, 3))
        self.assertEqual(falha.tipo, TipoFalha.SEM_TRANSICAO)
        self.assertEqual(falha.mensagem, "Não existe transição: a pilha está vazia.")

    def test_pilha_vazia_com_simbolo_fora_de_sigma_aplica_regra_2(self):
        falha = diagnosticar(apd_expressoes(), config(), tok("<table>", 1, 3))
        self.assertEqual(falha.tipo, TipoFalha.SIMBOLO_FORA_DO_ALFABETO)


class TestFalhaDevolvida(unittest.TestCase):
    """A ``Falha`` carrega exatamente a configuração e o token recebidos."""

    def test_mesma_configuracao_e_mesmo_token(self):
        configuracao = config("COL", "PAR", "Z0", posicao=2)
        token = tok(")", 1, 3)
        falha = diagnosticar(apd_expressoes(), configuracao, token)
        self.assertIs(falha.configuracao, configuracao)
        self.assertIs(falha.token, token)

    def test_token_none_e_preservado(self):
        configuracao = config("Z0")
        falha = diagnosticar(apd_expressoes(), configuracao, None)
        self.assertIs(falha.configuracao, configuracao)
        self.assertIsNone(falha.token)


class TestIntegracaoComNucleo(unittest.TestCase):
    """``APD.executar`` usa este diagnóstico quando o APD trava."""

    def test_executar_devolve_o_diagnostico(self):
        fita = [tok("(", 1, 1), tok("[", 1, 2), tok(")", 1, 3), tok("]", 1, 4),
                tok("$", 1, 5)]
        resultado = apd_expressoes().executar(fita)
        self.assertFalse(resultado.aceita)
        self.assertEqual(resultado.falha.tipo, TipoFalha.FECHAMENTO_INCOMPATIVEL)
        self.assertEqual(resultado.falha.configuracao, config("COL", "PAR", "Z0", posicao=2))
        self.assertIs(resultado.falha.token, fita[2])


if __name__ == "__main__":
    unittest.main()
