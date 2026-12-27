# Versões de um projeto

Volte a um salvamento anterior, compare com o atual e guarde os dois.

## TL;DR

1. Salve com `Ctrl+S` enquanto trabalha. Cada salvamento com mudança guarda o anterior.
2. Abra **Histórico → Versões** e clique em uma data.
3. Clique em **Restaurar no editor**, veja o resultado e aperte `Ctrl+S` para ficar com ele.

## Voltar a um salvamento anterior {#history}

1. Abra **Histórico → Versões**.
2. Clique em uma data. O YmirLand compara a semente e os nodes dela com o projeto atual.
3. Clique em **Restaurar no editor**. O grafo, o terreno e as notas voltam.
4. Aperte `Ctrl+Z` se preferir o que tinha antes.
5. Aperte `Ctrl+S` para ficar com a versão restaurada. Até aí, nada muda no disco.

## Onde ficam as versões {#files}

Cada salvamento com mudança guarda o anterior na pasta `.ymirland-history`, dentro da pasta do projeto.

- Mova a pasta inteira do projeto, e as versões vão junto.
- As imagens guardadas no projeto fazem parte de cada versão. Arquivos externos continuam como referência.
- As versões ocupam espaço em disco, e nada as apaga por você.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Nenhuma versão na lista | o projeto foi salvo só uma vez, ou sem mudanças | mude algo e salve de novo |
| A pasta do projeto cresce | todas as versões ficam ali | apague arquivos antigos em `.ymirland-history` |

## Veja também

- [A pasta do app](../guide/app-folder.md)
- [Arquivos de projeto](../guide/file-format.md)
