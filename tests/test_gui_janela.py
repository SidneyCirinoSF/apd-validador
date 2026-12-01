"""Testes de regressão da ``JanelaAPD`` (apd/gui.py) com uma janela escondida.

A janela é criada com ``withdraw()``, então nada aparece na tela. Se o tkinter não
estiver instalado ou não houver tela (ex.: servidor sem display), os testes são
pulados. A navegação em si é testada sem tkinter em ``test_gui_navegacao.py``.
"""

from __future__ import annotations

import unittest

try:
    import tkinter as tk
    _RAIZ_TESTE = tk.Tk()
    _RAIZ_TESTE.destroy()
    _TEM_TELA = True
except Exception:  # sem tkinter ou sem display
    _TEM_TELA = False

from apd.gui import JanelaAPD


@unittest.skipUnless(_TEM_TELA, "tkinter/tela indisponível")
class TestTrocaDeAutomato(unittest.TestCase):
    """Trocar de autômato depois de uma execução recarrega a tabela δ sem erro."""

    def setUp(self):
        self.raiz = tk.Tk()
        self.raiz.withdraw()
        self.janela = JanelaAPD(self.raiz)
        self.assertTrue(self.janela.pronta)
        self.indice = {caminho.stem: i
                       for i, (_n, caminho, _a) in enumerate(self.janela.automatos)}

    def tearDown(self):
        self.raiz.destroy()

    def _executar(self, automato: str, texto: str) -> None:
        self.janela.selecionar_automato(self.indice[automato])
        self.janela.entrada.delete("1.0", "end")
        self.janela.entrada.insert("1.0", texto)
        self.janela.executar()

    def test_xml_aceito_depois_expressoes(self):
        # No fim de um XML aceito, a linha destacada é a 56 (δ(q0, $, Z0)); o autômato
        # de expressões só tem 20 linhas, e a troca não pode quebrar.
        self._executar("xml_tags", "<div><p>Olá</p></div>")
        self.assertEqual(self.janela._linha_destacada, "56")
        self.janela.selecionar_automato(self.indice["expressoes"])
        self.assertEqual(len(self.janela.tabela.get_children()), 20)
        self.assertIsNone(self.janela._linha_destacada)
        self.assertIsNone(self.janela.navegador)

    def test_expressoes_depois_xml(self):
        self._executar("expressoes", "{[()]}")
        self.janela.selecionar_automato(self.indice["xml_tags"])
        self.assertEqual(len(self.janela.tabela.get_children()), 56)
        self.assertIsNone(self.janela._linha_destacada)

    def test_executa_normalmente_depois_da_troca(self):
        self._executar("xml_tags", "<div><p>Olá</p></div>")
        self._executar("expressoes", "([)]")
        self.assertIn("REJEITADA", self.janela.status.cget("text"))



@unittest.skipUnless(_TEM_TELA, "tkinter/tela indisponível")
class TestTamanhoDaJanela(unittest.TestCase):
    """A janela cabe na tela (projetor 1280×720) e pode ser maximizada."""

    def setUp(self):
        self.raiz = tk.Tk()
        self.raiz.withdraw()
        JanelaAPD(self.raiz)
        self.raiz.update_idletasks()

    def tearDown(self):
        self.raiz.destroy()

    def test_tamanho_inicial_cabe_na_tela(self):
        largura, altura = (int(n) for n in self.raiz.geometry().split("+")[0].split("x"))
        self.assertLessEqual(largura, self.raiz.winfo_screenwidth())
        self.assertLessEqual(altura, self.raiz.winfo_screenheight())

    def test_minimo_cabe_na_tela(self):
        largura, altura = self.raiz.minsize()
        self.assertLessEqual(largura, self.raiz.winfo_screenwidth())
        self.assertLessEqual(altura, self.raiz.winfo_screenheight())

if __name__ == "__main__":
    unittest.main()
