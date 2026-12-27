# Vulcão

Um vulcão com cratera no topo e sulcos nas encostas.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Vulcão` e aperte **Enter**.
2. Escolha o **Tipo** e depois mova **Intensidade**.
3. **O que você vê:** um cone que fica mais íngreme perto do cume.

## Como usar

![Vulcão](/images/nodes/volcano.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 34 | 0–100 | Tamanho da cratera no topo. |
| **Tipo** | Clássico (node novo: Natural (cristas e vales)) | Clássico, Natural (cristas e vales) | **Natural** tem sulcos e vales ligados. **Clássico** é uma forma mais simples, sempre usada em uma grade de mundo. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Paisagens realistas](../terrain/landscapes.md)
- [Todos os nodes](index.md)
