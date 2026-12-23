# Erosão, rios, neve e gelo

Água, gelo e gravidade transformam um ruído simples em paisagem. Estes nodes fazem esse trabalho e deixam mapas para você pintar.

## TL;DR

1. Adicione **Erosão por rios** depois de uma forma de relevo e deixe **Tipo** em **Vales abertos**.
2. Suba a intensidade até os vales se encontrarem. Perto de 60 funciona para a maioria das montanhas.
3. Suba **Encher os vales** para ter fundos planos.
4. Adicione **Neve** e mova a **Linha da neve** para cobrir os cumes.
5. Em **Mapas desta simulação**, clique em um mapa para usar como máscara.

## De qual eu preciso? {#choose}

| Você quer… | Node |
| --- | --- |
| vales que se encontram como uma rede de rios | **Erosão por rios** |
| pedras soltas ao pé dos paredões | **Deslizamento**, tipo **Encosta de cascalho** |
| marcas de chuva, poças e lama em detalhe | **Erosão hidráulica** |
| vales em forma de U | **Vales de geleira** |
| neve, avalanches, acúmulos do vento | **Neve** |
| uma geleira que chega ao mar | **Geleira e mar** |

## Erodir com rios e cobrir de neve {#rivers}

1. **Erosão por rios** abre vales conectados. **Tipo** escolhe **Vales abertos**, com planos limpos e bacias cheias, ou
   **Ravinas finas**. **Vales grandes** e **Vales finos** definem a escala, **Corte vertical** a
   profundidade dos rios, **Depósito** quanto material assenta e **Ângulo de repouso** quão íngremes ficam as margens.
   Mude a **Variante** para outra drenagem com os mesmos ajustes. **Encher os vales** espalha o sedimento no fundo dos
   vales, quase plano. Para cascalho ao pé dos paredões, adicione **Deslizamento** e escolha o **Tipo** **Encosta de
   cascalho**: as cristas ficam nítidas e o material para no **Ângulo de repouso**. **Assentar no ângulo** acomoda todas
   as encostas nesse ângulo e enche as dobras com material fino.
2. **Neve** acumula acima da **Linha da neve**. **Avalanches** tira a neve das encostas íngremes, **Derretimento** tira
   mais do lado voltado para o sol e **Vento** acumula no lado abrigado. **Cobrir o detalhe** faz a neve espessa esconder
   o relevo, e **Neve funda** põe até três vezes mais.
3. Os dois têm **Mapas desta simulação** em Propriedades: fluxo, desgaste e depósitos, ou neve e avalanches. Um clique
   insere o mapa como máscara, usando a mesma simulação, sem calcular duas vezes.
4. **Níveis** muda a faixa e a curva de uma altura, **Combinar alturas** junta duas com nove modos e **Células** faz
   picos, fendas ou placas.
5. Para rocha, **Camadas de rocha** corta degraus inclinados, **Afloramentos** faz blocos romperem as encostas
   (aumente **Cobrir o terreno** para quebrar tudo em degraus) e **Fraturas** abre fendas. **Vales de geleira** escava
   como o gelo: **Vales em U** ou **Camada larga de gelo**. **Rampa** faz uma encosta, um cone ou uma
   cúpula para começar.
6. **Montanha**, **Cristas**, **Vulcão**, **Cânion** e **Arquipélago** têm um **Tipo**. **Natural (cristas e vales)** ergue
   o terreno enquanto os rios cortam, então a forma já nasce com vales conectados. **Clássico** é a forma anterior;
   projetos salvos continuam com ela, e mundos em blocos sempre a usam.

Estes nodes são modelos numéricos ajustados pela aparência. Eles não preveem um lugar real.

## Erodir uma encosta com chuva {#rain}

![Erosão hidráulica com chuva e evaporação](/images/ui/hydroYL.webp)

