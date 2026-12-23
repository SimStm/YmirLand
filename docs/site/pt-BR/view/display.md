# Exibição e luz

Mude como o terreno aparece na tela: estilo, sol, céu, névoa e detalhe. Nada aqui muda o terreno nem a exportação.

## TL;DR

1. Clique em **Exibição** na vista 3D.
2. Escolha um estilo: **Realista**, **Argila**, **Dados** ou **Malha**.
3. Gire a **Luz solar** e baixe a **Elevação solar** para ter sombras mais longas.
4. Suba a **Qualidade na tela** quando quiser olhar de perto.

![O cartão Exibição](/images/ui/display.webp)

## Ilumine a grade completa e pinte a erosão {#lighting}

Escolha **Material aluvial** na biblioteca. Selecione a superfície e, em **Exibição**, reduza a qualidade na tela para 129. Alterne a iluminação da grade completa para comparar a mesma geometria. Ajuste a oclusão do céu para destacar ravinas. A iluminação preserva as alturas. Superfícies com saliências usam a iluminação da malha.

![Normais da grade completa e oclusão do céu](/images/ui/lightGrid.webp)

1. Siga a conexão da montanha até a erosão hidráulica. Os dois mapas de erosão recebem a mesma altura **original**. Mantenha chuva, evaporação, intensidade e iterações iguais às da erosão.
2. Selecione um mapa de erosão. O fluxo acumula a água que sai de cada célula. O desgaste soma o material removido e os depósitos somam o material devolvido ao solo. O sedimento suspenso é o que sobra na água no fim. Cada máscara é normalizada separadamente. O fluxo usa compressão logarítmica.
3. Ligue a altura erodida à entrada A de Material aluvial, o fluxo a B e os depósitos à máscara opcional. Encostas íngremes expõem rocha. A intensidade controla o escurecimento por umidade e a areia depositada. Experimente desconectar os depósitos.
4. Ligue a mesma altura erodida e o material à Superfície. Exporte uma grade de 4 × 4 para a Unity. Cada bloco recebe a cor base. O importador ainda não aplica os mapas separados de normais e oclusão automaticamente. A luz da cena influencia o resultado.

![Grafo aluvial](/images/ui/alluvial.webp)

![Grade na Unity depois de reabrir a cena](/images/ui/alluvialUnity.webp)

### Escave vales largos

Selecione a erosão hidráulica. Ajuste **Erosão em escala ampla** para 85. A primeira simulação usa um quarto da resolução por eixo e soma apenas a mudança de altura antes da simulação em resolução completa. Zero mantém a etapa única original. Clique em **Sincronizar erosão e mapas** para copiar os ajustes, a resolução e a expressão de intensidade para os ramos que recebem a mesma altura e máscara de chuva. Ramos com etapas salvas ficam de fora. Selecione Superfície novamente para ver o material.

![Controle de escala ampla e sincronização](/images/ui/hydroSync.webp)

## Ajuste a prévia à distância da câmera {#distance}

1. Escolha Serra, ajuste a malha para 513 × 513 e ative **Detalhe por distância**, os dois em **Exibição** na vista.
2. Aproxime a câmera do pico. O contador mostra o número de triângulos e a porcentagem da malha completa. O editor mantém mais triângulos perto de encostas irregulares do que em áreas planas.
3. Reduza a tolerância em pixels para preservar detalhes pequenos. Aumente para simplificar mais. A estimativa usa a distância da câmera e o erro de altura. Os blocos preservam as bordas compartilhadas.

![Malha distante](/images/ui/lodFar.webp)

![Malha de perto](/images/ui/lodNear.webp)

O controle começa desligado e afeta apenas a prévia. Saliências mantêm a malha fixa. A foto rápida captura a vista atual e as fotos de 2K a 8K usam toda a malha selecionada. A exportação usa as configurações de geração do terreno.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Girar a vista está lento | a malha é densa | baixe a **Qualidade na tela**, ou ligue **Detalhe por distância** |
| O terreno está todo cinza | o estilo é **Argila**, ou a vista mostra uma altura sem cor | escolha **Realista** e selecione a **Superfície** |
| A exportação tem outras cores | as cores de exibição valem só na tela | conecte uma cor na **Superfície** |

## Veja também

- [Fotos em até 8K e caminhada](photo.md)
- [Vistas, no tour pela interface](../guide/interface.md#views)
- [Cor](../terrain/colour.md)
