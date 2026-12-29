# Seu primeiro mapa real

Transforme um lugar real em terreno: busque um endereço, escolha a área e importe. Não precisa de conta nem de chave.

## TL;DR

1. Clique em **Mapa real** no alto da janela.
2. Digite um lugar no campo de busca, aperte Enter e clique em um resultado.
3. Arraste o retângulo, ou digite o **Lado (m)**, para escolher a área.
4. Ligue **Incluir ruas e prédios** se quiser.
5. Clique em **Importar área** e espere **Área pronta**.
6. Clique em **Novo projeto** para usar a área como nodes.

## Escolha o lugar {#place}

1. Clique em **Mapa real**. O mapa do mundo aparece.
2. Digite um lugar, por exemplo `Parque Ibirapuera`, e aperte Enter. A busca só roda quando você pede.
3. Clique em um resultado. O retângulo vai para lá.
4. Arraste o retângulo para mover e os cantos para mudar o tamanho. **Lado (m)** define um tamanho exato. O painel mostra os lados, a área e quanto dela é terra: veja [Tamanhos no mapa](../maps/sizes.md).

Enquanto as imagens do mapa chegam, uma barra mostra quantas já vieram, e o mapa de antes continua por baixo. A primeira visita a um lugar é a demorada: depois, as imagens vêm do disco. Se alguma não chegar, clique em **Tentar de novo**.

![A área Mapa real](/images/ui/real-map.webp)

## Importe {#import}

1. Na primeira vez, deixe as fontes como estão: o relevo **Terrarium** e a imagem **Sentinel-2** cobrem o mundo. [Fontes](../maps/sources.md) lista as mais nítidas por país.
2. Ligue **Incluir ruas e prédios** para trazer ruas, prédios, água e árvores.
3. Clique em **Importar área**. O painel mostra cada etapa, e você pode cancelar.
4. Veja a imagem: azul marca prédios e água, dourado marca ruas, verde marca árvores e uso do solo. **3D** mostra o relevo.

![Uma área importada com ruas e prédios sobre a foto](/images/ui/map-area.webp)

## Use {#use}

- **Novo projeto** transforma a área em nodes: uma altura, uma foto e uma **Superfície**. Todo node de terreno funciona sobre eles.
- **Textura + DEM + JSON · ZIP** guarda o relevo, a foto, os vetores e os créditos originais.

## Privacidade {#privacy}

O texto da busca vai para o Nominatim, o serviço de endereços do OpenStreetMap. Os serviços de mapa veem qual área você pede: AWS e EOX no relevo e na foto padrão, Overpass ou Overture nas ruas. A AWS também recebe o retângulo que você escolhe, para medir a terra. As respostas, inclusive endereços, ficam em `cache/geography` na [pasta do app](app-folder.md). Limpe em **Preferências → Pasta do app**.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| "… covers … only", ou **não cobre esta área** | a fonte é nacional e a área está fora dela | escolha uma fonte mundial, ou veja [Fontes](../maps/sources.md) |
| Terreno sem ruas | o Overpass e a reserva dele falharam | importe de novo mais tarde, ou [ponha o Overture primeiro](../maps/buildings.md) |
| Faltam prédios | ninguém os mapeou no OpenStreetMap | mude **Prédios** para **OpenStreetMap + Overture** ([como](../maps/buildings.md)) |
| Foto borrada | a foto padrão tem 10 m por pixel | use uma foto nacional onde houver ([fotos aéreas](../maps/europe.md#aerial)) |

## Relacionados

- [Um lugar real como terreno](../tutorials/real-map.md), o vídeo
- [Do mapa para a Unity](../tutorials/map-to-unity.md)
- [Quando um serviço de mapas cai](../maps/fallbacks.md)
