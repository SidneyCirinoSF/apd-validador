"""Interface gráfica (tkinter) do validador de APD.

Duas partes bem separadas (docs/ARQUITETURA.md §1 e §10):

* ``NavegadorPassos``: classe **sem tkinter** que guarda o ``Resultado`` já calculado
  por ``APD.executar`` e controla em que passo ⊢ estamos (avançar, voltar, reiniciar,
  ir ao fim). Ela só navega no histórico: não aplica δ, não consulta o APD e não decide
  aceitação. É a parte coberta por ``tests/test_gui_navegacao.py``.
* ``JanelaAPD``: a janela tkinter. Ela só **lê** o estado do ``NavegadorPassos`` e
  desenha: fita com o cabeçote, pilha como caixas que sobem e descem, tabela δ com a
  transição usada destacada, log dos passos e a barra de veredicto. Não existe uma
  segunda pilha "escondida" aqui: tudo vem de ``resultado.passos``.

Paleta (um significado por cor, igual em todos os componentes):

    verde     empilha · caixa nova · ACEITA
    vermelho  desempilha · caixa removida · REJEITADA · erro
    amarelo   cabeçote · transição atual
    cinza     já lido

Nada aqui abre janela ao ser importado: o ``tk.Tk()`` só é criado dentro de ``main()``.
O módulo também pode ser importado sem tkinter instalado (os testes do navegador não
precisam dele); nesse caso ``main()`` explica o problema e devolve 2.
"""

from __future__ import annotations

import sys
from pathlib import Path

from apd.automato import APD
from apd.carregador import carregar_apd, listar_automatos
from apd.cli import encontrar_abertura_pendente
from apd.modelos import (
    MARCADOR_FIM,
    Acao,
    Configuracao,
    DefinicaoInvalidaError,
    ErroLexico,
    Passo,
    Resultado,
    Token,
    Transicao,
)
from apd.tokenizador import tokenizar

try:  # tkinter pode não existir (Linux sem python3-tk); só main() precisa dele.
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from tkinter import font as tkfont
except ImportError:  # pragma: no cover - depende do ambiente
    tk = None

__all__ = [
    "NavegadorPassos",
    "JanelaAPD",
    "main",
    "atraso_da_animacao",
    "descrever_acao",
    "diferenca_pilha",
    "intervalo_destaque",
    "linha_do_log",
    "texto_da_transicao",
]

# --------------------------------------------------------------------------- estilo

TAMANHO_FONTE = 14
"""Fonte da fita e da pilha (projetor: mínimo 12, de preferência 14)."""

TAMANHO_FONTE_UI = 12
"""Fonte dos botões, rótulos, tabela δ e log."""

FAMILIAS_MONOESPACADAS = ("Consolas", "DejaVu Sans Mono", "Menlo", "Courier New",
                          "Liberation Mono")
"""A primeira que existir no computador é usada; senão, a fonte monoespaçada do Tk."""

CORES = {
    "fundo": "#FFFFFF",
    "painel": "#ECEFF1",
    "texto": "#111111",
    "texto_suave": "#37474F",
    "titulo": "#0D3B66",
    "borda": "#263238",
    # significado fixo em todos os componentes:
    "verde": "#1B8A3A",             # empilha · caixa nova · ACEITA (texto branco)
    "verde_claro": "#B7EBC4",
    "vermelho": "#C62828",          # desempilha · caixa removida · REJEITADA · erro
    "vermelho_claro": "#F6B8B8",
    "amarelo": "#FFD600",           # cabeçote · transição atual (texto preto)
    "amarelo_claro": "#FFF59D",
    "cinza": "#B0B0B0",             # já lido
    "cinza_claro": "#D9D9D9",
    "azul": "#0D47A1",              # ação "mantém"
    "roxo": "#6A1B9A",              # ação "substitui"
    "neutro": "#263238",            # barra de status durante a navegação
    "branco": "#FFFFFF",
}

COR_DA_ACAO = {
    Acao.EMPILHA: "verde",
    Acao.DESEMPILHA: "vermelho",
    Acao.MANTEM: "azul",
    Acao.SUBSTITUI: "roxo",
}
"""Cor do texto de cada efeito de δ sobre a pilha (a mesma ideia da CLI)."""

VELOCIDADE_MINIMA = 100
VELOCIDADE_MAXIMA = 1500
"""Faixa do controle de velocidade (a barra vai de lento, à esquerda, a rápido)."""

TEMPO_FANTASMA_MS = 650
"""Quanto tempo a caixa removida (vermelha tracejada) fica visível na pilha."""

_EPSILON = "ε"


# --------------------------------------------------------------------------- navegador


class NavegadorPassos:
    """Percorre os passos ⊢ já calculados pelo APD; não aplica δ, só navega no histórico.

    O índice 0 é a configuração inicial (nenhum passo aplicado); o índice k é a
    configuração depois do passo k. Nenhum método consulta δ ou o APD: a configuração
    inicial vem de fora, como ``Configuracao(apd.estado_inicial, 0, (apd.simbolo_inicial_pilha,))``.
    """

    def __init__(self, resultado: Resultado, configuracao_inicial: Configuracao):
        self._resultado = resultado
        self._inicial = configuracao_inicial
        self._indice = 0

    # ---- estado

    @property
    def resultado(self) -> Resultado:
        """O ``Resultado`` completo (para a GUI ler a fita, a falha etc.)."""
        return self._resultado

    @property
    def indice(self) -> int:
        """0 = configuração inicial; k = depois do passo k."""
        return self._indice

    @property
    def total(self) -> int:
        """Quantidade de passos: ``len(resultado.passos)``."""
        return len(self._resultado.passos)

    @property
    def no_inicio(self) -> bool:
        return self._indice == 0

    @property
    def no_fim(self) -> bool:
        return self._indice == self.total

    # ---- movimento

    def avancar(self) -> bool:
        """Vai ao próximo passo; ``False`` (sem mudar nada) se já está no fim."""
        if self.no_fim:
            return False
        self._indice += 1
        return True

    def voltar(self) -> bool:
        """Volta um passo; ``False`` (sem mudar nada) se já está no início."""
        if self.no_inicio:
            return False
        self._indice -= 1
        return True

    def reiniciar(self) -> None:
        """Volta à configuração inicial (índice 0)."""
        self._indice = 0

    def ir_para_fim(self) -> None:
        """Vai à configuração final (índice ``total``)."""
        self._indice = self.total

    # ---- consulta (tudo lido de resultado.passos)

    def configuracao_atual(self) -> Configuracao:
        """A configuração inicial, ou ``passos[indice - 1].depois``."""
        if self._indice == 0:
            return self._inicial
        return self._resultado.passos[self._indice - 1].depois

    def passo_atual(self) -> Passo | None:
        """O último passo aplicado (``None`` no índice 0)."""
        if self._indice == 0:
            return None
        return self._resultado.passos[self._indice - 1]

    def passos_aplicados(self) -> tuple[Passo, ...]:
        """Os passos 1..indice (o que o log mostra)."""
        return self._resultado.passos[:self._indice]

    def transicao_destacada(self) -> Transicao | None:
        """A transição do passo atual (a linha colorida da tabela δ)."""
        passo = self.passo_atual()
        return None if passo is None else passo.transicao

    def acao_atual(self) -> Acao | None:
        passo = self.passo_atual()
        return None if passo is None else passo.acao

    def posicao_cabecote(self) -> int:
        """Índice do próximo token a ler: ``configuracao_atual().posicao``."""
        return self.configuracao_atual().posicao

    def resultado_visivel(self) -> Resultado | None:
        """O resultado só aparece no fim; antes, ``None`` (não "estraga" o final)."""
        return self._resultado if self.no_fim else None


