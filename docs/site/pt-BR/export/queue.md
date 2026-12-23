# Fila e memória

Enfileire várias exportações, rode uma depois da outra e veja quanta memória cada uma usa.

## TL;DR

1. Abra **Histórico → Exportações** e clique em **Salvar e adicionar à fila**.
2. Mude o node ou os ajustes e adicione de novo.
3. Clique em **Executar fila** e deixe o app aberto.
4. Compare a memória estimada e a medida em cada relatório.

## Enfileirar exportações {#queue}

1. Em **Histórico → Exportações**, clique em **Salvar e adicionar à fila**. Mude o node selecionado ou o perfil e adicione outra tarefa. Cada entrada guarda uma cópia do documento e as opções daquele momento.
2. Remova uma entrada pendente com ×. Clique em **Executar fila** e mantenha o editor aberto. As tarefas são executadas em ordem e a fila para no primeiro erro. A entrada com falha fica disponível para repetir ou cancelar. Para alterar seus parâmetros, cancele e adicione uma nova cópia.
3. Abra o JSON de uma exportação para consultar o tempo, as opções e o diagnóstico. Em caso de falha, verifique a etapa e a mensagem. A memória indicada nos relatórios bem-sucedidos corresponde às matrizes retidas pelo grafo.

## Comparar a memória das exportações {#build-memory}

1. Abra a aba **Saída** em Propriedades. O **Pico estimado** inclui o grafo ativo, o processo de exportação e a montagem do pacote. Experimente o rascunho, uma área menor ou outro destino 3D. O recorte ainda avalia a grade de origem inteira.
2. Adicione uma tarefa à fila. A previsão acompanha os ajustes salvos. Execute a tarefa e abra **Histórico → Exportações** para comparar a estimativa em azul com a medição em verde. As duas barras usam a mesma escala dentro de cada relatório.
3. Baixe o JSON para consultar os valores em bytes. Quando error_percent é negativo, o consumo superou a previsão. **Grafo retido** indica as matrizes mantidas após a avaliação. O pico do processo inclui também matrizes temporárias e a geração da malha.

![Picos de memória em três relatórios de exportação](/images/ui/finished.webp)

A previsão é aproximada. Reserve memória para o navegador, o servidor, a GPU e os demais programas. A medição cobre um processo novo por exportação. Relatórios antigos e algumas plataformas podem ficar sem medição.

## Veja também

- [Arquivos da exportação](formats.md)
- [Terrenos grandes e a placa de vídeo](../terrain/large-terrains.md)
