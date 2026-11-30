"""Testes da interface de terminal (apd/cli.py).

A maior parte testa as **funções puras de formatação** com ``Passo`` e ``Resultado``
montados à mão (sem ``input`` nem ``print``). Os testes de ``main([...])`` rodam a
CLI de verdade sobre ``automatos/*.json``, com a saída redirecionada.

Nenhum teste depende do texto das mensagens do diagnóstico (#5): quando é preciso
uma ``Falha``, ela é montada aqui com a mensagem que o teste quiser.
"""

from __future__ import annotations

import contextlib
import io
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

from apd import cli
from apd.carregador import carregar_apd
from apd.cli import (
    RESET,
    apontar_erro,
    colorir,
    desenhar_fita,
    desenhar_pilha,
    encontrar_abertura_pendente,
    formatar_definicao,
    formatar_erro_lexico,
    formatar_passo_detalhado,
    formatar_pilha_linha,
    formatar_resultado,
    formatar_tabela_passos,
    formatar_travamento,
    main,
)
from apd.modelos import (
    Acao,
    Configuracao,
    ErroLexico,
    Falha,
    Passo,
    Resultado,
    TipoFalha,
    Token,
    Transicao,
)
from apd.tokenizador import tokenizar

RAIZ = Path(__file__).resolve().parent.parent
XML_TAGS = str(RAIZ / "automatos" / "xml_tags.json")

# Fita de "<div><p>oi</div>": rejeitada no </div> (o topo é P).
T_DIV = Token("<div>", "<div>", 1, 1)
T_P = Token("<p>", "<p>", 1, 6)
T_TEXTO = Token("#texto", "oi", 1, 9)
T_FECHA_DIV = Token("</div>", "</div>", 1, 11)
T_FIM = Token("$", "", 1, 17)
FITA_REJEITADA = (T_DIV, T_P, T_TEXTO, T_FECHA_DIV, T_FIM)

D1 = Transicao("q0", "<div>", "Z0", "q0", ("DIV", "Z0"))
D2 = Transicao("q0", "<p>", "DIV", "q0", ("P", "DIV"))
D3 = Transicao("q0", "#texto", "P", "q0", ("P",))

C0 = Configuracao("q0", 0, ("Z0",))
C1 = Configuracao("q0", 1, ("DIV", "Z0"))
C2 = Configuracao("q0", 2, ("P", "DIV", "Z0"))
C3 = Configuracao("q0", 3, ("P", "DIV", "Z0"))

P1 = Passo(1, C0, C1, D1, T_DIV, Acao.EMPILHA)
P2 = Passo(2, C1, C2, D2, T_P, Acao.EMPILHA)
P3 = Passo(3, C2, C3, D3, T_TEXTO, Acao.MANTEM)

MENSAGEM_DE_TESTE = "mensagem montada no teste"
REJEITADO = Resultado(
    aceita=False,
    entrada=FITA_REJEITADA,
    passos=(P1, P2, P3),
    configuracao_final=C3,
    falha=Falha(TipoFalha.FECHAMENTO_INCOMPATIVEL, MENSAGEM_DE_TESTE, C3, T_FECHA_DIV),
)

# Fita de "<div></div>": aceita.
T_FECHA_DIV_2 = Token("</div>", "</div>", 1, 6)
T_FIM_2 = Token("$", "", 1, 12)
D_FECHA = Transicao("q0", "</div>", "DIV", "q0", ())
D_FIM = Transicao("q0", "$", "Z0", "qf", ("Z0",))
ACEITO = Resultado(
    aceita=True,
    entrada=(T_DIV, T_FECHA_DIV_2, T_FIM_2),
    passos=(
        P1,
        Passo(2, C1, Configuracao("q0", 2, ("Z0",)), D_FECHA, T_FECHA_DIV_2,
              Acao.DESEMPILHA),
        Passo(3, Configuracao("q0", 2, ("Z0",)), Configuracao("qf", 3, ("Z0",)),
              D_FIM, T_FIM_2, Acao.MANTEM),
    ),
    configuracao_final=Configuracao("qf", 3, ("Z0",)),
    falha=None,
)


def rodar_main(argumentos: list[str]) -> tuple[int, str, str]:
    """Roda ``main`` com stdout e stderr capturados; devolve (código, saída, erros)."""
    saida, erros = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erros):
        codigo = main(argumentos)
    return codigo, saida.getvalue(), erros.getvalue()


