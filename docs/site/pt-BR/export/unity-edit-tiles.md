# Editar um mundo dividido

Abra um mundo que foi dividido em blocos, inteiro ou só alguns blocos, mude o que quiser e leve as mudanças para o jogo.

## TL;DR

1. Abra a cena do mundo e escolha **Tools → YmirLand → Terrain Builder**.
2. Clique no mapa nos blocos que você quer mudar.
3. Em **World**, clique em **Edit Selected Tiles**. Para tudo, clique em **Edit Whole World**.
4. Mude o chão, as ruas e os objetos.
5. Clique em **Update Tiles**.

## Os dois lados do mundo {#sides}

O jogo carrega os **blocos**. Você trabalha no **mundo editável**, que fica guardado ao lado deles e nunca vai para o jogo. **Update Tiles** faz os blocos de novo a partir do mundo editável. **World** sempre diz como os dois estão:

| O que ele diz | O que fazer |
| --- | --- |
| Os blocos estão em dia | nada |
| Há mudanças que não foram salvas | clique em **Update Tiles**: ele salva também |
| Alguns blocos são mais antigos que o mundo editável | clique em **Update Tiles** |
| Outra versão fez estes blocos | clique em **Update Tiles** uma vez, e daí em diante ele sabe |

No mapa, os blocos abertos ficam verdes, e os mais antigos que o mundo editável ficam laranja.

## Editar alguns blocos {#some}

Poucos blocos abrem rápido e gastam pouca memória, por maior que seja o mundo.

1. Clique em um bloco no mapa. `Ctrl` ou `Cmd` acrescenta outro, e `Shift` pega o retângulo até ele.
2. Leia a linha embaixo dos botões: ela diz quantos blocos vão abrir.
3. Clique em **Edit Selected Tiles**.

![Dois blocos abertos para editar](/images/ui/unityWorldPart.webp)

- Use os pincéis de terreno da Unity, mova e acrescente objetos e edite as ruas que estão abertas.
- As ruas do Arcade Road Builder em partes abrem sozinhas. Uma parte molda todo o chão embaixo dela, por isso os outros blocos embaixo dela abrem também.
- Onde uma rua continua numa parte fechada, deixe o último ponto dela no lugar. O resto da rua pode mudar, e os dois lados continuam se encontrando.
- A borda de um bloco fechado acompanha a do bloco aberto ao lado, então não aparece fresta.
- **Heights**, **Seams**, **Textures** e **Import** trabalham no chão inteiro. Abra o mundo inteiro para usar.

## Editar o mundo inteiro {#whole}

Clique em **Edit Whole World**. Todas as ferramentas do Terrain Builder funcionam, como antes de dividir.

Alguns mundos só abrem assim, e a janela diz por quê:

| Por quê | O que fazer |
| --- | --- |
| As ruas são uma rede única do Arcade Road Builder | para editar por blocos, importe as ruas de novo com [In Parts](unity-streaming.md#large) |
| Alguns objetos apontam para objetos de outros blocos | tire essas ligações, por exemplo procurando o objeto quando o jogo começa |
| Os dados do terreno não estão em arquivos próprios | salve como assets do projeto |

## Atualizar ou fechar {#update}

- **Update Tiles** refaz só os blocos que uma mudança alcançou. Quando nenhum está velho, refaz todos.
- **Close Without Updating** guarda o mundo editável. As mudanças salvas esperam lá, e os blocos que elas alcançam ficam laranja até você atualizar.
- Dá para cancelar uma atualização. As suas mudanças ficam no mundo editável, e os blocos continuam laranja. Eles podem ficar sem as ruas até o próximo **Update Tiles**.
- O chão do jogo muda assim que você salva, porque os dois lados usam os mesmos dados de terreno. Ruas e objetos só mudam com **Update Tiles**.

## Os seus objetos {#objects}

Tudo o que está dentro do terreno na **Hierarchy** é repartido entre os blocos: casas, pedras, cercas, luzes, os seus prefabs.

- Uma pasta, que é um objeto vazio que só guarda outros, é repartida objeto por objeto. Uma pasta dentro de outra também, quando os objetos dela se espalham por mais de 64 m. Uma menor conta como uma coisa feita de peças, como uma carroça com as rodas, e fica inteira.
- Um objeto com um componente, ou um prefab, fica inteiro, com todos os filhos. Ele vai com o bloco que está embaixo do meio dele.
- Um objeto que estava desligado continua desligado.

**World** e **Tiles** listam os objetos que estão em cima do terreno sem fazer parte dele. Marque os que você quer e clique em **Bring In**. Os outros ficam carregados o tempo todo, também quando o chão embaixo deles não está. Um objeto que você traz sai da cena do jogo e entra no mundo, então salve as duas cenas.

![Objetos fora do terreno, com Bring In](/images/ui/unityWorldOutside.webp)

Câmeras, o sol, jogadores e objetos que se movem pela física não entram na lista: eles são da cena do jogo. A janela também diz o nome de cada objeto maior que um bloco, porque ele vai e volta com um bloco só. Divida em menores quando isso aparecer.

## Os arquivos {#files}

Eles ficam na pasta `<nome> Streamed`, ao lado da cena. Guarde todos no controle de versão.

| Arquivo | O que é |
| --- | --- |
| `Tile_x_y.unity` | um bloco do jogo. Cada atualização faz de novo: não edite |
| `Edit_x_y.unity`, `Edit.unity` | o mundo editável, uma cena por bloco |
| `Source.unity` | os blocos que estão abertos agora. Mundos que só abrem inteiros ficam nela |
| `World.asset` | do que os blocos foram feitos, para saber quais estão velhos |

## Mundos divididos pela 1.2.1 ou anterior {#older}

Eles abrem e atualizam como estão. Na primeira vez que você usa **Edit Selected Tiles**, o mundo ganha uma cena por bloco. A cena antiga fica como `Source before tiles.unity`: apague quando tiver visto que está tudo no lugar.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Edit Selected Tiles** está apagado | nenhum bloco está selecionado, ou o mundo só abre inteiro | selecione um bloco, ou leia a linha embaixo dos botões |
| Abrem mais blocos do que você selecionou | as ruas de lá alcançam esses blocos | nada: eles têm que abrir juntos |
| O `World.asset` foi apagado | ele só diz do que os blocos foram feitos | clique em **Update Tiles**: o arquivo é feito de novo, e todos os blocos também |
| "The scene to edit this world is missing" | os arquivos do mundo editável foram apagados | traga de volta do controle de versão, ou importe e divida de novo |
| Uma mudança não aparece no jogo | os blocos estão velhos | clique em **Update Tiles** |
| Uma mudança na cena de um bloco sumiu | a atualização fez a cena de novo | faça a mudança no mundo editável |

## Relacionados

- [Um lugar real na Unity, passo a passo](../real-place/index.md)
- [Mundos que carregam por distância](unity-streaming.md)
- [Terrain Builder na Unity](unity-builder.md)
- [Arcade Road Builder](../about/arcade-road-builder.md)
