# Superfícies sem repetição visível na Unity

Uma textura que se repete mostra um padrão em paredes, praças e chão aberto. O shader **Ymir/Surface** esconde isso e dá profundidade real a pedras e juntas. Ele faz parte do pacote do YmirLand para a Unity e funciona em qualquer malha, não só em terreno.

![Pedras e lajes desenhadas com o Ymir/Surface](/images/ui/surfaceUnity.webp)

## TL;DR

1. Instale o pacote: **Window → Package Manager → + → Install package from disk**. Escolha `unity/Package/package.json` de uma exportação, ou o `package.json` do ZIP `YmirLand-Unity` na [página de releases](https://github.com/SimStm/YmirLand/releases).
2. Crie um material e escolha o shader **Ymir/Surface**.
3. Tijolos e lajes: **Pieces**. Grama, terra, cascalho e asfalto: **Cells**. Pedras grandes vistas de perto: **Blend**.
4. Com um mapa de altura, ligue **Show Relief**.
5. Para os seus próprios shaders, use os cinco nodes **Ymir** no Shader Graph.

Precisa da Unity 6 (6000.0) ou mais nova, com URP, HDRP ou o pipeline Built-in.

## Usar o shader {#shader}

1. Crie um material e escolha o shader **Ymir/Surface**.
2. Defina **Texture** e **Normal**.
3. Defina **Height**, se tiver: branco é alto, preto é baixo.
4. Escolha um **Method** em **Hide the Repeat**.
5. Ligue **Show Relief** e ajuste **Depth in Meters**.

| Método | Bom para | O que faz |
| --- | --- | --- |
| **None** | texturas que precisam ficar alinhadas | nada |
| **Cells** | grama, terra, cascalho, asfalto | cada mancha é uma cópia girada, espelhada e deslocada; uma leitura de cada mapa |
| **Blend** | pedras grandes vistas de perto | o mesmo, com emendas suaves |
| **Pieces** | tijolos, blocos, lajes | cada peça vem de outro lugar da textura; as juntas continuam alinhadas |

- Com **Blend** e **Seam Follows Height**, as emendas contornam as pedras em vez de cortá-las. Precisa de um mapa de altura.
- Para **Pieces**, diga ao shader como a textura está montada: peças na horizontal, peças na vertical, quanto cada fileira é deslocada e o deslocamento da primeira fileira, tudo em peças.
- Ligue **Use a Mask** para uma textura com metálico no vermelho, oclusão no verde e lisura no alfa. As máscaras do HDRP servem.

## Usar no Shader Graph {#graph}

Adicione estes nodes de **YmirLand** no menu de nodes. Eles funcionam em todo pipeline que o Shader Graph atende.

| Node | Uso |
| --- | --- |
| **Ymir Break Tiling Blend** | a superfície inteira em um node: cor, normal, máscara e relevo |
| **Ymir Break Tiling** | dá novas coordenadas de textura; uma leitura por mapa |
| **Ymir Break Tiling Pieces** | o mesmo para tijolos e lajes |
| **Ymir Fast Parallax** | desloca as coordenadas de textura por um mapa de altura |
| **Ymir Turn Normal** | gira a normal de volta depois do **Ymir Break Tiling** |

1. Ligue primeiro o node de repetição, depois o de relevo, depois as suas texturas.
2. Ponha **Mip Sampling Mode** dos nodes de textura em **Gradient**.
3. Ligue **DDX** e **DDY** a partir do node de repetição. Sem eles, as emendas aparecem como linhas finas.

## Relevo no terreno {#terrain}

As pedras e a rocha de um terreno importado também podem ter profundidade.

1. Ponha [texturas de solo](unity-terrain.md#ground) no terreno.
2. Selecione o `Ground.mat`, na pasta do terreno.
3. Ligue **Show Relief**.
4. Chegue perto do chão para ver.

| Ajuste | O que faz |
| --- | --- |
| **Depth in Meters** | profundidade de cada camada, na ordem das camadas do terreno; 0 deixa a camada lisa |
| **Gone at This Distance** | o relevo some aos poucos até esta distância, em metros |
| **Texels per Step** | menor é mais fino e mais lento |
| **Most Steps** | limite para olhares rasantes |

A altura vem do azul da máscara de cada camada. O relevo começa desligado: sem ele, o terreno tem a mesma aparência e o mesmo custo de antes.

## Custo {#cost}

Um chão que enche uma imagem 4K, visto da altura de um motorista, em uma RTX 3060 Ti com URP na Unity 6000.6. O quadro inteiro, em milissegundos da placa de vídeo:

| Método | Sem relevo | Com relevo |
| --- | --- | --- |
| URP/Lit | 0,83 | - |
| None | 0,88 | 1,37 |
| Pieces | 0,88 | 1,38 |
| Cells | 1,04 | 1,51 |
| Blend | 1,30 | 2,31 |

O terreno, na mesma imagem e placa, com sete camadas:

| Vista | Sem relevo | Com relevo |
| --- | --- | --- |
| terra debaixo dos pés | 3,8 | 5,5 |
| campo e paredão | 5,1 | 6,5 |
| grama e pedras soltas | 6,6 | 10,1 |
| de 45 m de altura, sem relevo à vista | 5,1 | 6,0 |

O relevo no terreno custa cerca de 0,9 ms mesmo onde está longe demais para aparecer. Ligue só quando o jogador chega perto do chão.

O relevo some sozinho onde é menor que um pixel. **Smallest Relief in Pixels** traz esse ponto para mais perto.

## Limites {#limits}

- O relevo não muda o contorno da malha e não projeta sombra.
- **Cells** mostra um grão fino nas emendas quando visto de muito perto sem antialiasing temporal. Use **Blend** nesse caso.
- Lightmaps funcionam nos três pipelines. Em URP e HDRP, a luz que rebate na superfície é calculada com a textura comum, sem esconder a repetição.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Ymir/Surface** não está na lista de shaders | o pacote não está instalado, ou veio dentro de uma exportação do YmirLand 1.0.0, que deixou os shaders de fora | instale o pacote de uma exportação mais nova ou da página de releases |
| Linhas finas nas emendas do seu Shader Graph | os nodes de textura escolhem o nível de mip errado | ponha **Mip Sampling Mode** em **Gradient** e ligue **DDX** e **DDY** |
| Sem relevo | **Show Relief** está desligado, falta o mapa de altura ou o relevo é menor que um pixel | ligue, defina **Height** ou reduza **Smallest Relief in Pixels** |
| Tijolos cortados no meio | **Pieces** não combina com a montagem da textura | ajuste as peças na horizontal, na vertical e o deslocamento das fileiras |

## Relacionados

- [Terreno na Unity](unity-terrain.md)
- [Esconder o encontro entre malhas na Unity](unity-blending.md)
- [Ruas, prédios e árvores na Unity](unity-city.md)
- [Limitações](../limitations.md)
