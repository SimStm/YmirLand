# Um lugar real na Unity, passo a passo

Leve uma cidade real do mapa até um mundo da Unity em que você dirige e que você edita: terreno, ruas, prédios e árvores, do primeiro clique ao **Play**.

## TL;DR

1. [Exporte o lugar do YmirLand](export.md). Você recebe um ZIP.
2. [Importe na Unity](import.md) com o Terrain Builder, dividido em blocos.
3. Opcional, com um asset vendido à parte: [faça as ruas com o Arcade Road Builder](arcade-roads.md).
4. [Edite alguns blocos](edit.md) e leve as mudanças para o jogo.
5. [Acerte as distâncias e aperte Play](play.md).

![Sintra na Unity, com as ruas do pacote do YmirLand](/images/ui/place-air.webp)

## O que você vai fazer {#result}

O exemplo é Sintra, em Portugal: 4 × 4 km em volta do palácio, no centro da vila. Siga uma vez com os mesmos valores e depois use o seu lugar.

| No exemplo | Quanto |
| --- | --- |
| Área | 4 × 4 km, em 16 blocos de 1 km |
| Ruas | 2.980 trechos, 256 km |
| Prédios | 5.553 |
| Árvores | 374 |

O mapa muda todo dia, então os seus números serão um pouco diferentes.

## O que é preciso {#need}

| O quê | Obrigatório | Observação |
| --- | --- | --- |
| [YmirLand](../guide/install.md) | sim | grátis, para Windows, macOS ou Linux |
| Unity 6000.0 ou mais nova | sim | Built-in, URP ou HDRP |
| O pacote do YmirLand para a Unity | sim | grátis. O [passo 2](import.md#install) instala |
| Internet | só para baixar o mapa | a exportação e a Unity funcionam sem ela |
| Prefabs de árvores | não | os que você tiver. Sem eles o mundo fica sem árvores |
| Arcade Road Builder | **não** | outro produto, **vendido à parte** e [em breve](../about/arcade-road-builder.md). Não faz parte do YmirLand |

Tudo neste guia funciona sem o Arcade Road Builder, menos a página com o nome dele. Pule essa página se você não o tem: o pacote faz ruas simples sozinho.

## Escolha o seu caminho {#ways}

| | Sem o asset | Com o Arcade Road Builder |
| --- | --- | --- |
| Páginas para seguir | [1](export.md), [2](import.md), [editar](edit.md), [jogar](play.md) | [1](export.md), [2](import.md), [ruas](arcade-roads.md), [editar](edit.md), [jogar](play.md) |
| Ruas | malhas lisas que seguem o chão | faixas, cruzamentos, calçadas, postes, pontes |
| Editar as ruas | as splines de cada rua | as ferramentas de rua do asset |
| Custo | grátis | vendido à parte |

Na dúvida, comece sem ele. Dá para fazer o mesmo mundo de novo depois, com a mesma exportação.

## Quanto tempo leva {#time}

Medido num computador de mesa, com os valores do exemplo:

| Passo | Tempo |
| --- | --- |
| Baixar o mapa | cerca de 90 s |
| Exportar o ZIP | alguns segundos |
| Terreno | 2 s |
| Pintar o chão (opcional) | 15 s |
| Ruas simples | 6 s |
| Prédios: **Simple** / **Modular** | 3 s / 45 a 110 s |
| Dividir em blocos | 15 a 55 s |
| Arcade Road Builder, em 5 partes (opcional) | 30 s |

O tempo que a janela mostra antes de começar é uma estimativa, e costuma ser maior que este.

## Palavras usadas aqui {#words}

| Palavra | O que é |
| --- | --- |
| **Export** (exportação) | o ZIP que o YmirLand grava para a Unity |
| `terrain.json` | o arquivo da exportação que você abre na Unity |
| `city.json` | ruas, prédios e árvores. A Unity o acha sozinha |
| **Tile** (bloco) | um quadrado do terreno. Num mundo dividido, uma cena |
| **Split world** (mundo dividido) | os blocos de perto carregam com o jogo rodando, e os de longe aparecem como uma malha leve |
| **Editable world** (mundo editável) | a cópia em que você trabalha. **Update Tiles** a leva para o jogo |
| **Terrain Builder** | a janela do pacote: **Tools → YmirLand → Terrain Builder** |
| **Part** (parte) | um grupo de ruas do Arcade Road Builder numa cena só dele |

Os nomes em negrito estão em inglês, como nas imagens e na Unity. Se o seu YmirLand está em português, o [passo 1](export.md#names) traz o nome de cada campo nos dois idiomas.

## Para assistentes de IA e scripts {#automation}

Os mesmos passos têm comandos: veja [Os mesmos passos por comando](automate.md). A página lista os valores, a ordem e como conferir cada resultado.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Você não sabe em que passo está | cada página começa onde a anterior terminou | leia "Está pronto quando" no fim de cada página |
| O lugar é muito maior que o exemplo | lugares maiores pedem outros valores | veja [Para um lugar maior](export.md#larger) |

## Relacionados

- [Regiões grandes](../maps/regions.md)
- [Mundos que carregam por distância](../export/unity-streaming.md)
- [Terrain Builder na Unity](../export/unity-builder.md)
- [Arcade Road Builder, em breve](../about/arcade-road-builder.md)
