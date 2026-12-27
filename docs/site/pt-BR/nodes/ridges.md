# Cristas

Cadeias longas de montanhas para começar um terreno.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Cristas` e aperte **Enter**.
2. Mova **Δ semente** até gostar do caminho das cristas.
3. **O que você vê:** cristas que fazem curvas e se dividem, com vales entre elas.

## Como usar

![Cristas](/images/nodes/ridges.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Δ semente** | 0 | 0–100 | Outro arranjo do mesmo tipo de cristas. O valor é somado à **Semente** do terreno. |
| **Tipo** | Clássico (node novo: Natural (cristas e vales)) | Clássico, Natural (cristas e vales) | **Natural** tem cristas e vales ligados. **Clássico** é uma forma mais simples, sempre usada em uma grade de mundo. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Floresta, paredões e quedas d'água](../tutorials/forest.md)
- [Como os nodes funcionam](../terrain/nodes.md)
- [Todos os nodes](index.md)
