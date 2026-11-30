"""Gera as definições JSON dos APDs de pares aninhados."""
import json
from pathlib import Path

PASTA_AUTOMATOS = Path(__file__).resolve().parent.parent / 'automatos'
TAGS_XML = ['html', 'body', 'div', 'p', 'ul', 'li']
PARES_EXPRESSAO = [('(', ')', 'PAR'), ('[', ']', 'COL'), ('{', '}', 'CHA')]


def gerar_apd_de_pares(nome: str, descricao: str, tokenizador: str,
                       pares: list[tuple[str, str, str]], simbolo_conteudo: str,
                       rotulos_pilha: dict[str, str]) -> dict:
    """Monta M=(Q, Σ, Γ, δ, q0, Z0, F) com topo à esquerda.

    δ(q0, abre, X)=(q0,Y X); δ(q0, fecha,Y)=(q0,ε).
    O conteúdo mantém X e somente $ com Z0 conduz a qf.
    """
    entrada = [a for a, _, _ in pares] + [f for _, f, _ in pares]
    entrada += [simbolo_conteudo, '$']
    pilha = ['Z0'] + [s for _, _, s in pares]
    if len(set(entrada)) != len(entrada) or len(set(pilha)) != len(pilha):
        raise ValueError('Símbolos repetidos na definição dos pares.')
    transicoes = []

    def adicionar(le, topo, empilha, destino='q0'):
        transicoes.append(dict(origem='q0', le=le, topo=topo,
                               destino=destino, empilha=empilha))

    for abre, _, simbolo in pares:
        for topo in pilha:
            adicionar(abre, topo, [simbolo, topo])
    for _, fecha, simbolo in pares:
        adicionar(fecha, simbolo, [])
    for topo in pilha:
        adicionar(simbolo_conteudo, topo, [topo])
    adicionar('$', 'Z0', ['Z0'], 'qf')
    return dict(nome=nome, descricao=descricao, tokenizador=tokenizador,
                estados=['q0', 'qf'], alfabeto_entrada=entrada,
                alfabeto_pilha=pilha, estado_inicial='q0',
                simbolo_inicial_pilha='Z0', estados_finais=['qf'],
                rotulos_pilha=dict(rotulos_pilha), transicoes=transicoes)


def gerar_xml() -> dict:
    """Define δ para as seis tags XML/HTML admitidas."""
    pares = [(f'<{t}>', f'</{t}>', t.upper()) for t in TAGS_XML]
    rotulos = {'Z0': 'fundo da pilha', **{s: a for a, _, s in pares}}
    return gerar_apd_de_pares('Tags XML/HTML (subconjunto)',
                            'Valida o aninhamento de html, body, div, p, ul e li.',
                            'xml', pares, '#texto', rotulos)


def gerar_expressoes() -> dict:
    """Define δ para parênteses, colchetes e chaves balanceados."""
    rotulos = {'Z0': 'fundo da pilha', **{s: a for a, _, s in PARES_EXPRESSAO}}
    return gerar_apd_de_pares('Expressões balanceadas',
                            'Valida ( ), [ ] e { } balanceados e aninhados.',
                            'expressao', PARES_EXPRESSAO, 'x', rotulos)


def salvar(definicao: dict, caminho: Path) -> None:
    """Serializa a tupla formal em JSON UTF-8 com ordem estável."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open('w', encoding='utf-8', newline='\n') as arquivo:
        json.dump(definicao, arquivo, ensure_ascii=False, indent=2)
        arquivo.write('\n')


def main() -> None:
    """Gera os dois APDs utilizados pelo carregador do projeto."""
    for nome, definicao in [('xml_tags.json', gerar_xml()),
                            ('expressoes.json', gerar_expressoes())]:
        salvar(definicao, PASTA_AUTOMATOS / nome)
        print(f"automatos/{nome}: {len(definicao['transicoes'])} transições")


if __name__ == '__main__':
    main()
