# Roteiro da demonstração ao vivo

Roteiro da **seção 4 do Prezi** (demonstração ao vivo, **2 min**) da apresentação de
03/12/2026. Quem apresenta é **só o Sidney**, e a apresentação inteira dura **no máximo
5 min**, com a demo incluída. Aqui está o que digitar, em que ordem, o que deve aparecer na
tela, o que falar e o que fazer se algo falhar.

Plano de tempo da apresentação:

| Começa | Seção | Tempo |
|---|---|---|
| 0:00 | 1. O problema e por que um AFD não basta | 0:30 |
| 0:30 | 2. Definição formal e diagrama | 0:50 |
| 1:20 | 3. Zoom na pilha (rastreamento de `<div><p>Olá</p></div>`) | 0:50 |
| 2:10 | 4. Demonstração ao vivo | 2:00 |
| 4:10 | 5. Conclusão | 0:20 |
| | **Total** | **4:30** (30 s de folga) |

Ordem da demo: uma entrada **aceita** passo a passo na CLI, um **erro** na CLI e a **GUI**
com a mesma computação de forma visual. Entrada do professor só se ele pedir, depois do
tempo.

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
      <https://github.com/SidneyCirinoSF/apd-validador>.
- [ ] Notebook reserva com o repositório clonado e os testes passando. Notebook reserva:
      `<a definir no ensaio>`.
- [ ] Este roteiro aberto num editor no notebook (para copiar e colar os comandos) e
      impresso ou no celular.
- [ ] Ensaio sozinho, cronometrado, da apresentação inteira (meta: 4:30).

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
- [ ] Os 3 comandos da demo já colados no editor, na ordem, prontos para copiar.
- [ ] Prezi aberto em tela cheia, parado no primeiro slide.
- [ ] Cronômetro à vista (celular ou relógio) para conferir as marcas 2:10 e 4:10.

## 2. Sequência da demonstração

### Visão geral

| # | Onde | Comando / entrada | Mostra | Tempo |
|---|---|---|---|---|
| 1 | CLI | `python -m apd -a xml_tags -e "<div><p>Olá</p></div>" --passo` | pilha crescendo e esvaziando, passo a passo (5 Enter) | ~40 s |
| 2 | CLI | `python -m apd -a xml_tags -f exemplos/xml/invalido_fechamento_incompativel.xml` | fechamento incompatível, `^` na linha 4, coluna 51 | ~30 s |
| 3 | GUI | `python -m apd --gui`, abrir `exemplos/xml/valido_01.xml`, **Animar ▶▶** | fita, pilha e δ destacada; se der tempo, um desempilha com ◀ Voltar / Passo ▶ | ~50 s |

Os comandos funcionam iguais no PowerShell e no cmd.

### Comandos para copiar e colar

```text
python -m apd -a xml_tags -e "<div><p>Olá</p></div>" --passo
python -m apd -a xml_tags -f exemplos/xml/invalido_fechamento_incompativel.xml
python -m apd --gui
```

### Passo 1. Uma entrada aceita, passo a passo (~40 s)

```text
python -m apd -a xml_tags -e "<div><p>Olá</p></div>" --passo
```

Apertar **Enter** a cada passo (são 6 passos, 5 Enter). `q` pula direto para o resultado.

**O que deve aparecer** (passos 2, 4 e o final):

```text
── Passo 2 de 6 ──────────────────────────────────────────
Estado: q0    Lê: <p> (linha 1, coluna 6)    Topo: DIV
Transição: δ(q0, <p>, DIV) = (q0, P DIV)    →  EMPILHA P
Pilha:  P ← topo, DIV, Z0
...
── Passo 4 de 6 ──────────────────────────────────────────
Estado: q0    Lê: </p> (linha 1, coluna 12)    Topo: P
Transição: δ(q0, </p>, P) = (q0, ε)    →  DESEMPILHA P
Pilha:  DIV ← topo, Z0
...
── Passo 6 de 6 ──────────────────────────────────────────
Estado: q0    Lê: $ (fim da entrada; linha 1, coluna 22)    Topo: Z0
Transição: δ(q0, $, Z0) = (qf, Z0)    →  MANTÉM (a pilha não muda)

✔ ACEITA: a fita foi consumida e o estado qf ∈ F.
```

