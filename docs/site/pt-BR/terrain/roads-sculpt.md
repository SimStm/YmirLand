# Estradas e escultura à mão

Desenhe uma estrada que nivela o chão embaixo dela, ou levante e escave o terreno com um pincel.

## TL;DR

1. Adicione **Traçado** e desenhe uma linha na vista 2D.
2. Adicione **Estrada**, com o terreno em **A** e o traçado em **Máscara**.
3. Para mudanças livres, adicione **Pintar relevo** depois do terreno e desenhe em 2D.
4. Força acima de 50 levanta o chão, abaixo de 50 escava.

## Desenhar uma estrada {#draw}

1. Adicione **Traçado** e desenhe em 2D. Arraste os pontos para ajustar as curvas.
2. Ligue Cristas em A de **Estrada** e Traçado em Máscara. Examine em 3D a faixa nivelada. A inclinação segue um plano ajustado ao caminho.
3. Para esculpir à mão, conecte **Pintar relevo** às cristas e desenhe em 2D. Ajuste a largura do pincel. Intensidade acima de 50 eleva, abaixo de 50 escava. Cada node guarda um traço. Encadeie outro para preservar o anterior.

Para ruas de uma cidade real, use [Mapa real](../guide/first-map.md) em vez de desenhar.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A estrada sai fina ou serrilhada | a vista tem poucas amostras | suba **Qualidade na tela** para 513 ou mais |
| Um traço novo trocou o antigo | cada **Pintar relevo** guarda um traço | adicione outro **Pintar relevo** depois dele |

## Veja também

- [Como os nodes funcionam](nodes.md)
- [Ruas, prédios e árvores na Unity](../export/unity-city.md)
