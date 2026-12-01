"""Testes da parte da GUI que não depende do tkinter (apd/gui.py).

O ``NavegadorPassos`` só navega no histórico de um ``Resultado`` já calculado, então
aqui o resultado é montado à mão (nenhum APD é executado) e nenhuma janela é aberta.
As funções puras que a janela usa para decidir o que desenhar (diferença entre
pilhas, trecho a destacar no texto, velocidade da animação) também são testadas aqui.
"""

from __future__ import annotations

import unittest

from apd.carregador import carregar_apd, listar_automatos
from apd.gui import (
    NavegadorPassos,
    atraso_da_animacao,
    descrever_acao,
    diferenca_pilha,
    intervalo_destaque,
    linha_do_log,
    texto_da_transicao,
)
from apd.modelos import Acao, Configuracao, Passo, Resultado, Token, Transicao
from apd.tokenizador import tokenizar

c0 = Configuracao("q0", 0, ("Z0",))
c1 = Configuracao("q0", 1, ("DIV", "Z0"))
c2 = Configuracao("q0", 2, ("Z0",))
c3 = Configuracao("qf", 3, ("Z0",))
t1 = Transicao("q0", "<div>", "Z0", "q0", ("DIV", "Z0"))
t2 = Transicao("q0", "</div>", "DIV", "q0", ())
t3 = Transicao("q0", "$", "Z0", "qf", ("Z0",))
fita = (Token("<div>", "<div>", 1, 1), Token("</div>", "</div>", 1, 6),
        Token("$", "", 1, 12))
passos = (Passo(1, c0, c1, t1, fita[0], Acao.EMPILHA),
          Passo(2, c1, c2, t2, fita[1], Acao.DESEMPILHA),
          Passo(3, c2, c3, t3, fita[2], Acao.MANTEM))
resultado = Resultado(True, fita, passos, c3, None)


class TestNavegadorPassos(unittest.TestCase):
    def setUp(self):
        self.nav = NavegadorPassos(resultado, c0)

    def test_comeca_no_indice_zero(self):
        self.assertEqual(self.nav.indice, 0)
        self.assertEqual(self.nav.total, 3)
        self.assertTrue(self.nav.no_inicio)
        self.assertFalse(self.nav.no_fim)
        self.assertEqual(self.nav.configuracao_atual(), c0)
        self.assertIsNone(self.nav.passo_atual())
        self.assertIsNone(self.nav.transicao_destacada())
        self.assertIsNone(self.nav.acao_atual())

    def test_avancar_um_passo(self):
        self.assertTrue(self.nav.avancar())
        self.assertEqual(self.nav.indice, 1)
        self.assertFalse(self.nav.no_inicio)
        self.assertEqual(self.nav.configuracao_atual(), c1)
        self.assertEqual(self.nav.passo_atual(), passos[0])
        self.assertEqual(self.nav.transicao_destacada(), t1)
        self.assertEqual(self.nav.acao_atual(), Acao.EMPILHA)

    def test_avancar_ate_o_fim_e_alem(self):
        for esperado in (True, True, True):
            self.assertIs(self.nav.avancar(), esperado)
        self.assertTrue(self.nav.no_fim)
        self.assertEqual(self.nav.indice, 3)
        self.assertEqual(self.nav.configuracao_atual(), c3)
        self.assertFalse(self.nav.avancar())          # já no fim
        self.assertEqual(self.nav.indice, 3)          # nada mudou
        self.assertEqual(self.nav.configuracao_atual(), c3)

    def test_voltar_no_inicio_devolve_false(self):
        self.assertFalse(self.nav.voltar())
        self.assertEqual(self.nav.indice, 0)

    def test_avancar_dois_e_voltar_um(self):
        self.nav.avancar()
        self.nav.avancar()
        self.assertEqual(self.nav.configuracao_atual(), c2)
        self.assertTrue(self.nav.voltar())
        self.assertEqual(self.nav.configuracao_atual(), c1)
        self.assertEqual(self.nav.transicao_destacada(), t1)

    def test_voltar_depois_do_fim(self):
        self.nav.ir_para_fim()
        self.assertTrue(self.nav.voltar())
        self.assertEqual(self.nav.indice, 2)
        self.assertEqual(self.nav.configuracao_atual(), c2)
        self.assertIsNone(self.nav.resultado_visivel())

    def test_reiniciar_e_ir_para_fim(self):
        self.nav.ir_para_fim()
        self.assertEqual(self.nav.indice, self.nav.total)
        self.assertTrue(self.nav.no_fim)
        self.nav.reiniciar()
        self.assertEqual(self.nav.indice, 0)
        self.assertTrue(self.nav.no_inicio)
        self.assertEqual(self.nav.configuracao_atual(), c0)

    def test_posicao_do_cabecote_acompanha_a_configuracao(self):
        esperadas = [0, 1, 2, 3]
        for indice, posicao in enumerate(esperadas):
            self.assertEqual(self.nav.posicao_cabecote(), posicao)
            self.assertEqual(self.nav.posicao_cabecote(), self.nav.configuracao_atual().posicao)
            self.assertEqual(self.nav.indice, indice)
            self.nav.avancar()

    def test_resultado_so_aparece_no_fim(self):
        self.assertIsNone(self.nav.resultado_visivel())
        self.nav.avancar()
        self.nav.avancar()
        self.assertIsNone(self.nav.resultado_visivel())
        self.nav.avancar()
        self.assertIs(self.nav.resultado_visivel(), resultado)

    def test_pilha_reflete_empilhar_e_desempilhar(self):
        self.assertEqual(self.nav.configuracao_atual().pilha, ("Z0",))
        self.nav.avancar()   # empilha DIV
        self.assertEqual(self.nav.configuracao_atual().pilha, ("DIV", "Z0"))
        self.nav.avancar()   # desempilha DIV
        self.assertEqual(self.nav.configuracao_atual().pilha, ("Z0",))

    def test_passos_aplicados(self):
        self.assertEqual(self.nav.passos_aplicados(), ())
        self.nav.avancar()
        self.nav.avancar()
        self.assertEqual(self.nav.passos_aplicados(), passos[:2])

    def test_resultado_sem_passos(self):
        """Rejeição no 1º token: começa e termina no índice 0."""
        vazio = Resultado(False, fita, (), c0, None)
        nav = NavegadorPassos(vazio, c0)
        self.assertEqual(nav.total, 0)
        self.assertTrue(nav.no_inicio)
        self.assertTrue(nav.no_fim)
        self.assertIs(nav.resultado_visivel(), vazio)
        self.assertFalse(nav.avancar())
        self.assertFalse(nav.voltar())
        self.assertEqual(nav.configuracao_atual(), c0)
        self.assertIsNone(nav.passo_atual())

    def test_navegador_nao_consulta_o_apd(self):
        """O construtor só recebe o resultado e a configuração inicial."""
        self.assertEqual(NavegadorPassos.__init__.__code__.co_varnames[1:3],
                         ("resultado", "configuracao_inicial"))


