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
