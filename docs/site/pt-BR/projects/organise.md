# Organizar um grafo

Mantenha um grafo grande legível com grupos, portais e pilhas de filtros.

## TL;DR

1. Selecione um node e digite um nome em **Grupo / subgrupo**.
2. Use **Portal** para levar uma altura a uma parte distante do grafo sem uma ligação longa.
3. Ponha vários filtros em uma **Pilha de filtros** e mude a ordem com as setas.

## Organizar a montanha e repetir filtros {#stack}

![Pilha de filtros com dois passos](/images/ui/stackYL.webp)

1. Selecione Montanha e digite Fjord/Serra no campo **Grupo / subgrupo**. Abra Grupos no Explorador para selecionar os membros. Retire o texto para remover um membro sem apagar o node.
2. Adicione **Portal**, nomeie a saída e clique em **Criar receptor**. Mude o grupo do receptor para Fjord/Litoral. **Ir à origem** volta ao emissor. A ligação transporta altura e continua válida ao renomear a origem.
3. No receptor, adicione **Pilha de filtros**. Use as setas para trocar Terraços e Suavizar. Suavizar por último arredonda os degraus. Terraços por último recria bordas nítidas.
4. Cada caixa ativa uma etapa. O controle **Repetições** executa a sequência inteira de zero a doze vezes. Zero devolve a entrada original. A intensidade geral e a máscara controlam a mistura do resultado final. Use até doze filtros por pilha.

## Veja também

- [Como os nodes funcionam](../terrain/nodes.md)
- [Reutilizar um ramo como extensão](extensions.md)
