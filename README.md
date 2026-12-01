# APD Validador

Simulador de **Autômato com Pilha Determinístico (APD)** para validar estruturas
aninhadas, feito em Python puro (somente biblioteca padrão) para a AV2 de
**Linguagens Formais e Autômatos**, Desafio 4: *Validador de Sintaxe com Autômato com Pilha*.

O programa lê um texto, transforma esse texto em uma fita de símbolos e executa um APD
M = (Q, Σ, Γ, δ, q0, Z0, F) sobre ela, mostrando **a pilha a cada símbolo consumido**
(empilha, desempilha ou mantém) e, quando a entrada é rejeitada, **o motivo exato da falha**.

## O que o APD valida

Dois autômatos, cada um descrito em um arquivo JSON na pasta `automatos/`:

| Autômato | Arquivo | O que reconhece |
|---|---|---|
| Tags XML/HTML (subconjunto) | `automatos/xml_tags.json` | Abertura e fechamento corretamente aninhados das tags `html`, `body`, `div`, `p`, `ul` e `li`, com texto entre elas |
| Expressões balanceadas | `automatos/expressoes.json` | Parênteses `( )`, colchetes `[ ]` e chaves `{ }` balanceados e corretamente aninhados, com qualquer conteúdo entre eles (ex.: `{[(2+3)*a]}`) |

Detalhes que valem para a entrada XML:

- atributos são ignorados (`<div class="x">` é lido como `<div>`) e o nome da tag não
  diferencia maiúsculas de minúsculas;
- comentários `<!-- ... -->`, espaços e quebras de linha são ignorados;
- tags fora do subconjunto (`<table>`, `<br/>` etc.) são rejeitadas, porque não
  pertencem ao alfabeto de entrada Σ.

Exemplos de motivos de rejeição que o programa informa: *fechamento incompatível com o
topo da pilha*, *fechamento sem abertura correspondente*, *pilha não vazia ao fim da
entrada* e *símbolo fora do alfabeto*, sempre com linha e coluna do símbolo. Um texto que
nem chega a virar fita (por exemplo, `<div` sem `>`) é apontado como *erro léxico*.

A definição formal completa (estados, alfabetos e a função de transição δ) está em
[docs/DEFINICAO_FORMAL.md](docs/DEFINICAO_FORMAL.md).

## Requisitos

- **Python 3.10 ou superior** (`python --version` para conferir).
- **Nenhuma dependência externa.** Só a biblioteca padrão (`json`, `dataclasses`,
  `argparse`, `tkinter`, `unittest` etc.). Não é preciso `pip install`.
- Para a interface gráfica: `tkinter`, que já vem com o instalador oficial do Python
  no Windows e no macOS. Em algumas distribuições Linux é preciso instalar o pacote
  `python3-tk`.

## Como executar

```bash
git clone https://github.com/SidneyCirinoSF/apd-validador.git
cd apd-validador
```

Na raiz do repositório:

```bash
python -m apd                                   # menu interativo no terminal
python -m apd --gui                             # abre a interface gráfica (tkinter)

# validar um texto direto pela linha de comando
python -m apd -a xml_tags -e "<div><p>Olá</p></div>"

# validar o conteúdo de um arquivo
python -m apd -a expressoes -f exemplos/expressoes/valida_01.txt

# opções de exibição (combinam com -e ou -f)
python -m apd ... --passo                       # pausa a cada passo (Enter avança, q para)
python -m apd ... --atraso 0.4                  # animação automática, 0,4 s por passo
python -m apd ... --definicao                   # mostra M = (...) e a tabela δ
python -m apd ... --sem-cor                     # desliga as cores ANSI

python -m apd -h                                # lista todas as opções
```

- `-a` aceita o nome curto do autômato (`xml_tags`, `expressoes`) ou o caminho do JSON
  (`-a automatos/xml_tags.json`).
- `-e` e `-f` precisam de `-a`. Só com `-a`, o menu abre com esse autômato; sem nenhuma
  opção, abre com o de tags XML.
- `--definicao` também funciona sem `-e`/`-f`: `python -m apd -a expressoes --definicao`.
- Códigos de saída: **0** aceita; **1** rejeitada ou erro léxico; **2** erro de uso,
  arquivo inexistente ou autômato inválido.
- A pasta [exemplos/](exemplos/README.md) traz entradas válidas e inválidas prontas, com o
  resultado esperado de cada uma.

No Windows, se `python` não for reconhecido, use `py` no lugar (ex.: `py -m apd`).

## Exemplo de saída