# --------------------------------------------------------------------------- funções puras
# Tudo o que a janela precisa calcular e que não depende do tkinter fica aqui,
# para poder ser testado sem abrir janela.


def atraso_da_animacao(velocidade: float) -> int:
    """Converte o valor da barra de velocidade (100 lento … 1500 rápido) em ms entre passos.

    Quanto mais à direita (rápido), menor o atraso: 100 → 1500 ms; 1500 → 100 ms.
    """
    velocidade = max(VELOCIDADE_MINIMA, min(VELOCIDADE_MAXIMA, velocidade))
    return int(VELOCIDADE_MINIMA + VELOCIDADE_MAXIMA - velocidade)


def diferenca_pilha(antes: tuple[str, ...], depois: tuple[str, ...]) -> tuple[int, tuple[str, ...]]:
    """Compara duas pilhas (topo em ``[0]``) e diz o que mudou, só olhando os dados.

    Devolve ``(novas, removidas)``: ``novas`` é quantas caixas do topo de ``depois``
    não existiam em ``antes``; ``removidas`` são as caixas do topo de ``antes`` que
    sumiram (topo primeiro). O que fica embaixo, igual nas duas, não é destacado.
    """
    comum = 0
    while (comum < len(antes) and comum < len(depois)
           and antes[len(antes) - 1 - comum] == depois[len(depois) - 1 - comum]):
        comum += 1
    return len(depois) - comum, antes[:len(antes) - comum]


def texto_da_transicao(transicao: Transicao) -> tuple[str, str]:
    """As duas colunas da tabela δ: ``δ(q, a, X)`` e ``(p, γ)``."""
    simbolo = _EPSILON if transicao.le is None else transicao.le
    gama = " ".join(transicao.empilha) if transicao.empilha else _EPSILON
    esquerda = f"δ({transicao.origem}, {simbolo}, {transicao.topo})"
    return esquerda, f"{transicao.destino}, {gama}"


def descrever_acao(passo: Passo) -> str:
    """Ação do passo em poucas palavras: ``EMPILHA P``, ``DESEMPILHA P``, ``MANTÉM P``."""
    transicao = passo.transicao
    if passo.acao is Acao.EMPILHA:
        return f"EMPILHA {transicao.empilha[0]}"
    if passo.acao is Acao.DESEMPILHA:
        return f"DESEMPILHA {transicao.topo}"
    if passo.acao is Acao.MANTEM:
        return f"MANTÉM {transicao.topo}"
    gama = " ".join(transicao.empilha) if transicao.empilha else _EPSILON
    return f"SUBSTITUI {transicao.topo} por {gama}"


def linha_do_log(passo: Passo) -> str:
    """Uma linha do log: número, transição, ação e a pilha depois do passo."""
    pilha = " ".join(passo.depois.pilha) if passo.depois.pilha else _EPSILON
    return (f"{passo.numero:>3}  {str(passo.transicao):<46} "
            f"{passo.acao.value:<10}  pilha: {pilha}")


def intervalo_destaque(texto: str, linha: int, coluna: int,
                       tamanho: int) -> tuple[int, int] | None:
    """Trecho do texto a destacar, como deslocamentos ``(inicio, fim)`` em caracteres.

    ``linha`` e ``coluna`` começam em 1 (como nos ``Token``); o trecho tem ``tamanho``
    caracteres. Para o marcador ``$`` (lexema vazio) ou uma posição que já passou do
    fim do texto, destaca o último caractere visível. Devolve ``None`` se o texto não
    tem nenhum caractere visível. No ``tk.Text``, o início é o índice ``"1.0+{inicio}c"``.
    """
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    if not texto.strip():
        return None
    linhas = texto.split("\n")
    dentro = 1 <= linha <= len(linhas) and 0 <= coluna - 1 < len(linhas[linha - 1])
    if tamanho <= 0 or not dentro:
        ultimo = len(texto.rstrip()) - 1
        return ultimo, ultimo + 1
    inicio = sum(len(anterior) + 1 for anterior in linhas[:linha - 1]) + (coluna - 1)
    return inicio, min(inicio + tamanho, len(texto))


# --------------------------------------------------------------------------- janela