(Resumido: na tela a pilha aparece desenhada em caixas, com a fita e o `^` em cima.)

**O que falar:**

- Passo 2: "Lendo `<p>` com DIV no topo: δ(q0, `<p>`, DIV) = (q0, P DIV), empilha P."
- Passo 4: "Lendo `</p>` com P no topo: desempilha."
- Fim: "Aceita porque a fita acabou e terminamos em qf ∈ F."

### Passo 2. Um erro: fechamento incompatível (~30 s)

```text
python -m apd -a xml_tags -f exemplos/xml/invalido_fechamento_incompativel.xml
```

**O que deve aparecer** (fim da tabela de passos):

```text
    5 │ q0     │ #texto │ P    │ δ(q0, #texto, P) = (q0, P)            │ mantém  │ P DIV BODY HTML Z0
    - │ q0     │ </div> │ P    │ nenhuma transição para (q0, </div>, P)

✘ REJEITADA: fechamento incompatível com o topo da pilha
  '</div>' (linha 4, coluna 51) é incompatível com o topo da pilha '<p>': era esperado '</p>'.

     4 │       <p>Texto sem fechar o paragrafo antes da div</div>
       │                                                   ^
```

**O que falar:** "Lendo `</div>` com P no topo, não existe δ(q0, `</div>`, P): o APD trava.
O `^` aponta a linha 4, coluna 51. A mensagem vem de δ: o esperado é o símbolo que
desempilharia P, ou seja, `</p>`."

### Passo 3. GUI (~50 s)

```text
python -m apd --gui
```

1. A janela "Validador APD — Autômato com Pilha Determinístico" abre já com
   **Tags XML/HTML (subconjunto)** selecionado. Se abrir atrás do Prezi, usar Alt+Tab.
2. **Abrir arquivo…** (canto superior direito) → pasta `xml` → `valido_01.xml`.
3. Arrastar a barra de velocidade quase até **rápido** e clicar em **Animar ▶▶**
   (21 passos; no extremo "rápido" são 0,1 s por passo, cerca de 2 s no total).
4. Se der tempo, com a animação no fim (Passo 21 de 21): **◀ Voltar** duas vezes
   (Passo 19, pilha `HTML Z0`) e **Passo ▶** uma vez (Passo 20, δ(q0, `</html>`, HTML) =
   (q0, ε), **Ação: DESEMPILHA HTML**). A caixa **HTML ✕** aparece vermelha e tracejada e
   some em menos de 1 s.

**O que deve aparecer** (ver `docs/imagens/gui_passo_a_passo.png` e `gui_aceita.png`):

```text
Fita de entrada:  símbolo atual em amarelo, com o "cabeçote" embaixo
Pilha (topo em cima):  chega a 6 caixas (LI, UL, DIV, BODY, HTML, Z0)
Tabela δ (56 transições):  a linha usada fica amarela, com ▶
No fim (barra verde):  ✔ ACEITA: a fita foi consumida e o estado qf ∈ F.
```

**O que falar:** "Mesma computação, agora visual: a altura da pilha é a profundidade do
aninhamento, e a linha amarela é a transição de δ usada." No desempilha: "`</html>` com
HTML no topo: γ = ε, desempilha."

### Se sobrar tempo / se o professor pedir

Cada item roda sozinho; a saída já foi conferida.

- Definição formal (tupla M e tabela δ, 56 transições):
  `python -m apd -a xml_tags --definicao`
- Outra linguagem, mesmo código (9 passos, cerca de 4,4 s):
  `python -m apd -a expressoes -e "{[(2+3)*a]}" --atraso 0.5`
- Pilha não vazia (3 símbolos pendentes):
  `python -m apd -a xml_tags -f exemplos/xml/invalido_pilha_nao_vazia.xml`
- Símbolo fora do alfabeto (`<table>` ∉ Σ, linha 5, coluna 7):
  `python -m apd -a xml_tags -f exemplos/xml/invalido_simbolo_fora_do_alfabeto.xml`
- Erro léxico (`<d!v>`, linha 5, coluna 9; o APD nem começa):
  `python -m apd -a xml_tags -f exemplos/xml/invalido_erro_lexico.xml`
