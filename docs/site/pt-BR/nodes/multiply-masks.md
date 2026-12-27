# Multiplicar máscaras

Fica só com os lugares brancos nas duas máscaras.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Multiplicar máscaras` e aperte **Enter**.
2. Ligue a máscara que vai mudar em **A** e a máscara que limita a primeira em **B**.
3. Deixe **Limiar** em 100 para o efeito completo.
4. **O que você vê:** uma máscara menor, como as encostas que também são altas.

## Como usar

![Multiplicar máscaras: antes à esquerda, depois à direita](/images/nodes/maskMix.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (máscara) | A máscara que vai mudar. |
| **B** (máscara) | A máscara que limita a primeira. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 100 | 0–100 | O quanto **B** limita **A**. 0 é só **A**. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Todos os nodes](index.md)
