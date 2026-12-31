# Arcade Road Builder (em breve)

O Arcade Road Builder é um produto separado da SIMSDEV para a Unity, que monta redes de ruas completas. Ele ainda não foi lançado, e o YmirLand não precisa dele.

## TL;DR

1. O YmirLand sozinho entrega **malhas de ruas simples e prédios modulares** na Unity.
2. O Arcade Road Builder será vendido à parte e sai **em breve**.
3. Quando os dois estão no mesmo projeto da Unity, **Import Road Splines** entrega as ruas ao Arcade Road Builder sozinho.

## O que cada um monta {#compare}

| Na Unity | Pacote do YmirLand | Com o Arcade Road Builder |
| --- | --- | --- |
| Ruas | malhas simples com um piso, sobre o terreno | rede de ruas com pistas e marcações |
| Cruzamentos | as malhas se sobrepõem | cruzamentos de verdade e faixas de pedestre |
| Calçadas, postes, bancos, semáforos | ficam de fora | montados, no estilo do país |
| Pontes e túneis | ficam de fora | montados, com o terreno cortado e aterrado |
| Prédios | modulares, dentro dos contornos reais | os mesmos: vêm do YmirLand |
| Árvores | os seus modelos nos pontos mapeados | as mesmas |

## Usando os dois {#both}

Esta parte vale para quem já tem o asset. Não é preciso configurar nada.

Se o asset Arcade Road Builder estiver no projeto da Unity, **Import Road Splines** monta a rede de ruas dele: cruzamentos de verdade, faixas de pedestre, pistas, pontes e o terreno cortado e aterrado para receber as ruas. É um produto separado e não faz parte do YmirLand; sem ele, valem as ruas descritas acima. Não é preciso configurar nada.

1. Importe o terreno.
2. Importe as ruas. A rede cobre só a grade selecionada e leva os créditos do mapa.
3. Importe prédios e árvores, que então se apoiam no chão já moldado. Se vierem antes das ruas, ficam na altura antiga e o Console avisa.

Desfazer remove a rede e devolve o relevo. Para importar de novo sem desfazer, apague primeiro as ruas da rede e depois a rede. Túneis de rua também são montados e abrem buracos no terreno; desfazer os fecha. Opções em **Tools → YmirLand**, válidas até fechar o Editor: **Use Arcade Road Builder** (ligada) volta às ruas do YmirLand quando desligada, e **Footways in Arcade Road Builder** (ligada) também monta calçadões, trilhas e escadas; a calçada que só acompanha uma rua fica de fora.

### Ruas no estilo do país {#look}

O importador descobre o país pelo mapa e escolhe os semáforos, a cor da linha central e o lado da direção. São Paulo recebe ruas brasileiras sem configurar nada.

1. Para escolher outro estilo, abra **Tools → YmirLand → Street Look** antes de importar: **Plain**, **Brazil**, **United States**, **Canada**, **Japan**, **Australia**, **Europe** ou **United Kingdom**. Outros países recebem **Plain**.
2. Para ruas sem calçadas, postes, bancos, semáforos e placas, desligue **Tools → YmirLand → Sidewalks and Street Objects** antes de importar.

As fronteiras são aproximadas: a até uns 50 km de uma delas, confira o estilo e escolha na mão se precisar. Uma versão mais antiga do Arcade Road Builder, sem essas opções, importa as ruas como antes.

### Memória para mapas grandes {#memory}

Ruas completas precisam de memória: cerca de 6 GB para 4.000 ruas, 12 GB para 12.000 e 34 GB para 48.000, uma ilha inteira. O YmirLand avisa antes de virar problema:

- **Ao exportar**: uma região em **Regiões guardadas** mostra quanto as ruas dela precisam na Unity quando este computador tem menos memória, ou menos memória livre, e **Unity** pergunta antes de exportar. A exportação em si não muda.
- **Ao importar as ruas na Unity**: o pacote compara o mapa com a memória disponível e pergunta antes de começar.

Com pouca memória, importe em partes:

1. Na Unity, salve a cena e importe as ruas como sempre.
2. Na pergunta sobre memória, clique em **Import in Parts…**. A janela **Import Map** do Arcade Road Builder abre com o mapa e as suas escolhas.
3. Clique em **Import Roads**. O mapa é dividido em cenas. Cada uma é construída, salva e descarregada antes da próxima, então a memória só precisa caber uma parte: cerca de 14 GB para aquela ilha, e menos com um valor menor em **Roads per Part**.
4. Para parar, clique em **Cancel** ou feche a Unity. Abra a cena de novo e clique em **Continue Import** para continuar.
5. Abra só as partes em que está trabalhando. Todas abertas juntas precisam de tanta memória quanto o mapa de uma vez.

Para usar partes também com memória de sobra, ligue **In Parts** na seção **Import** do [Terrain Builder](../export/unity-builder.md#import). Em um mundo [dividido em blocos](../export/unity-streaming.md#large), ruas em partes deixam você abrir só alguns blocos.

**Remove All Parts**, na mesma janela, apaga as partes e devolve o relevo. Import in Parts precisa de uma versão do Arcade Road Builder que tenha essa opção. As ruas simples do YmirLand precisam de muito menos e não são divididas.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| As ruas continuam como malhas simples | o asset não está no projeto, ou a opção está desligada | ligue **Tools → YmirLand → Use Arcade Road Builder** e importe as ruas de novo |
| Prédios e árvores na altura errada | foram importados antes das ruas | importe os prédios e as árvores de novo |
| Ruas com pequenos degraus ou bordas irregulares num mapa muito grande | a rede guarda as posições em precisão simples, contadas do meio das ruas: passos de 1,6 cm a 200 km e de 6 cm a 800 km | exporte a cidade onde você dirige como uma área própria. Para as ruas de um país inteiro, desligue **Use Arcade Road Builder** e importe as ruas simples, que mantêm os centímetros |
| "Not enough memory" ao importar as ruas | o mapa precisa de mais do que há disponível agora | escolha [Import in Parts](#memory), feche outros programas ou exporte uma área menor |
| Ruas no estilo de outro país | a área fica perto de uma fronteira | escolha o estilo em **Tools → YmirLand → Street Look** e importe as ruas de novo |

## Relacionados

- [Um lugar real na Unity, passo a passo](../real-place/index.md)
- [Ruas, prédios e árvores na Unity](../export/unity-city.md)
- [Do mapa para a Unity](../tutorials/map-to-unity.md)
