# Reutilizar um ramo como extensão

Transforme um grupo de nodes em um painel pequeno com os próprios controles, e insira de novo com um clique.

## TL;DR

1. Selecione o último node do ramo.
2. Abra **Biblioteca → Extensões → Criar da seleção**, digite um nome e clique em **Criar e instalar**.
3. Ajuste os controles do painel novo e clique em **Inserir nodes**.

## Testar o exemplo {#extensions}

1. Salve o projeto e clique no modelo **Serra** da **Biblioteca**.
2. Selecione a montanha.
3. Abra **Biblioteca → Extensões → Exemplo**.
4. Em **Fjord Strata**, escolha a montanha como entrada de altura.
5. Mova **Terraços**.
6. Clique em **Inserir nodes**. Aparecem quatro nodes conectados, em um grupo próprio.

## Criar a sua {#create}

1. Selecione o último node do ramo que você quer reutilizar.
2. Abra **Criar da seleção**.
3. Digite um nome, como `Nordlys`.
4. Clique em **Criar e instalar**. O painel aparece na lista.
5. Escolha uma altura para a entrada dele. Toda altura de fora do ramo vira uma entrada, então a mesma receita serve para outro terreno.
6. Clique em **Inserir nodes**.

![Controles gerados para a extensão](/images/ui/extensionAuthor.webp)

## Levar para outro computador {#share}

1. Clique no ícone de download do painel para salvar em JSON.
2. No outro computador, abra **Biblioteca → Extensões**.
3. Clique em **Abrir JSON** e escolha o arquivo. O YmirLand confere a versão e as entradas antes de instalar.

| Controle | O que faz |
| --- | --- |
| **Painel ativo** | esconde ou mostra os controles do painel |
| Lixeira | remove o painel; os nodes que ele já inseriu ficam, e o projeto continua abrindo sem ele |
| Controles deslizantes | valem para a próxima inserção |

Este navegador guarda até 16 painéis.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Não dá para **Criar e instalar** | já há 16 painéis guardados | remova um pela lixeira |
| Um controle do painel não muda nada | ele vale para a próxima inserção, não para os nodes que já estão no grafo | mude esses nodes em **Propriedades** |

## Veja também

- [Compartilhar uma coleção de terrenos](library.md)
- [Organizar um grafo](organise.md)
