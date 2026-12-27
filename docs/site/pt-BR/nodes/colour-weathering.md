# Desgaste da cor

Envelhece uma cor com sujeira nos vãos, bordas gastas e escorridos.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Desgaste da cor` e aperte **Enter**.
2. Ligue a cor que vai mudar em **A** e o terreno que tem os vãos e as bordas em **B**.
3. Aumente **Intensidade** e depois equilibre **Sujeira nos vãos**, **Bordas gastas** e **Escorridos**.
4. **O que você vê:** uma cor que mostra a forma do chão, menos chapada do que antes.

## Como usar

![Desgaste da cor: antes à esquerda, depois à direita](/images/nodes/weatherYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (cor) | A cor que vai mudar. |
| **B** (altura) | O terreno que tem os vãos e as bordas. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 60 | 0–100 | Força dos três efeitos juntos. |
| **Sujeira nos vãos** | 50 | 0–100 | Sujeira nos lugares baixos e fechados. |
| **Bordas gastas** | 35 | 0–100 | Cor mais clara nas bordas expostas. |
| **Escorridos** | 40 | 0–100 | Rastros escuros por onde a água desce. |
| **Tom da sujeira** | 50 | 0–100 | Sujeira escura ou clara. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cânions e desfiladeiros](../tutorials/canyon.md)
- [Cor](../terrain/colour.md#surface)
- [Todos os nodes](index.md)
