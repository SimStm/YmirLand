# Compartilhar uma coleção de terrenos

Guarde os seus terrenos como modelos, use em qualquer projeto e mande para outro computador.

## TL;DR

1. Abra **Meus terrenos** na **Biblioteca**, digite um nome e clique em **Guardar terreno atual**.
2. Em outro projeto, busque o nome e clique em **Aplicar ao projeto**.
3. Clique em **JSON** para salvar a coleção inteira e em **Importar** para abrir em outro computador.

## Compartilhar uma coleção de terrenos {#library}

1. Na **Biblioteca**, escolha o preset Penhasco e ajuste o node Superfície. Abra **Meus terrenos**, digite Jotunheim e clique em **Guardar terreno atual**. A coleção é local e independe do projeto aberto.
2. Use **JSON** para baixar todos os presets. O arquivo inclui grafo, parâmetros, máscaras e modelos incorporados, histórico das simulações e créditos. Revise o conteúdo antes de compartilhá-lo. A coleção aceita 32 presets e até 24 MiB.

![Coleção local de terrenos](/images/ui/library.webp)

3. Em outra instalação, escolha **Importar** e abra o JSON. Se algum nome já existir, a importação inteira será recusada. Use **Atualizar** caso a coleção tenha sido alterada em outra janela.
4. Busque Jotunheim e escolha **Aplicar ao projeto**. O grafo e os parâmetros mudam juntos. As notas continuam no projeto atual. Use **Desfazer** para voltar. Remover um preset da biblioteca não altera os terrenos já aplicados.

![Penhasco recuperado da coleção](/images/ui/libraryApplied.webp)

A exportação Houdini inclui um utilitário Python para processar presets em segundo plano. O arquivo de preset representa o terreno inteiro, mesmo quando o pacote exporta um recorte. Consulte o README da pasta houdini para iniciar, consultar ou cancelar um processamento e carregar as camadas no compositor.

## Veja também

- [Reutilizar um ramo como extensão](extensions.md)
- [Versões de um projeto](history.md)
