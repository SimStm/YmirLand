# Estradas e escultura à mão

Desenhe uma estrada que nivela o chão embaixo dela, ou levante e escave o terreno com um pincel.

## TL;DR

1. Adicione **Traçado** e desenhe uma linha na vista 2D.
2. Adicione **Estrada**, com o terreno em **A** e o traçado em **Máscara**.
3. Para mudanças livres, adicione **Pintar relevo** depois do terreno e desenhe em 2D.
4. Força acima de 50 levanta o chão, abaixo de 50 escava.

## Desenhar uma estrada {#draw}

1. Adicione **Traçado**.
2. Desenhe uma linha na vista 2D.
3. Arraste os pontos para ajustar as curvas.
4. Adicione **Estrada**.
5. Conecte o terreno em **A** e o traçado em **Máscara**.
6. Veja a faixa plana em 3D. A estrada segue uma inclinação só, de ponta a ponta.

Para ruas de uma cidade real, use [Mapa real](../guide/first-map.md) em vez de desenhar.

## Esculpir à mão {#sculpt}

1. Adicione **Pintar relevo** depois do terreno.
2. Escolha a largura do pincel.
3. Ajuste a intensidade: acima de 50 levanta o chão, abaixo de 50 escava.
4. Desenhe na vista 2D.
5. Adicione outro **Pintar relevo** para o próximo traço. Cada node guarda um.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A estrada sai fina ou serrilhada | a vista tem poucas amostras | suba **Qualidade na tela** para 513 ou mais |
| Um traço novo trocou o antigo | cada **Pintar relevo** guarda um traço | adicione outro **Pintar relevo** depois dele |

## Veja também

- [Como os nodes funcionam](nodes.md)
- [Ruas, prédios e árvores na Unity](../export/unity-city.md)