1. Ligue **Montanha** à entrada A de **Erosão hidráulica**. Use 12 passos, chuva 50 e evaporação 4%. Compare com 24 passos. O solo é removido onde a água ganha movimento e parte do material volta a se depositar.
2. Para criar uma nascente, ligue **Pincel** em Máscara. Aqui a máscara controla onde chove. A água pode atravessar a borda pintada. As bordas do terreno são fechadas.
3. Ligue **Vazão acumulada** e **Sedimento suspenso** à montanha original em ramos separados. Repita os parâmetros e a máscara. Use **Inundação** para ver a superfície da água. A máscara de profundidade satura a 12% da amplitude vertical.
4. Em **Competição de espécies**, varie umidade e nível do mar. A semente controla a distribuição inicial. A saída é uma textura. **Colonização vegetal** produz uma máscara de cobertura. Os passos são unidades do modelo, sem equivalência com tempo físico.

## Retomar a erosão hidráulica {#checkpoints}

1. Ligue a saída de altura de **Montanha** à entrada de **Erosão hidráulica**. Selecione o node de erosão e use 12 passos e chuva 50. Clique em **Guardar etapa** e salve o projeto.
2. Reabra o projeto. A prévia mostra o relevo ao fim dos 12 passos. Mude a chuva para zero e aumente a evaporação. Clique em **Continuar** para ver o que acontece com a água e os sedimentos que ficaram na superfície.

![Etapa guardada após 12 passos](/images/ui/erosionSaved.webp)

3. Em **12 + 12**, o primeiro número indica passos guardados e o segundo, passos em edição. **Voltar à etapa** descarta a prévia. **Guardar etapa** incorpora a nova etapa. **Reiniciar** apaga o histórico do node e simula a partir da entrada com os ajustes atuais.

![Continuação com mais 12 passos](/images/ui/erosionResume.webp)

A técnica também funciona com sedimento, inundação, profundidade, escoamento, canais e pigmento. Cada node guarda até 12 etapas ou 240 passos. O projeto aceita 480 passos guardados. O cache local acelera a retomada. Se a entrada, a máscara, a textura ou a resolução mudar, o programa repete as etapas na nova grade. A exportação também recalcula as etapas. Salve o projeto para levar o histórico para outra máquina.

## Criar uma ilha polar {#polar}

![Terreno polar e os dois ramos do grafo](/images/ui/polarPreset.webp)

1. Salve o grafo atual antes de escolher **Polar** na biblioteca. A montanha alimenta **Geleira e mar** para a altura e **Paleta polar** para a cor. Selecione a superfície final para ver o conjunto.
2. Selecione a geleira. Baixe a linha de neve para aumentar o acúmulo. Zere **Gelo marinho** para isolar as placas que se desprendem da geleira. Se o gelo terminar acima da costa, suba o nível do mar ou baixe a linha de neve. Uma máscara limita a formação de gelo. As placas podem sair da área mascarada.
3. Aumente os passos e a deriva. Compare uma corrente de 0° (leste) com 90° (sul). Clique em **Copiar ajustes para saídas polares** para alinhar os nodes que usam as mesmas entradas de relevo e máscara. A cópia vale para os valores atuais dos controles. Selecione a superfície novamente.
4. Adicione **Placas de gelo** e conecte a montanha original à entrada A. Copie os ajustes da geleira de novo. Selecione a nova máscara para exportar ou use-a para misturar duas texturas.

A simulação usa até 257 × 257 células. Resoluções maiores interpolam o resultado. As placas rígidas podem ficar presas umas nas outras ou na costa. Cada passo é um controle artístico sem duração fixa.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A erosão muda em outra resolução | a água segue a grade | escolha a **Resolução** final antes do ajuste fino |
| Margens de rio moles | o terreno é alto para a **Largura** dele | suba a **Largura** ou baixe a **Altitude máxima** |
| Um mapa não combina com o terreno | o mapa vem de outra simulação | crie de novo em **Mapas desta simulação** do node certo |

## Veja também

- [Terreno montanhoso](../tutorials/mountains.md)
- [Rocha](rock.md)
- [Terrenos grandes e a placa de vídeo](large-terrains.md)
