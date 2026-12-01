# Apresentação: Validador de estruturas aninhadas com APD

- **Prezi:** <link de visualização>  ·  **Versão offline/PDF:** <onde está>
- **Data:** quinta-feira, 03/12/2026  ·  **Tempo:** 5 min no máximo (roteiro de 4:30, 30 s de folga)
- **Quem apresenta:** Sidney, sozinho (fala, passa o Prezi e opera a demo)
- **Navegação:** visão geral M = (Q, Σ, Γ, δ, q0, Z0, F) → problema → definição formal e
  diagrama → zoom na pilha → demonstração ao vivo → conclusão → volta à visão geral

Guia de fala da apresentação da AV2 (Desafio 4, apresentação no Prezi: 25% da nota). As falas
são tópicos curtos, não texto para ler. Os comandos e o plano B da demo estão em
[ROTEIRO_DEMO.md](ROTEIRO_DEMO.md); a teoria completa, em
[DEFINICAO_FORMAL.md](DEFINICAO_FORMAL.md).

## Ordem e tempos

| Começa | Seção | Tempo | No Prezi |
|---|---|---|---|
| 0:00 | 1. O problema e por que um AFD não basta | 0:30 | exemplos aninhados; `(ⁿ )ⁿ` não é regular |
| 0:30 | 2. Definição formal e diagrama | 0:50 | tupla M, Σ e Γ, 4 famílias de δ (56 e 20), diagrama q0 → qf |
| 1:20 | 3. Zoom na pilha | 0:50 | rastreamento de `<div><p>Olá</p></div>`, pilha ao lado da fita |
| 2:10 | 4. Demonstração ao vivo | 2:00 | quadro "ao vivo" com os 3 comandos |
| 4:10 | 5. Conclusão | 0:20 | limitações e repositório |

Se o tempo apertar, corte na demo (o plano B do [ROTEIRO_DEMO.md](ROTEIRO_DEMO.md) diz o quê).
Nunca corte a seção 3: ela é o foco do Desafio 4.

## 1. O problema (0:30)

- HTML e expressões têm estruturas **aninhadas**: tudo que abre fecha, na ordem inversa.
- `L = { (ⁿ )ⁿ }` **não é regular**: um AFD tem memória finita e não conta aberturas sem limite.
- Solução: um **Autômato com Pilha Determinístico**.

**Transição:** "Formalmente, o nosso autômato é este."

## 2. Definição formal e diagrama (0:50)

- M = (Q, Σ, Γ, δ, q0, Z0, F), com **Q = {q0, qf}** e **F = {qf}**.
- Tags: Σ com 6 aberturas, 6 fechamentos, `#texto` e `$`; Γ = {Z0, HTML, BODY, DIV, P, UL, LI}.
- δ em 4 famílias: abre **empilha**, fecha **desempilha**, texto **mantém**, `$` com Z0 **aceita**:
  42 + 6 + 7 + 1 = **56** transições (expressões: 12 + 3 + 4 + 1 = 20).
- Diagrama: só 2 estados; quem "lembra" é a pilha. Determinístico: nenhuma tripla
  (q, a, X) repetida e nenhuma ε-transição (o `$` marca o fim da entrada).

**Transição:** "Vamos ver a pilha trabalhando."

## 3. Zoom na pilha (0:50)

| Passo | Lê | Transição | Pilha (topo → fundo) |
|---|---|---|---|
| 0 | | configuração inicial | Z0 |
| 1 | `<div>` | δ(q0, `<div>`, Z0) = (q0, DIV Z0) | DIV Z0 |
| 2 | `<p>` | δ(q0, `<p>`, DIV) = (q0, P DIV) | P DIV Z0 |
| 3 | `#texto` | δ(q0, `#texto`, P) = (q0, P) | P DIV Z0 |
| 4 | `</p>` | δ(q0, `</p>`, P) = (q0, ε) | DIV Z0 |
| 5 | `</div>` | δ(q0, `</div>`, DIV) = (q0, ε) | Z0 |
| 6 | `$` | δ(q0, `$`, Z0) = (qf, Z0) | Z0 → **qf ∈ F: ACEITA** |

- A pilha **cresce** nas aberturas e **esvazia** nos fechamentos, em paralelo à fita.
- A altura da pilha é a profundidade do aninhamento.
- Se o fechamento não bate com o topo, não há transição: o APD trava e o programa diz por quê.

**Transição:** "Agora no programa, ao vivo."

