# Mundos que carregam por distância

Divida um terreno grande em cenas que carregam em volta do jogador, com as ruas, os prédios e as árvores que ficam em cima delas.

## TL;DR

1. Importe o terreno e depois as ruas e os prédios.
2. Salve a cena e selecione a grade.
3. Escolha **Tools → YmirLand → Stream Terrain Grid**.
4. Aperte **Play** e mova a câmera. Os blocos carregam conforme você chega perto.

## Quando você precisa disto {#when}

Um terreno que cabe na memória não precisa: sem carregar aos poucos, não há nada para esperar. Divida quando a cena demora demais para abrir, quando falta memória, ou quando os prédios de uma cidade inteira são demais para desenhar.

## Dividir a grade {#split}

1. Termine o terreno antes: alturas, texturas, ruas e prédios.
2. Deixe a raiz da grade sem pai, sem rotação e sem escala.
3. Escolha **Tools → YmirLand → Stream Terrain Grid**. O [Terrain Builder](unity-builder.md) tem o mesmo botão, com opções.
4. Deixe as cenas dos blocos na build quando a Unity montar o seu jogo. A ferramenta põe todas na lista para você.

- Cada bloco vira uma cena. O que está em cima dele vai junto, e uma rua vai com o bloco onde está a maior parte dela.
- Uma malha leve com a foto do mapa mostra cada bloco que não está carregado, até o horizonte.
- A grade inteira fica em `Source.unity`. Para mudar, escolha **Open Streamed Grid to Edit** e divida de novo.

## Ajustar as distâncias {#settings}

Selecione o objeto com o componente **TerrainStreamer**.

| Campo | O que faz |
| --- | --- |
| **Load Distance** | metros em volta do jogador onde os blocos ficam carregados |
| **Margin** | metros a mais antes de um bloco sair, para ele não ir e voltar na borda |
| **Solid Distance** | metros onde o chão tem colisor |
| **At Once** | blocos que carregam ao mesmo tempo: um é mais suave, mais é mais rápido |
| **Budget** | milissegundos de um quadro para mostrar o que está em cima de um bloco novo |
| **Recentre Distance** | a quantos metros da origem o mundo volta para ela. 0 nunca move |

O componente segue a câmera principal e todo objeto com um **PhysicsFocus**. Um servidor sem câmera usa só o segundo.

## Longe da origem {#origin}

Os números perdem precisão longe da origem: depois de uns 10 km, rodas e sombras começam a tremer. Ponha **Recentre Distance** em 5000 e o mundo volta para baixo do jogador quando ele chega tão longe. Um terreno com mais de 60 km já começa com 5000.

- Tudo nas cenas carregadas se move junto. Para mover os seus objetos por conta própria, desligue **Move Everything** e escute `TerrainStreamer.WorldMoved`.
- `Fixed(position)` dá o lugar no mundo como se ele nunca tivesse se movido: use para salvar o jogo e entre computadores.
- Static batching e oclusão pré-calculada não funcionam com um mundo que se move.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| "The road network of Arcade Road Builder … cannot be split" | a rede molda o terreno como um todo | importe as ruas como ruas simples |
| O jogador cai quando o jogo começa | o chão ainda não tinha carregado | espere `Settled` antes de soltar o jogador |
| Os blocos aparecem tarde em alta velocidade | eles carregam um por um | aumente **Load Distance**, ou **At Once** para 2 |
| Falta um bloco no jogo, mas não no Editor | a cena dele não está na build | acrescente as cenas da pasta ao perfil de build |

## Relacionados

- [Terrain Builder na Unity](unity-builder.md)
- [Ruas, prédios e árvores na Unity](unity-city.md)
- [Regiões grandes](../maps/regions.md)
