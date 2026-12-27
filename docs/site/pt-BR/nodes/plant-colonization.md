# Colonização vegetal

Uma máscara rápida de onde as plantas se espalham, por umidade e inclinação. Para tipos de planta e clareiras, use **Vegetação em cadeia**.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Colonização vegetal` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Ajuste **Umidade** e depois aumente **Passos**.
4. **O que você vê:** manchas brancas no terreno suave acima do mar.

## Como usar

![Colonização vegetal: antes à esquerda, depois à direita](/images/nodes/forestYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |
| **Máscara** | Opcional: onde as plantas podem viver. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Umidade** | 60 | 0–100 | Valores altos ajudam as árvores e valores baixos ajudam o capim. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Nível do mar (%)** | 18 | 0–100 | Altura do mar, do ponto mais baixo ao mais alto. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md#rain)
- [Todos os nodes](index.md)