def linhas_da_seta(trecho: str) -> tuple[str, str]:
    """Separa as duas linhas de ``apontar_erro``: a do texto e a do ``^``."""
    linha_texto, linha_seta = trecho.split("\n")
    return linha_texto, linha_seta


class TestPilha(unittest.TestCase):
    def test_pilha_em_linha_com_topo_a_esquerda(self):
        self.assertEqual(formatar_pilha_linha(("P", "DIV", "Z0")), "P DIV Z0")

    def test_pilha_vazia_em_linha_e_epsilon(self):
        self.assertEqual(formatar_pilha_linha(()), "ε")

    def test_desenho_tem_topo_na_primeira_caixa_e_z0_na_ultima(self):
        desenho = desenhar_pilha(("P", "DIV", "Z0")).split("\n")
        caixas = [linha for linha in desenho if "│" in linha]
        self.assertIn("P", caixas[0])
        self.assertIn("← topo", caixas[0])
        self.assertIn("DIV", caixas[1])
        self.assertIn("Z0", caixas[-1])
        self.assertNotIn("← topo", caixas[-1])
        self.assertTrue(desenho[0].strip().startswith("┌"))
        self.assertTrue(desenho[-1].strip().startswith("└"))

    def test_desenho_tem_caixas_da_mesma_largura(self):
        desenho = desenhar_pilha(("COL", "CHA", "Z0")).split("\n")
        larguras = {len(linha.replace(" ← topo", "")) for linha in desenho}
        self.assertEqual(len(larguras), 1)


class TestFita(unittest.TestCase):
    def test_cabecote_fica_onde_comeca_o_segundo_simbolo(self):
        linha_fita, linha_cabecote = desenhar_fita(FITA_REJEITADA, 1).split("\n")
        self.assertEqual(linha_cabecote.index("^"), linha_fita.index("<p>"))
        self.assertEqual(linha_cabecote.strip(), "^")

    def test_cabecote_no_primeiro_simbolo(self):
        _, linha_cabecote = desenhar_fita(FITA_REJEITADA, 0).split("\n")
        self.assertEqual(linha_cabecote, "^")

    def test_cabecote_depois_do_fim_quando_a_fita_foi_toda_lida(self):
        linha_fita, linha_cabecote = desenhar_fita(FITA_REJEITADA, 5).split("\n")
        self.assertGreater(linha_cabecote.index("^"), len(linha_fita.rstrip()) - 1)

    def test_fita_longa_mostra_um_trecho_em_volta_do_cabecote(self):
        fita = [Token("<div>", "<div>", 1, 1)] * 40 + [Token("$", "", 1, 200)]
        linha_fita, linha_cabecote = desenhar_fita(fita, 20).split("\n")
        self.assertLessEqual(len(linha_fita), 80)
        self.assertIn("…", linha_fita)
        self.assertEqual(linha_fita[linha_cabecote.index("^")], "<")


class TestApontarErro(unittest.TestCase):
    def test_seta_embaixo_do_menor_que_do_fechamento(self):
        linha_texto, linha_seta = linhas_da_seta(apontar_erro("<div><p>oi</div>", 1, 11))
        self.assertIn("<div><p>oi</div>", linha_texto)
        self.assertEqual(linha_seta.index("^"), linha_texto.index("</div>"))

    def test_mostra_a_linha_certa_num_texto_de_varias_linhas(self):
        texto = "<html>\n  <body></div>\n</html>"
        linha_texto, linha_seta = linhas_da_seta(apontar_erro(texto, 2, 9))
        self.assertIn("2 │", linha_texto)
        self.assertIn("<body></div>", linha_texto)
        self.assertNotIn("<html>", linha_texto)
        self.assertEqual(linha_seta.index("^"), linha_texto.index("</div>"))

    def test_copia_as_tabulacoes_para_alinhar_a_seta(self):
        texto = "<div>\n\t\t</p>"
        linha_texto, linha_seta = linhas_da_seta(apontar_erro(texto, 2, 3))
        self.assertIn("\t\t</p>", linha_texto)
        self.assertTrue(linha_seta.endswith("│ \t\t^"))

    def test_coluna_alem_do_fim_poe_a_seta_logo_depois_do_ultimo_caractere(self):
        for coluna in (6, 50):
            linha_texto, linha_seta = linhas_da_seta(apontar_erro("<div>", 1, coluna))
            self.assertEqual(linha_seta.index("^"), len(linha_texto))

    def test_quebras_de_linha_do_windows(self):
        linha_texto, _ = linhas_da_seta(apontar_erro("<a>\r\n<b>\r\n", 2, 1))
        self.assertTrue(linha_texto.endswith("<b>"))

    def test_rotulo_depois_da_seta(self):
        _, linha_seta = linhas_da_seta(apontar_erro("<div>", 1, 1, "aberto aqui"))
        self.assertTrue(linha_seta.endswith("^ aberto aqui"))


