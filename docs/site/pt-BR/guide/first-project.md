# Seu primeiro projeto

Em cinco minutos: crie um projeto a partir de um exemplo, adicione um item, salve e exporte. Cada passo mostra
primeiro o app desktop e depois a mesma coisa na linha de comando.

## 1. Abra um exemplo {#open}

A janela de [boas-vindas](interface.md#welcome) começa um terreno a partir de um modelo com um clique. Para seguir esta
página com um exemplo, feche-a e escolha **Arquivo → Abrir projeto** (`Ctrl+O`). A janela lista os seus projetos e, abaixo deles, os **Exemplos** que
vêm com o app.

![A janela Abrir projeto com o exemplo Welcome](/images/ui/open-project.png)

Clique em **Usar como novo projeto** ao lado de **Welcome** e digite um nome, por exemplo `Garden`. O app cria a pasta do
projeto `projects/Garden/` na [pasta do app](app-folder.md), com uma cópia do exemplo dentro.

```powershell
ymirland-cli list-projects --samples
ymirland-cli new-project "Garden" --sample welcome
```

## 2. Adicione e altere itens {#items}

Abra **Notas** no **Explorador**, clique com o botão direito e escolha **Novo item** (`Ctrl+N`), ou use o botão **+**. Selecione o item e
mude **Nome**, **Tipo**, **Cor** e **Tamanho** no painel **Propriedades**.

![O menu de contexto de um item: Renomear, Duplicar, Mover, Apagar](/images/ui/context-menu.png)

O mesmo na linha de comando. `read-project` mostra os ids dos itens (`i1`, `i2`…) que os outros comandos usam:

```powershell
ymirland-cli add-item Garden "Water the roses" --kind task --color green
ymirland-cli read-project Garden
ymirland-cli update-item Garden i2 --size 80 --no-enabled
```

## 3. Salve {#save}

**Arquivo → Salvar** (`Ctrl+S`) grava `projects/Garden/Garden.ymirland`. A barra de título mostra **salvo** ou
**não salvo**, e um aviso verde confirma cada salvamento.

![Avisos: informação, sucesso, alerta e erro](/images/ui/toasts.png)

Os comandos salvam sozinhos: todo comando que altera um projeto grava o arquivo antes de responder. Um valor que não
cabe (um `--size` de 150, um `--kind` desconhecido) é recusado e nada é gravado.

## 4. Exporte {#export}

**Arquivo → Exportar** (`Ctrl+E`) gera um ZIP da saída selecionada em projects/Garden/exports/. Para exportar a lista de itens em CSV use a CLI.

```powershell
ymirland-cli export-project Garden --format csv
```

**Arquivo → Mostrar a pasta do projeto** abre a pasta no gerenciador de arquivos.

## Próximos passos {#next}

- Conheça os painéis, menus e atalhos: [Tour pela interface](interface.md).
- Veja o que tem dentro do arquivo do projeto: [Arquivos de projeto](file-format.md).
- Todos os comandos e argumentos: [Referência da linha de comando](../reference/cli.md).
