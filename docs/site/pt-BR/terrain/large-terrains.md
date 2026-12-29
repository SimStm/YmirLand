# Terrenos grandes e a placa de vídeo

Trabalhe rápido em uma grade pequena e exporte até 8193 × 8193 alturas no fim.

## TL;DR

1. Trabalhe com **Resolução** de 1025 ou 2049.
2. Quando o terreno estiver pronto, escolha 4097 ou 8193 na aba **Terreno**.
3. Abra **Saída** e compare o **Pico estimado** com a memória do seu computador.
4. Aperte `Ctrl+E` e espere: são minutos, não segundos.

## Terrenos grandes e a placa de vídeo {#large-terrains}

A erosão por rios, a neve, as encostas que deslizam e os nodes de água rodam na placa de vídeo quando o computador tem uma. O resultado é o mesmo do processador, com diferenças pequenas demais para ver. **Preferências → Geral** mostra a placa e permite desligá-la.

1. Em **Propriedades → Terreno**, mude **Resolução** para 4097 ou 8193.
2. As vistas continuam rápidas: elas calculam até 2049 amostras. Para ver 4097, escolha esse valor em **Qualidade**, no botão **Exibição** da vista.
3. **Exportar** calcula o tamanho inteiro. Antes, veja o **Pico estimado** em **Saída**.

Em um computador com uma RTX 3060 Ti, exportar um grafo de montanha com dez nodes com todos os arquivos extras levou 28 segundos em 2049, menos de 2 minutos em 4097 e 7 minutos em 8193, com 9 GB de memória. A erosão foi 6, 12 e 29 segundos desse tempo.

- Acima de 4097, os rios são desenhados em 4097 e o terreno acrescenta o próprio relevo fino.
- **Afloramentos**, **Fraturas**, **Cor levada pela água** e **Desgaste da cor** rodam no processador e levam vários minutos em 8193.
- Um grafo pode ocupar um terço da memória do computador por vez. Se o app pedir para reduzir a resolução, use um tamanho menor ou menos nodes com textura.
- Um terreno da Unity tem no máximo 4097 amostras por lado: use **2 × 2** blocos ou mais para 8193. O app mostra o tamanho da exportação e quanto ela ocupa na Unity antes de começar. Um Landscape da Unreal é feito em até 2017.

Pela linha de comando: `ymirland-cli graphics-card` mostra a placa e `ymirland-cli graphics-card --no-use` a desliga.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O app pede para reduzir a resolução | o grafo usaria mais de um terço da memória | use um tamanho menor, ou menos nodes com texturas |
| A exportação demora | alguns nodes rodam no processador | veja a lista acima |
| A placa de vídeo não aparece | o driver não oferece suporte | tudo continua funcionando no processador |

## Relacionados

- [Terreno na Unity](../export/unity-terrain.md)
- [Fila e memória](../export/queue.md)
- [Regiões grandes](../maps/regions.md)
