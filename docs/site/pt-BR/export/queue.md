# Fila e memória

Enfileire várias exportações, rode uma depois da outra e veja quanta memória cada uma usa.

## TL;DR

1. Abra **Histórico → Exportações** e clique em **Salvar e adicionar à fila**.
2. Mude o node ou os ajustes e adicione de novo.
3. Clique em **Executar fila** e deixe o app aberto.
4. Compare a memória estimada e a medida em cada relatório.

## Pôr exportações na fila {#queue}

1. Abra **Histórico → Exportações**.
2. Clique em **Salvar e adicionar à fila**. O item guarda uma cópia do projeto e dos ajustes como estão agora.
3. Mude o node selecionado ou os ajustes.
4. Clique em **Salvar e adicionar à fila** de novo.
5. Clique em **×** em um item que você não quer.
6. Clique em **Executar fila** e deixe o app aberto. As exportações rodam em ordem.

A fila para no primeiro erro, e o item fica ali para você rodar de novo ou cancelar. Para mudar os ajustes dele, cancele e adicione outro.

## Ler um relatório {#report}

1. Em **Histórico → Exportações**, abra o JSON de uma exportação.
2. Veja os tempos e as opções usadas.
3. Se ela falhou, leia a etapa e a mensagem.

## Comparar a memória {#build-memory}

1. Abra **Propriedades → Saída** e veja o **Pico estimado**. Ele conta o grafo, a exportação e o pacote.
2. Teste uma resolução menor ou outro **Destino 3D** e veja o número mudar. Um recorte economiza pouco, porque o terreno inteiro ainda é calculado.
3. Ponha a exportação na fila e rode.
4. Em **Histórico → Exportações**, compare a barra azul (estimada) com a verde (medida).

![Picos de memória em três relatórios de exportação](/images/ui/finished.webp)

| No JSON | O que é |
| --- | --- |
| **Grafo retido** | as alturas, máscaras e cores guardadas depois do cálculo do grafo |
| Pico do processo | o máximo de memória que a exportação usou, com dados temporários e a malha |
| `error_percent` abaixo de zero | a exportação usou mais que o estimado |

A estimativa não é exata. Deixe espaço para o navegador, o app e os outros programas.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A fila parou | uma exportação falhou, e as próximas esperam | abra o relatório, corrija a causa e rode a fila de novo |
| Uma exportação da fila tem ajustes antigos | cada item guarda uma cópia do momento em que entrou | remova o item e adicione de novo |
| Um relatório não tem a memória medida | o relatório é antigo, ou o sistema não informa o número | rode a exportação de novo no Windows para comparar |

## Veja também

- [Arquivos da exportação](formats.md)
- [Terrenos grandes e a placa de vídeo](../terrain/large-terrains.md)
