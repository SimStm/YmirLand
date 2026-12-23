# Versões de um projeto

Volte a um salvamento anterior, compare com o atual e guarde os dois.

## TL;DR

1. Salve com `Ctrl+S` enquanto trabalha. Cada salvamento com mudança guarda o anterior.
2. Abra **Histórico → Versões** e clique em uma data.
3. Clique em **Restaurar no editor**, veja o resultado e aperte `Ctrl+S` para ficar com ele.

## Comparar e restaurar versões {#history}

1. Salve o projeto, altere um node e salve novamente. Abra **Histórico → Versões**. Cada salvamento com alterações preserva o documento anterior em .ymirland-history dentro do projeto.
2. Escolha a data para comparar a semente e os nodes por posição. **Restaurar no editor** recupera grafo, terreno e notas. Ctrl+Z desfaz a recuperação. Só Ctrl+S grava essa escolha no projeto.
3. Ao mover o projeto, leve a pasta inteira. As versões incluem imagens incorporadas, mas os arquivos externos continuam sendo referências. O histórico ocupa espaço em disco e não tem limpeza automática.

## Veja também

- [A pasta do app](../guide/app-folder.md)
- [Arquivos de projeto](../guide/file-format.md)
