# Lógica

Junta duas máscaras com E, OU ou OU exclusivo. O resultado tem só preto e branco.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Lógica` e aperte **Enter**.
2. Ligue a primeira máscara em **A** e a segunda máscara em **B**.
3. Ponha **Limiar** em 0 para E, 50 para OU ou 100 para OU exclusivo.
4. **O que você vê:** e fica com o que as duas têm, OU com o que qualquer uma tem e OU exclusivo com o que só uma tem.

## Como usar

![Lógica: antes à esquerda, depois à direita](/images/nodes/logicYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (máscara) | A primeira máscara. |
| **B** (máscara) | A segunda máscara. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 0 | 0–100 | Abaixo de 33 é E, abaixo de 67 é OU e o restante é OU exclusivo. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Todos os nodes](index.md)
