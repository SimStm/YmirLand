# Classes do chão

Guarda o mapa do que cobre o chão, uma cor para cada classe, e o corrige.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Classes do chão` e aperte **Enter**.
2. Ligue a imagem do mapa em **A**.
3. Vem junto com uma área real. Para corrigir um lugar, pinte uma **Máscara**, ligue-a e escolha em **Trocar por** o que a classe dali vira.
4. **O que você vê:** o mapa corrigido. A exportação com blocos da Unity o leva junto, um arquivo por bloco, mesmo sem nada ligado a ele.

## Como usar

![Classes do chão: antes à esquerda, depois à direita](/images/nodes/landYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (cor) | A imagem do mapa. |
| **Máscara** | Opcional: onde a troca acontece. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limpar manchas** | 0 | 0–100 | Usa a classe mais comum em volta de cada ponto: some a mancha pequena e a borda fica lisa. 0 não muda nada. |
| **Classe a trocar** | Qualquer uma | Qualquer uma, Água do rio, Areia, Solo, Rocha, Neve, Capim, Arbusto, Árvore, Plantação, Construído, Área alagada | Só esta classe muda. **Qualquer uma** muda todas. |
| **Trocar por** | Não trocar | Não trocar, Água do rio, Areia, Solo, Rocha, Neve, Capim, Arbusto, Árvore, Plantação, Construído, Área alagada | O que a classe vira. **Não trocar** deixa o mapa como está. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Classes do chão: água, areia, floresta e cidade](../maps/land-classes.md)
- [Todos os nodes](index.md)
