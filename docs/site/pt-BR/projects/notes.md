# Notas e itens

Guarde uma lista curta de tarefas e notas dentro do projeto, ao lado do terreno.

## TL;DR

1. Abra **Notas** no **Explorador**.
2. Aperte `Ctrl+N` para adicionar um item e digite o nome.
3. Ajuste **Tipo**, **Cor** e **Tamanho** em **Propriedades**.
4. Salve o projeto. As notas vão junto.

![O menu de contexto de um item: Renomear, Duplicar, Mover, Apagar](/images/ui/context-menu.webp)

## Na linha de comando {#cli}

`read-project` mostra os ids dos itens (`i1`, `i2`…) que os outros comandos usam:

```powershell
ymirland-cli add-item Garden "Check the river mouth" --kind task --color green
ymirland-cli read-project Garden
ymirland-cli update-item Garden i2 --size 80 --no-enabled
ymirland-cli export-project Garden --format csv
```

Cada comando salva o arquivo antes de responder. Um valor que não cabe (um `--size` de 150, um `--kind` desconhecido) é recusado e nada é gravado.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Um comando não acha o item | ele usa o id, não o nome | rode `read-project` para ver os ids |
| Um valor é recusado | ele está fora dos limites | veja os limites em [Arquivos de projeto](../guide/file-format.md#items) |

## Veja também

- [Arquivos de projeto](../guide/file-format.md)
- [Referência da linha de comando](../reference/cli.md)
