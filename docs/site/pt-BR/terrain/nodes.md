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

1. Com o ponteiro sobre o grafo, aperte **Tab** ou clique em **+**. Digite o nome ou as iniciais e, se quiser, a
   intensidade: `er 70` insere **Erosão por rios** em 70. **Enter** insere no ponteiro, já ligado ao node selecionado.

![Inserir node pelo nome](/images/ui/quick-insert.webp)

2. Uma entrada que ainda precisa de fonte aparece marcada no node. **Conectar para mim** liga as entradas livres ao node
   mais próximo do tipo certo.
3. A **saída final** é o node com a bandeira; é ela que a exportação grava. O node selecionado só comanda as vistas.
   Clique com o botão direito num node e escolha **Usar como saída final** para mudar a bandeira.
4. **Exportar também** põe os mapas de outros nodes no ZIP, na pasta `layers`.

## Comparar erosão na mesma serra {#first}

1. Abra um projeto novo. Use a semente 42, altitude máxima 1600, rugosidade 60 e resolução 513.
2. Clique em **Cristas** e gire a câmera para ver o perfil. Selecione **Térmica** e aumente a erosão de 4 para 20. Os cumes íngremes cedem material para as encostas.
3. Alterne entre os dois nodes. A primeira saída preserva o original. Volte a Térmica e restaure 4.

## Misturar terraços e cristas {#mix}

1. Com **Térmica** selecionado, procure **Terraços** na Biblioteca e clique para inserir. Use 8 para dividir a altitude em dez intervalos.
2. Adicione **Misturar**. Arraste da saída de Terraços até **A** e de Cristas até **B**. Também dá para escolher as fontes nas listas de Propriedades.
3. Experimente o peso de B em 0, 50 e 100. Você verá os degraus, a média e as cristas originais. Uma saída pode alimentar várias entradas. O editor recusa ciclos e tipos incompatíveis.
4. Arraste os blocos para organizar. Clique com o botão direito para duplicar ou desconectar. Dois cliques em uma ligação de altura inserem um filtro térmico. Ctrl+Z desfaz a edição.

## Aplicar uma textura só nos cumes {#branches}

1. Selecione Cristas, adicione **Por altitude** e ajuste o limiar em 65. Veja em 2D onde a máscara fica branca.
2. Insira **Textura** e importe um PNG ou JPEG em Propriedades. Para trazer sua própria máscara use **Máscara de arquivo**.
3. Adicione **Superfície**. Ligue Cristas em A, Textura em B e Por altitude em Máscara. Com intensidade máxima, a imagem aparece nas áreas brancas. **Negar máscara** troca cumes por vales.
4. Para trabalhar com dados reais, importe uma região no mapa e envie ao grafo. Isso substitui o grafo atual por relevo, imagem e superfície. Salve antes para manter as duas versões. Guarde o ZIP geográfico com os créditos e vetores.

## Escolher qualidade e exportar {#help}

- **Resolução** define o terreno calculado. **Qualidade na tela**, em **Exibição** na vista, controla a malha exibida, de 65 a 4097 amostras por lado, limitada pela resolução. Comece com 129 e aumente para 513 ao inspecionar uma estrada. Experimente luz, sombras e malha de arame.
- O limite é de 64 nodes e 8193 amostras por lado ([terrenos grandes](large-terrains.md#large-terrains)). A prévia inicial simplificada pode mudar ao terminar o cálculo.
- Ctrl+S salva o projeto. Confira se a bandeira está na saída que você quer e use Ctrl+E para exportar um ZIP. Uma saída de altura inclui relevo e materiais. Uma máscara ou textura exporta o raster correspondente. O perfil de rascunho calcula em 257. O recorte regional de altura mantém a densidade original.

## Reutilizar uma fórmula {#variables}

Em **Variáveis e resolução**, digite base = roughness / 2. Em **Fórmula da intensidade**, use base + 5. Com rugosidade 60, o resultado é 35. Apague a fórmula para recuperar o slider. Use uma definição por linha, ponto decimal e operadores +, -, * e /. Os nomes seed, relief e roughness são reservados.

Escolha 129 × 129 no node de erosão e 513 × 513 no terreno. O filtro recebe uma grade reduzida e a saída volta à grade do projeto por interpolação bilinear. Reavalie na resolução final porque a escala dos detalhes e do transporte muda.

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
