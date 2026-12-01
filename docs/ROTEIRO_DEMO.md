# Roteiro da demonstração ao vivo

Roteiro da **seção 6 do Prezi** (demonstração ao vivo, cerca de **5,5 min**) da apresentação
de 03/12/2026. Aqui está o que digitar, em que ordem, o que deve aparecer na tela, o que
falar e o que fazer se algo falhar. Qualquer pessoa do grupo deve conseguir assumir o lugar
de quem faltar usando só este documento.

Ordem da demo: primeiro uma entrada **aceita** (o caminho normal do APD), depois os
**tipos de rejeição** da teoria (fechamento incompatível, pilha não vazia, símbolo fora de
Σ e erro léxico) e, por fim, a **GUI**, que mostra a mesma computação de forma visual.

Todos os comandos foram executados na `main` (`faab7bf`); o registro do teste está no
[fim do documento](#registro-do-teste). Os trechos de saída abaixo foram copiados da
execução real com `--sem-cor`; na apresentação as cores ficam ligadas (verde para ACEITA,
vermelho para REJEITADA).

## 1. Preparação (antes de entrar na sala)

### Na véspera

- [ ] Python 3.10 ou superior no notebook que vai para o projetor (`python --version`).
      Se `python` não for reconhecido, usar `py` no lugar de `python` em todos os comandos.
- [ ] Repositório atualizado: `git checkout main && git pull`, de preferência na tag `v1.0`
      (criada no #11: `git checkout v1.0`).
- [ ] Todos os testes passando: `python -m unittest discover -s tests -v`
      (no teste deste roteiro: 244 testes, `OK`, cerca de 2 s).
- [ ] `python -m tkinter` abre a janelinha de teste do Tk (tkinter OK).
- [ ] GUI testada: `python -m apd --gui`, abrir `exemplos/xml/valido_01.xml`, clicar em
      **Animar ▶▶** e ver a barra verde de ACEITA no fim.
- [ ] Prezi **baixado para uso offline** (ou PDF exportado no pendrive). Link do Prezi:
      `<a definir no ensaio>`.
- [ ] Cópia do repositório num pendrive e o link do GitHub anotado:
      <https://github.com/SidneyCirinoSF/apd-validador>. Quem leva o pendrive:
      `<a definir no ensaio>`.
- [ ] Notebook reserva com o repositório clonado e os testes passando. Notebook reserva:
      `<a definir no ensaio>`.
- [ ] Este roteiro aberto num editor no notebook (para copiar e colar os comandos) e
      impresso ou no celular de quem conduz.

### Na sala, antes de começar

- [ ] Terminal com **fonte grande** (mínimo 18 a 20 pt), tema escuro com bom contraste,
      janela maximizada. De preferência o **Windows Terminal** (PowerShell ou cmd);
      **não** usar o Git Bash (ver Plano B: ele altera argumentos como `</p>`).
- [ ] Terminal já aberto **na pasta do repositório** e histórico limpo (`cls`).
- [ ] Acentos, δ, Σ, ε e as bordas da pilha aparecendo certo: rodar
      `python -m apd -a xml_tags --definicao` e conferir a primeira linha
      `M = (Q, Σ, Γ, δ, q0, Z0, F)`.
- [ ] Notificações desligadas (modo "Não incomodar"), carregador na tomada, protetor de tela
      e suspensão desligados. Wi-Fi **não** é necessário para o programa.
- [ ] Projetor em modo **Duplicar** (Win+P) e resolução conferida; a janela da GUI cabe na
      tela (se não couber, maximizar com Win+↑).
- [ ] Prezi aberto em tela cheia, parado no slide da seção 6.
- [ ] Combinar o sinal de tempo com quem cronometra (seção 6 deste roteiro).

## 2. Sequência da demonstração

### Visão geral

| # | Quem fala | Teclado | Onde | Comando / entrada | Mostra |
|---|---|---|---|---|---|
| 1 | Sidney | Sidney | CLI | `python -m apd -a xml_tags --definicao` | tupla M e tabela δ (56 transições) |
| 2 | Sidney | Sidney | CLI | `python -m apd -a xml_tags -e "<div><p>Olá</p></div>" --passo` | pilha crescendo e esvaziando, passo a passo (5 Enter) |
| 3 | Sidney | Sidney | CLI | `python -m apd -a expressoes -e "{[(2+3)*a]}" --atraso 0.5` | mesmo APD genérico, outra linguagem (animação de 9 passos) |
| 4 | Pedro | Sidney | CLI | `python -m apd -a xml_tags -f exemplos/xml/invalido_fechamento_incompativel.xml` | fechamento incompatível, `^` na linha 4, coluna 51 |
| 5 | Pedro | Sidney | CLI | `python -m apd -a xml_tags -f exemplos/xml/invalido_pilha_nao_vazia.xml` | pilha não vazia, 3 símbolos pendentes |
| 6 | Pedro | Sidney | CLI | `python -m apd -a xml_tags -f exemplos/xml/invalido_simbolo_fora_do_alfabeto.xml` | `<table>` ∉ Σ (linha 5, coluna 7) |
| 7 | Pedro | Sidney | CLI | `python -m apd -a xml_tags -f exemplos/xml/invalido_erro_lexico.xml` | erro léxico na linha 5, coluna 9 |
| 8 | Pedro | Sidney | CLI | `python -m apd -a expressoes -f exemplos/expressoes/invalida_fechamento_incompativel.txt` | `)` com `[` no topo: esperado `]` |
| 9 | Fabrício | Fabrício | GUI | `python -m apd --gui`, abrir `exemplos/xml/valido_01.xml`, **Animar ▶▶** | fita, pilha e δ destacada |
| 10 | Fabrício | Fabrício | GUI | **◀ Voltar** duas vezes e **Passo ▶** uma vez | caixa vermelha tracejada saindo da pilha |
| 11 | Sidney | Sidney | CLI | "Professor, quer testar alguma entrada?" | entrada livre (menu `python -m apd`, opção 2) |

Nos passos de Pedro, o ponto de partida é Sidney no teclado e Pedro explicando cada erro
(confirmar no ensaio, #11). Os comandos funcionam iguais no PowerShell e no cmd.

### Comandos para copiar e colar

```text
python -m apd -a xml_tags --definicao
python -m apd -a xml_tags -e "<div><p>Olá</p></div>" --passo
python -m apd -a expressoes -e "{[(2+3)*a]}" --atraso 0.5
python -m apd -a xml_tags -f exemplos/xml/invalido_fechamento_incompativel.xml
python -m apd -a xml_tags -f exemplos/xml/invalido_pilha_nao_vazia.xml
python -m apd -a xml_tags -f exemplos/xml/invalido_simbolo_fora_do_alfabeto.xml
python -m apd -a xml_tags -f exemplos/xml/invalido_erro_lexico.xml
python -m apd -a expressoes -f exemplos/expressoes/invalida_fechamento_incompativel.txt
python -m apd --gui
python -m apd
```

### Parte 1: CLI (Sidney, ~1,5 min)

#### Passo 1. Definição formal

```text
python -m apd -a xml_tags --definicao
```

**O que deve aparecer** (a tabela δ rola; subir até o começo para mostrar a tupla):

```text
M = (Q, Σ, Γ, δ, q0, Z0, F)  —  Tags XML/HTML (subconjunto)
  Q  = {q0, qf}
  Σ  = {#texto, $, </body>, </div>, </html>, </li>, </p>, </ul>, <body>, <div>, <html>, <li>, <p>, <ul>}
  Γ  = {BODY, DIV, HTML, LI, P, UL, Z0}
  δ  = 56 transições (ver tabela δ)
  ...
Tabela δ (56 transições):
  1  δ(q0, <html>, Z0) = (q0, HTML Z0)
  ...
 56  δ(q0, $, Z0) = (qf, Z0)
```

**O que falar:** "Esta é a mesma definição do slide; o programa lê do JSON
(`automatos/xml_tags.json`). São 2 estados, 14 símbolos de entrada, 7 de pilha e 56
transições: 42 de abertura, 6 de fechamento, 7 de texto e 1 de aceitação."

#### Passo 2. Uma entrada aceita, passo a passo

```text
python -m apd -a xml_tags -e "<div><p>Olá</p></div>" --passo
```

Apertar **Enter** a cada passo (são 6 passos, 5 Enter). `q` pula direto para o resultado.

**O que deve aparecer** (passo 2 e o final):

```text
Autômato: Tags XML/HTML (subconjunto)
Fita:     <div> <p> #texto </p> </div> $        (6 símbolos)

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
[Enter] próximo passo   [q] parar
...
── Passo 6 de 6 ──────────────────────────────────────────
Estado: q0    Lê: $ (fim da entrada; linha 1, coluna 22)    Topo: Z0
Transição: δ(q0, $, Z0) = (qf, Z0)    →  MANTÉM (a pilha não muda)

✔ ACEITA: a fita foi consumida e o estado qf ∈ F.
```

**O que falar:** ler em voz alta 2 ou 3 transições. Por exemplo: "no passo 2, em q0, lendo
`<p>` com DIV no topo, aplicamos δ(q0, `<p>`, DIV) = (q0, P DIV): empilha P"; no passo 4,
"lendo `</p>` com P no topo, desempilha". No fim: "o texto `Olá` virou um único símbolo
`#texto`, que mantém a pilha. Aceita porque a fita foi consumida e terminamos em qf ∈ F;
o `$` só leva a qf com Z0 no topo, isto é, com tudo fechado."

#### Passo 3. Outra linguagem, mesmo código

```text
python -m apd -a expressoes -e "{[(2+3)*a]}" --atraso 0.5
```

Roda sozinho, meio segundo por passo (9 passos, cerca de 4,4 s).

**O que deve aparecer:**

```text
Autômato: Expressões balanceadas
Fita:     { [ ( x ) x ] } $        (9 símbolos)

── Passo 4 de 9 ──────────────────────────────────────────
Estado: q0    Lê: x "2+3" (linha 1, coluna 4)    Topo: PAR
Transição: δ(q0, x, PAR) = (q0, PAR)    →  MANTÉM (a pilha não muda)
...
✔ ACEITA: a fita foi consumida e o estado qf ∈ F.
```

**O que falar:** "Mesmo código, só mudou o JSON. Aqui Σ tem 8 símbolos e δ tem 20
transições. O operando `2+3` virou um único `x`; a pilha guarda CHA, COL e PAR."

### Parte 2: casos de erro (Pedro, ~2 min)

#### Passo 4. Fechamento incompatível

```text
python -m apd -a xml_tags -f exemplos/xml/invalido_fechamento_incompativel.xml
```

**O que deve aparecer:**

```text
    5 │ q0     │ #texto │ P    │ δ(q0, #texto, P) = (q0, P)            │ mantém  │ P DIV BODY HTML Z0
    - │ q0     │ </div> │ P    │ nenhuma transição para (q0, </div>, P)

✘ REJEITADA: fechamento incompatível com o topo da pilha
  '</div>' (linha 4, coluna 51) é incompatível com o topo da pilha '<p>': era esperado '</p>'.

     4 │       <p>Texto sem fechar o paragrafo antes da div</div>
       │                                                   ^
```

**O que falar (Pedro):** "O APD trava ao ler `</div>` em q0 com P no topo: não existe
δ(q0, `</div>`, P). A mensagem vem de δ: existe uma transição que desempilha com `</div>`,
mas para o topo DIV; e o fechamento esperado é o que desempilharia P, ou seja, `</p>`."

#### Passo 5. Pilha não vazia ao fim da entrada

```text
python -m apd -a xml_tags -f exemplos/xml/invalido_pilha_nao_vazia.xml
```

**O que deve aparecer:**

```text
   11 │ q0     │ </ul>  │ UL   │ δ(q0, </ul>, UL) = (q0, ε)            │ desempilha │ DIV BODY HTML Z0
    - │ q0     │ $      │ DIV  │ nenhuma transição para (q0, $, DIV)

✘ REJEITADA: pilha não vazia ao fim da entrada
  Pilha não vazia ao fim da entrada: '<div>' foi aberto e nunca fechado (3 símbolos pendentes).

     7 │       </ul>
       │            ^ fim da entrada ($)
     3 │     <div>
       │     ^ '<div>' aberto aqui
```

**O que falar (Pedro):** "Até o `</ul>` está tudo certo. Só percebemos o erro no `$`, o
marcador de fim: só existe δ(q0, `$`, Z0), e o topo ainda é DIV. Sobraram `<div>`,
`<body>` e `<html>` abertos (3 pendentes, sem contar o Z0)."

#### Passo 6. Símbolo fora do alfabeto

```text
python -m apd -a xml_tags -f exemplos/xml/invalido_simbolo_fora_do_alfabeto.xml
```

**O que deve aparecer:**

```text
    - │ q0     │ <table> │ DIV  │ nenhuma transição para (q0, <table>, DIV)

✘ REJEITADA: símbolo fora do alfabeto
  Símbolo '<table>' (linha 5, coluna 7) não pertence ao alfabeto de entrada Σ.

     5 │       <table>
       │       ^
```

**O que falar (Pedro):** "O tokenizador aceita `<table>`: virou um token normal na fita.
Quem rejeita é o APD, porque `<table>` não pertence a Σ."

#### Passo 7. Erro léxico

```text
python -m apd -a xml_tags -f exemplos/xml/invalido_erro_lexico.xml
```

**O que deve aparecer:**

```text
✘ ERRO LÉXICO: Linha 5, coluna 9: caractere inválido '!' no nome da tag
  O texto não pôde ser transformado em fita, então o APD nem começou.

     5 │       <d!v>Conteudo quebrado</div>
       │         ^
```

**O que falar (Pedro):** "Aqui é erro léxico: `<d!v>` nem vira símbolo, o texto nem virou
fita. Repare que não há tabela de passos: o APD nem começou. No passo anterior foi
diferente: `<table>` virou fita e o APD rejeitou."

#### Passo 8. A mesma regra em expressões

```text
python -m apd -a expressoes -f exemplos/expressoes/invalida_fechamento_incompativel.txt
```

**O que deve aparecer:**

```text
   12 │ q0     │ x  │ COL  │ δ(q0, x, COL) = (q0, COL)     │ mantém     │ COL PAR CHA Z0
    - │ q0     │ )  │ COL  │ nenhuma transição para (q0, ), COL)

✘ REJEITADA: fechamento incompatível com o topo da pilha
  ')' (linha 3, coluna 10) é incompatível com o topo da pilha '[': era esperado ']'.

     3 │   ([c - d)]
       │          ^
```

**O que falar (Pedro):** "Mesma regra de δ, outra linguagem: em `([c - d)]`, o `)` chega com
`[` no topo. Era esperado `]`."

### Parte 3: GUI (Fabrício, ~2 min)

A GUI não foi aberta no teste por agente; a descrição abaixo vem de `apd/gui.py` e dos
prints em `docs/imagens/gui_*.png`. Conferir na tela durante o ensaio (#11).

#### Passo 9. Abrir um exemplo e animar

```text
python -m apd --gui
```

1. A janela "Validador APD — Autômato com Pilha Determinístico" abre já com
   **Tags XML/HTML (subconjunto)** selecionado. Se abrir atrás do Prezi, usar Alt+Tab.
2. Clicar em **Abrir arquivo…** (canto superior direito). A caixa de diálogo abre na pasta
   `exemplos`: entrar em `xml` e escolher `valido_01.xml`.
3. Clicar em **Animar ▶▶**. O botão vira **Pausar ⏸** e a animação anda sozinha: 21 passos
   em cerca de 17 s com a barra de velocidade no meio (0,8 s por passo). Para acelerar,
   arrastar a barra para "rápido".

**O que deve aparecer** (ver `docs/imagens/gui_passo_a_passo.png` e `gui_aceita.png`):

```text
Fita de entrada:  símbolos já lidos em cinza; o atual em amarelo, com o "cabeçote" embaixo
Pilha (topo em cima):  caixa nova em verde com "◀ topo"; chega a 6 caixas
                       (LI, UL, DIV, BODY, HTML, Z0) dentro da lista
Tabela δ (56 transições):  a linha usada fica amarela, com ▶ (ex.: ▶41 δ(q0, <li>, UL))
Log:  verde = empilha, vermelho = desempilha, azul = mantém
Linha de estado:  Estado: q0     Passo 11 de 21     Ação: EMPILHA LI
No fim (barra verde):  ✔ ACEITA: a fita foi consumida e o estado qf ∈ F.
```

**O que falar (Fabrício):** "A altura da pilha é a profundidade do aninhamento: abertura
empilha, fechamento desempilha, texto mantém. A linha amarela da tabela muda conforme o
topo, porque δ só olha (q, a, X): o estado, o símbolo lido e o **topo**. A GUI não calcula
nada: só reexibe os passos que o núcleo já calculou."

#### Passo 10. Voltar e ver um desempilha

Com a animação no fim (Passo 21 de 21):

1. Clicar **◀ Voltar** duas vezes: vai para o **Passo 19 de 21**, pilha `HTML Z0`.
2. Clicar **Passo ▶** uma vez: **Passo 20 de 21**, δ(q0, `</html>`, HTML) = (q0, ε),
   **Ação: DESEMPILHA HTML**.

**O que deve aparecer:** a caixa **HTML ✕** aparece vermelha e tracejada acima do topo e
some em menos de 1 s (cerca de 0,65 s); fica só Z0. Se ninguém viu, repetir ◀ Voltar e
Passo ▶. As setas ← e → do teclado fazem o mesmo (com o foco fora da caixa de texto).

**O que falar (Fabrício):** "Voltando um passo, a pilha volta a ter HTML; avançando,
`</html>` com HTML no topo desempilha: γ = ε."

**Extra, se sobrar tempo:** apagar a caixa **Entrada**, digitar `<div><p>oi</div>` e
apertar **F5** (Executar). A barra fica vermelha com "✘ REJEITADA: fechamento incompatível
com o topo da pilha" e o `</div>` fica destacado em vermelho no texto
(como em `docs/imagens/gui_rejeitada.png`).

### Encerramento (Sidney)

#### Passo 11. Entrada do professor

"Professor, quer testar alguma entrada?" Usar o menu, que aceita qualquer texto sem
problema de aspas:

```text
python -m apd
```

O menu abre no autômato de tags XML. **Opção 2** (Digitar uma cadeia) e digitar a entrada;
**Enter** sozinho testa a entrada vazia. Para expressões: **opção 1**, depois **1**
(Expressões balanceadas), depois **opção 2**. **Opção 6** troca o modo para passo a passo.
**0** sai.

Algumas entradas prováveis, com o resultado já conferido, estão na seção 3.

### Cronometragem

Tempos de execução medidos por agente no notebook de desenvolvimento (comando sozinho,
sem fala). A duração com fala é estimada.

| Passo | Comando | Execução medida | Duração estimada com fala |
|---|---|---|---|
| 1 | `--definicao` | 0,27 s | 25 s |
| 2 | `--passo` (5 Enter) | 0,27 s + tempo dos Enter | 40 s |
| 3 | `--atraso 0.5` | 4,38 s | 25 s |
| **CLI** | | | **1 min 30 s** |
| 4 | fechamento incompatível | 0,50 s | 30 s |
| 5 | pilha não vazia | 0,47 s | 25 s |
| 6 | fora do alfabeto | 0,41 s | 20 s |
| 7 | erro léxico | 0,38 s | 20 s |
| 8 | expressões | 0,29 s | 20 s |
| **Casos de erro** | | | **1 min 55 s** |
| 9 | GUI: abrir, carregar, animar | não medida (janela não aberta); animação calculada: 21 × 0,8 s = 16,8 s | 1 min 15 s |
| 10 | GUI: voltar e avançar | instantâneo | 30 s |
| **GUI** | | | **1 min 45 s** |
| **Total (passos 1 a 10)** | | 7,0 s de CLI + 16,8 s de animação | **5 min 10 s** (folga de 20 s para trocar de pessoa) |
| 11 | entrada do professor | ~0,3 s por entrada | fora do tempo; só se sobrar ou se pedirem |

Ensaio real: ___

Se o tempo estourar, pular os passos 3, 8 e 10 (economiza cerca de 1 min 15 s).

## 3. Entradas "surpresa" (o professor pode pedir)

Todas foram executadas na `main` e o resultado abaixo é a saída real. As 17 foram
conferidas no Windows PowerShell 5.1 e no cmd com os comandos listados logo depois da
tabela (exceções nas observações sobre aspas). Na dúvida sobre aspas, digitar pelo menu:
`python -m apd`, opção 2 (o menu lê a linha inteira, sem nenhum problema de aspas).

| # | Entrada | Autômato | Resultado conferido | Onde trava e por quê |
|---|---|---|---|---|
| 1 | (vazia) | qualquer | ACEITA | a fita é só `$` e δ(q0, `$`, Z0) = (qf, Z0): ε pertence à linguagem |
| 2 | `<div><p></div></p>` | xml | REJEITADA: fechamento incompatível, `'</div>'` (linha 1, coluna 9), esperado `'</p>'` | cruzamento: lê `</div>` com P no topo |
| 3 | `<ul><li>a</li><li>b</li></ul>` | xml | ACEITA | irmãos: empilha e desempilha LI duas vezes |
| 4 | `<DIV CLASS="x">oi</div>` | xml | ACEITA (fita `<div> #texto </div> $`) | maiúsculas e atributos são normalizados pelo tokenizador |
| 5 | `<!-- <p> --><div></div>` | xml | ACEITA (fita `<div> </div> $`) | o comentário é descartado antes de virar fita |
| 6 | `</p>` | xml | REJEITADA: fechamento sem abertura, `'</p>'` (linha 1, coluna 1) | lê `</p>` com Z0 no topo |
| 7 | `<p><p><p>` | xml | REJEITADA: pilha não vazia, 3 símbolos pendentes | trava no `$` com P no topo |
| 8 | `<li><html></html></li>` | xml | ACEITA | **limitação**: o APD verifica só o balanceamento, não as regras de HTML |
| 9 | `<br/>` | xml | REJEITADA: símbolo fora do alfabeto, `'<br/>'` (linha 1, coluna 1) | auto-fechada não está no subconjunto, então ∉ Σ |
| 10 | `2*(3+[4-1])` | expressões | ACEITA (fita `x ( x [ x ] ) $`) | operandos viram `x`; os delimitadores fecham na ordem certa |
| 11 | `((a)` | expressões | REJEITADA: pilha não vazia, 1 símbolo pendente, `'('` aberto na coluna 1 | trava no `$` com PAR no topo |
| 12 | `)(` | expressões | REJEITADA: fechamento sem abertura, `')'` (linha 1, coluna 1) | lê `)` com Z0 no topo |
| 13 | `{[}]` | expressões | REJEITADA: fechamento incompatível, `'}'` (linha 1, coluna 3), esperado `']'` | lê `}` com COL no topo |
| 14 | `<div` | xml | ERRO LÉXICO: linha 1, coluna 1, `'<' sem '>' correspondente` | o texto nem vira fita; o APD não começa |
| 15 | `<span>oi</span>` | xml | REJEITADA: símbolo fora do alfabeto, `'<span>'` (linha 1, coluna 1) | `span` ∉ T, então `<span>` ∉ Σ |
| 16 | `(+)` | expressões | ACEITA (fita `( x ) $`) | **limitação**: só o balanceamento é verificado, não a aritmética |
| 17 | `Olá` | xml | ACEITA (fita `#texto $`) | texto fora de tags é permitido (δ(q0, `#texto`, Z0) = (q0, Z0)) |

Comandos (funcionam iguais no PowerShell e no cmd, salvo as observações):

```text
python -m apd -a xml_tags -e ""
python -m apd -a xml_tags -e "<div><p></div></p>"
python -m apd -a xml_tags -e "<ul><li>a</li><li>b</li></ul>"
python -m apd -a xml_tags -e "<DIV CLASS='x'>oi</div>"
python -m apd -a xml_tags -e "<!-- <p> --><div></div>"
python -m apd -a xml_tags -e "</p>"
python -m apd -a xml_tags -e "<p><p><p>"
python -m apd -a xml_tags -e "<li><html></html></li>"
python -m apd -a xml_tags -e "<br/>"
python -m apd -a expressoes -e "2*(3+[4-1])"
python -m apd -a expressoes -e "((a)"
python -m apd -a expressoes -e ")("
python -m apd -a expressoes -e "{[}]"
python -m apd -a xml_tags -e "<div"
python -m apd -a xml_tags -e "<span>oi</span>"
python -m apd -a expressoes -e "(+)"
python -m apd -a xml_tags -e "Olá"
```

Observações sobre aspas:

- **Entrada vazia (1):** `-e ""` funciona no cmd, mas o **Windows PowerShell 5.1 descarta o
  `""`** e o programa responde `erro: argument -e/--entrada: expected one argument`. No
  PowerShell, usar o menu: `python -m apd`, opção 2 e **Enter** sozinho.
- **Atributo com aspas (4):** no comando acima o valor está entre aspas **simples**
  (`CLASS='x'`), que o tokenizador também aceita e que passa igual nos dois shells. Se o
  professor quiser exatamente `<DIV CLASS="x">oi</div>`, **digitar pelo menu** (opção 2):
  conferido, dá ACEITA com a fita `<div> #texto </div> $`. Pela linha de comando também
  funciona, mas com aspas diferentes em cada shell: no cmd
  `-e "<DIV CLASS=\"x\">oi</div>"`; no PowerShell `-e '<DIV CLASS="x">oi</div>'`.
- `<`, `>`, `*`, `(`, `)`, `{`, `}` e `!` dentro de aspas duplas não causam problema nem no
  PowerShell nem no cmd (conferido). Não usar `$` dentro de aspas duplas no PowerShell.

## 4. Perguntas prováveis do professor

| # | Pergunta | Quem responde | Resposta curta |
|---|---|---|---|
| 1 | Por que não um AFD? | Sidney | O aninhamento não tem profundidade limitada e um AFD tem um número finito de estados. Pelo Lema do Bombeamento, { `(`ⁿ `)`ⁿ } não é regular; como L_expr ∩ `(`\* `)`\* dá exatamente essa linguagem, L_expr também não é regular (DEFINICAO_FORMAL.md §2). A pilha guarda as aberturas pendentes. |
| 2 | O que é determinístico aqui? | Sidney | Para cada (q, a, X) existe no máximo uma transição, e não há nenhuma ε-transição. Em qualquer configuração há no máximo um movimento possível. `APD.validar()` confere isso ao carregar o JSON e recusa uma definição que viole as condições. |
| 3 | Por que o `$`? | Wagner | Para aceitar sem ε. Uma ε-transição δ(q0, ε, Z0) conviveria com δ(q0, `<div>`, Z0) e quebraria o determinismo. Com o `$` no fim da fita, a aceitação δ(q0, `$`, Z0) = (qf, Z0) só acontece quando a entrada acabou **e** a pilha só tem Z0; se o topo não for Z0, o erro é exatamente "pilha não vazia". |
| 4 | De onde vem o 56? | Joalison | 6 tags × 7 símbolos de pilha = 42 aberturas (abre com qualquer topo), + 6 fechamentos (um por tag, só com o próprio topo), + 7 de texto (um por topo), + 1 de aceitação = 56. Nas expressões: 3 × 4 + 3 + 4 + 1 = 20. |
| 5 | Por que só 2 estados? | Joalison | Quem "lembra" o que está aberto é a pilha, não os estados. q0 processa a fita inteira; qf só é alcançado ao ler `$` com Z0 no topo. |
| 6 | Qual a diferença entre erro léxico e rejeição? | Wagner | Erro léxico: o texto nem vira fita (ex.: `<div` sem `>` ou `<d!v>`); o tokenizador, que é regular, para antes do APD. Rejeição: o texto vira fita e o APD trava (ex.: `<table>` vira token, mas ∉ Σ). |
| 7 | Como a mensagem de erro é gerada? | Sidney | Quando o APD trava, `diagnosticar` olha só δ e a configuração, sem regra especial de XML: símbolo ∉ Σ; `$` com topo ≠ Z0 (pilha não vazia); existe transição que desempilha com esse símbolo para outro topo (incompatível, ou sem abertura se o topo é Z0). O "esperado" é o símbolo que desempilharia o topo atual. |
| 8 | Por que esse exemplo dá esse erro? | Pedro | Dizer em que símbolo o APD trava e qual (estado, topo) não tem transição. Ex.: no passo 4, em q0 lendo `</div>` com P no topo; não existe δ(q0, `</div>`, P). Alguns tipos de falha (SEM_TRANSICAO, ESTADO_NAO_FINAL, LIMITE_DE_PASSOS) não têm exemplo porque nenhum texto os produz com nossos autômatos (`exemplos/README.md`, "Tipos sem exemplo"). |
| 9 | A GUI calcula a pilha? | Fabrício | Não. A GUI chama o mesmo `APD.executar` e só navega nos passos já calculados (`NavegadorPassos`). Não existe uma segunda pilha na interface; voltar um passo é só mostrar a configuração anterior. |
| 10 | Aceitação por estado final ou por pilha vazia? | Sidney | Por estado final: aceita se a fita foi consumida e o estado está em F = {qf}. Z0 nunca é desempilhado; como só se chega a qf lendo `$` com Z0 no topo, aceitar por estado final aqui equivale a terminar com a pilha "vazia". |

Se a pergunta for sobre a limitação (ex.: "`<li>` fora de `<ul>` é aceito?"): sim, o APD
reconhece só o balanceamento (uma linguagem livre de contexto do tipo Dyck). Regras como
"`<li>` só dentro de `<ul>`" não estão em δ; dariam para colocar com mais símbolos de pilha
e menos transições de abertura (DEFINICAO_FORMAL.md §4.7). Quem responde: Sidney.

## 5. Plano B

| Problema | O que fazer |
|---|---|
| GUI não abre ou tkinter dá erro | Seguir só pela CLI: `--passo` mostra a mesma pilha passo a passo. Para o passo 9, usar `python -m apd -a xml_tags -f exemplos/xml/valido_01.xml --atraso 0.3` (21 passos, cerca de 6 s, ACEITA). |
| GUI abre atrás do Prezi ou não cabe na tela | Alt+Tab até a janela; maximizar com Win+↑. |
| Notebook principal falha | Notebook reserva, já com o repositório clonado e os testes passando: `<a definir no ensaio>`. Se não houver, clonar do pendrive. |
| Projetor não reconhece ou resolução ruim | Win+P → Duplicar; baixar para 1280×720; aumentar a fonte do terminal (Ctrl + roda do mouse ou Ctrl+= no Windows Terminal). |
| Sem internet | Prezi offline ou PDF no pendrive; o programa não precisa de internet. |
| Acentos, δ ou bordas da pilha quebrados | Usar o Windows Terminal em vez do console antigo; `chcp 65001` antes de rodar. Se as cores aparecerem como códigos `[32m`, acrescentar `--sem-cor`. |
| `python` não é reconhecido | Usar `py` no lugar de `python` (ex.: `py -m apd --gui`). |
| Comando digitado errado | Todos os comandos estão neste roteiro para copiar e colar (seções 2 e 3). Se der erro de uso, o programa mostra `uso: python -m apd ...` e nada quebra: é só repetir. |
| Entrada com aspas não funciona no shell | Digitar pelo menu: `python -m apd`, opção 2. |
| `-e ""` (entrada vazia) dá "expected one argument" | É o Windows PowerShell 5.1 descartando o `""`. Usar o menu (opção 2 e Enter sozinho) ou o cmd. |
| Rodando no Git Bash, `</p>` vira `<C:/Program Files/Git/p>` | O Git Bash converte argumentos que parecem caminhos. Não usar o Git Bash na demo; usar PowerShell ou cmd. |
| `--passo` parado esperando Enter | Enter avança; `q` pula direto para o resultado; Ctrl+C sai sem erro ("Interrompido."). |
| Algo estranho no código | `git checkout v1.0` volta para a versão testada (depois que a tag for criada no #11) e rodar de novo os testes. |
| Tempo estourando | Pular os passos 3, 8 e 10. |

## 6. Divisão de papéis na hora

| Papel | Pessoa | Quando |
|---|---|---|
| Condução e fala da CLI | Sidney | passos 1 a 3 e 11 |
| Teclado da CLI | Sidney | passos 1 a 8 e 11 |
| Fala dos casos de erro | Pedro | passos 4 a 8 |
| Teclado, mouse e fala da GUI | Fabrício | passos 9 e 10 |
| Controle do Prezi | Joalison | a apresentação toda; na seção 6, volta ao Prezi no fim |
| Cronômetro e sinais de tempo | Wagner | sinal discreto em 1 min 30 s (fim da CLI), 3 min 30 s (fim dos erros) e 5 min 30 s (fim) |

Combinados:

- Quem está no teclado só digita o que está neste roteiro; tudo pode ser copiado e colado.
- Na troca de pessoa (passo 3 para 4 e passo 8 para 9), quem sai do teclado diz o nome de
  quem entra ("agora Pedro mostra os erros"; "agora Fabrício mostra a GUI").
- Ao receber o sinal de tempo estourado, quem estiver falando corta para o próximo passo
  obrigatório (ver "Se o tempo estourar" na cronometragem).
- Perguntas técnicas durante a demo: responder em uma frase e seguir.
- Substitutos se alguém faltar: `<a definir no ensaio>`. Este roteiro serve para qualquer
  pessoa do grupo assumir qualquer parte.
- Leitura dos trechos: Pedro (parte 2) e Fabrício (parte 3) leem e ensaiam o próprio trecho
  e confirmam na issue #9 ou no PR (sem commit).
- Data e horário do ensaio geral (#11): `<a definir no ensaio>`.

## Registro do teste

| Item | Valor |
|---|---|
| Data | 30/11/2026 |
| Sistema | Windows 11 Home (10.0.26300) |
| Python | 3.14.2 (`python --version`) |
| Código | `main` em `faab7bf` |
| Testes | `python -m unittest discover -s tests -v`: 244 testes, `OK` (2,1 s) |
| Shells conferidos | Windows PowerShell 5.1 e cmd |
| Tempo total medido | 7,0 s de execução nos passos 1 a 8 (CLI) + 16,8 s de animação calculada na GUI; demo estimada em 5 min 10 s com fala |
| Ensaio real | ___ |
