# Máscara de classe

Escolhe uma classe do mapa do chão, como árvores ou água, e faz dela uma máscara.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Máscara de classe` e aperte **Enter**.
2. Ligue o mapa do chão em **A**.
3. Ligue as **Classes do chão** e escolha a **Classe**.
4. **O que você vê:** branco onde o chão tem aquela classe.

## Como usar

![Máscara de classe: antes à esquerda, depois à direita](/images/nodes/landMaskYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (cor) | O mapa do chão. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Borda suave** | 0 | 0–100 | Até onde a borda some aos poucos. 0 é uma borda seca. |
| **Classe** | Árvore | Água do rio, Areia, Solo, Rocha, Neve, Capim, Arbusto, Árvore, Plantação, Construído, Área alagada | A classe que fica branca na máscara. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Classes do chão: água, areia, floresta e cidade](../maps/land-classes.md)
- [Todos os nodes](index.md)