class TestTabelaDePassos(unittest.TestCase):
    def test_tem_cabecalho_e_a_transicao_de_cada_passo(self):
        tabela = formatar_tabela_passos(ACEITO)
        for coluna in ("Passo", "Estado", "Lê", "Topo", "Transição", "Ação", "Pilha"):
            self.assertIn(coluna, tabela)
        for passo in ACEITO.passos:
            self.assertIn(str(passo.transicao), tabela)
        self.assertIn("desempilha", tabela)

    def test_rejeitado_tem_a_linha_de_travamento(self):
        tabela = formatar_tabela_passos(REJEITADO)
        ultima = tabela.split("\n")[-1]
        self.assertIn("nenhuma transição para (q0, </div>, P)", ultima)
        self.assertTrue(ultima.lstrip().startswith("-"))

    def test_travamento_sem_token_le_fim(self):
        falha = Falha(TipoFalha.ESTADO_NAO_FINAL, MENSAGEM_DE_TESTE, C3, None)
        resultado = Resultado(False, FITA_REJEITADA[:3], (P1, P2, P3), C3, falha)
        ultima = formatar_tabela_passos(resultado).split("\n")[-1]
        self.assertIn("fim", ultima)

    def test_colunas_alinhadas(self):
        linhas = formatar_tabela_passos(REJEITADO).split("\n")
        divisorias = [[i for i, c in enumerate(linha) if c in "│┼"] for linha in linhas]
        for posicoes in divisorias[1:-1]:
            self.assertEqual(posicoes, divisorias[0])
        # a linha "travou" alinha as quatro primeiras colunas
        self.assertEqual(divisorias[-1], divisorias[0][:4])

    def test_estado_e_topo_do_antes_e_pilha_do_depois(self):
        linha_passo_2 = formatar_tabela_passos(REJEITADO).split("\n")[3]
        celulas = [celula.strip() for celula in linha_passo_2.split("│")]
        self.assertEqual(celulas, ["2", "q0", "<p>", "DIV", str(D2), "empilha", "P DIV Z0"])

    def test_epsilon_transicao_le_epsilon(self):
        transicao = Transicao("q0", None, "Z0", "q1", ("Z0",))
        passo = Passo(1, C0, Configuracao("q1", 0, ("Z0",)), transicao, None, Acao.MANTEM)
        resultado = Resultado(True, (), (passo,), passo.depois, None)
        celulas = formatar_tabela_passos(resultado).split("\n")[2].split("│")
        self.assertEqual(celulas[2].strip(), "ε")


class TestPassoDetalhado(unittest.TestCase):
    def test_bloco_do_passo_2(self):
        bloco = formatar_passo_detalhado(P2, FITA_REJEITADA, 3)
        self.assertIn("Passo 2 de 3", bloco)
        self.assertIn("Lê: <p> (linha 1, coluna 6)", bloco)
        self.assertIn("Topo: DIV", bloco)
        self.assertIn(str(D2), bloco)
        self.assertIn("EMPILHA P", bloco)
        self.assertIn("← topo", bloco)

    def test_cabecote_embaixo_do_simbolo_lido(self):
        linhas = formatar_passo_detalhado(P2, FITA_REJEITADA, 3).split("\n")
        linha_fita = next(linha for linha in linhas if linha.startswith("Fita:"))
        linha_cabecote = linhas[linhas.index(linha_fita) + 1]
        self.assertEqual(linha_cabecote.index("^"), linha_fita.index("<p>"))

    def test_travamento_mostra_a_configuracao_sem_transicao(self):
        bloco = formatar_travamento(REJEITADO)
        self.assertIn("O APD travou", bloco)
        self.assertIn("nenhuma transição para (q0, </div>, P)", bloco)
        self.assertEqual(formatar_travamento(ACEITO), "")


