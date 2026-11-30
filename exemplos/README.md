# Exemplos de Entrada e Resultados Esperados

Este diretório reúne entradas válidas e inválidas utilizadas tanto na demonstração ao vivo quanto na suíte de testes de integração (`tests/test_integracao.py`).

## Como executar um exemplo

Na raiz do repositório:

```bash
python -m apd -a automatos/xml_tags.json -f exemplos/xml/valido_01.xml
python -m apd -a automatos/expressoes.json -f exemplos/expressoes/valida_01.txt --passo
```

## Convenção de nomes

O teste de integração usa o **nome** do arquivo para saber o resultado esperado:

| Prefixo do arquivo | Resultado esperado |
|---|---|
| `valido_...` (XML) / `valida_...` (expressão) | ACEITA |
| `invalido_<tipo>...` / `invalida_<tipo>...` | REJEITADA com `TipoFalha.<TIPO>` |
| `invalido_erro_lexico...` | `ErroLexico` no tokenizador |

A pasta define o autômato: `xml/` → `automatos/xml_tags.json` (extensão `.xml`);
`expressoes/` → `automatos/expressoes.json` (extensão `.txt`).

## Resultados esperados

As mensagens seguem os modelos de `docs/ARQUITETURA.md` §9. A linha e a coluna são as do
primeiro caractere do símbolo em que o APD trava (o `<` da tag ou o próprio delimitador);
em "pilha não vazia", o APD trava no `$`, logo depois do último caractere do arquivo.

| Arquivo | Autômato | Esperado | Motivo / mensagem esperada |
|---|---|---|---|
| `xml/valido_01.xml` | xml_tags | ACEITA | — |
| `xml/valido_02_atributos_comentarios.xml` | xml_tags | ACEITA | — |
| `xml/invalido_fechamento_incompativel.xml` | xml_tags | REJEITADA (`FECHAMENTO_INCOMPATIVEL`) | `'</div>' (linha 4, coluna 51) é incompatível com o topo da pilha '<p>': era esperado '</p>'.` |
| `xml/invalido_fechamento_sem_abertura.xml` | xml_tags | REJEITADA (`FECHAMENTO_SEM_ABERTURA`) | `'</p>' (linha 8, coluna 1) fecha algo que nunca foi aberto: a pilha está vazia.` |
| `xml/invalido_pilha_nao_vazia.xml` | xml_tags | REJEITADA (`PILHA_NAO_VAZIA`) | `Pilha não vazia ao fim da entrada: '<div>' foi aberto e nunca fechado (3 símbolos pendentes).` |
| `xml/invalido_simbolo_fora_do_alfabeto.xml` | xml_tags | REJEITADA (`SIMBOLO_FORA_DO_ALFABETO`) | `Símbolo '<table>' (linha 5, coluna 7) não pertence ao alfabeto de entrada Σ.` |
| `xml/invalido_simbolo_fora_do_alfabeto_autofechada.xml` | xml_tags | REJEITADA (`SIMBOLO_FORA_DO_ALFABETO`) | `Símbolo '<br/>' (linha 5, coluna 7) não pertence ao alfabeto de entrada Σ.` |
| `xml/invalido_erro_lexico.xml` | xml_tags | `ErroLexico` (o texto nem vira fita) | `Linha 5, coluna 9: caractere inválido '!' no nome da tag` |
| `expressoes/valida_01.txt` | expressoes | ACEITA | — |
| `expressoes/valida_02_aninhamento_profundo.txt` | expressoes | ACEITA | — |
| `expressoes/valida_03_varias_linhas.txt` | expressoes | ACEITA | — |
| `expressoes/invalida_fechamento_incompativel.txt` | expressoes | REJEITADA (`FECHAMENTO_INCOMPATIVEL`) | `')' (linha 3, coluna 10) é incompatível com o topo da pilha '[': era esperado ']'.` |
| `expressoes/invalida_fechamento_sem_abertura.txt` | expressoes | REJEITADA (`FECHAMENTO_SEM_ABERTURA`) | `')' (linha 3, coluna 8) fecha algo que nunca foi aberto: a pilha está vazia.` |
| `expressoes/invalida_pilha_nao_vazia.txt` | expressoes | REJEITADA (`PILHA_NAO_VAZIA`) | `Pilha não vazia ao fim da entrada: '[' foi aberto e nunca fechado (2 símbolos pendentes).` |

### Onde o APD trava em cada exemplo inválido

- **`xml/invalido_fechamento_incompativel.xml`**: lê `</div>` com `<p>` no topo. Só existe
  δ(q0, `</div>`, DIV), então não há movimento.
- **`xml/invalido_fechamento_sem_abertura.xml`**: a estrutura fecha certinho e a pilha volta
  a ter só Z0. O `</p>` a mais chega com Z0 no topo.
- **`xml/invalido_pilha_nao_vazia.xml`**: o `$` chega com `<div>`, `<body>` e `<html>` ainda
  empilhados. Só existe δ(q0, `$`, Z0).
- **`xml/invalido_simbolo_fora_do_alfabeto*.xml`**: `<table>` e `<br/>` viram tokens
  normalmente, mas não pertencem a Σ.
- **`xml/invalido_erro_lexico.xml`**: `<d!v>` nem vira símbolo. O tokenizador para antes do
  APD começar.
- **`expressoes/invalida_fechamento_incompativel.txt`**: em `([c - d)]`, o `)` chega com `[`
  no topo.
- **`expressoes/invalida_fechamento_sem_abertura.txt`**: o último `)` chega com Z0 no topo.
- **`expressoes/invalida_pilha_nao_vazia.txt`**: o `$` chega com `[` e `{` ainda empilhados.

## Tipos sem exemplo

Alguns tipos de falha não têm arquivo de exemplo porque nenhum texto consegue produzi-los
com os nossos autômatos e o nosso tokenizador. Isso é consequência da forma de δ, não falta
de teste.

| Tipo | Por que nenhum texto produz esse erro | Onde é testado |
|---|---|---|
| `SIMBOLO_FORA_DO_ALFABETO` em **expressões** | o tokenizador transforma qualquer caractere que não é delimitador em `x`, então toda fita de expressão só tem símbolos de Σ | #5 (APD de teste) |
| `SEM_TRANSICAO` | nos dois autômatos, todo símbolo de Σ tem transição em q0 para qualquer topo, exceto fechamentos (regra 4) e `$` (regra 3) | #5 (APD de teste) |
| `ESTADO_NAO_FINAL` | o tokenizador sempre põe `$` no fim e δ(q0, $, Z0) leva a qf | #2 (fita sem `$`) |
| `LIMITE_DE_PASSOS` | nossos autômatos não têm ε-transições, então não há laço | #2 (APD com laço ε) |