class JanelaAPD:
    """A janela principal: lê o ``NavegadorPassos`` e desenha, sem lógica de δ."""

    def __init__(self, raiz: "tk.Tk"):
        self.raiz = raiz
        self.pronta = False

        # estado
        self.automatos: list[tuple[str, Path, APD]] = []   # (nome, caminho, apd)
        self.apd: APD | None = None
        self.navegador: NavegadorPassos | None = None
        self.texto_executado = ""
        self.erro_lexico: ErroLexico | None = None
        self.fita: tuple[Token, ...] = ()
        self._linha_da_transicao: dict[Transicao, str] = {}
        self._linha_destacada: str | None = None
        self._animando = False
        self._id_animacao: str | None = None
        self._id_fantasma: str | None = None
        self._destaque_pilha: tuple[int, tuple[str, ...]] = (0, ())
        self._janela_formal: "tk.Toplevel | None" = None

        raiz.title("Validador APD — Autômato com Pilha Determinístico")
        # Tamanho inicial limitado à tela (projetor 1280×720 tem menos de 750 px de altura).
        largura = min(1200, raiz.winfo_screenwidth())
        altura = min(750, raiz.winfo_screenheight() - 80)
        raiz.geometry(f"{largura}x{altura}")
        raiz.minsize(min(1000, largura), min(640, altura))
        raiz.configure(bg=CORES["painel"])

        self._preparar_estilo()
        self._montar_topo()
        self._montar_corpo()
        self._montar_log()
        self._montar_status()
        self._ligar_atalhos()
        raiz.protocol("WM_DELETE_WINDOW", self.fechar)

        if not self._carregar_todos_os_automatos():
            return
        self.pronta = True
        # Abre no autômato de tags XML (o da demonstração), se existir; senão, no primeiro.
        inicial = next((i for i, (_n, caminho, _a) in enumerate(self.automatos)
                        if caminho.stem == "xml_tags"), 0)
        self.selecionar_automato(inicial)

    # ------------------------------------------------------------------ montagem

    def _preparar_estilo(self) -> None:
        existentes = set(tkfont.families(self.raiz))
        familia = next((f for f in FAMILIAS_MONOESPACADAS if f in existentes), None)
        if familia is None:
            familia = tkfont.nametofont("TkFixedFont").actual("family")
        self.familia_mono = familia
        self.fonte_mono = (familia, TAMANHO_FONTE)
        self.fonte_mono_negrito = (familia, TAMANHO_FONTE, "bold")
        self.fonte_mono_ui = (familia, TAMANHO_FONTE_UI)
        self.fonte_mono_pequena = (familia, max(9, TAMANHO_FONTE_UI - 2))
        self.fonte_entrada = (familia, TAMANHO_FONTE_UI + 1)
        familia_ui = tkfont.nametofont("TkDefaultFont").actual("family")
        self.fonte_ui = (familia_ui, TAMANHO_FONTE_UI)
        self.fonte_ui_negrito = (familia_ui, TAMANHO_FONTE_UI, "bold")
        self.fonte_titulo = (familia_ui, TAMANHO_FONTE_UI + 1, "bold")

        estilo = ttk.Style(self.raiz)
        try:
            estilo.theme_use("clam")   # tema igual em todos os sistemas; respeita as cores
        except tk.TclError:
            pass
        estilo.configure("TButton", font=self.fonte_ui_negrito, padding=(10, 6))
        estilo.configure("TLabel", background=CORES["painel"], font=self.fonte_ui)
        estilo.configure("TFrame", background=CORES["painel"])
        estilo.configure("TCombobox", font=self.fonte_ui, padding=4)
        estilo.configure("Treeview", font=self.fonte_mono_ui,
                         rowheight=TAMANHO_FONTE_UI * 2 + 2,
                         background=CORES["fundo"], fieldbackground=CORES["fundo"],
                         foreground=CORES["texto"])
        estilo.configure("Treeview.Heading", font=self.fonte_ui_negrito)
        estilo.map("Treeview", background=[("selected", CORES["amarelo"])],
                   foreground=[("selected", CORES["texto"])])
        self.raiz.option_add("*TCombobox*Listbox.font", self.fonte_ui)

    def _titulo(self, pai, texto: str) -> "ttk.Label":
        return ttk.Label(pai, text=texto, font=self.fonte_titulo,
                         foreground=CORES["titulo"])

    def _montar_topo(self) -> None:
        topo = ttk.Frame(self.raiz, padding=(10, 8))
        topo.grid(row=0, column=0, sticky="ew")
        topo.columnconfigure(1, weight=1)
        ttk.Label(topo, text="Autômato:", font=self.fonte_ui_negrito).grid(
            row=0, column=0, padx=(0, 8))
        self.combo = ttk.Combobox(topo, state="readonly", font=self.fonte_ui)
        self.combo.grid(row=0, column=1, sticky="ew")
        self.combo.bind("<<ComboboxSelected>>",
                        lambda _e: self.selecionar_automato(self.combo.current()))
        ttk.Button(topo, text="Definição formal",
                   command=self.mostrar_definicao_formal).grid(row=0, column=2, padx=8)
        ttk.Button(topo, text="Abrir arquivo…",
                   command=self.abrir_arquivo).grid(row=0, column=3)

    def _montar_corpo(self) -> None:
        corpo = ttk.Frame(self.raiz, padding=(10, 0))
        corpo.grid(row=1, column=0, sticky="nsew")
        corpo.rowconfigure(0, weight=1)
        corpo.columnconfigure(0, weight=3, uniform="col")
        corpo.columnconfigure(1, weight=2, uniform="col")
        esquerda = ttk.Frame(corpo)
        esquerda.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        direita = ttk.Frame(corpo)
        direita.grid(row=0, column=1, sticky="nsew")
        self._montar_entrada(esquerda)
        self._montar_fita(esquerda)
        self._montar_tabela(direita)
        self._montar_pilha(direita)

    def _montar_entrada(self, pai) -> None:
        pai.columnconfigure(0, weight=1)
        self._titulo(pai, "Entrada:").grid(row=0, column=0, sticky="w")
        quadro = ttk.Frame(pai)
        quadro.grid(row=1, column=0, sticky="nsew")
        quadro.columnconfigure(0, weight=1)
        quadro.rowconfigure(0, weight=1)
        pai.rowconfigure(1, weight=2)
        self.entrada = tk.Text(quadro, height=6, wrap="none", font=self.fonte_entrada,
                               undo=True, bg=CORES["fundo"], fg=CORES["texto"],
                               insertbackground=CORES["texto"], relief="solid",
                               borderwidth=1)
        self.entrada.grid(row=0, column=0, sticky="nsew")
        rolagem = ttk.Scrollbar(quadro, orient="vertical", command=self.entrada.yview)
        rolagem.grid(row=0, column=1, sticky="ns")
        self.entrada.configure(yscrollcommand=rolagem.set)
        self.entrada.tag_configure("pendente", background=CORES["amarelo_claro"])
        self.entrada.tag_configure("erro", background=CORES["vermelho_claro"],
                                   foreground=CORES["texto"])
        self.entrada.tag_raise("erro")
        self.entrada.bind("<<Modified>>", self._ao_editar_entrada)

        botoes = ttk.Frame(pai)
        botoes.grid(row=2, column=0, sticky="w", pady=(8, 4))
        self.botao_executar = ttk.Button(botoes, text="Executar (F5)", command=self.executar)
        self.botao_voltar = ttk.Button(botoes, text="◀ Voltar", command=self.voltar)
        self.botao_passo = ttk.Button(botoes, text="Passo ▶", command=self.passo)
        self.botao_reiniciar = ttk.Button(botoes, text="Reiniciar", command=self.reiniciar)
        for coluna, botao in enumerate((self.botao_executar, self.botao_voltar,
                                        self.botao_passo, self.botao_reiniciar)):
            botao.grid(row=0, column=coluna, padx=(0, 6))
        animacao = ttk.Frame(pai)
        animacao.grid(row=3, column=0, sticky="w", pady=(0, 6))
        self.botao_animar = ttk.Button(animacao, text="Animar ▶▶", command=self.alternar_animacao)
        self.botao_animar.grid(row=0, column=0, padx=(0, 12))
        ttk.Label(animacao, text="Velocidade: lento").grid(row=0, column=1)
        self.escala = ttk.Scale(animacao, from_=VELOCIDADE_MINIMA, to=VELOCIDADE_MAXIMA,
                                orient="horizontal", length=220)
        self.escala.set((VELOCIDADE_MINIMA + VELOCIDADE_MAXIMA) / 2)
        self.escala.grid(row=0, column=2, padx=6)
        ttk.Label(animacao, text="rápido").grid(row=0, column=3)

    def _montar_fita(self, pai) -> None:
        self._titulo(pai, "Fita de entrada:").grid(row=4, column=0, sticky="w")
        quadro = ttk.Frame(pai)
        quadro.grid(row=5, column=0, sticky="ew")
        quadro.columnconfigure(0, weight=1)
        self.canvas_fita = tk.Canvas(quadro, height=96, bg=CORES["fundo"],
                                     highlightthickness=1,
                                     highlightbackground=CORES["borda"])
        self.canvas_fita.grid(row=0, column=0, sticky="ew")
        rolagem = ttk.Scrollbar(quadro, orient="horizontal", command=self.canvas_fita.xview)
        rolagem.grid(row=1, column=0, sticky="ew")
        self.canvas_fita.configure(xscrollcommand=rolagem.set)
        self.canvas_fita.bind("<Configure>", lambda _e: self.desenhar_fita())
        self.var_info = tk.StringVar()
        ttk.Label(pai, textvariable=self.var_info, font=self.fonte_mono_ui,
                  foreground=CORES["texto"]).grid(row=6, column=0, sticky="w", pady=(6, 0))
        self.var_hover = tk.StringVar()
        ttk.Label(pai, textvariable=self.var_hover, font=self.fonte_mono_pequena,
                  foreground=CORES["texto_suave"]).grid(row=7, column=0, sticky="w")

    def _montar_tabela(self, pai) -> None:
        pai.columnconfigure(0, weight=1)
        pai.rowconfigure(1, weight=3)
        pai.rowconfigure(3, weight=2)
        self.var_titulo_tabela = tk.StringVar(value="Tabela δ")
        ttk.Label(pai, textvariable=self.var_titulo_tabela, font=self.fonte_titulo,
                  foreground=CORES["titulo"]).grid(row=0, column=0, sticky="w")
        quadro = ttk.Frame(pai)
        quadro.grid(row=1, column=0, sticky="nsew")
        quadro.columnconfigure(0, weight=1)
        quadro.rowconfigure(0, weight=1)
        self.tabela = ttk.Treeview(quadro, columns=("n", "delta", "res"),
                                   show="headings", selectmode="none", height=8)
        self.tabela.heading("n", text="#")
        self.tabela.heading("delta", text="δ(q, a, X)")
        self.tabela.heading("res", text="(p, γ)")
        self.tabela.column("n", width=56, anchor="e", stretch=False)
        self.tabela.column("delta", width=230, anchor="w")
        self.tabela.column("res", width=170, anchor="w")
        self.tabela.tag_configure("atual", background=CORES["amarelo"],
                                  foreground=CORES["texto"])
        self.tabela.grid(row=0, column=0, sticky="nsew")
        rolagem = ttk.Scrollbar(quadro, orient="vertical", command=self.tabela.yview)
        rolagem.grid(row=0, column=1, sticky="ns")
        self.tabela.configure(yscrollcommand=rolagem.set)

    def _montar_pilha(self, pai) -> None:
        self._titulo(pai, "Pilha (topo em cima)").grid(row=2, column=0, sticky="w",
                                                         pady=(8, 0))
        self.canvas_pilha = tk.Canvas(pai, width=300, height=250, bg=CORES["fundo"],
                                      highlightthickness=1,
                                      highlightbackground=CORES["borda"])
        self.canvas_pilha.grid(row=3, column=0, sticky="nsew")
        self.canvas_pilha.bind("<Configure>", lambda _e: self.desenhar_pilha())

    def _montar_log(self) -> None:
        quadro = ttk.Frame(self.raiz, padding=(10, 6, 10, 0))
        quadro.grid(row=2, column=0, sticky="ew")
        quadro.columnconfigure(0, weight=1)
        self._titulo(quadro, "Log:").grid(row=0, column=0, sticky="w")
        self.log = tk.Text(quadro, height=5, wrap="none", state="disabled",
                           font=self.fonte_mono_ui, bg=CORES["fundo"], fg=CORES["texto"],
                           relief="solid", borderwidth=1)
        self.log.grid(row=1, column=0, sticky="ew")
        rolagem = ttk.Scrollbar(quadro, orient="vertical", command=self.log.yview)
        rolagem.grid(row=1, column=1, sticky="ns")
        self.log.configure(yscrollcommand=rolagem.set)
        for acao, cor in COR_DA_ACAO.items():
            self.log.tag_configure(acao.name, foreground=CORES[cor])
        self.log.tag_configure("atual", background=CORES["amarelo_claro"])
        self.log.tag_configure("erro", foreground=CORES["vermelho"],
                               font=(self.familia_mono, TAMANHO_FONTE_UI, "bold"))

    def _montar_status(self) -> None:
        self.status = tk.Label(self.raiz, text="", font=self.fonte_ui_negrito,
                               anchor="w", justify="left", padx=12, pady=10,
                               bg=CORES["neutro"], fg=CORES["branco"])
        self.status.grid(row=3, column=0, sticky="ew", pady=(8, 0))
        self.status.bind("<Configure>",
                         lambda e: self.status.configure(wraplength=max(200, e.width - 24)))
        self.raiz.rowconfigure(1, weight=1)
        self.raiz.columnconfigure(0, weight=1)

    def _ligar_atalhos(self) -> None:
        def sem_digitacao(acao):
            # Setas e Home também movem o cursor da caixa de entrada: lá não interferem.
            def tratador(_evento):
                if self.raiz.focus_get() is self.entrada:
                    return None
                acao()
                return "break"
            return tratador

        self.raiz.bind("<F5>", lambda _e: self.executar())
        self.raiz.bind("<Right>", sem_digitacao(self.passo))
        self.raiz.bind("<Left>", sem_digitacao(self.voltar))
        self.raiz.bind("<Home>", sem_digitacao(self.reiniciar))

    # ------------------------------------------------------------------ autômatos

    def _carregar_todos_os_automatos(self) -> bool:
        """Lê os JSON de ``automatos/``; devolve ``False`` se nenhum pôde ser usado."""
        for caminho in listar_automatos():
            try:
                apd = carregar_apd(caminho)
            except DefinicaoInvalidaError as erro:
                messagebox.showerror("Autômato inválido", str(erro), parent=self.raiz)
                continue
            self.automatos.append((apd.nome, caminho, apd))
        if not self.automatos:
            messagebox.showerror(
                "Nenhum autômato", "Nenhuma definição válida foi encontrada na pasta "
                "'automatos'. Rode o programa a partir da raiz do repositório.",
                parent=self.raiz)
            return False
        self.combo.configure(values=[nome for nome, _caminho, _apd in self.automatos])
        return True

    def selecionar_automato(self, indice: int) -> None:
        """Troca o autômato: recarrega a tabela δ e limpa a execução."""
        if not 0 <= indice < len(self.automatos):
            return
        _nome, _caminho, self.apd = self.automatos[indice]
        self.combo.current(indice)
        # A tabela δ é recriada antes de limpar a execução: o destaque antigo aponta
        # para uma linha do autômato anterior, que pode nem existir no novo.
        self._preencher_tabela()
        self.limpar_execucao()
        if self._janela_formal is not None:
            self._janela_formal.destroy()
            self._janela_formal = None

    def _preencher_tabela(self) -> None:
        self.tabela.delete(*self.tabela.get_children())
        self._linha_da_transicao = {}
        self._linha_destacada = None
        tabela = self.apd.tabela_transicoes()
        for numero, transicao in enumerate(tabela, start=1):
            iid = str(numero)
            esquerda, direita = texto_da_transicao(transicao)
            self.tabela.insert("", "end", iid=iid, values=(numero, esquerda, direita))
            self._linha_da_transicao[transicao] = iid
        self.var_titulo_tabela.set(f"Tabela δ ({len(tabela)} transições)")

    # ------------------------------------------------------------------ execução

    def limpar_execucao(self) -> None:
        """Esquece a execução atual (ao trocar de autômato ou de texto) e redesenha."""
        self._parar_animacao()
        self.navegador = None
        self.erro_lexico = None
        self.fita = ()
        self.texto_executado = ""
        self._destaque_pilha = (0, ())
        self._limpar_marcas_do_texto()
        self.atualizar(movimento=0)

    def _texto_da_entrada(self) -> str:
        return self.entrada.get("1.0", "end-1c")

    def _preparar(self) -> bool:
        """Tokeniza e executa o APD sobre o texto da caixa; deixa o navegador no índice 0.

        Devolve ``False`` se o tokenizador rejeitou o texto (erro léxico).
        """
        self._parar_animacao()
        texto = self._texto_da_entrada()
        self.texto_executado = texto
        self.erro_lexico = None
        self._limpar_marcas_do_texto()
        self._destaque_pilha = (0, ())
        try:
            fita = tokenizar(texto, self.apd.tokenizador)
        except ErroLexico as erro:
            self.navegador = None
            self.fita = ()
            self.erro_lexico = erro
            self._marcar_erro_lexico(erro)
            self.atualizar(movimento=0)
            return False
        resultado = self.apd.executar(fita)     # a única implementação de δ está no núcleo
        inicial = Configuracao(self.apd.estado_inicial, 0, (self.apd.simbolo_inicial_pilha,))
        self.fita = resultado.entrada
        self.navegador = NavegadorPassos(resultado, inicial)
        return True

    def _texto_mudou(self) -> bool:
        return self.navegador is not None and self._texto_da_entrada() != self.texto_executado

    def executar(self) -> None:
        """Tokeniza, executa e vai direto ao fim, mostrando tudo."""
        if not self._preparar():
            return
        self.navegador.ir_para_fim()
        self._destaque_do_passo_atual()
        self.atualizar(movimento=0)

    def passo(self) -> None:
        """Avança um passo; se ainda não executou, executa e fica no índice 0."""
        self._parar_animacao()
        if self.navegador is None or self._texto_mudou():
            if not self._preparar():
                return
            self.atualizar(movimento=0)
            return
        self._mover(self.navegador.avancar)

    def voltar(self) -> None:
        self._parar_animacao()
        if self.navegador is not None:
            self._mover(self.navegador.voltar)

    def reiniciar(self) -> None:
        self._parar_animacao()
        if self.navegador is not None:
            self.navegador.reiniciar()
            self._destaque_pilha = (0, ())
            self.atualizar(movimento=0)

    def _mover(self, acao) -> bool:
        """Executa ``navegador.avancar``/``voltar`` e redesenha com a animação da pilha."""
        antes = self.navegador.configuracao_atual()
        indice_antes = self.navegador.indice
        if not acao():
            return False
        depois = self.navegador.configuracao_atual()
        # Só os dados das duas configurações: o que apareceu e o que sumiu da pilha.
        self._destaque_pilha = diferenca_pilha(antes.pilha, depois.pilha)
        self.atualizar(movimento=self.navegador.indice - indice_antes)
        return True

    def _destaque_do_passo_atual(self) -> None:
        """Ao ir direto ao fim: realça a caixa que o último passo empilhou (sem fantasma)."""
        passo = self.navegador.passo_atual()
        if passo is None:
            self._destaque_pilha = (0, ())
        else:
            novas, _removidas = diferenca_pilha(passo.antes.pilha, passo.depois.pilha)
            self._destaque_pilha = (novas, ())

    # ------------------------------------------------------------------ animação

    def alternar_animacao(self) -> None:
        if self._animando:
            self._parar_animacao()
            return
        if self.navegador is None or self._texto_mudou():
            if not self._preparar():
                return
            self.atualizar(movimento=0)
        elif self.navegador.no_fim and self.navegador.total > 0:
            self.navegador.reiniciar()
            self._destaque_pilha = (0, ())
            self.atualizar(movimento=0)
        if self.navegador.total == 0:
            return
        self._animando = True
        self.botao_animar.configure(text="Pausar ⏸")
        self._atualizar_botoes()
        self._id_animacao = self.raiz.after(atraso_da_animacao(self.escala.get()),
                                            self._tique_da_animacao)

    def _tique_da_animacao(self) -> None:
        self._id_animacao = None
        if not self._animando or self.navegador is None:
            return
        if not self._mover(self.navegador.avancar) or self.navegador.no_fim:
            self._parar_animacao()
            return
        self._id_animacao = self.raiz.after(atraso_da_animacao(self.escala.get()),
                                            self._tique_da_animacao)

    def _parar_animacao(self) -> None:
        self._animando = False
        if self._id_animacao is not None:
            self.raiz.after_cancel(self._id_animacao)
            self._id_animacao = None
        self.botao_animar.configure(text="Animar ▶▶")
        self._atualizar_botoes()

    def fechar(self) -> None:
        """Cancela os ``after`` pendentes antes de destruir a janela."""
        self._animando = False
        for identificador in (self._id_animacao, self._id_fantasma):
            if identificador is not None:
                self.raiz.after_cancel(identificador)
        self._id_animacao = self._id_fantasma = None
        self.raiz.destroy()

    # ------------------------------------------------------------------ redesenho

    def atualizar(self, movimento: int = 0) -> None:
        """Redesenha tudo a partir do estado do navegador.

        ``movimento`` é +1 (avançou), -1 (voltou) ou 0 (salto/início): só a pilha o
        usa, para mostrar a caixa nova em verde e a removida em vermelho tracejado.
        """
        if self._id_fantasma is not None:
            self.raiz.after_cancel(self._id_fantasma)
            self._id_fantasma = None
        if movimento == 0:
            novas, _removidas = self._destaque_pilha
            self._destaque_pilha = (novas, ())     # sem fantasma em saltos
        self.desenhar_fita()
        self.desenhar_pilha()
        self.destacar_transicao()
        self.desenhar_log()
        self.atualizar_status()
        self._atualizar_botoes()
        if self._destaque_pilha[1]:
            tempo = min(TEMPO_FANTASMA_MS, int(atraso_da_animacao(self.escala.get()) * 0.8))
            self._id_fantasma = self.raiz.after(max(tempo, 60), self._apagar_fantasma)

    def _apagar_fantasma(self) -> None:
        self._id_fantasma = None
        self._destaque_pilha = (self._destaque_pilha[0], ())
        self.desenhar_pilha()

    def _atualizar_botoes(self) -> None:
        navegador = self.navegador

        def estado(ligado: bool) -> str:
            return "normal" if ligado else "disabled"

        self.botao_voltar.configure(state=estado(navegador is not None and not navegador.no_inicio))
        self.botao_passo.configure(state=estado(navegador is None or not navegador.no_fim))
        self.botao_reiniciar.configure(state=estado(navegador is not None and not navegador.no_inicio))
        self.botao_animar.configure(
            state=estado(self._animando or navegador is None or navegador.total > 0))

    # ---- fita

    def desenhar_fita(self) -> None:
        canvas = self.canvas_fita
        canvas.delete("all")
        altura = self._dimensao(canvas.winfo_height(), 96)
        if not self.fita:
            mensagem = ("fita vazia (erro léxico: o texto não virou símbolos)"
                        if self.erro_lexico else "a fita aparece aqui depois de Executar")
            canvas.configure(scrollregion=(0, 0, 0, altura))
            canvas.create_text(12, altura // 2 - 6, anchor="w", text=mensagem,
                               font=self.fonte_mono_ui,
                               fill=CORES["vermelho"] if self.erro_lexico else CORES["texto_suave"])
            return

        posicao = self.navegador.posicao_cabecote()
        resultado = self.navegador.resultado_visivel()
        travou = resultado is not None and resultado.falha is not None
        fonte = self.fonte_mono_negrito
        largura_caractere = tkfont.Font(font=fonte).measure("0")
        x, topo, altura_celula = 8, 12, 44
        x_cabecote = x
        for indice, token in enumerate(self.fita):
            largura = max(64, largura_caractere * len(token.simbolo) + 26)
            if indice < posicao:
                fundo, borda, cor_texto, espessura = CORES["cinza_claro"], CORES["cinza"], CORES["texto_suave"], 1
            elif indice == posicao:
                if travou:
                    fundo, borda, cor_texto = CORES["vermelho"], CORES["borda"], CORES["branco"]
                else:
                    fundo, borda, cor_texto = CORES["amarelo"], CORES["borda"], CORES["texto"]
                espessura = 3
            else:
                fundo, borda, cor_texto, espessura = CORES["fundo"], CORES["borda"], CORES["texto"], 1
            etiqueta = f"celula{indice}"
            canvas.create_rectangle(x, topo, x + largura, topo + altura_celula, fill=fundo,
                                    outline=borda, width=espessura, tags=(etiqueta,))
            canvas.create_text(x + largura / 2, topo + altura_celula / 2, text=token.simbolo,
                               font=fonte, fill=cor_texto, tags=(etiqueta,))
            canvas.tag_bind(etiqueta, "<Enter>", lambda _e, t=token: self._mostrar_token(t))
            canvas.tag_bind(etiqueta, "<Leave>", lambda _e: self.var_hover.set(""))
            if indice == posicao:
                x_cabecote = x + largura / 2
            x += largura + 6
        if posicao >= len(self.fita):            # fita toda consumida: cabeçote após o fim
            x_cabecote = x + 8
        base = topo + altura_celula + 4
        canvas.create_polygon(x_cabecote - 11, base + 16, x_cabecote + 11, base + 16,
                              x_cabecote, base, fill=CORES["borda"], outline=CORES["borda"])
        canvas.create_text(x_cabecote, base + 18, anchor="n", text="cabeçote",
                           font=self.fonte_mono_pequena, fill=CORES["texto"])
        largura_total = x + 60
        canvas.configure(scrollregion=(0, 0, largura_total, altura))
        visivel = self._dimensao(canvas.winfo_width(), 400)
        if largura_total > visivel:              # mantém o cabeçote à vista
            canvas.xview_moveto(max(0.0, (x_cabecote - visivel / 2) / largura_total))
        else:
            canvas.xview_moveto(0)

    @staticmethod
    def _dimensao(medida: int, padrao: int) -> int:
        """Tamanho real do canvas; antes da janela aparecer o Tk informa 1, e vale o padrão."""
        return int(medida) if int(medida) > 20 else padrao

    def _mostrar_token(self, token: Token) -> None:
        lexema = token.lexema if token.lexema else "(fim da entrada)"
        self.var_hover.set(f"{token.simbolo}  ←  {lexema!r}   linha {token.linha}, "
                           f"coluna {token.coluna}")

    # ---- pilha

    def desenhar_pilha(self) -> None:
        canvas = self.canvas_pilha
        canvas.delete("all")
        largura = self._dimensao(canvas.winfo_width(), 300)
        altura = self._dimensao(canvas.winfo_height(), 250)
        pilha = self.navegador.configuracao_atual().pilha if self.navegador else ()
        novas, removidas = self._destaque_pilha
        rotulos = self.apd.rotulos_pilha if self.apd else {}

        if self.navegador is None:
            canvas.create_text(largura / 2, altura / 2, text="a pilha aparece aqui\ndepois de Executar",
                               font=self.fonte_mono_ui, fill=CORES["texto_suave"], justify="center")
            return

        margem, rodape = 10, 14
        largura_caixa = max(120, min(largura - 150, 240))
        x0 = (largura - largura_caixa) / 2 - 24
        cabem = max(3, int((altura - margem - rodape) // 24) - len(removidas))
        itens = self._itens_visiveis(pilha, novas, cabem)
        quantidade = len(itens) + len(removidas)
        altura_caixa = max(24, min(46, (altura - margem - rodape) / max(quantidade, 1)))
        y_fundo = altura - rodape                 # o fundo da pilha encosta aqui

        # chão do recipiente
        canvas.create_line(x0 - 14, y_fundo + 2, x0 + largura_caixa + 14, y_fundo + 2,
                           width=5, fill=CORES["borda"])
        if not pilha:
            canvas.create_text(x0 + largura_caixa / 2, y_fundo - altura_caixa / 2,
                               text="pilha vazia", font=self.fonte_mono, fill=CORES["texto_suave"])

        # caixas, de baixo (fundo) para cima (topo)
        for posicao_visual, (simbolo, eh_novo, eh_reticencias) in enumerate(reversed(itens)):
            y1 = y_fundo - posicao_visual * altura_caixa
            y0 = y1 - altura_caixa + 3
            if eh_reticencias:
                canvas.create_text(x0 + largura_caixa / 2, (y0 + y1) / 2, text=simbolo,
                                   font=self.fonte_mono_ui, fill=CORES["texto_suave"])
                continue
            eh_topo = posicao_visual == len(itens) - 1
            fundo = CORES["verde"] if eh_novo else CORES["fundo"]
            cor_texto = CORES["branco"] if eh_novo else CORES["texto"]
            canvas.create_rectangle(x0, y0, x0 + largura_caixa, y1, fill=fundo,
                                    outline=CORES["borda"], width=5 if eh_topo else 1)
            canvas.create_text(x0 + largura_caixa / 2, (y0 + y1) / 2, text=simbolo,
                               font=self.fonte_mono_negrito, fill=cor_texto)
            rotulo = rotulos.get(simbolo)
            if rotulo and rotulo != simbolo:
                canvas.create_text(x0 + largura_caixa - 8, (y0 + y1) / 2, anchor="e", text=rotulo,
                                   font=self.fonte_mono_pequena, fill=cor_texto)
            if eh_topo:
                canvas.create_text(x0 + largura_caixa + 12, (y0 + y1) / 2, anchor="w",
                                   text="◀ topo", font=self.fonte_mono_ui, fill=CORES["verde"]
                                   if novas else CORES["texto"])

        # caixas removidas: vermelhas e tracejadas, acima do topo
        topo_y = y_fundo - len(itens) * altura_caixa
        for deslocamento, simbolo in enumerate(reversed(removidas)):
            y1 = topo_y - deslocamento * altura_caixa
            y0 = y1 - altura_caixa + 3
            canvas.create_rectangle(x0, y0, x0 + largura_caixa, y1, outline=CORES["vermelho"],
                                    dash=(7, 4), width=3, fill=CORES["vermelho_claro"])
            canvas.create_text(x0 + largura_caixa / 2, (y0 + y1) / 2, text=f"{simbolo}  ✕",
                               font=self.fonte_mono_negrito, fill=CORES["vermelho"])

    def _itens_visiveis(self, pilha: tuple[str, ...], novas: int, maximo: int = 9):
        """Caixas a desenhar, do topo ao fundo: ``(texto, é_nova, é_reticências)``.

        Pilhas muito altas mostram só as de cima, um ``⋮`` e o fundo (Z0), para as
        caixas continuarem legíveis.
        """
        itens = [(simbolo, indice < novas, False) for indice, simbolo in enumerate(pilha)]
        if len(itens) <= maximo:
            return itens
        escondidas = len(itens) - (maximo - 2)
        return itens[:maximo - 2] + [(f"⋮ (+{escondidas})", False, True), itens[-1]]

    # ---- tabela δ

    def destacar_transicao(self) -> None:
        """Colore a linha da transição do passo atual e a deixa visível."""
        if self._linha_destacada is not None and self.tabela.exists(self._linha_destacada):
            numero = self._linha_destacada
            self.tabela.item(numero, tags=(), values=self._valores_da_linha(numero, False))
        self._linha_destacada = None
        if self.navegador is None:
            return
        transicao = self.navegador.transicao_destacada()
        iid = None if transicao is None else self._linha_da_transicao.get(transicao)
        if iid is None:
            return
        self.tabela.item(iid, tags=("atual",), values=self._valores_da_linha(iid, True))
        self.tabela.see(iid)
        self._linha_destacada = iid

    def _valores_da_linha(self, iid: str, marcada: bool) -> tuple[str, str, str]:
        transicao = self.apd.tabela_transicoes()[int(iid) - 1]
        esquerda, direita = texto_da_transicao(transicao)
        return (f"▶{iid}" if marcada else iid, esquerda, direita)

    # ---- log

    def desenhar_log(self) -> None:
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        if self.erro_lexico is not None:
            self.log.insert("end", f"Erro léxico: {self.erro_lexico}\n", "erro")
        elif self.navegador is not None:
            passos = self.navegador.passos_aplicados()
            for passo in passos:
                ultimo = passo is passos[-1]
                self.log.insert("end", linha_do_log(passo) + "\n",
                                (passo.acao.name,) + (("atual",) if ultimo else ()))
            resultado = self.navegador.resultado_visivel()
            if resultado is not None and resultado.falha is not None:
                self.log.insert("end", f"  -  travou: {resultado.falha.tipo.value}\n", "erro")
        self.log.see("end")
        self.log.configure(state="disabled")

    # ---- status

    def atualizar_status(self) -> None:
        if self.erro_lexico is not None:
            self._definir_status(f"✘ ERRO LÉXICO: {self.erro_lexico}", "vermelho")
            self.var_info.set("Estado: —     (o texto não virou fita)")
            return
        if self.navegador is None:
            self._definir_status("Escreva ou abra um texto e clique em Executar (F5) ou Passo ▶.",
                                 "neutro")
            self.var_info.set("")
            return
        navegador = self.navegador
        configuracao = navegador.configuracao_atual()
        passo = navegador.passo_atual()
        acao = "pronto para ler a fita" if passo is None else descrever_acao(passo)
        self.var_info.set(f"Estado: {configuracao.estado}     "
                          f"Passo {navegador.indice} de {navegador.total}     Ação: {acao}")
        resultado = navegador.resultado_visivel()      # só existe no fim
        if resultado is None:
            self._definir_status(f"Passo {navegador.indice} de {navegador.total} · "
                                 f"Estado {configuracao.estado} · Ação: {acao}", "neutro")
        elif resultado.aceita:
            self._definir_status(f"✔ ACEITA: a fita foi consumida e o estado "
                                 f"{resultado.configuracao_final.estado} ∈ F.", "verde")
        else:
            self._definir_status(f"✘ REJEITADA: {resultado.falha.tipo.value} — "
                                 f"{resultado.falha.mensagem}", "vermelho")
        self._marcar_rejeicao(resultado)

    def _definir_status(self, texto: str, cor: str) -> None:
        self.status.configure(text=texto, bg=CORES[cor], fg=CORES["branco"])

    # ------------------------------------------------------------------ marcas no texto

    def _limpar_marcas_do_texto(self) -> None:
        self.entrada.tag_remove("erro", "1.0", "end")
        self.entrada.tag_remove("pendente", "1.0", "end")

    def _ao_editar_entrada(self, _evento) -> None:
        if self.entrada.edit_modified():
            self.entrada.edit_modified(False)
            self._limpar_marcas_do_texto()   # a posição marcada já não vale

    def _marcar(self, etiqueta: str, linha: int, coluna: int, tamanho: int) -> None:
        intervalo = intervalo_destaque(self._texto_da_entrada(), linha, coluna, tamanho)
        if intervalo is None:
            return
        inicio, fim = intervalo
        self.entrada.tag_add(etiqueta, f"1.0+{inicio}c", f"1.0+{fim}c")
        self.entrada.see(f"1.0+{inicio}c")

    def _marcar_erro_lexico(self, erro: ErroLexico) -> None:
        self._marcar("erro", erro.linha, erro.coluna, 1)

    def _marcar_rejeicao(self, resultado: Resultado | None) -> None:
        """Destaca no texto onde o APD travou (e, se for o caso, a abertura pendente)."""
        self._limpar_marcas_do_texto()
        if resultado is None or resultado.falha is None or self._texto_mudou():
            return
        token = resultado.falha.token
        if token is not None:
            self._marcar("erro", token.linha, token.coluna, len(token.lexema))
        abertura = encontrar_abertura_pendente(resultado)
        if abertura is not None and token is not None and token.simbolo == MARCADOR_FIM:
            self._marcar("pendente", abertura.linha, abertura.coluna, len(abertura.lexema))

    # ------------------------------------------------------------------ arquivo e definição

    def abrir_arquivo(self) -> None:
        pasta = Path("exemplos")
        if not pasta.is_dir():
            pasta = Path(__file__).resolve().parent.parent / "exemplos"
        caminho = filedialog.askopenfilename(
            parent=self.raiz, title="Abrir arquivo de entrada",
            initialdir=str(pasta) if pasta.is_dir() else ".",
            filetypes=[("Texto, XML e HTML", "*.txt *.xml *.html *.htm"),
                       ("Todos os arquivos", "*.*")])
        if not caminho:
            return
        try:
            conteudo = Path(caminho).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as erro:
            messagebox.showerror("Não foi possível abrir o arquivo",
                                 f"{caminho}\n\n{erro}", parent=self.raiz)
            return
        self.entrada.delete("1.0", "end")
        self.entrada.insert("1.0", conteudo)
        self.limpar_execucao()

    def mostrar_definicao_formal(self) -> None:
        """Janela com a tupla M = (Q, Σ, Γ, δ, q0, Z0, F) e a tabela δ."""
        if self._janela_formal is not None and self._janela_formal.winfo_exists():
            self._janela_formal.lift()
            self._janela_formal.focus_force()
            return
        janela = tk.Toplevel(self.raiz)
        janela.title("Definição formal")
        janela.geometry("760x560")
        texto = tk.Text(janela, wrap="none", font=self.fonte_mono_ui, bg=CORES["fundo"],
                        fg=CORES["texto"], padx=12, pady=10)
        rolagem = ttk.Scrollbar(janela, orient="vertical", command=texto.yview)
        texto.configure(yscrollcommand=rolagem.set)
        rolagem.pack(side="right", fill="y")
        texto.pack(side="left", fill="both", expand=True)
        linhas = [self.apd.tupla_formal(), "", "Tabela δ:"]
        for numero, transicao in enumerate(self.apd.tabela_transicoes(), start=1):
            linhas.append(f"  {numero:>3}  {transicao}")
        texto.insert("1.0", "\n".join(linhas))
        texto.configure(state="disabled")
        self._janela_formal = janela


# --------------------------------------------------------------------------- main


def maximizar(raiz: "tk.Tk") -> None:
    """Abre a janela maximizada, para caber inteira no projetor (Windows e macOS).

    Fica fora de ``JanelaAPD`` para que os testes possam criar a janela escondida.
    Onde o estado ``zoomed`` não existe (alguns gerenciadores do Linux), mantém o
    tamanho inicial.
    """
    try:
        raiz.state("zoomed")
    except tk.TclError:
        pass


def main() -> int:
    """Abre a janela (``python -m apd --gui``). Devolve 0, ou 2 se não deu para abrir."""
    if tk is None:
        print("Não foi possível abrir a interface gráfica: o tkinter não está instalado "
              "(no Linux, instale o pacote python3-tk).", file=sys.stderr)
        return 2
    if sys.platform == "win32":
        try:    # texto nítido no projetor em telas com escala de 125%/150%
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    try:
        raiz = tk.Tk()
    except tk.TclError as erro:
        print(f"Não foi possível abrir a janela: {erro}", file=sys.stderr)
        return 2
    janela = JanelaAPD(raiz)
    maximizar(raiz)
    if not janela.pronta:
        raiz.destroy()
        return 2
    raiz.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