A pilha é escrita com o **topo à esquerda** e Z0 marca o fundo. As colunas Estado, Lê e
Topo são da configuração **antes** do passo; a coluna Pilha é a pilha **depois** dele.

### Entrada aceita

![CLI: entrada aceita](docs/imagens/cli_aceita.png)

```text
$ python -m apd -a xml_tags -e "<div><p>Olá</p></div>" --sem-cor
Autômato: Tags XML/HTML (subconjunto)
Fita:     <div> <p> #texto </p> </div> $        (6 símbolos)

Passo │ Estado │ Lê     │ Topo │ Transição                       │ Ação       │ Pilha (topo → fundo)
──────┼────────┼────────┼──────┼─────────────────────────────────┼────────────┼─────────────────────
    1 │ q0     │ <div>  │ Z0   │ δ(q0, <div>, Z0) = (q0, DIV Z0) │ empilha    │ DIV Z0
    2 │ q0     │ <p>    │ DIV  │ δ(q0, <p>, DIV) = (q0, P DIV)   │ empilha    │ P DIV Z0
    3 │ q0     │ #texto │ P    │ δ(q0, #texto, P) = (q0, P)      │ mantém     │ P DIV Z0
    4 │ q0     │ </p>   │ P    │ δ(q0, </p>, P) = (q0, ε)        │ desempilha │ DIV Z0
    5 │ q0     │ </div> │ DIV  │ δ(q0, </div>, DIV) = (q0, ε)    │ desempilha │ Z0
    6 │ q0     │ $      │ Z0   │ δ(q0, $, Z0) = (qf, Z0)         │ mantém     │ Z0

✔ ACEITA: a fita foi consumida e o estado qf ∈ F.
```

### Entrada rejeitada

![CLI: entrada rejeitada](docs/imagens/cli_rejeitada.png)

```text
$ python -m apd -a xml_tags -e "<div><p>oi</div>" --sem-cor
Autômato: Tags XML/HTML (subconjunto)
Fita:     <div> <p> #texto </div> $        (5 símbolos)

Passo │ Estado │ Lê     │ Topo │ Transição                       │ Ação    │ Pilha (topo → fundo)
──────┼────────┼────────┼──────┼─────────────────────────────────┼─────────┼─────────────────────
    1 │ q0     │ <div>  │ Z0   │ δ(q0, <div>, Z0) = (q0, DIV Z0) │ empilha │ DIV Z0
    2 │ q0     │ <p>    │ DIV  │ δ(q0, <p>, DIV) = (q0, P DIV)   │ empilha │ P DIV Z0
    3 │ q0     │ #texto │ P    │ δ(q0, #texto, P) = (q0, P)      │ mantém  │ P DIV Z0
    - │ q0     │ </div> │ P    │ nenhuma transição para (q0, </div>, P)

✘ REJEITADA: fechamento incompatível com o topo da pilha
  '</div>' (linha 1, coluna 11) é incompatível com o topo da pilha '<p>': era esperado '</p>'.

     1 │ <div><p>oi</div>
       │           ^
```

A linha `-` mostra a configuração em que o APD **trava**: δ(q0, `</div>`, P) não está
definida. O diagnóstico usa a própria δ para dizer qual fechamento era esperado.

O símbolo `$` é o marcador de fim de entrada que o tokenizador acrescenta ao final da
fita; o porquê dele está em [docs/ARQUITETURA.md](docs/ARQUITETURA.md) §4.

### Passo a passo

Com `--passo` (Enter avança) ou `--atraso` (animação), cada movimento aparece em detalhe,
com o cabeçote `^` na fita e a pilha desenhada. Trecho do passo 2 da entrada aceita acima:

```text
── Passo 2 de 6 ──────────────────────────────────────────
Fita:   <div>  <p>  #texto  </p>  </div>  $
               ^
Estado: q0    Lê: <p> (linha 1, coluna 6)    Topo: DIV
Transição: δ(q0, <p>, DIV) = (q0, P DIV)    →  EMPILHA P

Pilha:
   ┌───────┐
   │   P   │ ← topo
   ├───────┤
   │  DIV  │
   ├───────┤
   │  Z0   │
   └───────┘
```

## Interface gráfica

`python -m apd --gui` abre a janela tkinter: escolha o autômato, digite o texto (ou use
**Abrir arquivo…**) e clique em **Executar (F5)**. Depois navegue com **Passo ►**,
**◄ Voltar**, **Reiniciar** ou **Animar ►►**. A janela mostra a fita com o cabeçote, a
pilha crescendo e diminuindo, a tabela δ com a transição usada destacada, o log dos passos
e o veredicto. O botão **Definição formal** mostra a 7-tupla e a tabela δ do autômato.

