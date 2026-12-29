# Esconder o encontro entre malhas na Unity

Uma pedra no chão mostra uma linha dura onde encosta. O pacote do YmirLand para a Unity esconde essa linha de dois jeitos: um mistura a imagem de quaisquer malhas que se tocam, o outro deixa o chão subir um pouco pela malha que está sobre um terreno.

![Pedras em um terreno, antes e depois](/images/ui/blendUnity.webp)

## TL;DR

1. Instale o pacote: **Window → Package Manager → + → Install package from disk**. Escolha `unity/Package/package.json` de uma exportação, ou o `package.json` do ZIP `YmirLand-Unity` na [página de releases](https://github.com/SimStm/YmirLand/releases).
2. Adicione o componente **Ymir Seam** às suas pedras.
3. Ajuste **Width**: até onde a mistura pode chegar, em metros.
4. Para muitas malhas sobre um terreno, use **Blend with the Ground** no shader **Ymir/Surface**.

Precisa da Unity 6 (6000.0) ou mais nova, com URP, HDRP ou o pipeline Built-in.

## Escolher um jeito {#choose}

| | Ymir Seam | Blend with the Ground |
| --- | --- | --- |
| **O que se encontra** | malha com malha, ou com um terreno | malha com terreno |
| **Material** | qualquer um sólido | **Ymir/Surface**, ou o seu grafo com o node **Ymir Ground Contact** |
| **Como** | espelha a imagem pronta dos dois lados da linha | a malha assume a cor, as saliências e o brilho do chão |
| **Custo** | da tela inteira, veja [Custo](#cost) | só nos pixels dessas malhas |
| **Bom para** | montes de pedras, poucos objetos grandes | muitas pedras, muros e postes no chão, computadores mais lentos |

Os dois podem estar na mesma cena.

## Misturar quaisquer malhas {#seam}

1. Selecione a pedra.
2. Clique em **Add Component** e escolha **YmirLand → Ymir Seam**. Ele vale também para as malhas dos filhos.
3. Ajuste **Width**. Comece com 0,25.

- Basta uma das duas malhas que se tocam. O chão sem o componente acompanha a pedra.
- Com o componente nas duas, vale a menor **Width**.
- Um objeto pequeno limita a largura sozinho, para um poste fino não ficar lavado.
- Em HDRP, mantenha **Custom Pass** ligado nos frame settings da câmera.
- Sem nenhum **Ymir Seam** na cena, o efeito não roda.

Por script:

| Membro | O que faz |
| --- | --- |
| `YmirSeam.Show` | desliga e liga o efeito em todas as câmeras, para um menu de qualidade |
| `YmirSeam.Uneven` | quanto a borda da mistura é irregular, de 0 a 1 |
| `YmirSeam.Floor` | contatos abaixo desta altura do mundo ficam como estão; use o nível da água |
| `Refresh()` | chame depois de somar malhas ou materiais abaixo do objeto |

## Deixar o chão subir pela malha {#ground}

1. Crie um objeto vazio e adicione **YmirLand → Ymir Ground**. Um só serve para todos os terrenos.
2. Dê às suas malhas um material com o shader **Ymir/Surface**.
3. Ligue **Blend with the Ground** no material.
4. Ajuste **How Far It Climbs in Meters** e **Unevenness**.

O **Ymir Ground** guarda um mapa pequeno em volta da câmera: que camadas do terreno estão em cada lugar e em que altura. Ele o desenha de novo quando a câmera anda o bastante ou quando um terreno muda. As texturas são as do próprio terreno, então o chão na malha é nítido como ele.

| Ajuste | O que faz |
| --- | --- |
| **Side** | lado do mapa, em metros; além dele nada se mistura |
| **Texels** | pixels por lado do mapa; **Normal** usa 20 MB de memória de vídeo, **High** quatro vezes mais |
| **Follow** | o que o mapa segue; vazio é a câmera principal |

Depois de mudar por script as camadas ou o material de um terreno, chame `Refresh()` nele.

### No Shader Graph {#graph}

1. Adicione o node **Ymir Ground Contact**, de **YmirLand**.
2. Ligue a sua cor, normal, lisura, metálico e oclusão.
3. Nos ajustes do grafo, ponha **Fragment Normal Space** em **World**. O node recebe e devolve normais do mundo.
4. Ligue as saídas ao fragment.

## Custo {#cost}

COST

## Limites {#limits}

- O **Ymir Seam** precisa de uma câmera com perspectiva. Não roda em VR nem com câmera ortográfica.
- Ele deixa de fora materiais transparentes e os que recortam buracos, como folhas e grades.
- Ele trabalha na imagem pronta: luz e sombra na linha são misturadas com o resto.
- **Blend with the Ground** só conhece terrenos, não malhas que servem de chão. Ela conhece oito camadas ao mesmo tempo, as dos terrenos mais próximos; o resto aparece só com a cor média.
- No OpenGL e no WebGPU, **Blend with the Ground** mostra só a cor média do chão: eles têm poucos lugares para texturas.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| A linha continua lá | nenhum dos dois objetos tem **Ymir Seam**, ou as malhas não se tocam de verdade | adicione, ou afunde um pouco a pedra no chão |
| A pedra na água fica borrada na linha d'água | a mistura com o fundo submerso aparece através da água | ponha em `YmirSeam.Floor` o nível da água |
| **Blend with the Ground** não muda nada | não há **Ymir Ground** na cena, ou a malha não está sobre um terreno | adicione um; para uma malha como chão, use **Ymir Seam** |
| O chão na malha é uma cor lisa | a camada não está entre as oito mais próximas, ou o jogo roda em OpenGL ou WebGPU | use menos camadas por perto, ou DirectX, Vulkan ou Metal |

## Relacionados

- [Superfícies sem repetição visível](unity-surfaces.md)
- [Terreno na Unity](unity-terrain.md)
- [Limitações](../limitations.md)
