# Areia, rios sinuosos e plantas

Três simulações que mudam o terreno e dizem onde a areia, a água e as plantas foram parar.

## TL;DR

1. Adicione **Dunas ao vento**, **Rio sinuoso** ou **Vegetação em cadeia** depois do relevo.
2. Antes, defina a **Largura** do terreno: os tamanhos são em metros.
3. Mova a intensidade principal até gostar da forma.
4. Clique em um mapa em **Mapas desta simulação** e use como máscara de uma **Camada de textura**.

## Dunas, rios sinuosos e plantas {#dunes-rivers-plants}

Três simulações mudam o terreno e deixam mapas para colorir. Adicione cada mapa como máscara em **Mapas desta simulação**. Tamanhos e inclinações são medidos em metros, então a largura do terreno importa.

**Dunas ao vento** carrega areia a partir do lado de onde o vento sopra.

1. Ajuste **Vento vem de** pela bússola: 270 é vento de oeste. O lado comprido de cada duna fica virado para ele.
2. **Quantidade de areia** vai de dunas isoladas sobre a rocha até um mar de areia. **Tamanho das dunas** é a distância entre as cristas.
3. **Vento que muda** faz ele soprar de dois lados, um de cada vez, e quebra as cristas longas em outras menores e cruzadas.
4. Atrás de um morro o ar fica calmo e a areia se acumula ali. **Ar calmo** é essa zona; **Areia** e **Cristas das dunas** são os outros mapas.

**Rio sinuoso** encontra o rio mais longo do terreno e deixa ele se mover. As curvas crescem, descem o rio e são cortadas.

1. **Tempo de movimento** é há quanto tempo o rio se move. **Largura do rio** também define o tamanho das curvas.
2. **Encostas firmes** segura o rio dentro do vale. Uma máscara no node diz onde as margens podem ceder.
3. Mapas: **Água do rio**, **Leitos antigos** (mais claros onde o rio passou por último), **Lagoas de meandro**, **Várzea** e **Bancos de areia**. Em terreno íngreme o rio corre reto, então ele começa a serpentear onde a inclinação diminui.

**Vegetação em cadeia** faz crescer capim, depois arbustos, árvores jovens e floresta madura; cada um prepara o solo para o próximo.

1. **Passos** é o tempo. **Limite das árvores**, **Linha da água** e **Umidade** dizem onde as plantas vivem; encostas viradas para **Sol vem de** são mais secas.
2. **Zonas mortas** abre falhas de vento, fogo e seca. O capim volta primeiro. Elas também são um mapa.
3. **Altura das copas** eleva o terreno sob as árvores. Em 0 a altura não muda e só os mapas são feitos.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Dunas pequenas demais | o terreno é largo | suba o **Tamanho das dunas** ou diminua a **Largura** |
| O rio não faz curvas | o chão é íngreme | baixe a **Altitude máxima**, ou ponha antes uma **Erosão por rios** com **Encher os vales** |
| Nenhuma árvore | o chão está acima do **Limite das árvores**, ou seco | suba o **Limite das árvores** ou a **Umidade** |

## Veja também

- [Um rio cortando um vale](../tutorials/river.md)
- [Floresta, paredões e quedas d'água](../tutorials/forest.md)
- [Cor](colour.md)
