# Compartilhar uma coleção de terrenos

Guarde os seus terrenos como modelos, use em qualquer projeto e mande para outro computador.

## TL;DR

1. Abra **Meus terrenos** na **Biblioteca**, digite um nome e clique em **Guardar terreno atual**.
2. Em outro projeto, busque o nome e clique em **Aplicar ao projeto**.
3. Clique em **JSON** para salvar a coleção inteira e em **Importar** para abrir em outro computador.

## Guardar um terreno {#library}

1. Faça um terreno, ou comece de um modelo da **Biblioteca**, como **Penhasco**.
2. Abra **Meus terrenos**.
3. Digite um nome, como `Jotunheim`.
4. Clique em **Guardar terreno atual**. A coleção é deste computador, não do projeto aberto.

![Coleção local de terrenos](/images/ui/library.webp)

## Usar em outro projeto {#apply}

1. Abra o outro projeto.
2. Busque o nome em **Meus terrenos**.
3. Clique em **Aplicar ao projeto**. O grafo e os ajustes mudam juntos, e as notas do projeto ficam.
4. Aperte `Ctrl+Z` para voltar.

![Penhasco recuperado da coleção](/images/ui/libraryApplied.webp)

## Mandar a coleção para outro computador {#share}

1. Clique em **JSON** para salvar todos os terrenos da coleção em um arquivo.
2. Confira o que vai nele antes de compartilhar: grafos, ajustes, máscaras e modelos guardados no projeto, histórico das simulações e créditos.
3. No outro computador, clique em **Importar** e abra o arquivo.

| Limite | Valor |
| --- | --- |
| Terrenos em uma coleção | 32 |
| Tamanho de uma coleção | 24 MiB |

Remover um terreno da coleção não muda os projetos que já o usam.

::: info Houdini
A exportação para Houdini traz um utilitário em Python que calcula esses terrenos em segundo plano. O `README.md` da pasta `houdini` mostra como iniciar, acompanhar e cancelar. Ele sempre calcula o terreno inteiro, mesmo quando a exportação é um recorte.
:::

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A importação é recusada | já existe um modelo com o mesmo nome | renomeie ou remova o seu e importe de novo |
| Um modelo novo não está na lista | outra janela o salvou | clique em **Atualizar** |

## Veja também

- [Reutilizar um ramo como extensão](extensions.md)
- [Versões de um projeto](history.md)
