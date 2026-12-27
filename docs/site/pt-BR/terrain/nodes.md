# Como os nodes funcionam

Um terreno é uma corrente de passos pequenos, chamados nodes: um faz montanhas, o seguinte faz a erosão, outro dá a cor. Conecte os nodes e mude qualquer passo quando quiser.

![Terraços e cristas conectados em Mistura](/images/ui/nodes.webp)

## TL;DR

1. Com o ponteiro sobre o grafo, aperte `Tab`. Digite o nome de um node, uma intensidade se quiser, e aperte Enter.
2. Clique em um node para ver o resultado nas vistas e os ajustes em **Propriedades**.
3. Arraste do ponto à direita de um node até um ponto à esquerda de outro para conectar.
4. Clique com o botão direito no último node e escolha **Usar como saída final**. A exportação grava esse node.

## Três tipos de resultado {#kinds}

| Tipo | O que é | Exemplos |
| --- | --- | --- |
| Altura | a forma do chão | **Cristas**, **Erosão por rios**, **Neve** |
| Máscara | onde algo acontece, do preto (não) ao branco (sim) | **Por altitude**, **Neve**, **Água do rio** |
| Cor | a imagem sobre o chão | **Cor de satélite**, **Textura**, **Camada de textura** |

A **Superfície** junta uma altura e uma cor. Normalmente é o último node.

## Inserir e conectar nodes mais rápido {#quick}

1. Ponha o ponteiro sobre o grafo e aperte `Tab`, ou clique em **+**.
2. Digite o nome ou as iniciais. Ponha a intensidade se quiser: `er 70` insere **Erosão por rios** em 70.
3. Aperte **Enter**. O node aparece no ponteiro, já conectado ao selecionado.
4. Se uma entrada está marcada no node, ela ainda precisa de uma fonte. Clique em **Conectar para mim** para ligar as entradas livres ao node mais próximo do tipo certo.

![Inserir node pelo nome](/images/ui/quick-insert.webp)

Cada node tem a própria página, com uma imagem e todos os ajustes: veja [Todos os nodes](../nodes/index.md).

## Escolher o que a exportação grava {#output}

A **saída final** é o node com a bandeira. O node selecionado só muda o que as vistas mostram.

1. Clique com o botão direito no node que você quer exportar.
2. Escolha **Usar como saída final**. A bandeira passa para ele.
3. Para mandar os mapas de outros nodes no mesmo ZIP, ligue **Exportar também** em cada um. Eles vão para a pasta `layers`.

## Comparar erosão na mesma serra {#first}

1. Abra um projeto novo.
2. Na aba **Terreno**, ponha a semente em 42, a altitude máxima em 1600, a rugosidade em 60 e a resolução em 513.
3. Clique em **Cristas** e gire a vista 3D para ver o perfil.
4. Selecione **Térmica**.
5. Suba a erosão de 4 para 20. Os picos íngremes soltam material nas encostas.
6. Clique em **Cristas** de novo. Ela não mudou: cada node guarda o próprio resultado.

## Misturar terraços e cristas {#mix}

1. Com **Térmica** selecionado, clique em **Terraços** na **Biblioteca**.
2. Ponha em 8. A altura é cortada em degraus.
3. Adicione **Misturar**.
4. Conecte **Terraços** em **A** e **Cristas** em **B**. Uma saída pode alimentar vários nodes.
5. Mova o peso de B de 0 a 100. Você vai dos degraus às cristas originais.

| Para fazer isto | Faça assim |
| --- | --- |
| mover um node | arraste |
| duplicar ou desconectar um node | clique com o botão direito nele |
| pôr uma **Térmica** no meio de uma ligação de altura | clique duas vezes na ligação |
| desfazer | aperte `Ctrl+Z` |

## Aplicar uma textura só nos cumes {#branches}

1. Selecione **Cristas** e adicione **Por altitude**.
2. Ponha o limiar em 65. Na vista 2D, os cumes ficam brancos.
3. Adicione **Textura** e carregue um PNG ou JPEG em **Propriedades**.
4. Adicione **Superfície**.
5. Conecte **Cristas** em **A**, **Textura** em **B** e **Por altitude** em **Máscara**. A imagem aparece só nas áreas brancas.
6. Adicione **Negar máscara** depois da máscara para trocar cumes por vales.

Para trazer uma máscara pintada em outro programa, use [Máscara de arquivo](../nodes/mask-file.md).

## Escolher a qualidade {#help}

1. Trabalhe com a **Resolução** em 513 ou 1025. Este é o terreno calculado e exportado.
2. Abra **Exibição** na vista e ajuste a **Qualidade na tela**. Esta é só o que você vê.
3. Suba a qualidade na tela para 513 ou mais para olhar estradas e detalhes pequenos.
4. Suba a **Resolução** quando o terreno estiver pronto.

| Limite | Valor |
| --- | --- |
| Nodes em um grafo | 64 |
| Resolução | até 8193 amostras por lado ([terrenos grandes](large-terrains.md#large-terrains)) |
| Qualidade na tela | de 65 a 4097 amostras por lado, nunca mais que a resolução |
| Exportação de rascunho | 257 amostras por lado |

A primeira imagem é um rascunho rápido e pode mudar um pouco quando o cálculo termina.

## Controlar a intensidade com uma fórmula {#variables}

1. Abra **Variáveis e resolução** em **Propriedades**.
2. Digite `base = roughness / 2`. Use uma linha para cada variável.
3. Em **Fórmula da intensidade**, digite `base + 5`. Com a rugosidade em 60, a intensidade vira 35.
4. Apague a fórmula para voltar a usar o controle.

As fórmulas usam ponto decimal e os sinais `+`, `-`, `*` e `/`. Os nomes `seed`, `relief` e `roughness` são os valores do terreno.

## Calcular um node em uma grade menor {#node-resolution}

1. Selecione um node lento, como uma erosão.
2. Em **Variáveis e resolução**, escolha uma resolução menor para ele, como 129 × 129.
3. Veja o resultado. O node trabalha na grade pequena, e o resultado é ampliado para o tamanho do projeto.
4. Volte à resolução cheia antes de exportar, porque os detalhes pequenos e o alcance da água mudam com a grade.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Um aviso em uma entrada do node | essa entrada ainda precisa de uma fonte | clique em **Conectar para mim** |
| A ligação não prende | os tipos são diferentes, ou ela faria um ciclo | conecte altura com altura, máscara com máscara, cor com cor |
| A exportação traz o terreno errado | a bandeira está em outro node | clique com o botão direito no certo e escolha **Usar como saída final** |

## Veja também

- [Organizar um grafo](../projects/organise.md)
- [Terreno montanhoso](../tutorials/mountains.md)
- [Tour pela interface](../guide/interface.md)
