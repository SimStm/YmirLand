# Organizar um grafo

Mantenha um grafo grande legível com grupos, portais e pilhas de filtros.

## TL;DR

1. Selecione um node e digite um nome em **Grupo / subgrupo**.
2. Use **Portal** para levar uma altura a uma parte distante do grafo sem uma ligação longa.
3. Ponha vários filtros em uma **Pilha de filtros** e mude a ordem com as setas.

## Pôr nodes em grupos {#groups}

1. Selecione um node.
2. Digite um nome em **Grupo / subgrupo**. Uma barra cria um subgrupo, como em `Fjord/Serra`.
3. Abra **Grupos** no Explorador e clique no grupo para selecionar todos os nodes dele.
4. Apague o texto para tirar um node do grupo. O node continua no grafo.

## Levar uma altura sem ligação longa {#portal}

1. Adicione **Portal** depois da altura que você quer levar.
2. Digite um nome para ele.
3. Clique em **Criar receptor**.
4. Use o receptor como uma altura comum, em qualquer parte do grafo. Ele continua funcionando se você mudar o nome do portal.
5. Clique em **Ir à origem** no receptor para voltar ao portal.

## Repetir vários filtros {#stack}

1. Adicione **Pilha de filtros** depois de uma altura.
2. Adicione os filtros que quiser, até doze.
3. Mude a ordem com as setas. **Suavizar** por último arredonda os degraus de **Terraços**; **Terraços** por último deixa as bordas nítidas de novo.
4. Desmarque um filtro para desligar sem remover.
5. Suba **Repetições** para rodar a lista inteira de novo, até doze vezes. Zero devolve a entrada.

![Pilha de filtros com dois passos](/images/ui/stackYL.webp)

A intensidade e a máscara da pilha misturam o resultado final com a entrada.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A pilha não muda nada | **Repetições** está em 0, ou os filtros estão desligados | ponha 1 ou mais e marque as caixas |
| Um portal não aceita uma cor | ele leva só alturas | use uma ligação comum para cores e máscaras |

## Veja também

- [Como os nodes funcionam](../terrain/nodes.md)
- [Reutilizar um ramo como extensão](extensions.md)
