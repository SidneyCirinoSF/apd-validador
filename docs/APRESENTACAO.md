# Apresentação: Validador de estruturas aninhadas com APD

- **Prezi:** <link de visualização>  ·  **Versão offline/PDF:** <onde está>
- **Data:** quinta-feira, 03/12/2026  ·  **Tempo total:** ~18 min + perguntas
- **Navegação:** visão geral M = (Q, Σ, Γ, δ, q0, Z0, F) → problema → definição formal →
  diagrama de estados → fita → núcleo → zoom na pilha → demonstração ao vivo → conclusão →
  volta à visão geral

Guia de fala da apresentação da AV2 (Desafio 4, apresentação no Prezi: 25% da nota). Cada
seção traz quem fala, a ideia principal, as falas em tópicos, a frase de transição e as
perguntas prováveis. Os comandos da demonstração ao vivo estão em
[ROTEIRO_DEMO.md](ROTEIRO_DEMO.md) e a teoria completa, em
[DEFINICAO_FORMAL.md](DEFINICAO_FORMAL.md).

## Ordem e tempos

| # | Seção | Quem | Tempo | Conteúdo no Prezi |
|---|---|---|---|---|
| 1 | Abertura: o problema e por que um AFD não basta | Sidney | 2 min | estruturas aninhadas (HTML, expressões); a linguagem `{ (ⁿ )ⁿ }` não é regular (lema do bombeamento, intuição: um AFD tem memória finita e não conta aberturas sem limite); por isso, pilha |
| 2 | Definição formal e diagrama dos dois autômatos | Joalison (#3) | 2,5 min | M = (Q, Σ, Γ, δ, q0, Z0, F) do XML e das expressões; as 4 famílias de transições e a conta 42 + 6 + 7 + 1 = 56 e 12 + 3 + 4 + 1 = 20; diagrama: q0 com laços `a, X / γ` e seta q0 → qf com `$, Z0 / Z0`; determinismo |
| 3 | Do texto à fita: a tokenização | Wagner (#4) | 2 min | `<div class="a">Olá</div>` → `<div> #texto </div> $`; linha/coluna; o `$`; erro léxico × rejeição |
| 4 | Núcleo e diagnóstico das rejeições | Sidney | 2 min | `APD.executar` como única implementação de δ; as 5 regras de diagnóstico derivadas de δ; exemplos de cada mensagem com linha/coluna |
| 5 | Zoom na pilha: crescimento e esvaziamento em paralelo à fita | Sidney | 2,5 min | rastreamento de `<div><p>Olá</p></div>` (tabela abaixo), um zoom por passo; print da GUI |
| 6 | Demonstração ao vivo | CLI: Sidney (#6) · casos de erro: Pedro (#7) · GUI: Fabrício (#8) | 5,5 min (1,5 + 2 + 2) | quadro com os comandos do `docs/ROTEIRO_DEMO.md` (#9); a demo em si é no terminal e na janela da GUI |
| 7 | Conclusão e limitações | Sidney | 1,5 min | o que foi atendido (critérios); limitações: só balanceamento, sem regras semânticas de HTML, subconjunto de tags, `<` solto no texto; extensões possíveis; equipe e repositório |

Total: 2 + 2,5 + 2 + 2 + 2,5 + 5,5 + 1,5 = **18 min**, mais as perguntas. Se o professor der
menos tempo, corte primeiro na seção 6 (os cortes estão no plano B do
[ROTEIRO_DEMO.md](ROTEIRO_DEMO.md)).

**Marcos do cronômetro** (quem cronometra avisa se alguém passar mais de 30 s do marco):

| Começa em | Seção | Quem |
|---|---|---|
| 0:00 | 1. Abertura | Sidney |
| 2:00 | 2. Definição formal e diagrama | Joalison |
| 4:30 | 3. Do texto à fita | Wagner |
| 6:30 | 4. Núcleo e diagnóstico | Sidney |
| 8:30 | 5. Zoom na pilha | Sidney |
| 11:00 | 6. Demonstração: CLI | Sidney |
| 12:30 | 6. Demonstração: casos de erro | Pedro |
| 14:30 | 6. Demonstração: GUI | Fabrício |
| 16:30 | 7. Conclusão | Sidney |
| 18:00 | perguntas | todos |

**Confirmação dos colegas** (cada um comenta no #10 depois de ler o quadro e as falas da
própria parte e de ensaiar com cronômetro):

| Quem | Parte | Leu e ensaiou |
|---|---|---|
| Joalison (@Joalison7) | seção 2 | <confirmação pendente> |
| Wagner (@WagnerDaniell) | seção 3 | <confirmação pendente> |
| Pedro (@PedroValencav2) | seção 6, casos de erro | <confirmação pendente> |
| Fabrício (@Cibr0) | seção 6, GUI | <confirmação pendente> |

Se alguém faltar, quem cobre cada parte é decidido no ensaio geral (#11). Por isso, cada um
deve conseguir responder a uma pergunta sobre a parte vizinha.

## Como usar este guia

- As falas estão em **tópicos**: são lembretes do que dizer, não um texto para ler em voz
  alta. Fale com as suas palavras.
- **[Prezi: ...]** indica o quadro que deve estar na tela naquele momento. O texto de cada
  quadro está no [apêndice](#apêndice-conteúdo-dos-quadros-do-prezi).
- As mensagens de erro citadas aqui foram copiadas da saída real do programa
  (`python -m apd ... --sem-cor`).
- A pilha é sempre escrita com o **topo à esquerda**: `P DIV Z0` é P no topo e Z0 no fundo.

---

## 1. Abertura: o problema e por que um AFD não basta (Sidney, 2 min)

**Ideia principal:** estruturas aninhadas exigem contar aberturas sem limite. Um AFD tem
memória finita e não consegue; por isso usamos um autômato **com pilha**.

**Falas (tópicos):**

- [Prezi: visão geral] Apresentar o grupo e o tema: Desafio 4, validador de sintaxe com
  Autômato com Pilha Determinístico (APD).
- Mostrar dois exemplos lado a lado: `<div><p>Olá</p></div>` e `{[(2+3)*a]}`.
  - O que têm em comum: tudo que abre tem de fechar, e na **ordem inversa** (o último que
    abriu é o primeiro que fecha).
- O que o programa faz:
  - valida tags de um subconjunto de HTML/XML (html, body, div, p, ul, li) e expressões com
    `( )`, `[ ]` e `{ }`;
  - mostra a pilha a cada símbolo lido (empilha, desempilha ou mantém);
  - quando rejeita, diz o motivo exato, com linha e coluna;
  - Python só com biblioteca padrão, com CLI e interface gráfica.
- [Prezi: zoom em "por que não um AFD"] Por que não um AFD:
  - para validar `((( … )))` é preciso **contar** quantos estão abertos, e a profundidade
    não tem limite;
  - um AFD tem um número finito de estados, então só distingue uma quantidade finita de
    profundidades.
- Formalmente: L = { `(`ⁿ `)`ⁿ | n ≥ 0 } **não é regular** (lema do bombeamento):
  - pega s = `(`ᵖ `)`ᵖ; como |uv| ≤ p, o pedaço v só tem `(`;
  - bombeando v duas vezes, sobram mais `(` do que `)`: a cadeia sai de L. Contradição.
  - Vale também para as tags: é só trocar `(` por `<div>` e `)` por `</div>`.
- A saída é a **pilha**: abriu, empilha; fechou, desempilha; no fim, a pilha tem de estar
  vazia.
- Essas linguagens são **livres de contexto** e, mais que isso, **determinísticas**:
  Regulares ⊊ LLC determinísticas ⊊ LLC. Por isso um APD basta.
- Mostrar o caminho da apresentação: definição formal → diagrama → fita → núcleo → pilha →
  demonstração ao vivo.

**Transição:** "Agora, Joalison mostra como esse autômato é definido formalmente: a tupla e
o diagrama dos dois autômatos."

**Perguntas que podem surgir:**

- *Um AFD com muitos estados não resolveria?* Não: com k estados, ele falha numa entrada com
  profundidade maior que k. O lema do bombeamento prova isso para qualquer k.
- *Qual gramática gera essa linguagem?* S → `<t>` S `</t>` S | `#texto` S | ε (uma produção
  por tag); nas expressões, E → ( E ) E | [ E ] E | { E } E | x E | ε. É a linguagem de
  Dyck, com um símbolo neutro.
- *O enunciado mostra M = (Q, Σ, δ, q0, F). Por que vocês usam 7 elementos?* A 5-tupla é a
  de autômato finito. O autômato com pilha acrescenta Γ (alfabeto da pilha) e Z0 (símbolo
  inicial da pilha).

---

## 2. Definição formal e diagrama dos dois autômatos (Joalison, 2,5 min)

**Ideia principal:** os dois autômatos têm a mesma forma: 2 estados e 4 famílias de
transições. Quem "lembra" o que está aberto é a **pilha**, não os estados.

**Falas (tópicos):**

- [Prezi: tupla] M = (Q, Σ, Γ, δ, q0, Z0, F): estados, alfabeto de entrada, alfabeto da
  pilha, função de transição, estado inicial, símbolo inicial da pilha e estados finais.
- [zoom em Q, Σ, Γ] Autômato das tags:
  - Q = {q0, qf}, F = {qf};
  - Σ com 14 símbolos: 6 aberturas, 6 fechamentos, `#texto` e `$`;
  - Γ = {Z0, HTML, BODY, DIV, P, UL, LI}, com 7 símbolos: um por tag, mais o fundo Z0.
- Autômato das expressões: Σ = { `(` `)` `[` `]` `{` `}` `x` `$` }, com 8 símbolos, e
  Γ = {Z0, PAR, COL, CHA}, com 4.
- [zoom em δ] As 4 famílias de δ:
  - abertura: δ(q0, `<t>`, X) = (q0, Yₜ X), com **qualquer** topo: 6 × 7 = 42;
  - fechamento: δ(q0, `</t>`, Yₜ) = (q0, ε), só com o topo certo: 6;
  - texto: δ(q0, `#texto`, X) = (q0, X), não mexe na pilha: 7;
  - aceitação: δ(q0, `$`, Z0) = (qf, Z0): 1.
  - Conta: 42 + 6 + 7 + 1 = **56**. Nas expressões: 12 + 3 + 4 + 1 = **20**.
- Ler uma transição em voz alta: "δ(q0, `<div>`, BODY) = (q0, DIV BODY): em q0, lendo
  `<div>` com BODY no topo, fica em q0 e empilha DIV".
- [Prezi: zoom no diagrama] Diagrama de estados:
  - q0 com laços rotulados `a, X / γ`: abertura `<t>, X / Yₜ X`, fechamento `</t>, Yₜ / ε`,
    texto `#texto, X / X`;
  - uma seta q0 → qf com `$, Z0 / Z0`; qf (círculo duplo) não tem transições de saída.
- Por que só 2 estados bastam: o estado não guarda nada sobre as tags; a pilha guarda.
- Por que é **determinístico**:
  - nenhuma tripla (q, a, X) aparece duas vezes, porque as 4 famílias leem símbolos
    diferentes;
  - não existe nenhuma ε-transição;
  - o programa confere isso ao carregar o JSON e recusa um autômato não determinístico.
- A definição não está espalhada em `if`s no código: está em `automatos/xml_tags.json` e
  `automatos/expressoes.json`, e o programa mostra a tupla com `--definicao`.

**Transição:** "Agora, Wagner mostra como um texto como `<div class="a">Olá</div>` vira a
fita de símbolos que esse autômato lê."

**Perguntas que podem surgir:**

- *De onde vem o 56?* Abertura com qualquer topo (6 tags × 7 símbolos de pilha = 42),
  fechamento só com o topo da mesma tag (6), texto com qualquer topo (7) e a aceitação (1).
- *Por que a abertura tem 42 transições e o fechamento só 6?* Abrir é permitido com
  qualquer coisa no topo; fechar `</t>` só é permitido se a última tag aberta for t. As
  células vazias da tabela δ são justamente os erros.
- *Por que não precisa de mais estados?* Porque o que precisa ser lembrado (quais tags estão
  abertas e em que ordem) fica na pilha. O estado só marca "ainda lendo" (q0) ou "aceitou"
  (qf).

---

## 3. Do texto à fita: a tokenização (Wagner, 2 min)

**Ideia principal:** o APD lê **símbolos de Σ**, não caracteres. O tokenizador (um AFD)
transforma o texto na fita e acrescenta o `$` no fim. Separar o léxico do sintático é o
mesmo que um compilador faz.

**Falas (tópicos):**

- [Prezi: fita] Exemplo: `<div class="a">Olá</div>` vira a fita `<div> #texto </div> $`.
  - Atributos são ignorados, o nome da tag vai para minúsculas, o texto vira `#texto`;
    comentários e espaços são descartados.
  - `<div>` é **um** símbolo de Σ, não 5 caracteres; por isso Σ do XML tem só 14 símbolos.
- Cada símbolo guarda o lexema, a linha e a coluna: `<div>` em 1:1, `Olá` em 1:16, `</div>`
  em 1:19 e `$` em 1:25. É daí que vêm a linha e a coluna das mensagens de erro.
- Nas expressões, todo trecho sem delimitador vira um `x`: `{[(2+3)*a]}` vira
  `{ [ ( x ) x ] } $`.
- A tokenização é **regular**: um AFD lendo caractere a caractere, com estados como "fora
  de tag", "lendo nome", "lendo atributos", "dentro de aspas" e "dentro de comentário". O
  aninhamento não é regular, por isso fica com o APD.
- [zoom no `$`] Por que o `$` no fim da fita:
  - sem ele, aceitar exigiria δ(q0, ε, Z0) = (qf, Z0), que conflita com
    δ(q0, `<div>`, Z0): o autômato não saberia se para ou se continua lendo, e deixaria de
    ser determinístico;
  - com o `$`, aceitar é **ler um símbolo**: δ(q0, `$`, Z0) = (qf, Z0) só acontece quando a
    entrada acabou **e** a pilha está vazia.
- [zoom em erro léxico × rejeição] Dois tipos de erro diferentes:
  - `<div` sem `>`: **erro léxico**, o texto nem vira fita e o APD nem começa.
    Mensagem: "Linha 1, coluna 1: '<' sem '>' correspondente".
  - `<div><table></table></div>`: vira fita normalmente, mas `<table>` ∉ Σ e o **APD
    rejeita**. Mensagem: "Símbolo '<table>' (linha 1, coluna 6) não pertence ao alfabeto de
    entrada Σ."

**Transição:** "Com a fita pronta, Sidney mostra como o núcleo aplica δ sobre ela e como
explica cada rejeição."

**Perguntas que podem surgir:**

- *Por que o `$`?* Para aceitar sem ε-transição e continuar determinístico; e para detectar
  "pilha não vazia" no momento exato em que a entrada acaba.
- *O tokenizador não poderia já validar o aninhamento?* Não: ele é um AFD, tem memória finita
  e cairia no mesmo problema da seção 1. Ele só reconhece os símbolos; quem valida a
  estrutura é o APD.
- *Por que `<table>` não é erro léxico?* Porque é uma tag bem escrita. O problema não é a
  forma, é que ela não pertence a Σ, e quem decide isso é o autômato.

---

## 4. Núcleo e diagnóstico das rejeições (Sidney, 2 min)

**Ideia principal:** `APD.executar` é a **única** implementação de δ do projeto. Quando o
APD trava, `diagnosticar` deduz o motivo **só olhando δ**, sem nenhuma regra especial para
XML.

**Falas (tópicos):**

- [Prezi: arquitetura] O fluxo: texto → tokenizador → fita → `APD.executar` → `Resultado` →
  CLI e GUI só exibem. Nenhuma interface decide nada.
- Como `executar` funciona, a cada passo:
  - olha a tripla (estado, símbolo atual, topo);
  - se δ está definida, troca o topo por γ, avança o cabeçote e registra o passo
    (configuração antes ⊢ configuração depois);
  - se δ não está definida, o APD **trava** e chama `diagnosticar`.
- Um APD rejeita em dois casos: trava (δ indefinida), ou consome a fita toda e termina fora
  de F.
- [zoom nas 5 regras] As 5 regras do diagnóstico, nesta ordem:
  1. a fita acabou e o estado não é final: estado não final;
  2. o símbolo lido não está em Σ: símbolo fora do alfabeto;
  3. leu `$` com topo diferente de Z0: pilha não vazia;
  4. existe uma transição que desempilha com esse símbolo, mas para outro topo: com topo
     Z0, fechamento sem abertura; senão, fechamento incompatível;
  5. qualquer outro caso: sem transição.
- Como a mensagem sai de δ: "era esperado `</p>`" é o símbolo b tal que δ(q0, b, P)
  desempilha.
- [Prezi: mensagens reais] Exemplos de cada mensagem:
  - `<div><p>oi</div>`: "'</div>' (linha 1, coluna 11) é incompatível com o topo da pilha
    '<p>': era esperado '</p>'."
  - `<p></p></p>`: "'</p>' (linha 1, coluna 8) fecha algo que nunca foi aberto: a pilha
    está vazia."
  - `<html><body>`: "Pilha não vazia ao fim da entrada: '<body>' foi aberto e nunca fechado
    (2 símbolos pendentes)."
  - `<div><table></table></div>`: "Símbolo '<table>' (linha 1, coluna 6) não pertence ao
    alfabeto de entrada Σ."
- A pilha não vazia só é percebida ao ler o `$`: antes disso, o APD não sabe que a entrada
  acabou.
- O mesmo código serve para as tags e para as expressões; só muda o JSON.

**Transição:** "Até aqui vimos a teoria e o código. Agora vamos dar zoom na pilha e ver, passo
a passo, ela crescer e esvaziar enquanto o cabeçote anda na fita."

**Perguntas que podem surgir:**

- *A aceitação é por estado final ou por pilha vazia?* Por estado final (qf ∈ F). O `$`
  garante que só se chega a qf com a pilha contendo apenas Z0.
- *Como vocês sabem que o fechamento esperado é `</p>`?* Procurando em δ qual símbolo
  desempilharia o topo atual P: é a transição δ(q0, `</p>`, P) = (q0, ε).
- *Por que as regras 1 e 5 nunca aparecem na demonstração?* Com o tokenizador, a fita sempre
  termina em `$`, e toda célula vazia de δ cai na regra 3 ou 4. As regras 1 e 5 existem
  porque o núcleo serve para qualquer APD em JSON, e são cobertas pelos testes com fitas
  montadas à mão.

---

## 5. Zoom na pilha: crescimento e esvaziamento em paralelo à fita (Sidney, 2,5 min)

**Ideia principal:** a **altura da pilha acompanha a profundidade do aninhamento** enquanto
o cabeçote anda na fita: abertura empilha, fechamento desempilha, texto mantém.

Rastreamento de `<div><p>Olá</p></div>` (fita `<div> <p> #texto </p> </div> $`), igual ao
que o programa mostra:

| Passo | Lê | Topo | Transição | Ação | Pilha (topo → fundo) |
|---|---|---|---|---|---|
| 0 | | | (configuração inicial) | | Z0 |
| 1 | `<div>` | Z0 | δ(q0, `<div>`, Z0) = (q0, DIV Z0) | empilha | DIV Z0 |
| 2 | `<p>` | DIV | δ(q0, `<p>`, DIV) = (q0, P DIV) | empilha | P DIV Z0 |
| 3 | `#texto` | P | δ(q0, `#texto`, P) = (q0, P) | mantém | P DIV Z0 |
| 4 | `</p>` | P | δ(q0, `</p>`, P) = (q0, ε) | desempilha | DIV Z0 |
| 5 | `</div>` | DIV | δ(q0, `</div>`, DIV) = (q0, ε) | desempilha | Z0 |
| 6 | `$` | Z0 | δ(q0, `$`, Z0) = (qf, Z0) | mantém | Z0 → **qf ∈ F: ACEITA** |

**Falas (tópicos):** um zoom por passo; em cada um, dizer **o que leu**, **o topo**, **a
transição** e **o que aconteceu com a pilha**.

- [passo 0] Começo: estado q0, cabeçote no primeiro símbolo, pilha só com Z0 (o fundo).
- [passo 1] Lê `<div>` com Z0 no topo: δ(q0, `<div>`, Z0) = (q0, DIV Z0). Empilha DIV: a
  pilha **cresce**.
- [passo 2] Lê `<p>` com DIV no topo: empilha P. Altura 3 = estamos 2 níveis dentro.
- [passo 3] Lê `#texto` com P no topo: δ(q0, `#texto`, P) = (q0, P). A pilha **não muda**.
- [passo 4] Lê `</p>` com P no topo: é exatamente o par do topo. Desempilha: a pilha
  **diminui**.
- [passo 5] Lê `</div>` com DIV no topo: desempilha de novo. Sobrou só Z0.
- [passo 6] Lê `$` com Z0 no topo: a única forma de chegar a qf. Fita consumida, qf ∈ F:
  **ACEITA**.
- Em notação de configurações: (q0, w, Z0) ⊢\* (qf, ε, Z0).
- [Prezi: print da GUI] A interface gráfica mostra exatamente isso: a fita com o cabeçote,
  a pilha com o topo em cima e a transição destacada na tabela δ.
- Reparar: em todo passo, só o **topo** importa para escolher a transição.

**Transição:** "Agora vamos sair do Prezi e ver isso rodando ao vivo: começo pela CLI, depois
Pedro mostra os casos de erro e Fabrício mostra a interface gráfica."

**Perguntas que podem surgir:**

- *Por que o texto não mexe na pilha?* Porque texto é permitido em qualquer nível:
  δ(q0, `#texto`, X) = (q0, X) para todo X.
- *E se a entrada fosse `<div><p></div>`?* No 3º símbolo, lê `</div>` com P no topo:
  δ(q0, `</div>`, P) é indefinida e o APD trava. Fechamento incompatível, era esperado
  `</p>`.
- *O Z0 sai da pilha em algum momento?* Nunca. Ele marca o fundo; "pilha vazia" significa
  "só Z0".

---

## 6. Demonstração ao vivo (5,5 min: CLI 1,5 · casos de erro 2 · GUI 2)

[Prezi: quadro "AO VIVO" com os comandos; depois, sair do Prezi para o terminal.]

Os comandos exatos, o que deve aparecer na tela, as entradas surpresa e o plano B estão em
[ROTEIRO_DEMO.md](ROTEIRO_DEMO.md). Ordem resumida:

1. **CLI** (Sidney): tupla e tabela δ; entrada aceita passo a passo; a mesma coisa com
   expressões.
2. **Casos de erro** (Pedro): fechamento incompatível, pilha não vazia, símbolo fora do
   alfabeto, erro léxico e fechamento incompatível nas expressões.
3. **GUI** (Fabrício): abrir um exemplo, animar e voltar num passo de desempilha.
4. Se sobrar tempo: o professor testa uma entrada (Sidney, pelo menu `python -m apd`).

Os comandos abaixo são os previstos no #9; se houver diferença, vale o
[ROTEIRO_DEMO.md](ROTEIRO_DEMO.md).

### 6.1 CLI (Sidney, 1,5 min)

**Ideia principal:** a CLI mostra cada **configuração instantânea** da computação; quem
decide é δ, no núcleo. A CLI só exibe.

**Falas (tópicos):**

- `python -m apd -a xml_tags --definicao`: "Esta é a mesma tupla do Prezi, lida do JSON:
  56 transições."
- `python -m apd -a xml_tags -e "<div><p>Olá</p></div>" --passo`:
  - cada linha da tabela é uma configuração, e a sequência é a computação
    (q0, w, Z0) ⊢\* (qf, ε, Z0);
  - ler um passo em voz alta: "no passo 2, em q0, lendo `<p>` com DIV no topo, aplicamos
    δ(q0, `<p>`, DIV) = (q0, P DIV): empilha P";
  - no fim: "ACEITA: a fita foi consumida e o estado qf ∈ F."
- `python -m apd -a expressoes -e "{[(2+3)*a]}" --atraso 0.5`: "mesmo código, só mudou o
  JSON."

**Transição:** "Agora, Pedro mostra o que acontece quando a entrada está errada."

**Perguntas que podem surgir:**

- *A CLI tem alguma lógica de validação?* Não. Ela chama o tokenizador e `APD.executar` e
  só formata o `Resultado`; a GUI faz o mesmo.
- *Dá para testar uma entrada nova agora?* Sim: `python -m apd` abre o menu, ou
  `-e "<texto>"` direto na linha de comando.

### 6.2 Casos de erro (Pedro, 2 min)

**Ideia principal:** cada erro é uma **célula vazia de δ**: o APD trava numa configuração
(estado, topo) sem transição, e o diagnóstico diz qual e onde.

**Falas (tópicos):** para cada exemplo, dizer **em que símbolo** o APD trava e **qual
configuração** (estado, topo) não tem transição.

- `exemplos/xml/invalido_fechamento_incompativel.xml`:
  - trava em `</div>` com P no topo: δ(q0, `</div>`, P) não existe;
  - existe δ(q0, `</div>`, DIV) que desempilha, mas o topo é P: fechamento incompatível;
  - "'</div>' (linha 4, coluna 51) é incompatível com o topo da pilha '<p>': era esperado
    '</p>'."
- `exemplos/xml/invalido_pilha_nao_vazia.xml`:
  - lê o `$` com DIV no topo: δ(q0, `$`, DIV) não existe;
  - "Pilha não vazia ao fim da entrada: '<div>' foi aberto e nunca fechado (3 símbolos
    pendentes)."
  - só dá para perceber no `$`, o marcador de fim.
- `exemplos/xml/invalido_simbolo_fora_do_alfabeto.xml`:
  - "Símbolo '<table>' (linha 5, coluna 7) não pertence ao alfabeto de entrada Σ."
  - o tokenizador aceita `<table>`, mas ele não está em Σ.
- `exemplos/xml/invalido_erro_lexico.xml`:
  - "Linha 5, coluna 9: caractere inválido '!' no nome da tag"
  - erro léxico: o texto nem virou fita, o APD nem começou.
- `exemplos/expressoes/invalida_fechamento_incompativel.txt`:
  - "')' (linha 3, coluna 10) é incompatível com o topo da pilha '[': era esperado ']'."
  - mesma regra de δ, outra linguagem.
- Por que não há exemplo de "estado não final", "sem transição" ou "símbolo fora do
  alfabeto" nas expressões: é consequência da forma de δ e do tokenizador (a fita sempre
  termina em `$` e toda célula vazia cai nas regras 3 ou 4), não falta de teste. Esses
  casos são testados em `tests/`.

**Transição:** "Agora, Fabrício mostra a mesma pilha na interface gráfica."

**Perguntas que podem surgir:**

- *Qual a diferença entre erro léxico e rejeição?* No erro léxico, o texto nem vira fita
  (o tokenizador para). Na rejeição, a fita existe e o APD trava numa configuração sem
  transição.
- *Por que "fechamento incompatível" e não "sem transição"?* Porque existe em δ uma
  transição que desempilha com aquele símbolo, só que para outro topo; isso identifica o
  erro como um fechamento trocado.

### 6.3 GUI (Fabrício, 2 min)

**Ideia principal:** a **altura da pilha acompanha a profundidade do aninhamento** enquanto
o cabeçote anda na fita, e a GUI só reexibe as configurações calculadas pelo núcleo.

**Falas (tópicos):**

- `python -m apd --gui`, abrir `exemplos/xml/valido_01.xml` e clicar em **Animar**.
- O que cada cor significa:
  - verde: empilha (caixa nova no topo) e ACEITA;
  - vermelho: desempilha (caixa que sai) e REJEITADA;
  - amarelo: cabeçote na fita e transição atual na tabela δ;
  - cinza: símbolo já lido.
- Abertura empilha (Yₜ X), fechamento desempilha (ε), texto mantém (X): a pilha sobe e desce
  junto com o aninhamento.
- Usar **◀ Voltar** e **Passo ▶** num passo de desempilha: a caixa sai em vermelho.
- Só o **topo** importa: δ olha (q, a, X). Por isso a linha destacada na tabela δ muda
  conforme o topo.
- Não existe uma segunda pilha "escondida" na interface: ela mostra os passos que o núcleo
  já calculou.

**Transição:** "Para fechar, Sidney retoma com o que o projeto atende e as limitações."
(Se sobrar tempo, antes: "Professor, quer testar alguma entrada?")

**Perguntas que podem surgir:**

- *A GUI calcula a pilha?* Não. Ela recebe o `Resultado` de `APD.executar` (a lista de
  passos) e desenha cada configuração. Voltar um passo é só mostrar a configuração anterior.
- *Por que a linha destacada na tabela δ muda quando lê o mesmo símbolo?* Porque a
  transição depende do topo: `<li>` com UL no topo é δ(q0, `<li>`, UL), e com LI no topo é
  outra transição.

---

## 7. Conclusão e limitações (Sidney, 1,5 min)

**Ideia principal:** o projeto atende ao que o enunciado pede, com corretude formal, e tem
limitações conhecidas, que vêm da linguagem escolhida e não de erros no autômato.

**Falas (tópicos):**

- [Prezi: o que foi atendido]
  - a pilha aparece a cada símbolo consumido (CLI e GUI);
  - o motivo exato da falha, com linha e coluna;
  - corretude formal: uma única pilha, δ lida do JSON, determinismo verificado ao carregar,
    diagnóstico baseado só em δ;
  - Python só com biblioteca padrão, código em módulos com docstrings ligadas à teoria e
    testes com `unittest`.
- [zoom em limitações] Limitações:
  - verifica **só o balanceamento**: `<div><li>a</li></div>` e `<p><html></html></p>`
    são aceitos (não há regras semânticas de HTML);
  - só o subconjunto de 6 tags: `<table>` e `<br/>` são rejeitadas;
  - um `<` solto no texto é erro léxico: `<div><p>a < b</p></div>` dá "tag sem nome";
  - nas expressões, só os delimitadores: `(2+)` é aceito, porque vira `( x )`.
- Extensões possíveis:
  - regras de HTML no próprio δ (por exemplo, `<li>` só dentro de `<ul>`), com mais símbolos
    de pilha e menos transições de abertura;
  - mais tags (é só gerar de novo o JSON), validação de atributos, JSON como linguagem de
    entrada.
- [Prezi: equipe e repositório] Como o grupo se organizou: issues, branches, pull requests e
  Kanban no GitHub, com os commits de cada um no repositório.
- Agradecer e voltar à visão geral.

**Transição:** "Obrigado. Ficamos à disposição para perguntas." [Prezi: volta à visão geral]

**Perguntas que podem surgir:**

- *Como vocês fariam `<li>` só dentro de `<ul>`?* Tirando de δ as transições de abertura de
  `<li>` com topo diferente de UL. Ler `<li>` fora de `<ul>` passaria a travar, e o APD
  continuaria determinístico.
- *O projeto valida JSON?* Não a gramática completa. O JSON é o formato de definição dos
  autômatos; as chaves e os colchetes de um JSON são cobertos estruturalmente pelo autômato
  de expressões.
- *Como garantem que o código está certo?* δ tem uma única implementação (`APD.executar`), o
  determinismo é verificado ao carregar e há testes com `unittest` para o núcleo, o
  tokenizador, o diagnóstico e as interfaces.

---

## Apêndice: conteúdo dos quadros do Prezi

Guia para montar os quadros no prezi.com: título, texto pronto para colar (no máximo cerca de
6 linhas, fórmulas grandes) e a imagem de cada quadro. Os prints ficam em `docs/imagens/`.

### Estrutura de zoom

```text
                     ┌──────────────────────────────────────────────┐
                     │  Visão geral: "Validador com APD"            │
                     │                                              │
                     │      M = (Q, Σ, Γ, δ, q0, Z0, F)             │  ← tópico central
                     │   ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐  │
                     │   │ 1  │ │ 2  │ │3·4 │ │ 5  │ │ 6  │ │ 7  │  │  ← subtópicos (zoom)
                     │   └────┘ └────┘ └────┘ └────┘ └────┘ └────┘  │
                     └──────────────────────────────────────────────┘
  1 Problema  →  2 Definição formal (zoom em cada componente: Q, Σ, Γ, δ...) → zoom no diagrama
  →  3 Fita / 4 Núcleo e diagnóstico  →  5 Zoom na pilha (fita e pilha lado a lado, passo a passo)
  →  6 Demonstração (quadro que só diz "ao vivo" + comandos)  →  7 Conclusão  →  volta à visão geral
```

Dentro do subtópico 5, os quadros dos passos ficam lado a lado, cada um um pouco à direita do
anterior, para o zoom "andar" junto com a fita.

### Caminho (path)

| Parada | Quadro | Seção | Quem fala |
|---|---|---|---|
| 1 | V. Visão geral | abertura | Sidney |
| 2 | 1.1 Estruturas aninhadas | 1 | Sidney |
| 3 | 1.2 Por que um AFD não basta | 1 | Sidney |
| 4 | 2.1 A tupla M | 2 | Joalison |
| 5 | 2.2 Q, Σ e Γ | 2 | Joalison |
| 6 | 2.3 δ: as 4 famílias | 2 | Joalison |
| 7 | 2.4 Diagrama de estados | 2 | Joalison |
| 8 | 2.5 Determinismo | 2 | Joalison |
| 9 | 3.1 Do texto à fita | 3 | Wagner |
| 10 | 3.2 O marcador `$` | 3 | Wagner |
| 11 | 3.3 Erro léxico × rejeição | 3 | Wagner |
| 12 | 4.1 Núcleo: `APD.executar` | 4 | Sidney |
| 13 | 4.2 As 5 regras do diagnóstico | 4 | Sidney |
| 14 | 4.3 Mensagens reais | 4 | Sidney |
| 15 a 21 | 5.0 a 5.6 Passos 0 a 6 | 5 | Sidney |
| 22 | 5.7 A mesma pilha na GUI | 5 | Sidney |
| 23 | 6.1 Ao vivo: CLI | 6 | Sidney |
| 24 | 6.2 Ao vivo: casos de erro | 6 | Pedro |
| 25 | 6.3 Ao vivo: GUI | 6 | Fabrício |
| 26 | 7.1 O que foi atendido | 7 | Sidney |
| 27 | 7.2 Limitações e extensões | 7 | Sidney |
| 28 | 7.3 Equipe e repositório | 7 | Sidney |
| 29 | V. Visão geral (volta) | perguntas | todos |

### Quadros

**V. Visão geral** · imagem: nenhuma

```text
Validador de estruturas aninhadas com APD
M = (Q, Σ, Γ, δ, q0, Z0, F)
1 Problema · Sidney        2 Definição formal · Joalison
3 Fita · Wagner   4 Núcleo · Sidney   5 Pilha · Sidney
6 Ao vivo · Sidney, Pedro, Fabrício   7 Conclusão · Sidney
```

**1.1 Estruturas aninhadas** · imagem: nenhuma

```text
<div><p>Olá</p></div>        {[(2+3)*a]}
Tudo que abre tem de fechar, na ordem inversa
Validar com um Autômato com Pilha Determinístico
Mostrar a pilha a cada símbolo · explicar cada rejeição
```

**1.2 Por que um AFD não basta** · imagem: nenhuma

```text
L = { (ⁿ )ⁿ | n ≥ 0 } não é regular
s = (ᵖ )ᵖ  →  v = (ᵏ  →  u v² w = (ᵖ⁺ᵏ )ᵖ ∉ L
AFD: memória finita, não conta aberturas sem limite
Solução: PILHA · Regulares ⊊ LLC determinísticas ⊊ LLC
```

**2.1 A tupla M** · imagem: nenhuma

```text
M = (Q, Σ, Γ, δ, q0, Z0, F)
Q estados · Σ entrada · Γ pilha · δ transições
q0 inicial · Z0 fundo da pilha · F finais
Dois autômatos: tags XML/HTML e expressões
```

**2.2 Q, Σ e Γ** · imagem: nenhuma

```text
Q = {q0, qf}     F = {qf}
Tags: |Σ| = 14 (6 aberturas, 6 fechamentos, #texto, $)
      Γ = {Z0, HTML, BODY, DIV, P, UL, LI}
Expressões: Σ = { ( ) [ ] { } x $ }   Γ = {Z0, PAR, COL, CHA}
```

**2.3 δ: as 4 famílias** · imagem: nenhuma

```text
abertura    δ(q0, <t>, X) = (q0, Yₜ X)     6 × 7 = 42
fechamento  δ(q0, </t>, Yₜ) = (q0, ε)          6
texto       δ(q0, #texto, X) = (q0, X)         7
aceitação   δ(q0, $, Z0) = (qf, Z0)            1
Tags: 42 + 6 + 7 + 1 = 56    Expressões: 12 + 3 + 4 + 1 = 20
```

**2.4 Diagrama de estados** · imagem: desenhar no Prezi (ou usar o diagrama da seção 4.5 do
[DEFINICAO_FORMAL.md](DEFINICAO_FORMAL.md)). Guia:

```text
            <t>, X / Yₜ X
           </t>, Yₜ / ε
          #texto, X / X
             ┌───┐
             ▼   │
  início ──► ( q0 ) ──── $, Z0 / Z0 ────► (( qf ))
```

**2.5 Determinismo** · imagem: nenhuma

```text
Nenhuma tripla (q, a, X) repetida
Nenhuma ε-transição
2 estados bastam: quem lembra é a pilha
Verificado ao carregar o JSON
```

**3.1 Do texto à fita** · imagem: nenhuma

```text
<div class="a">Olá</div>
        ↓ tokenizador (um AFD)
<div>   #texto   </div>   $
 1:1     1:16     1:19   1:25
```

**3.2 O marcador `$`** · imagem: nenhuma

```text
Sem $:  δ(q0, ε, Z0) = (qf, Z0)  ✘ conflita com δ(q0, <div>, Z0)
Com $:  δ(q0, $, Z0) = (qf, Z0)  ✔ sem ε-transição
Só aceita se a entrada acabou E a pilha está vazia
```

**3.3 Erro léxico × rejeição** · imagem: nenhuma

```text
<div          → ERRO LÉXICO: nem vira fita
                "Linha 1, coluna 1: '<' sem '>' correspondente"
<div><table>  → vira fita, mas <table> ∉ Σ: o APD REJEITA
```

**4.1 Núcleo: `APD.executar`** · imagem: nenhuma

```text
texto → tokenizador → fita → APD.executar → Resultado → CLI / GUI
APD.executar: a ÚNICA implementação de δ
δ(q, a, X) definida → aplica e registra o passo
δ(q, a, X) indefinida → trava → diagnosticar
```

**4.2 As 5 regras do diagnóstico** · imagem: nenhuma

```text
1 fita acabou fora de F         → estado não final
2 símbolo ∉ Σ                   → símbolo fora do alfabeto
3 lê $ com topo ≠ Z0            → pilha não vazia
4 desempilha com outro topo     → sem abertura (Z0) / incompatível
5 qualquer outro caso           → sem transição
```

**4.3 Mensagens reais** · imagem: `docs/imagens/cli_rejeitada.png`

```text
<div><p>oi</div>
'</div>' (linha 1, coluna 11) é incompatível com o topo da pilha '<p>': era esperado '</p>'.
<html><body>
Pilha não vazia ao fim da entrada: '<body>' foi aberto e nunca fechado (2 símbolos pendentes).
```

**5.0 a 5.6: um quadro por passo.** Em todos: fita à esquerda com o cabeçote (▲), pilha à
direita com o topo em cima. Desenhe a pilha com caixas do mesmo tamanho e **a base sempre na
mesma altura**, para que ela fique visivelmente maior ou menor de um quadro para o outro.
Cores, iguais às da GUI: verde para a caixa empilhada, vermelho para a que sai, amarelo
para o cabeçote, cinza para o que já foi lido. Imagem: nenhuma (o desenho é o próprio
quadro).

**5.0 Passo 0: configuração inicial**

```text
q0 · pilha só com Z0 · cabeçote no 1º símbolo
```

```text
FITA                                            PILHA


┌───────┬─────┬────────┬──────┬────────┬───┐
│ <div> │ <p> │ #texto │ </p> │ </div> │ $ │
└───────┴─────┴────────┴──────┴────────┴───┘    ┌─────┐
    ▲                                           │  Z0 │ ← topo
▲ próximo a ler                                 └─────┘
```

**5.1 Passo 1: lê `<div>`, empilha DIV**

```text
δ(q0, <div>, Z0) = (q0, DIV Z0)
empilha: a pilha cresce
```

```text
FITA                                            PILHA


┌───────┬─────┬────────┬──────┬────────┬───┐    ┌─────┐
│ <div> │ <p> │ #texto │ </p> │ </div> │ $ │    │ DIV │ ← topo
└───────┴─────┴────────┴──────┴────────┴───┘    ├─────┤
    ▲                                           │  Z0 │
✓ já lido   ▲ lido neste passo                  └─────┘
```

**5.2 Passo 2: lê `<p>`, empilha P**

```text
δ(q0, <p>, DIV) = (q0, P DIV)
empilha: a pilha cresce
```

```text
FITA                                            PILHA
                                                ┌─────┐
                                                │  P  │ ← topo
┌───────┬─────┬────────┬──────┬────────┬───┐    ├─────┤
│ <div> │ <p> │ #texto │ </p> │ </div> │ $ │    │ DIV │
└───────┴─────┴────────┴──────┴────────┴───┘    ├─────┤
    ✓      ▲                                    │  Z0 │
✓ já lido   ▲ lido neste passo                  └─────┘
```

**5.3 Passo 3: lê `#texto`, mantém**

```text
δ(q0, #texto, P) = (q0, P)
mantém: a pilha não muda
```

```text
FITA                                            PILHA
                                                ┌─────┐
                                                │  P  │ ← topo
┌───────┬─────┬────────┬──────┬────────┬───┐    ├─────┤
│ <div> │ <p> │ #texto │ </p> │ </div> │ $ │    │ DIV │
└───────┴─────┴────────┴──────┴────────┴───┘    ├─────┤
    ✓      ✓       ▲                            │  Z0 │
✓ já lido   ▲ lido neste passo                  └─────┘
```

**5.4 Passo 4: lê `</p>`, desempilha P**

```text
δ(q0, </p>, P) = (q0, ε)
desempilha: a pilha diminui
```

```text
FITA                                            PILHA


┌───────┬─────┬────────┬──────┬────────┬───┐    ┌─────┐
│ <div> │ <p> │ #texto │ </p> │ </div> │ $ │    │ DIV │ ← topo
└───────┴─────┴────────┴──────┴────────┴───┘    ├─────┤
    ✓      ✓       ✓       ▲                    │  Z0 │
✓ já lido   ▲ lido neste passo                  └─────┘
```

**5.5 Passo 5: lê `</div>`, desempilha DIV**

```text
δ(q0, </div>, DIV) = (q0, ε)
desempilha: sobrou só Z0
```

```text
FITA                                            PILHA


┌───────┬─────┬────────┬──────┬────────┬───┐
│ <div> │ <p> │ #texto │ </p> │ </div> │ $ │
└───────┴─────┴────────┴──────┴────────┴───┘    ┌─────┐
    ✓      ✓       ✓       ✓       ▲            │  Z0 │ ← topo
✓ já lido   ▲ lido neste passo                  └─────┘
```

**5.6 Passo 6: lê `$`, vai para qf**

```text
δ(q0, $, Z0) = (qf, Z0)
qf ∈ F: ACEITA
(q0, w, Z0) ⊢* (qf, ε, Z0)
```

```text
FITA                                            PILHA


┌───────┬─────┬────────┬──────┬────────┬───┐
│ <div> │ <p> │ #texto │ </p> │ </div> │ $ │
└───────┴─────┴────────┴──────┴────────┴───┘    ┌─────┐
    ✓      ✓       ✓       ✓       ✓     ▲      │  Z0 │ ← topo
✓ já lido   ▲ lido neste passo                  └─────┘
                                     estado qf ∈ F: ACEITA
```

**5.7 A mesma pilha na GUI** · imagem: `docs/imagens/gui_passo_a_passo.png`

```text
Fita com o cabeçote · pilha com o topo em cima
Transição atual destacada na tabela δ
A altura da pilha = a profundidade do aninhamento
```

**6.1 Ao vivo: CLI** · imagem: `docs/imagens/cli_aceita.png` (plano B, se o terminal falhar)

```text
AO VIVO
python -m apd -a xml_tags --definicao
python -m apd -a xml_tags -e "<div><p>Olá</p></div>" --passo
python -m apd -a expressoes -e "{[(2+3)*a]}" --atraso 0.5
```

**6.2 Ao vivo: casos de erro** · imagens: `docs/imagens/cli_rejeitada.png` e
`docs/imagens/gui_rejeitada.png` (plano B)

```text
AO VIVO · python -m apd -a xml_tags -f exemplos/xml/...
invalido_fechamento_incompativel.xml · invalido_pilha_nao_vazia.xml
invalido_simbolo_fora_do_alfabeto.xml · invalido_erro_lexico.xml
python -m apd -a expressoes -f exemplos/expressoes/invalida_fechamento_incompativel.txt
```

**6.3 Ao vivo: GUI** · imagem: `docs/imagens/gui_aceita.png` (plano B)

```text
AO VIVO
python -m apd --gui → exemplos/xml/valido_01.xml → Animar
verde empilha · vermelho desempilha · amarelo cabeçote
◀ Voltar / Passo ▶ num desempilha
```

**7.1 O que foi atendido** · imagem: nenhuma

```text
Pilha visível a cada símbolo (CLI e GUI)
Motivo exato da falha, com linha e coluna
Uma única pilha · δ em JSON · determinismo verificado
Python só com biblioteca padrão · testes com unittest
```

**7.2 Limitações e extensões** · imagem: nenhuma

```text
Só balanceamento: <div><li>a</li></div> é aceito
Subconjunto de 6 tags · < solto no texto é erro léxico
Expressões: só delimitadores, (2+) é aceito
Extensões: regras de HTML em δ, mais tags, atributos, JSON
```

**7.3 Equipe e repositório** · imagem: nenhuma

```text
Sidney · Joalison · Wagner · Pedro · Fabrício
github.com/SidneyCirinoSF/apd-validador
Issues, branches, pull requests e Kanban
Obrigado! Perguntas?
```
