# Solução de problemas

Comece aqui quando algo não parecer certo. Cada página desta documentação também tem a própria tabela.

## TL;DR

1. Leia as últimas linhas do painel **Registro**: todo alerta e erro fica ali.
2. Ache o que você vê nas tabelas abaixo.
3. Aperte `Ctrl+Z` se começou depois de uma mudança.
4. Se nada ajudar, use **Ajuda → Deixe seu feedback** e conte o que você fez.

## O app {#app}

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Um painel sumiu | ele foi fechado | **Exibir → Painéis**, ou **Exibir → Layout → Restaurar o layout padrão** |
| Meu projeto não está na lista | o app usa outra pasta | **Preferências → Pasta do app** |
| Trabalho perdido depois de uma queda | o projeto não estava salvo | **Recuperar rascunho** na janela de boas-vindas |
| Duas janelas, uma mudança perdida | vale o último salvamento | mantenha uma janela por projeto |

## O terreno {#terrain}

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| A vista não acompanha o meu node | a vista está presa | escolha o node selecionado na lista do alto da vista |
| O terreno está plano ou pontudo | a **Altitude máxima** não combina com a **Largura** | para montanhas, tente um pico de 20 a 45% da largura |
| Sem cor | a vista ou a exportação usa um node de altura | selecione a **Superfície** e use-a como saída final |
| O app pede para reduzir a resolução | falta memória | um tamanho menor, ou menos nodes com texturas |

## Mapas {#maps}

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **não cobre esta área** | a fonte é nacional | [escolha outra fonte](../maps/sources.md) |
| Terreno sem ruas | o serviço de ruas está ocupado | [use uma reserva](../maps/buildings.md) |
| "Reduza a área" | ruas e prédios vão até 0,1° de lado | escolha um **Lado (m)** menor |

## Unity {#unity}

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Tools → YmirLand** não aparece | o pacote não está instalado | [instale pelo disco](../export/unity-terrain.md) |
| O `city.json` é recusado | ele vem de outra importação | exporte de novo junto com o terreno, sem recorte |
| Nenhuma árvore | nenhum modelo de árvore foi indicado | arraste um prefab de árvore para a lista, com o tipo **Any** |

## Relacionados

- [Limitações](../limitations.md)
- [Tour pela interface](../guide/interface.md)