class TestResultado(unittest.TestCase):
    def test_aceito(self):
        texto = formatar_resultado(ACEITO, "<div></div>")
        self.assertIn("ACEITA", texto)
        self.assertIn("qf ∈ F", texto)
        self.assertNotIn("REJEITADA", texto)

    def test_rejeitado_tem_tipo_mensagem_e_seta(self):
        texto = formatar_resultado(REJEITADO, "<div><p>oi</div>")
        self.assertIn("REJEITADA", texto)
        self.assertIn(TipoFalha.FECHAMENTO_INCOMPATIVEL.value, texto)
        self.assertIn(MENSAGEM_DE_TESTE, texto)
        linha_texto, linha_seta = texto.split("\n")[-2:]
        self.assertEqual(linha_seta.index("^"), linha_texto.index("</div>"))

    def test_pilha_nao_vazia_aponta_o_fim_e_onde_foi_aberto(self):
        texto = "<div><p>oi"
        fim = Token("$", "", 1, 11)
        falha = Falha(TipoFalha.PILHA_NAO_VAZIA, MENSAGEM_DE_TESTE, C3, fim)
        resultado = Resultado(False, (T_DIV, T_P, T_TEXTO, fim), (P1, P2, P3), C3, falha)
        saida = formatar_resultado(resultado, texto)
        self.assertIn("fim da entrada ($)", saida)
        linha_texto, linha_seta = saida.split("\n")[-2:]
        self.assertIn("'<p>' aberto aqui", linha_seta)
        self.assertEqual(linha_seta.index("^"), linha_texto.index("<p>"))

    def test_abertura_pendente_ignora_mesmo_simbolo_ja_fechado(self):
        # <div><div></div>: o pendente é o PRIMEIRO <div>, não o segundo.
        apd = carregar_apd(XML_TAGS)
        resultado = apd.executar(tokenizar("<div><div></div>", "xml"))
        self.assertFalse(resultado.aceita)
        self.assertEqual(encontrar_abertura_pendente(resultado).coluna, 1)

    def test_entrada_vazia_explica_a_aceitacao(self):
        apd = carregar_apd(XML_TAGS)
        resultado = apd.executar(tokenizar("", "xml"))
        texto = formatar_resultado(resultado, "")
        self.assertIn("ACEITA", texto)
        self.assertIn("vazia", texto)

    def test_erro_lexico(self):
        erro = ErroLexico("'<' sem '>' correspondente", 1, 6)
        texto = formatar_erro_lexico(erro, "<div><p")
        self.assertIn("ERRO LÉXICO", texto)
        self.assertIn("'<' sem '>' correspondente", texto)
        linha_texto, linha_seta = texto.split("\n")[-2:]
        self.assertEqual(linha_seta.index("^"), linha_texto.index("<p"))


class TestDefinicao(unittest.TestCase):
    def test_tupla_e_tabela_numerada(self):
        apd = carregar_apd(XML_TAGS)
        texto = formatar_definicao(apd)
        self.assertIn("M = (Q, Σ, Γ, δ, q0, Z0, F)", texto)
        primeira = apd.tabela_transicoes()[0]
        self.assertIn(f"  1  {primeira}", texto)
        self.assertEqual(texto.count("δ(q0,"), len(apd.tabela_transicoes()))


class TestCores(unittest.TestCase):
    def test_colorir_com_cor(self):
        texto = colorir("x", "verde", True)
        self.assertTrue(texto.startswith("\033["))
        self.assertTrue(texto.endswith(RESET))
        self.assertIn("x", texto)

    def test_colorir_sem_cor_devolve_o_texto(self):
        self.assertEqual(colorir("x", "verde", False), "x")

    def test_nenhuma_sequencia_ansi_sem_cor(self):
        saidas = [
            desenhar_pilha(("P", "DIV", "Z0")),
            desenhar_fita(FITA_REJEITADA, 2),
            formatar_tabela_passos(ACEITO),
            formatar_tabela_passos(REJEITADO),
            formatar_passo_detalhado(P2, FITA_REJEITADA, 3),
            formatar_travamento(REJEITADO),
            formatar_resultado(ACEITO, "<div></div>"),
            formatar_resultado(REJEITADO, "<div><p>oi</div>"),
            formatar_erro_lexico(ErroLexico("x", 1, 1), "<"),
        ]
        for saida in saidas:
            self.assertNotIn("\033[", saida)

    def test_com_cor_ha_sequencias_ansi(self):
        self.assertIn("\033[", formatar_tabela_passos(ACEITO, usar_cor=True))
        self.assertIn("\033[", formatar_resultado(REJEITADO, "<div><p>oi</div>", True))

    def test_cores_so_em_terminal_e_sem_a_opcao_sem_cor(self):
        with mock.patch.object(sys, "stdout") as terminal:
            terminal.isatty.return_value = True
            self.assertTrue(cli.cores_ativas(False))
            self.assertFalse(cli.cores_ativas(True))
            terminal.isatty.return_value = False
            self.assertFalse(cli.cores_ativas(False))


