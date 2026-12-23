# Cor

Dê cores naturais ao terreno, ponha chãos diferentes nas encostas e nos cumes, e deixe a água e o desgaste misturarem tudo.

## TL;DR

1. Conecte uma altura em **Cor de satélite** e escolha uma das 40 paletas.
2. Adicione outra para a rocha.
3. Junte as duas com **Camada de textura**: base em **A**, rocha em **B**, altura em **C**.
4. Mova **Inclinação mínima** até a rocha ficar só no terreno íngreme.
5. Conecte o resultado em **B** da **Superfície**.

## Colorir um terreno com paletas de satélite {#surface}

![Cor de satélite com as paletas](/images/ui/colour-ramps.webp)

1. Ligue uma altura em **Cor de satélite** e escolha uma das 40 paletas, agrupadas por paisagem. As cores seguem
   altitude, inclinação, fluxo da água ou vãos; conecte uma máscara para que sigam ela. **Grão** e **Variação natural**
   quebram as faixas. As paletas foram medidas em imagens abertas do Sentinel-2 (EOX, CC BY 4.0).
2. **Camada de textura** põe a cor B sobre a cor A. Ligue o relevo em C para escolher onde, por altitude e inclinação. Os
   modos de mistura funcionam como num editor de imagens.
3. **Desgaste da cor** acrescenta sujeira nos vãos, bordas gastas e escorridos. **Cor levada pela água** arrasta as cores
   morro abaixo pelos riachos.
4. **Altitude e inclinação** faz o mesmo tipo de escolha como máscara, com a direção da encosta.

## Transferir uma crista e pintar altitudes {#colors}

![Paleta com amostras editáveis](/images/ui/swatchYL.webp)

1. Em **Transpor relevo**, conecte o terreno de destino em A e a montanha de origem em B. Origem X e Y selecionam o centro da área em B. Destino X e Y posicionam o recorte em A. As posições e o raio são percentuais da grade.
2. A transferência subtrai um plano calculado na borda da origem. Aumente a suavização para integrar a crista à encosta. A máscara controla a influência no destino.
3. Adicione **Paleta linear**. Escolha uma das quatro paletas, clique nas cores para alterá-las e use Inverter ordem para trocar vales e cumes. Com intensidade 50, as cores são espaçadas igualmente por altitude e interpoladas em luz linear. Conecte a saída em B de Superfície e a altura em A.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A exportação sai sem cor | a saída final é uma altura | conecte a cor na **Superfície** e use-a como saída final |
| A cor muda em faixas retas | a paleta segue só a altitude | suba **Grão** e **Variação natural** |
| A segunda cor cobre tudo | a **Camada de textura** está sem altura em **C** e sem máscara | conecte uma das duas |

## Veja também

- [Terreno montanhoso](../tutorials/mountains.md)
- [Exibição e luz](../view/display.md)
- [Mapas reais: fontes](../maps/sources.md), para fotos aéreas