Passo a passo (`exemplos/xml/valido_01.xml`, passo 11 de 21, no meio da lista `<ul>`):

![GUI: execução passo a passo](docs/imagens/gui_passo_a_passo.png)

Entrada aceita (o mesmo arquivo, depois do último passo):

![GUI: entrada aceita](docs/imagens/gui_aceita.png)

Entrada rejeitada (`exemplos/xml/invalido_fechamento_incompativel.xml`), com o trecho do
erro destacado no texto:

![GUI: entrada rejeitada](docs/imagens/gui_rejeitada.png)

## Como rodar os testes

Os testes usam `unittest`, da biblioteca padrão, e cobrem os modelos, o núcleo do APD, o
carregador, os JSON dos autômatos, o tokenizador, o diagnóstico, a CLI e a GUI:

```bash
python -m unittest discover -s tests -v
```

Os JSON da pasta `automatos/` são gerados por `python ferramentas/gerar_automatos.py`.

## Estrutura do repositório

```text
apd-validador/
├── apd/            pacote principal: modelos, núcleo do APD, tokenizador, diagnóstico, CLI e GUI
├── automatos/      definição formal dos autômatos em JSON
├── ferramentas/    gerador dos arquivos JSON
├── exemplos/       entradas válidas e inválidas para testar e demonstrar
├── tests/          testes com unittest
└── docs/           documentação do projeto (e os prints em docs/imagens/)
```

A descrição de cada módulo e de quem é responsável por ele está em
[docs/ARQUITETURA.md](docs/ARQUITETURA.md) §2.

## Mapa da documentação

| Documento | Para que serve |
|---|---|
| [docs/ENUNCIADO.md](docs/ENUNCIADO.md) | Resumo do enunciado da AV2, critérios de avaliação e onde cada requisito é atendido |
| [docs/DEFINICAO_FORMAL.md](docs/DEFINICAO_FORMAL.md) | Definição formal M = (Q, Σ, Γ, δ, q0, Z0, F) dos dois autômatos |
| [docs/ARQUITETURA.md](docs/ARQUITETURA.md) | Contrato técnico entre os módulos: nomes, assinaturas e convenções |
| [exemplos/README.md](exemplos/README.md) | Entradas de exemplo e o resultado esperado de cada uma |
| [docs/ROTEIRO_DEMO.md](docs/ROTEIRO_DEMO.md) | Roteiro da demonstração ao vivo (CLI e GUI) |
| [docs/APRESENTACAO.md](docs/APRESENTACAO.md) | Roteiro da apresentação no Prezi |
| [docs/CONTRIBUINDO.md](docs/CONTRIBUINDO.md) | Guia de Git e GitHub da equipe: branch, commit, pull request e Kanban |
| [docs/TAREFAS.md](docs/TAREFAS.md) | Divisão das tarefas e ordem de execução |

Quadro Kanban: aba Projects do repositório.

## Equipe

| Integrante | GitHub | Responsabilidade |
|---|---|---|
| Sidney (líder) | [@SidneyCirinoSF](https://github.com/SidneyCirinoSF) | Contratos (`modelos.py`) e núcleo do APD (`automato.py`, `carregador.py`) (#1, #2); diagnóstico de falhas (`diagnostico.py`, #5); interface de terminal (`cli.py`, `__main__.py`, #6); roteiro da demonstração (#9); apresentação no Prezi (#10); teste de integração e integração final (#11) |
| Joalison | [@Joalison7](https://github.com/Joalison7) | Gerador e JSON dos autômatos (`ferramentas/gerar_automatos.py`, `automatos/`, #3) |
| Wagner Daniel | [@WagnerDaniell](https://github.com/WagnerDaniell) | Tokenizador (`tokenizador.py`, #4) |
| Pedro Valença | [@PedroValencav2](https://github.com/PedroValencav2) | Exemplos de entrada e resultados esperados (`exemplos/`, #7) |
| Fabrício | [@Cibr0](https://github.com/Cibr0) | Interface gráfica tkinter (`gui.py`, #8) |

## Disciplina

| | |
|---|---|
| Instituição | Centro Universitário Maurício de Nassau (UNINASSAU) |
| Curso | Ciência da Computação, 6º período, turma da manhã |
| Disciplina | Linguagens Formais e Autômatos |
| Professor | Alamy Veríssimo Pereira Jr. |
| Avaliação | AV2 (2026.2), tipo Projetos, Desafio 4 |
| Apresentação | 03/12/2026 (quinta-feira), com slides no Prezi |