class TestLinhaDeComando(unittest.TestCase):
    def test_codigo_0_aceita_e_1_rejeitada(self):
        self.assertEqual(rodar_main(["-a", "automatos/xml_tags.json", "-e", "<div></div>"])[0], 0)
        self.assertEqual(rodar_main(["-a", "automatos/xml_tags.json", "-e", "<div>"])[0], 1)

    def test_entrada_sem_automato_e_erro_de_uso(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as contexto:
                main(["-e", "x"])
        self.assertEqual(contexto.exception.code, 2)

    def test_entrada_e_arquivo_juntos_e_erro_de_uso(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as contexto:
                main(["-a", "xml_tags", "-e", "x", "-f", "y"])
        self.assertEqual(contexto.exception.code, 2)

    def test_nome_curto_do_automato(self):
        codigo, saida, _ = rodar_main(["-a", "xml_tags", "-e", "<div><p>oi</p></div>"])
        self.assertEqual(codigo, 0)
        self.assertIn("ACEITA", saida)
        self.assertEqual(rodar_main(["-a", "expressoes", "-e", "{[(2+3)*a]}"])[0], 0)

    def test_saida_redirecionada_nao_tem_cores(self):
        _, saida, _ = rodar_main(["-a", "xml_tags", "-e", "<div><p>oi</div>", "--sem-cor"])
        self.assertNotIn("\033[", saida)
        self.assertIn("REJEITADA", saida)

    def test_arquivo_inexistente_e_codigo_2(self):
        codigo, _, erros = rodar_main(["-a", "xml_tags", "-f", "nao/existe.xml"])
        self.assertEqual(codigo, 2)
        self.assertIn("não encontrado", erros)

    def test_automato_inexistente_e_codigo_2(self):
        codigo, _, erros = rodar_main(["-a", "nao_existe", "-e", "x"])
        self.assertEqual(codigo, 2)
        self.assertIn("xml_tags", erros)

    def test_arquivo_de_exemplo(self):
        caminho = str(RAIZ / "exemplos" / "xml" / "valido_01.xml")
        self.assertEqual(rodar_main(["-a", "xml_tags", "-f", caminho])[0], 0)

    def test_entrada_vazia_e_aceita(self):
        codigo, saida, _ = rodar_main(["-a", "xml_tags", "-e", ""])
        self.assertEqual(codigo, 0)
        self.assertIn("ACEITA", saida)

    def test_erro_lexico_e_codigo_1(self):
        codigo, saida, _ = rodar_main(["-a", "xml_tags", "-e", "<div"])
        self.assertEqual(codigo, 1)
        self.assertIn("ERRO LÉXICO", saida)
        self.assertNotIn("Traceback", saida)

    def test_definicao_sozinha(self):
        codigo, saida, _ = rodar_main(["-a", "expressoes", "--definicao"])
        self.assertEqual(codigo, 0)
        self.assertIn("M = (Q, Σ, Γ, δ, q0, Z0, F)", saida)
        self.assertIn("  1  δ(", saida)

    def test_passo_a_passo_para_com_q(self):
        with mock.patch("builtins.input", side_effect=["", "q"]) as entrada:
            codigo, saida, _ = rodar_main(["-a", "xml_tags", "-e", "<div><p>oi</p></div>",
                                           "--passo"])
        self.assertEqual(codigo, 0)
        self.assertEqual(entrada.call_count, 2)
        self.assertIn("Passo 2 de 6", saida)
        self.assertNotIn("Passo 3 de 6", saida)
        self.assertIn("ACEITA", saida)

    def test_passo_vence_atraso(self):
        with mock.patch("builtins.input", side_effect=["q"]), \
                mock.patch("apd.cli.time.sleep") as dormir:
            rodar_main(["-a", "xml_tags", "-e", "<div></div>", "--passo", "--atraso", "1"])
        dormir.assert_not_called()

    def test_atraso_anima_sem_pedir_enter(self):
        with mock.patch("builtins.input") as entrada, \
                mock.patch("apd.cli.time.sleep") as dormir:
            codigo, saida, _ = rodar_main(["-a", "xml_tags", "-e", "<div><p>oi</div>",
                                           "--atraso", "0.4"])
        self.assertEqual(codigo, 1)
        entrada.assert_not_called()
        self.assertEqual(dormir.call_count, 3)  # 3 passos + travamento = 4 blocos
        dormir.assert_called_with(0.4)
        self.assertIn("O APD travou", saida)

    def test_gui_ausente_e_codigo_2(self):
        with mock.patch.dict(sys.modules, {"apd.gui": None}):
            codigo, _, erros = rodar_main(["--gui"])
        self.assertEqual(codigo, 2)
        self.assertIn("issue #8", erros)

    def test_gui_presente_e_chamada(self):
        gui_falsa = types.ModuleType("apd.gui")
        gui_falsa.main = mock.Mock(return_value=None)
        with mock.patch.dict(sys.modules, {"apd.gui": gui_falsa}):
            codigo, _, _ = rodar_main(["--gui"])
        self.assertEqual(codigo, 0)
        gui_falsa.main.assert_called_once_with()


class TestMenu(unittest.TestCase):
    def rodar_menu(self, respostas) -> tuple[int, str]:
        with mock.patch("builtins.input", side_effect=respostas):
            codigo, saida, _ = rodar_main([])
        return codigo, saida

    def test_digitar_cadeia_e_sair(self):
        # 1 → 2: escolhe xml_tags; 2: digita a cadeia; Enter; 0: sai
        codigo, saida = self.rodar_menu(["1", "2", "2", "<div></div>", "", "0"])
        self.assertEqual(codigo, 0)
        self.assertIn("Tags XML/HTML", saida)
        self.assertIn("ACEITA", saida)
        self.assertIn("Até mais!", saida)

    def test_opcao_invalida_volta_ao_menu(self):
        codigo, saida = self.rodar_menu(["9", "0"])
        self.assertEqual(codigo, 0)
        self.assertIn("Opção inválida", saida)

    def test_alternar_modo(self):
        _, saida = self.rodar_menu(["6", "6", "6", "0"])
        self.assertIn("Modo de exibição: passo a passo", saida)
        self.assertIn("Modo de exibição: animado", saida)
        self.assertIn("Modo de exibição: completo", saida)

    def test_arquivo_inexistente_volta_ao_menu(self):
        codigo, saida = self.rodar_menu(["3", "nao/existe.txt", "0"])
        self.assertEqual(codigo, 0)
        self.assertIn("não encontrado", saida)

    def test_fim_da_entrada_e_ctrl_c_saem_sem_traceback(self):
        for interrupcao in (EOFError, KeyboardInterrupt):
            codigo, saida = self.rodar_menu(interrupcao)
            self.assertEqual(codigo, 0)
            self.assertIn("Até mais!", saida)

    def test_gui_ausente_volta_ao_menu(self):
        with mock.patch.dict(sys.modules, {"apd.gui": None}):
            codigo, saida = self.rodar_menu(["5", "0"])
        self.assertEqual(codigo, 0)
        self.assertIn("Até mais!", saida)



class TestAutomatoInicial(unittest.TestCase):
    """O menu abre com o autômato de tags XML, o foco da demonstração."""

    def test_prefere_xml_tags_mesmo_fora_da_ordem_alfabetica(self):
        lista = [Path("automatos/expressoes.json"), Path("automatos/xml_tags.json")]
        self.assertEqual(cli.escolher_automato_inicial(lista), lista[1])

    def test_sem_xml_tags_usa_o_primeiro(self):
        lista = [Path("automatos/b.json"), Path("automatos/a.json")]
        self.assertEqual(cli.escolher_automato_inicial(lista), lista[0])

    def test_lista_vazia(self):
        self.assertIsNone(cli.escolher_automato_inicial([]))

if __name__ == "__main__":
    unittest.main()
