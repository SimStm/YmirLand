# Cor

Dê cores naturais ao terreno, ponha chãos diferentes nas encostas e nos cumes, e deixe a água e o desgaste misturarem tudo.

## TL;DR

1. Conecte uma altura em **Cor de satélite** e escolha uma das 40 paletas.
2. Adicione outra para a rocha.
3. Junte as duas com **Camada de textura**: base em **A**, rocha em **B**, altura em **C**.
4. Mova **Inclinação mínima** até a rocha ficar só no terreno íngreme.
5. Conecte o resultado em **B** da **Superfície**.

## Colorir um terreno com paletas de satélite {#surface}

1. Adicione **Cor de satélite** e conecte uma altura nela.
2. Escolha uma das 40 paletas, agrupadas por paisagem.
3. Em **Cores seguem**, escolha altitude, inclinação, fluxo da água ou vãos. Uma máscara conectada toma o lugar deles.
4. Suba **Grão** e **Variação natural** para quebrar as faixas.
5. Conecte em **B** da **Superfície**.

![Cor de satélite com as paletas](/images/ui/colour-ramps.webp)

As paletas foram medidas em imagens abertas do Sentinel-2 (EOX, CC BY 4.0).

## Pôr outro chão nas encostas {#layer}

1. Adicione **Camada de textura**.
2. Conecte a cor de base em **A** e a segunda cor em **B**.
3. Conecte a altura em **C**.
4. Mova **Inclinação mínima** até a segunda cor ficar só no terreno íngreme.
5. Mova a altitude mínima e a máxima para limitar a uma parte da montanha.

Para usar a mesma escolha como máscara, adicione [Altitude e inclinação](../nodes/altitude-and-slope.md).

## Deixar as cores gastas {#worn}

1. Adicione **Desgaste da cor** depois das cores. Ele põe sujeira nos vãos, bordas gastas e escorridos.
2. Adicione **Cor levada pela água** depois dele. Ela arrasta as cores morro abaixo pelos riachos.
3. Conecte o último em **B** da **Superfície**.

## Colorir por altitude com a sua paleta {#colors}

1. Adicione **Paleta linear** e conecte uma altura.
2. Escolha um dos quatro modelos.
3. Clique em uma cor para mudar.
4. Inverta a ordem para trocar as cores dos vales e dos cumes.
5. Conecte em **B** da **Superfície**, com a altura em **A**.

![Paleta com amostras editáveis](/images/ui/swatchYL.webp)

Com a intensidade em 50, as cores ficam espaçadas por igual do ponto mais baixo ao mais alto.

## Copiar uma crista para outro lugar {#transplant}

1. Adicione **Transpor relevo**.
2. Conecte em **A** o terreno que recebe a crista, e em **B** a montanha que a fornece.
3. Mova **Origem X** e **Origem Y** até a crista que você quer.
4. Mova **Destino X** e **Destino Y** até onde ela vai ficar.
5. Ajuste o **Raio**.
6. Suba **Suavização da borda** até o contorno sumir na encosta.

As posições e o raio são porcentagens do terreno.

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
