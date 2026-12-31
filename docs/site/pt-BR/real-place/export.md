# Passo 1: exportar o lugar do YmirLand

Escolha um lugar real no mapa, baixe o relevo, as ruas, os prédios e as árvores, e salve um ZIP para a Unity.

## TL;DR

1. Abra **Real map** e procure o lugar.
2. Acerte **Side (m)** e escolha **Large region**.
3. Acerte **One sample every (m)**, e **Over the relief** em **Streets, buildings, water and land use**.
4. Clique em **Import region** e espere.
5. Em **Saved regions**, escolha os blocos e clique em **Unity**.
6. Extraia o ZIP numa pasta que não vai mudar de lugar.

## Ache o lugar {#find}

1. Abra o YmirLand e clique em **Real map** (Mapa real), no alto.
2. Em **Place** (Lugar), digite `Palácio Nacional de Sintra` e aperte `Enter`.
3. Clique no resultado. O mapa vai até lá.
4. Em **Side (m)** (Lado), digite `4000`. Aparece um quadrado de 4 × 4 km.
5. Para mover o quadrado, arraste-o. Para mudar o tamanho, arraste um canto.

Procure um prédio ou uma praça no meio do lugar, e não só o nome da cidade. `Sintra, Portugal` vai para uma base aérea a alguns quilômetros dali.

## Escolha o que baixar {#choose}

1. À direita, clique em **Large region** (Região grande).
2. Acerte os campos da tabela.
3. Leia o plano abaixo deles: download, disco e tempo.

| Campo | Valor | O que faz |
| --- | --- | --- |
| **Elevation** (Relevo) | **Terrarium · AWS** | de onde vem o relevo. Cobre o mundo todo |
| **Imagery** (Imagem) | **Sentinel-2 · EOX** | de onde vem a imagem do chão |
| **One sample every (m)** (Um ponto a cada) | `8` | a distância entre duas alturas. Menor é mais fino e baixa mais |
| **Over the relief** (Sobre o relevo) | **Streets, buildings, water and land use** | o que vem com o relevo. As árvores só vêm com esta opção |
| **Narrowest road (m)** (Largura mínima da rua) | `0` | deixa de fora as ruas mais estreitas. `0` mantém todas |

![A área e as escolhas do exemplo, em Real map](/images/ui/place-choose.webp)

**Large region** também serve para uma área pequena. Use-a aqui porque ela grava os blocos da Unity direto das alturas medidas.

## Baixe {#download}

1. Clique em **Import region** (Importar região).
2. Espere até todas as linhas terem a marca de pronto.

Se uma linha falhar, clique em **Continue** (Continuar). Só o que falta é pedido de novo.

## Salve o ZIP {#save}

A região agora está em **Saved regions** (Regiões guardadas), e fica ali para a próxima vez.

1. Em **Unity tiles** (Blocos Unity), escolha **4 × 4**.
2. Em **Tile samples** (Amostras por bloco), escolha **257 × 257**.
3. Clique em **Unity**.
4. Leia o caminho abaixo do botão. O ZIP fica em `regions/<name>/exports`, na [pasta do app](../guide/app-folder.md).
5. Extraia o ZIP inteiro numa pasta que não vai mudar de lugar, como `C:/Maps/Sintra`.

![A região guardada, com os blocos escolhidos e o caminho do ZIP](/images/ui/place-saved.webp)

## O que há no ZIP {#files}

| Arquivo | O que é |
| --- | --- |
| `unity/terrain.json` | o arquivo que você abre na Unity |
| `unity/tiles/` | alturas e imagem de cada bloco |
| `unity/city.json` | ruas, prédios e árvores |
| `unity/Package/` | o pacote para a Unity, para instalar sem internet |

Não tire arquivos da pasta: a Unity acha os outros ao lado do `terrain.json`.

## Para um lugar maior {#larger}

| Lado do lugar | **One sample every (m)** | **Unity tiles** | **Tile samples** |
| --- | --- | --- | --- |
| até 4 km | 4 a 8 | 4 × 4 | 257 × 257 |
| 10 km | 5 a 10 | 8 × 8 | 257 × 257 |
| 20 km | 5 a 10 | 16 × 16 | 257 × 257 |
| uma ilha, 50 km ou mais | 20 | 16 × 16 | 257 × 257 ou 513 × 513 |

- Blocos de 1 a 2 km são um bom tamanho para dirigir.
- **Streets, buildings, water and land use** vai até cerca de 0,8° × 0,8°. Para mais, escolha só ruas: veja [Regiões grandes](../maps/regions.md#roads).
- Faça antes o exemplo de 4 km. Em minutos ele mostra se o seu computador tem folga para mais.

## Os nomes em inglês e em português {#names}

As imagens e este guia usam o app em inglês. O botão **EN** ou **PT**, no alto à direita, troca o idioma.

| Inglês | Português |
| --- | --- |
| **Real map** | **Mapa real** |
| **Place** | **Lugar** |
| **Side (m)** | **Lado (m)** |
| **Large region** | **Região grande** |
| **Elevation** | **Relevo** |
| **Imagery** | **Imagem** |
| **One sample every (m)** | **Um ponto a cada (m)** |
| **Over the relief** | **Sobre o relevo** |
| **Streets, buildings, water and land use** | **Ruas, prédios, água e uso do solo** |
| **Narrowest road (m)** | **Largura mínima da rua (m)** |
| **Import region** | **Importar região** |
| **Saved regions** | **Regiões guardadas** |
| **Unity tiles** | **Blocos Unity** |
| **Tile samples** | **Amostras por bloco** |

## Está pronto quando {#ready}

- a pasta que você extraiu tem `unity/terrain.json` e `unity/city.json`.

A seguir: [Passo 2: importar o lugar na Unity](import.md).

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O mapa vai para outro lugar | há vários lugares com o mesmo nome | digite um prédio ou uma praça do lugar |
| **Incomplete** (Incompleta), ou uma linha que falhou | um servidor do mapa não respondeu | clique em **Continue** um pouco depois |
| "Many road requests" (muitas consultas de ruas) | a área é grande | escolha uma área menor, ou **Go on** (Continuar) |
| 0 prédios ou 0 árvores | **Over the relief** trouxe só ruas, ou ninguém os pôs no mapa ali | escolha **Streets, buildings, water and land use** e importe de novo |
| Não há `city.json` no ZIP | **Over the relief** estava em **Nothing** (Nada) | importe a região de novo, com ruas |

## Relacionados

- [Um lugar real na Unity, passo a passo](index.md)
- [Regiões grandes](../maps/regions.md)
- [Fontes do mapa](../maps/sources.md)