class TestFuncoesDaJanela(unittest.TestCase):
    def test_diferenca_ao_empilhar(self):
        self.assertEqual(diferenca_pilha(("Z0",), ("DIV", "Z0")), (1, ()))
        self.assertEqual(diferenca_pilha(("DIV", "Z0"), ("P", "DIV", "Z0")), (1, ()))

    def test_diferenca_ao_desempilhar(self):
        self.assertEqual(diferenca_pilha(("P", "DIV", "Z0"), ("DIV", "Z0")), (0, ("P",)))

    def test_diferenca_quando_a_pilha_nao_muda(self):
        self.assertEqual(diferenca_pilha(("P", "DIV", "Z0"), ("P", "DIV", "Z0")), (0, ()))

    def test_diferenca_ao_substituir_o_topo(self):
        self.assertEqual(diferenca_pilha(("A", "Z0"), ("B", "Z0")), (1, ("A",)))

    def test_diferenca_com_pilha_vazia(self):
        self.assertEqual(diferenca_pilha(("Z0",), ()), (0, ("Z0",)))
        self.assertEqual(diferenca_pilha((), ("Z0",)), (1, ()))

    def test_atraso_da_animacao(self):
        self.assertEqual(atraso_da_animacao(100), 1500)      # lento
        self.assertEqual(atraso_da_animacao(1500), 100)      # rápido
        self.assertLess(atraso_da_animacao(1000), atraso_da_animacao(400))
        self.assertEqual(atraso_da_animacao(0), 1500)        # fora da faixa: limitado
        self.assertEqual(atraso_da_animacao(99999), 100)

    def test_texto_da_transicao(self):
        self.assertEqual(texto_da_transicao(t1), ("δ(q0, <div>, Z0)", "q0, DIV Z0"))
        self.assertEqual(texto_da_transicao(t2), ("δ(q0, </div>, DIV)", "q0, ε"))
        epsilon = Transicao("q0", None, "Z0", "qf", ("Z0",))
        self.assertEqual(texto_da_transicao(epsilon), ("δ(q0, ε, Z0)", "qf, Z0"))

    def test_descrever_acao(self):
        self.assertEqual(descrever_acao(passos[0]), "EMPILHA DIV")
        self.assertEqual(descrever_acao(passos[1]), "DESEMPILHA DIV")
        self.assertEqual(descrever_acao(passos[2]), "MANTÉM Z0")

    def test_linha_do_log(self):
        linha = linha_do_log(passos[0])
        self.assertIn("δ(q0, <div>, Z0) = (q0, DIV Z0)", linha)
        self.assertIn("empilha", linha)
        self.assertTrue(linha.endswith("pilha: DIV Z0"))
        self.assertTrue(linha.lstrip().startswith("1"))

    def test_intervalo_destaque_no_meio_do_texto(self):
        texto = "<div>\n  <p>oi</div>\n"
        # </div> está na linha 2, coluna 8 (lexema de 6 caracteres)
        inicio, fim = intervalo_destaque(texto, 2, 8, 6)
        self.assertEqual(texto[inicio:fim], "</div>")

    def test_intervalo_destaque_na_primeira_linha(self):
        self.assertEqual(intervalo_destaque("{[(", 1, 3, 1), (2, 3))

    def test_intervalo_destaque_do_marcador_fim_usa_o_ultimo_caractere(self):
        texto = "<div><p>oi</p>\n"
        # o $ fica na linha 2, coluna 1: não existe caractere ali
        inicio, fim = intervalo_destaque(texto, 2, 1, 0)
        self.assertEqual(texto[inicio:fim], ">")
        self.assertEqual(intervalo_destaque("(((", 1, 4, 0), (2, 3))

    def test_intervalo_destaque_texto_vazio(self):
        self.assertIsNone(intervalo_destaque("", 1, 1, 0))
        self.assertIsNone(intervalo_destaque("  \n ", 1, 1, 0))

    def test_intervalo_destaque_com_quebras_do_windows(self):
        texto = "<div>\r\n</p>"
        inicio, fim = intervalo_destaque(texto, 2, 1, 4)
        self.assertEqual(texto.replace("\r\n", "\n")[inicio:fim], "</p>")