- Fechamento incompatível em expressões (`)` com `[` no topo, esperado `]`):
  `python -m apd -a expressoes -f exemplos/expressoes/invalida_fechamento_incompativel.txt`
- Rejeição na GUI: apagar a caixa **Entrada**, digitar `<div><p>oi</div>` e apertar **F5**
  (barra vermelha, `</div>` destacado; ver `docs/imagens/gui_rejeitada.png`).
- **Entrada do professor**, pelo menu, que aceita qualquer texto sem problema de aspas:
  `python -m apd`. Abre no autômato de tags XML: **opção 2** (Digitar uma cadeia) e digitar
  a entrada; **Enter** sozinho testa a entrada vazia. Para expressões: **opção 1**, depois
  **1**, depois **opção 2**. **Opção 6** troca para passo a passo. **0** sai. Entradas
  prováveis, com o resultado conferido, na seção 3.

### Cronometragem

Tempos de execução medidos por agente no notebook de desenvolvimento (comando sozinho,
sem fala). A duração com fala é estimada.

| Passo | Comando | Execução medida | Duração estimada com fala |
|---|---|---|---|
| 1 | `--passo` (5 Enter) | 0,27 s + tempo dos Enter | 40 s |
| 2 | fechamento incompatível | 0,50 s | 30 s |
| 3 | GUI: abrir, carregar, animar e (se der) voltar/avançar | janela abre sem erro; animação calculada: 21 × 0,1 s a 0,3 s = 2 a 6 s | 50 s |
| **Total da demo** | | | **2 min** (de 2:10 a 4:10) |
| — | entrada do professor | ~0,3 s por entrada | fora do tempo; só se ele pedir |

Ensaio real: ___

Se o tempo estourar, ver "Tempo estourando" no Plano B.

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

Todas respondidas pelo Sidney, em uma ou duas frases.

| # | Pergunta | Resposta curta |
|---|---|---|
| 1 | Por que não um AFD? | O aninhamento não tem profundidade limitada e um AFD tem estados finitos. Pelo Lema do Bombeamento, { `(`ⁿ `)`ⁿ } não é regular, então L_expr também não é (DEFINICAO_FORMAL.md §2). A pilha guarda as aberturas pendentes. |
| 2 | O que é determinístico aqui? | Para cada (q, a, X) há no máximo uma transição e não há ε-transição. `APD.validar()` confere isso ao carregar o JSON. |
| 3 | Por que o `$`? | Para aceitar sem ε-transição, que quebraria o determinismo. δ(q0, `$`, Z0) = (qf, Z0) só dispara com a entrada no fim **e** só Z0 na pilha. |
| 4 | De onde vem o 56? | 6 tags × 7 símbolos de pilha = 42 aberturas, + 6 fechamentos, + 7 de texto, + 1 de aceitação. Nas expressões: 3 × 4 + 3 + 4 + 1 = 20. |
| 5 | Por que só 2 estados? | Quem lembra o que está aberto é a pilha. q0 processa a fita; qf só é alcançado lendo `$` com Z0 no topo. |
| 6 | Qual a diferença entre erro léxico e rejeição? | Erro léxico: o texto nem vira fita (`<d!v>`); o APD nem começa. Rejeição: o texto vira fita e o APD trava (`<table>` ∉ Σ). |
| 7 | Como a mensagem de erro é gerada? | Quando o APD trava, `diagnosticar` olha só δ e a configuração, sem regra de XML: símbolo ∉ Σ, `$` com topo ≠ Z0, ou fechamento que só desempilharia outro topo. O "esperado" é o símbolo que desempilharia o topo atual. |
| 8 | Por que esse exemplo dá esse erro? | Dizer em que símbolo o APD trava e qual (estado, topo) não tem transição. Ex.: no passo 2 da demo, `</div>` com P no topo; não existe δ(q0, `</div>`, P). |
| 9 | A GUI calcula a pilha? | Não. Chama o mesmo `APD.executar` e só navega nos passos já calculados (`NavegadorPassos`). |
| 10 | Aceitação por estado final ou por pilha vazia? | Por estado final, F = {qf}. Como só se chega a qf lendo `$` com Z0 no topo, equivale a terminar com a pilha "vazia". |