## 4. Demonstração ao vivo (2:00)

Comandos e saídas esperadas no [ROTEIRO_DEMO.md](ROTEIRO_DEMO.md).

1. **Aceita, passo a passo** (~40 s): `python -m apd -a xml_tags -e "<div><p>Olá</p></div>" --passo`.
   "É o mesmo rastreamento do quadro, calculado pelo programa a partir do JSON."
2. **Rejeita** (~30 s): `python -m apd -a xml_tags -f exemplos/xml/invalido_fechamento_incompativel.xml`.
   "Leu um fechamento que não bate com o topo: a mensagem vem de δ, com linha e coluna."
3. **GUI** (~50 s): `python -m apd --gui`, abrir `exemplos/xml/valido_01.xml`, **Animar**.
   "Fita, pilha e a transição de δ destacada; verde empilha, vermelho desempilha."

**Transição:** "Para fechar."

## 5. Conclusão (0:20)

- Pilha visível a cada símbolo e motivo exato de cada rejeição, na CLI e na GUI.
- Limitação: verifica só o **balanceamento**, não as regras de HTML.
- Código, testes e documentação em github.com/SidneyCirinoSF/apd-validador. Obrigado!

## Perguntas prováveis

| Pergunta | Resposta curta |
|---|---|
| Por que não um AFD? | `(ⁿ )ⁿ` exige contar sem limite; pelo lema do bombeamento, não é regular. |
| O que é determinístico aqui? | Para cada (q, a, X) há no máximo uma transição e não há ε-transição. |
| Por que o `$`? | Sem ele, aceitar exigiria δ(q0, ε, Z0), que conflita com as aberturas lidas com Z0 no topo. |
| De onde vem o 56? | 6 aberturas × 7 topos = 42, mais 6 fechamentos, 7 de texto e 1 de aceitação. |
| Aceitação por estado final ou pilha vazia? | Estado final: aceita ao ler `$` com Z0 no topo e ir para qf. |
| Como a mensagem de erro é gerada? | Quando δ não está definida, o diagnóstico olha a configuração e o próprio δ (5 regras). |
| A GUI calcula a pilha? | Não; usa o mesmo `APD.executar` e só navega nos passos já calculados. |
| `<li><html></html></li>` é aceito? | Sim: é limitação do modelo, que só verifica balanceamento. |

## Apêndice: quadros do Prezi

Uma parada por quadro, nesta ordem. No Prezi, os quadros ficam em 4 tópicos de zoom ao redor da visão geral: Introdução (1), Teoria e APD (2 e 3), Funcionamento (4 e 5) e Prática (6 e 7). As imagens dos quadros 4 e 5 são geradas a partir dos mesmos passos do programa.

| Parada | Quadro | Texto |
|---|---|---|
| 1 | Visão geral | **Validador de estruturas aninhadas com APD** · M = (Q, Σ, Γ, δ, q0, Z0, F) · Linguagens Formais e Autômatos · AV2 · Desafio 4 |
| 2 | 1. O problema | `<div><p>Olá</p></div>` · `{[(2+3)*a]}` · Tudo que abre fecha, na ordem inversa · L = { (ⁿ )ⁿ } não é regular: AFD não conta · Solução: pilha |
| 3 | 2. Definição formal | M = (Q, Σ, Γ, δ, q0, Z0, F) · Q = {q0, qf}, F = {qf} · Σ = 6 aberturas + 6 fechamentos + #texto + $ · Γ = {Z0, HTML, BODY, DIV, P, UL, LI} · abre empilha · fecha desempilha · texto mantém · $ aceita · 42 + 6 + 7 + 1 = 56 |
| 4 | 2. Diagrama de estados | imagem [prezi_diagrama.png](imagens/prezi_diagrama.png): q0 com os laços `<t>, X / Yt X`, `</t>, Yt / ε` e `#texto, X / X`; seta q0 → qf com `$, Z0 / Z0` |
| 5 | 3. Zoom na pilha: `<div><p>Olá</p></div>` | imagem [prezi_pilha.png](imagens/prezi_pilha.png): a pilha de cada passo, com a base na mesma altura, crescendo e esvaziando |
| 6 | 4. Ao vivo | os 3 comandos da seção 4 |
| 7 | 5. Conclusão | pilha visível e motivo de cada rejeição · só balanceamento · github.com/SidneyCirinoSF/apd-validador · Obrigado! |
| 8 | Visão geral (volta) | perguntas |
