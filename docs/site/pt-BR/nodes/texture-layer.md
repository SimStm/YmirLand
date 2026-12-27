# Camada de textura

Põe uma cor sobre outra e escolhe o lugar por altitude e inclinação.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Camada de textura` e aperte **Enter**.
2. Ligue a cor de baixo em **A** e a cor de cima em **B**.
3. Ligue o terreno em **C** e aumente **Inclinação mínima** até a segunda cor ficar só nas partes íngremes.
4. **O que você vê:** capim embaixo e rocha nos paredões, com uma borda natural.

## Como usar

![Camada de textura: antes à esquerda, depois à direita](/images/nodes/layerYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (cor) | A cor de baixo. |
| **B** (cor) | A cor de cima. |
| **Máscara** | Opcional: onde a cor de cima aparece. |
| **C** (altura) | Opcional: o terreno, para escolher o lugar por altitude e inclinação. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Opacidade** | 100 | 0–100 | A força da cor de cima. |
| **Mistura** | Normal | Normal, Multiplicar, Clarear (tela), Sobrepor, Luz suave, Mais claro, Mais escuro, Só a cor | Como as duas cores se juntam, igual às camadas de um editor de imagens. **Só a cor** mantém o claro e escuro da cor de baixo. |
| **Altitude mínima** | 0 | 0–100 | Deixa de fora o terreno mais baixo do que isto. 0 não tira nada. |
| **Altitude máxima** | 100 | 0–100 | Deixa de fora o terreno mais alto do que isto. 100 não tira nada. |
| **Inclinação mínima** | 0 | 0–100 | Deixa de fora o terreno mais plano do que isto. Aumente para ficar só com as encostas. |
| **Inclinação máxima** | 100 | 0–100 | Deixa de fora o terreno mais íngreme do que isto. Diminua para ficar só com os lugares planos. |
| **Suavidade** | 12 | 0–100 | Largura da passagem na borda. |
| **Borda irregular** | 35 | 0–100 | O quanto a borda é irregular. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cânions e desfiladeiros](../tutorials/canyon.md)
- [Cor](../terrain/colour.md#surface)
- [Todos os nodes](index.md)