class TestComOsAutomatosReais(unittest.TestCase):
    """O navegador sobre execuções reais do núcleo (a GUI só reexibe resultado.passos)."""

    def _navegador(self, nome_do_arquivo: str, texto: str) -> NavegadorPassos:
        caminho = next(p for p in listar_automatos() if p.name == nome_do_arquivo)
        apd = carregar_apd(caminho)
        resultado = apd.executar(tokenizar(texto, apd.tokenizador))
        inicial = Configuracao(apd.estado_inicial, 0, (apd.simbolo_inicial_pilha,))
        return NavegadorPassos(resultado, inicial)

    def test_altura_da_pilha_acompanha_o_aninhamento(self):
        nav = self._navegador("xml_tags.json", "<div><p>Olá</p></div>")
        alturas = [len(nav.configuracao_atual().pilha)]
        while nav.avancar():
            alturas.append(len(nav.configuracao_atual().pilha))
        self.assertEqual(alturas, [1, 2, 3, 3, 2, 1, 1])
        self.assertTrue(nav.resultado_visivel().aceita)

    def test_transicao_destacada_existe_na_tabela_delta(self):
        caminho = next(p for p in listar_automatos() if p.name == "xml_tags.json")
        apd = carregar_apd(caminho)
        tabela = set(apd.tabela_transicoes())
        nav = self._navegador("xml_tags.json", "<div><p>Olá</p></div>")
        while nav.avancar():
            self.assertIn(nav.transicao_destacada(), tabela)

    def test_rejeicao_mostra_a_falha_so_no_fim(self):
        nav = self._navegador("xml_tags.json", "<div><p>oi</div>")
        self.assertIsNone(nav.resultado_visivel())
        nav.ir_para_fim()
        resultado_final = nav.resultado_visivel()
        self.assertFalse(resultado_final.aceita)
        self.assertIsNotNone(resultado_final.falha)

    def test_rejeicao_no_primeiro_token(self):
        nav = self._navegador("xml_tags.json", "</p>")
        self.assertEqual(nav.total, 0)
        self.assertTrue(nav.no_inicio and nav.no_fim)
        self.assertFalse(nav.resultado_visivel().aceita)


if __name__ == "__main__":
    unittest.main()
