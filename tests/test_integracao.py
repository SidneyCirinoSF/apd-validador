"""Teste de integração: o caminho completo texto → tokenizar → carregar_apd → executar.

Roda todos os arquivos de ``exemplos/`` sobre os autômatos de ``automatos/`` e confere
o ``Resultado`` com o esperado, que vem do **nome** do arquivo (convenção do
``exemplos/README.md``):

    Prefixo do arquivo                          Esperado
    valido_... / valida_...                     ACEITA
    invalido_<tipo>... / invalida_<tipo>...     REJEITADA com TipoFalha.<TIPO>
    invalido_erro_lexico...                     ErroLexico no tokenizador

A pasta define o autômato: ``exemplos/xml/`` → ``automatos/xml_tags.json`` (``*.xml``)
e ``exemplos/expressoes/`` → ``automatos/expressoes.json`` (``*.txt``). Um exemplo novo
que siga a convenção entra no teste sem mudar este arquivo; um nome fora da convenção
faz o teste falhar, para que nenhum exemplo fique sem verificação.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

from apd.carregador import carregar_apd
from apd.modelos import Acao, ErroLexico, TipoFalha
from apd.tokenizador import tokenizar

RAIZ = Path(__file__).resolve().parent.parent
CASOS = [
    (RAIZ / "exemplos" / "xml", RAIZ / "automatos" / "xml_tags.json", "*.xml"),
    (RAIZ / "exemplos" / "expressoes", RAIZ / "automatos" / "expressoes.json", "*.txt"),
]
README_EXEMPLOS = RAIZ / "exemplos" / "README.md"

ACEITA = "aceita"
LEXICO = "lexico"
PREFIXOS_ACEITA = ("valido_", "valida_")
PREFIXOS_REJEITA = ("invalido_", "invalida_")
PREFIXO_LEXICO = "invalido_erro_lexico"


def esperado_pelo_nome(nome: str) -> str | TipoFalha:
    """'aceita', 'lexico' ou o TipoFalha esperado, a partir do prefixo do arquivo.

    ``invalido_<tipo>`` aceita um sufixo depois do tipo (``_autofechada``, ``_2``...).
    Quando um nome de tipo é prefixo de outro, vale o mais longo. Levanta
    ``ValueError`` com a convenção completa se o nome não segue nenhum prefixo.
    """
    base = Path(nome).stem
    if base.startswith(PREFIXOS_ACEITA):
        return ACEITA
    if base == PREFIXO_LEXICO or base.startswith(PREFIXO_LEXICO + "_"):
        return LEXICO
    for prefixo in PREFIXOS_REJEITA:
        if base.startswith(prefixo):
            resto = base[len(prefixo):]
            candidatos = [tipo for tipo in TipoFalha
                          if resto == tipo.name.lower()
                          or resto.startswith(tipo.name.lower() + "_")]
            if candidatos:
                return max(candidatos, key=lambda tipo: len(tipo.name))
    tipos = ", ".join(tipo.name.lower() for tipo in TipoFalha)
    raise ValueError(
        f"o nome '{nome}' não segue a convenção de exemplos/README.md: use "
        f"valido_.../valida_... (ACEITA), invalido_<tipo>.../invalida_<tipo>... "
        f"(REJEITADA, com <tipo> em: {tipos}) ou invalido_erro_lexico... (ErroLexico)."
    )


def arquivos_de_exemplo(pasta: Path, padrao: str) -> list[Path]:
    """Exemplos de uma pasta em ordem alfabética (só ``padrao``; o README fica de fora)."""
    return sorted(pasta.glob(padrao))


def posicoes_no_readme() -> dict[str, tuple[int, int]]:
    """Linha e coluna anotadas na tabela "Resultados esperados" do ``exemplos/README.md``.

    Devolve ``{"xml/arquivo.xml": (linha, coluna)}`` para as linhas da tabela cuja
    mensagem cita a posição ("linha L, coluna C" ou "Linha L, coluna C").
    """
    linha_da_tabela = re.compile(r"^\|\s*`([^`]+)`\s*\|")
    posicao = re.compile(r"[Ll]inha (\d+), coluna (\d+)")
    posicoes = {}
    for linha in README_EXEMPLOS.read_text(encoding="utf-8").splitlines():
        arquivo = linha_da_tabela.match(linha)
        achada = posicao.search(linha)
        if arquivo and achada:
            posicoes[arquivo.group(1)] = (int(achada.group(1)), int(achada.group(2)))
    return posicoes


class TestExemplos(unittest.TestCase):
    """Cada arquivo de ``exemplos/`` produz o resultado que o seu nome promete."""

    def test_todos_os_exemplos(self):
        for pasta, json_apd, padrao in CASOS:
            apd = carregar_apd(json_apd)
            arquivos = arquivos_de_exemplo(pasta, padrao)
            self.assertGreater(len(arquivos), 0, f"nenhum exemplo em {pasta}")
            for arquivo in arquivos:
                with self.subTest(arquivo=arquivo.name):
                    fora_da_convencao = None
                    try:
                        esperado = esperado_pelo_nome(arquivo.name)
                    except ValueError as erro:
                        fora_da_convencao = str(erro)
                    if fora_da_convencao:  # falha fora do except: traceback mais limpo
                        self.fail(f"{pasta.name}/{arquivo.name}: {fora_da_convencao}")
                    texto = arquivo.read_text(encoding="utf-8")

                    if esperado == LEXICO:
                        with self.assertRaises(ErroLexico):
                            tokenizar(texto, apd.tokenizador)
                        continue

                    resultado = apd.executar(tokenizar(texto, apd.tokenizador))
                    if esperado == ACEITA:
                        self.assertTrue(resultado.aceita, resultado.falha
                                        and resultado.falha.mensagem)
                        self.assertIsNone(resultado.falha)
                        self.assertEqual(resultado.passos[-1].depois.estado, "qf")
                        self.assertEqual(resultado.configuracao_final.pilha, ("Z0",))
                    else:
                        self.assertFalse(resultado.aceita,
                                         f"esperava REJEITADA com {esperado.name}")
                        self.assertEqual(resultado.falha.tipo, esperado,
                                         resultado.falha.mensagem)

    def test_nome_fora_da_convencao_e_recusado(self):
        # Garante que um exemplo "esquecido" não passa sem verificação.
        for nome in ("teste.xml", "valido.xml", "invalido_tipo_inexistente.txt",
                     "invalida_erro_lexico.txt", "exemplo_valido_01.xml"):
            with self.subTest(nome=nome):
                with self.assertRaisesRegex(ValueError, "não segue a convenção"):
                    esperado_pelo_nome(nome)

    def test_convencao_de_nomes(self):
        casos = {
            "valido_01.xml": ACEITA,
            "valida_03_varias_linhas.txt": ACEITA,
            "invalido_erro_lexico.xml": LEXICO,
            "invalido_pilha_nao_vazia.xml": TipoFalha.PILHA_NAO_VAZIA,
            "invalida_fechamento_incompativel.txt": TipoFalha.FECHAMENTO_INCOMPATIVEL,
            "invalido_simbolo_fora_do_alfabeto_autofechada.xml":
                TipoFalha.SIMBOLO_FORA_DO_ALFABETO,
        }
        for nome, esperado in casos.items():
            with self.subTest(nome=nome):
                self.assertEqual(esperado_pelo_nome(nome), esperado)


class TestPosicaoExata(unittest.TestCase):
    """A linha e a coluna da falha batem com as anotadas no ``exemplos/README.md``."""

    def test_posicoes_do_readme(self):
        posicoes = posicoes_no_readme()
        for obrigatorio in ("xml/invalido_fechamento_incompativel.xml",
                            "expressoes/invalida_fechamento_incompativel.txt"):
            self.assertIn(obrigatorio, posicoes,
                          f"exemplos/README.md não anota a posição de {obrigatorio}")

        automatos = {pasta.name: json_apd for pasta, json_apd, _ in CASOS}
        for relativo, (linha, coluna) in sorted(posicoes.items()):
            with self.subTest(arquivo=relativo):
                arquivo = RAIZ / "exemplos" / relativo
                self.assertTrue(arquivo.exists(), f"o README cita {relativo}, que não existe")
                apd = carregar_apd(automatos[arquivo.parent.name])
                texto = arquivo.read_text(encoding="utf-8")
                if esperado_pelo_nome(arquivo.name) == LEXICO:
                    with self.assertRaises(ErroLexico) as contexto:
                        tokenizar(texto, apd.tokenizador)
                    obtida = (contexto.exception.linha, contexto.exception.coluna)
                else:
                    falha = apd.executar(tokenizar(texto, apd.tokenizador)).falha
                    self.assertIsNotNone(falha)
                    obtida = (falha.token.linha, falha.token.coluna)
                self.assertEqual(obtida, (linha, coluna))


class TestCobertura(unittest.TestCase):
    """Os tipos de falha que um texto consegue produzir têm exemplo nas pastas."""

    def tipos_da_pasta(self, nome_pasta: str) -> set:
        """Resultados esperados (pelo nome) de todos os exemplos de uma pasta."""
        pasta, _, padrao = next(caso for caso in CASOS if caso[0].name == nome_pasta)
        return {esperado_pelo_nome(arquivo.name)
                for arquivo in arquivos_de_exemplo(pasta, padrao)}

    def test_tipos_nas_duas_pastas(self):
        comuns = {TipoFalha.FECHAMENTO_INCOMPATIVEL, TipoFalha.FECHAMENTO_SEM_ABERTURA,
                  TipoFalha.PILHA_NAO_VAZIA, ACEITA}
        for nome_pasta in ("xml", "expressoes"):
            with self.subTest(pasta=nome_pasta):
                self.assertLessEqual(comuns, self.tipos_da_pasta(nome_pasta))

    def test_simbolo_fora_do_alfabeto_e_erro_lexico_no_xml(self):
        tipos = self.tipos_da_pasta("xml")
        self.assertIn(TipoFalha.SIMBOLO_FORA_DO_ALFABETO, tipos)
        self.assertIn(LEXICO, tipos)


class TestExemploDoEnunciado(unittest.TestCase):
    """``<div><p>Olá</p></div>``: a computação (q0, w, Z0) ⊢* (qf, ε, Z0) em 6 passos."""

    def test_div_p_ola(self):
        apd = carregar_apd(RAIZ / "automatos" / "xml_tags.json")
        resultado = apd.executar(tokenizar("<div><p>Olá</p></div>", apd.tokenizador))
        self.assertTrue(resultado.aceita)
        self.assertEqual(len(resultado.passos), 6)
        self.assertEqual(
            [passo.acao for passo in resultado.passos],
            [Acao.EMPILHA, Acao.EMPILHA, Acao.MANTEM,
             Acao.DESEMPILHA, Acao.DESEMPILHA, Acao.MANTEM])
        self.assertEqual(resultado.configuracao_final.estado, "qf")
        self.assertEqual(resultado.configuracao_final.pilha, ("Z0",))


@unittest.skipUnless((RAIZ / "apd" / "cli.py").exists(), "aguardando #6")
class TestCliPontaAPonta(unittest.TestCase):
    """``python -m apd`` num processo separado: código de saída 0 (aceita) ou 1."""

    def rodar_cli(self, *argumentos: str) -> subprocess.CompletedProcess:
        """Roda a CLI na raiz do projeto, com saída em UTF-8 (acentos no Windows)."""
        ambiente = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        return subprocess.run(
            [sys.executable, "-m", "apd", *argumentos, "--sem-cor"],
            cwd=RAIZ, env=ambiente, stdin=subprocess.DEVNULL, capture_output=True,
            text=True, encoding="utf-8", timeout=60)

    def test_entrada_valida_sai_com_0(self):
        processo = self.rodar_cli("-a", "automatos/expressoes.json",
                                  "-f", "exemplos/expressoes/valida_01.txt")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertIn("ACEITA", processo.stdout)

    def test_entrada_invalida_sai_com_1(self):
        processo = self.rodar_cli("-a", "automatos/expressoes.json",
                                  "-f", "exemplos/expressoes/invalida_pilha_nao_vazia.txt")
        self.assertEqual(processo.returncode, 1, processo.stderr)
        self.assertIn("REJEITADA", processo.stdout)


if __name__ == "__main__":
    unittest.main()
