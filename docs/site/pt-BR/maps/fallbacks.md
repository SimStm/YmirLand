# Quando um serviço de mapas cai

Serviços de mapa param de vez em quando. O YmirLand consulta outra fonte sozinho e diz qual respondeu.

## TL;DR

1. Em **Mapa real**, abra **Fontes e qualidade**.
2. Embaixo de cada fonte, escolha a próxima em **Se falhar, usar**.
3. Clique em **Importar área** como sempre.
4. Leia o aviso em **Área pronta** quando uma reserva for usada.

## Continuar importando quando um serviço de mapas cai {#fallbacks}

Relevo, imagem e ruas têm cada um uma fonte principal e reservas. Uma reserva só é consultada quando a fonte anterior falha.

1. Em **Mapa real**, em **Fontes e qualidade**, escolha **Relevo** e **Imagem**. **Se falhar, usar**, logo abaixo de cada um, é a reserva. O padrão não pede chave: **Terrarium** e depois **Copernicus GLO-30**; **Sentinel-2 · EOX** e depois **Sentinel-2 · AWS**.
2. **E depois** acrescenta mais uma. **Nenhuma** desliga as reservas: se a fonte principal falhar, a importação para e diz o motivo. A escolha fica guardada neste computador.
3. **Importar área**. Quando uma reserva foi usada, **Área pronta** diz qual fonte falhou e qual respondeu. Passe o mouse sobre o aviso para ler o motivo.

Só aparecem como reserva as fontes que podem cobrir a região. Se a reserva não alcança o detalhe de imagem que você pediu, a imagem mantém o tamanho e tem menos detalhe.

**Sentinel-2 · AWS** também pode ser a imagem principal. Ela lê cenas recentes do Sentinel-2 (de 2021 em diante) no lugar do mosaico de 2016: cerca de 10 m por pixel, com preferência para céu limpo e sol alto. Uma cena ainda pode ter uma nuvem pequena, e a região pode ter no máximo 1,5 grau de largura. O Copernicus como reserva é um modelo de superfície: copas e prédios fazem parte das alturas.

Pela linha de comando: `ymirland-cli extract-area ... --elevation terrarium --elevation-fallbacks="copernicus" --imagery eox --imagery-fallbacks=""`. Uma lista vazia significa sem reserva. O `metadata.json` traz as fontes usadas em `sources` e o que falhou em `elevation_failures` e `imagery_failures`.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A importação parou com um erro | as reservas estão em **Nenhuma** | escolha uma fonte em **Se falhar, usar** |
| A imagem tem menos detalhe do que antes | uma reserva respondeu | leia o aviso em **Área pronta** e importe de novo mais tarde |

## Veja também

- [Fontes de mapa](sources.md)
- [Prédios e ruas](buildings.md)