Se a pergunta for sobre a limitação (ex.: "`<li>` fora de `<ul>` é aceito?"): sim, o APD
reconhece só o balanceamento. Regras como "`<li>` só dentro de `<ul>`" caberiam com mais
símbolos de pilha e menos transições de abertura (DEFINICAO_FORMAL.md §4.7).

## 5. Plano B

| Problema | O que fazer |
|---|---|
| GUI não abre ou tkinter dá erro | Fazer o passo 3 pela CLI: `python -m apd -a xml_tags -f exemplos/xml/valido_01.xml --atraso 0.3` (21 passos, cerca de 6 s, ACEITA), ou mostrar o print `docs/imagens/gui_aceita.png`. |
| GUI abre atrás do Prezi ou não cabe na tela | Alt+Tab até a janela; maximizar com Win+↑. |
| Notebook principal falha | Notebook reserva, já com o repositório clonado e os testes passando: `<a definir no ensaio>`. Se não houver, clonar do pendrive. |
| Projetor não reconhece ou resolução ruim | Win+P → Duplicar; baixar para 1280×720; aumentar a fonte do terminal (Ctrl + roda do mouse ou Ctrl+= no Windows Terminal). |
| Sem internet | Prezi offline ou PDF no pendrive; o programa não precisa de internet. |
| Acentos, δ ou bordas da pilha quebrados | Usar o Windows Terminal em vez do console antigo; `chcp 65001` antes de rodar. Se as cores aparecerem como códigos `[32m`, acrescentar `--sem-cor`. |
| `python` não é reconhecido | Usar `py` no lugar de `python` (ex.: `py -m apd --gui`). |
| Comando digitado errado | Copiar e colar deste roteiro (seções 2 e 3). Se der erro de uso, o programa mostra `uso: python -m apd ...` e nada quebra: é só repetir. |
| Entrada com aspas não funciona no shell | Digitar pelo menu: `python -m apd`, opção 2. |
| `-e ""` (entrada vazia) dá "expected one argument" | É o Windows PowerShell 5.1 descartando o `""`. Usar o menu (opção 2 e Enter sozinho) ou o cmd. |
| Rodando no Git Bash, `</p>` vira `<C:/Program Files/Git/p>` | O Git Bash converte argumentos que parecem caminhos. Não usar o Git Bash na demo; usar PowerShell ou cmd. |
| `--passo` parado esperando Enter | Enter avança; `q` pula direto para o resultado; Ctrl+C sai sem erro ("Interrompido."). |
| Algo estranho no código | `git checkout v1.0` volta para a versão testada (depois que a tag for criada no #11) e rodar de novo os testes. |
| Tempo estourando | No passo 3, pular ◀ Voltar / Passo ▶. Se ainda estiver atrasado (demo começando depois de 2:30), trocar o passo 3 inteiro pelo print `docs/imagens/gui_aceita.png` e ir para a conclusão. |

## 6. Papéis na hora

Só o **Sidney** fala, digita os comandos, opera a GUI e passa o Prezi, do começo ao fim, e
controla o próprio tempo pelo cronômetro. Os colegas não falam nem operam nada; podem ficar
na plateia só como apoio, sem tarefa.

Combinados:

- Só digitar o que está neste roteiro; tudo pode ser copiado e colado.
- Na marca 4:10, encerrar a demo onde estiver e ir para a conclusão.
- Perguntas técnicas durante a demo: responder em uma frase e seguir; as longas ficam para
  depois do tempo.
- Data e horário do ensaio geral (#11): `<a definir no ensaio>`.

## Registro do teste

| Item | Valor |
|---|---|
| Data | 30/11/2026; demo de 3 passos conferida em 01/12/2026 |
| Sistema | Windows 11 Home (10.0.26300) |
| Python | 3.14.2 (`python --version`) |
| Código | `main` em `faab7bf` |
| Testes | `python -m unittest discover -s tests -v`: 244 testes, `OK` (cerca de 2 s) |
| Shells conferidos | Windows PowerShell 5.1 e cmd |
| GUI | `python -m apd --gui` abre sem erro; os cliques (abrir, animar, voltar) não foram feitos por agente: conferir no ensaio |
| Tempo total medido | 0,8 s de execução nos passos 1 e 2 (CLI) + 2 a 6 s de animação calculada na GUI; demo estimada em 2 min com fala |
| Ensaio real | ___ |
