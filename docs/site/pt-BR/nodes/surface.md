# Superfície

Junta uma altura e uma cor. Normalmente é o último node, e o que você exporta.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Superfície` e aperte **Enter**.
2. Ligue o terreno em **A** e a cor em **B**.
3. Ligue o terreno em **A** e a cor em **B**, e use este node como saída final.
4. **O que você vê:** o terreno com a sua cor, nas vistas e na exportação.

## Como usar

![Superfície: antes à esquerda, depois à direita](/images/nodes/surfaceYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno. |
| **B** (cor) | A cor. |
| **Máscara** | Opcional: onde a cor e o deslocamento agem. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 100 | 0–100 | Quanto da cor é usado. |
| **Avanço (% da largura)** | 0 | 0–25 | Desloca o topo para o lado, para fazer um penhasco que avança. 0 desliga. |
| **Direção (°)** | 90 | 0–360° | Direção do avanço: 0 é norte e 90 é leste. |
| **Altura da borda (%)** | 55 | 0–100 | Altura em que o deslocamento começa. |
| **Transição (%)** | 25 | 1–100 | Altura da curva entre a base e o topo deslocado. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Arquivos da exportação](../export/formats.md)
- [Rocha](../terrain/rock.md#cliff)
- [Seu primeiro terreno](../guide/first-project.md)
- [Todos os nodes](index.md)
