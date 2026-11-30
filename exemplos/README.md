# Exemplos de Entrada e Resultados Esperados

Este diretório reúne entradas válidas e inválidas utilizadas tanto na demonstração ao vivo quanto na suíte de testes de integração (`tests/test_integracao.py`).

## Como executar um exemplo

Na raiz do repositório:

```bash
python -m apd -a automatos/xml_tags.json -f exemplos/xml/valido_01.xml
python -m apd -a automatos/expressoes.json -f exemplos/expressoes/valida_01.txt --passo