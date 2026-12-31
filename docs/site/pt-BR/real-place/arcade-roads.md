# Opcional: ruas com o Arcade Road Builder

Se você tem o Arcade Road Builder, use-o nas ruas do mesmo lugar: faixas, cruzamentos, calçadas, postes e pontes. Ele é outro produto, vendido à parte, e nada mais neste guia precisa dele.

## TL;DR

1. Tenha o Arcade Road Builder no projeto. Ele sai [em breve](../about/arcade-road-builder.md) e não faz parte do YmirLand.
2. Em **Import**, escolha **Arcade Road Builder** e ligue **In Parts**.
3. Clique em **Import World**. O terreno vem e a janela **Import Map** abre.
4. Acerte **Roads per Part** e clique em **Import Roads**.
5. De volta ao **Terrain Builder**, clique em **Import What Is Missing**.

![O mesmo lugar com as ruas do Arcade Road Builder](/images/ui/place-arb-air.webp)

## Você precisa desta página? {#need}

| Você tem | Faça assim |
| --- | --- |
| só o YmirLand | pule esta página. O [passo 2](import.md) faz ruas simples, de graça |
| o YmirLand e o Arcade Road Builder | siga esta página **no lugar** da importação do passo 2 |
| um mundo com ruas simples, e agora o asset | comece uma cena nova com a mesma exportação, e siga esta página |

A exportação do [passo 1](export.md) é a mesma nos dois casos.

## Escolha as ruas {#choose}

1. Faça [Instale o pacote](import.md#install), [Prepare a cena](import.md#scene) e [Escolha a exportação](import.md#choose), como no passo 2.
2. Em **2. Roads**, escolha **Arcade Road Builder**.
3. Acerte os campos da tabela.
4. Escolha os prédios, as árvores e **Split into Tiles**, como no [passo 2](import.md#options).

| Campo | Valor | O que faz |
| --- | --- | --- |
| **Footways and Paths** | ligado | também constrói passeios, trilhas e escadas |
| **Sidewalks and Objects** | ligado | calçadas, postes, bancos, semáforos e placas |
| **Street Look** | **Automatic** | o estilo do país, lido do mapa. Sintra recebe **Europe** |
| **In Parts** | ligado | divide as ruas em cenas, para você poder abrir só alguns blocos depois |

![Import, com Arcade Road Builder e In Parts](/images/ui/place-arb-import.webp)

Sem **In Parts**, as ruas são uma rede só. É mais simples, mas depois o mundo só abre inteiro para editar.

## Importe as ruas {#roads}

1. Clique em **Import World**. O terreno aparece, e a janela **Import Map** abre com as suas escolhas.
2. Confira se **Import in Parts** está ligado.
3. Em **Roads per Part**, digite `500`. A linha abaixo diz quantas partes isso dá, mais ou menos.
4. Clique em **Import Roads** e espere.
5. Quando ela disser que todas as partes estão salvas, feche **Import Map**.

![Import Map, com 500 ruas por parte](/images/ui/place-arb-map.webp)

| Tamanho do mapa | **Roads per Part** |
| --- | --- |
| até 5.000 ruas | 500 |
| 5.000 a 20.000 | 1.000 a 2.000 |
| mais | 4.000, o valor de fábrica |

Menos ruas em cada parte pedem menos memória e abrem menos blocos juntos. Com as 4.000 de fábrica, este exemplo é uma parte só.

## Importe o resto {#rest}

1. Volte ao **Terrain Builder**. **2. Roads** diz **In the scene.**
2. Clique em **Import What Is Missing**. Os prédios e as árvores vêm sobre o chão que as ruas moldaram, e o mundo é dividido.
3. Salve a cena.

![Uma rua do exemplo, com o Arcade Road Builder](/images/ui/place-arb-street.webp)

Os blocos recebem cópias prontas das ruas. O jogo não precisa das partes, então não ponha as cenas delas na build.

## Está pronto quando {#ready}

- **Import Map** diz que todas as partes estão salvas;
- **World** diz **Split into 16 tiles** e **The tiles are up to date**.

A seguir: [Edite o mundo](edit.md).

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Arcade Road Builder** está cinza em **2. Roads** | o asset não está no projeto | importe-o, ou escolha **Simple** |
| Não há **In Parts** | o asset é de uma versão mais antiga | atualize-o, ou importe as ruas numa peça só |
| A importação parou no meio | foi cancelada, ou a Unity fechou | abra a cena e clique em **Continue Import**, em **Import Map** |
| "Not enough memory" | cada parte é grande demais | diminua **Roads per Part** |
| **Edit Selected Tiles** abre muito mais blocos | uma parte das ruas passa por baixo de todos eles | num lugar pequeno isso é normal. Para abrir menos, importe de novo com menos **Roads per Part** |
| Ruas no estilo de outro país | o lugar fica perto de uma fronteira | escolha o país em **Street Look** antes de importar |

## Relacionados

- [Arcade Road Builder, em breve](../about/arcade-road-builder.md)
- [Um lugar real na Unity, passo a passo](index.md)
- [Memória para mapas grandes](../about/arcade-road-builder.md#memory)
