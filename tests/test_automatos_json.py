"""Verifica as definições formais sem depender do pacote apd."""
import importlib.util
import json
from pathlib import Path
import unittest

RAIZ = Path(__file__).resolve().parent.parent
CASOS = {
    'xml_tags.json': ('xml', [(f'<{t}>', f'</{t}>', t.upper())
                            for t in ('html', 'body', 'div', 'p', 'ul', 'li')], '#texto', 56),
    'expressoes.json': ('expressao', [('(', ')', 'PAR'), ('[', ']', 'COL'),
                                     ('{', '}', 'CHA')], 'x', 20),
}


class TestAutomatosJson(unittest.TestCase):
    """Confere M e δ contra o contrato formal, independentemente do núcleo."""

    def setUp(self):
        self.dados = {}
        for nome in CASOS:
            with (RAIZ / 'automatos' / nome).open(encoding='utf-8') as arquivo:
                self.dados[nome] = json.load(arquivo)

    def test_campos_e_alfabetos(self):
        campos = {'nome', 'descricao', 'tokenizador', 'estados', 'alfabeto_entrada',
                  'alfabeto_pilha', 'estado_inicial', 'simbolo_inicial_pilha',
                  'estados_finais', 'rotulos_pilha', 'transicoes'}
        for nome, (tipo, pares, conteudo, total) in CASOS.items():
            with self.subTest(arquivo=nome):
                d = self.dados[nome]
                self.assertEqual(set(d), campos)
                self.assertEqual(d['tokenizador'], tipo)
                self.assertEqual(d['estados'], ['q0', 'qf'])
                self.assertEqual(d['estado_inicial'], 'q0')
                self.assertEqual(d['simbolo_inicial_pilha'], 'Z0')
                self.assertEqual(d['estados_finais'], ['qf'])
                self.assertEqual(d['alfabeto_entrada'], [a for a, _, _ in pares] +
                                 [f for _, f, _ in pares] + [conteudo, '$'])
                self.assertEqual(d['alfabeto_pilha'], ['Z0'] + [s for _, _, s in pares])
                self.assertEqual(len(d['transicoes']), total)
                self.assertEqual(d['rotulos_pilha'], {'Z0': 'fundo da pilha',
                                                      **{s: a for a, _, s in pares}})

    def test_determinismo_e_simbolos(self):
        for nome, d in self.dados.items():
            with self.subTest(arquivo=nome):
                chaves = set()
                grupos = {}
                for t in d['transicoes']:
                    self.assertIn(t['origem'], d['estados'])
                    self.assertIn(t['destino'], d['estados'])
                    self.assertTrue(t['le'] is None or t['le'] in d['alfabeto_entrada'])
                    self.assertIn(t['topo'], d['alfabeto_pilha'])
                    self.assertTrue(set(t['empilha']) <= set(d['alfabeto_pilha']))
                    chave = (t['origem'], t['le'], t['topo'])
                    self.assertNotIn(chave, chaves)
                    chaves.add(chave)
                    grupos.setdefault((t['origem'], t['topo']), set()).add(t['le'])
                for leituras in grupos.values():
                    self.assertFalse(None in leituras and len(leituras) > 1)

    def test_fundo_e_aceitacao(self):
        for nome, d in self.dados.items():
            with self.subTest(arquivo=nome):
                finais = []
                for t in d['transicoes']:
                    if t['topo'] == 'Z0':
                        self.assertTrue(t['empilha'])
                        self.assertEqual(t['empilha'][-1], 'Z0')
                    self.assertNotEqual(t['origem'], 'qf')
                    if t['destino'] == 'qf':
                        finais.append(t)
                self.assertEqual(finais, [dict(origem='q0', le='$', topo='Z0',
                                               destino='qf', empilha=['Z0'])])

    def test_transicoes_exatas_em_ordem(self):
        for nome, (_, pares, conteudo, _) in CASOS.items():
            with self.subTest(arquivo=nome):
                d = self.dados[nome]
                gamma = ['Z0'] + [s for _, _, s in pares]
                esperado = [(a, x, 'q0', [s, x]) for a, _, s in pares for x in gamma]
                esperado += [(f, s, 'q0', []) for _, f, s in pares]
                esperado += [(conteudo, x, 'q0', [x]) for x in gamma]
                esperado += [('$', 'Z0', 'qf', ['Z0'])]
                self.assertTrue(all(t['origem'] == 'q0' for t in d['transicoes']))
                self.assertEqual([(t['le'], t['topo'], t['destino'], t['empilha'])
                                  for t in d['transicoes']], esperado)

    def test_json_atualizado(self):
        spec = importlib.util.spec_from_file_location('gerador', RAIZ / 'ferramentas' / 'gerar_automatos.py')
        gerador = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gerador)
        self.assertEqual(self.dados['xml_tags.json'], gerador.gerar_xml())
        self.assertEqual(self.dados['expressoes.json'], gerador.gerar_expressoes())

    def test_exemplos_de_fitas(self):
        for nome, (_, pares, conteudo, _) in CASOS.items():
            a, f, _ = pares[0]
            b, g, _ = pares[1]
            d = self.dados[nome]
            delta = {(t['origem'], t['le'], t['topo']): t for t in d['transicoes']}
            exemplos = [([], True), ([conteudo], True), ([a,b,conteudo,g,f], True),
                        ([a,f,b,g], True), ([a]*100+[f]*100, True),
                        ([a,b,f,g], False), ([f], False), ([a], False),
                        (['DESCONHECIDO'], False)]
            for fita, aceita in exemplos:
                with self.subTest(arquivo=nome, fita=fita):
                    estado, pilha = 'q0', ['Z0']
                    for simbolo in fita + ['$']:
                        t = delta.get((estado, simbolo, pilha[0]))
                        if t is None:
                            estado = 'rejeitado'
                            break
                        estado, pilha = t['destino'], t['empilha'] + pilha[1:]
                    self.assertEqual(estado == 'qf', aceita)


if __name__ == '__main__':
    unittest.main()
