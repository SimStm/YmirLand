# Reutilizar um ramo como extensão

Transforme um grupo de nodes em um painel pequeno com os próprios controles, e insira de novo com um clique.

## TL;DR

1. Selecione o último node do ramo.
2. Abra **Biblioteca → Extensões → Criar da seleção**, digite um nome e clique em **Criar e instalar**.
3. Ajuste os controles do painel novo e clique em **Inserir nodes**.

## Reutilizar um ramo como extensão {#extensions}

1. Salve o projeto antes de testar o preset Serra. Selecione a montanha e abra **Biblioteca → Extensões → Exemplo**. Em Fjord Strata, escolha a montanha como entrada de altura, ajuste Terraços e clique em **Inserir nodes**. Aparecem quatro nodes conectados em um grupo próprio.
2. Selecione a nova superfície e abra **Criar da seleção**. Dê o nome Nordlys e clique em **Criar e instalar**. A montanha externa vira uma entrada. Escolha outra altura para aplicar a mesma receita a um ramo diferente.
3. Use o ícone de download para guardar uma cópia em JSON. Em outra máquina, carregue com **Abrir JSON**. O editor verifica a compatibilidade com a API v1 e os tipos das portas. É possível guardar até 16 painéis localmente neste navegador.

![Controles gerados para a extensão](/images/ui/extensionAuthor.webp)

Desmarque **Painel ativo** para ocultar os controles. A lixeira remove a receita instalada. Os nodes inseridos continuam editáveis e o projeto pode ser reaberto sem a extensão. Alterações nos sliders valem para a próxima inserção.

## Veja também

- [Compartilhar uma coleção de terrenos](library.md)
- [Organizar um grafo](organise.md)
