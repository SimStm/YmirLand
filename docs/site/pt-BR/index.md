# YmirLand

O YmirLand é um gerador gratuito de terrenos para jogos, com nodes e mapas reais. Monte uma paisagem com nodes, ou transforme um lugar real do mapa em terreno, ruas, prédios e árvores, e leve o resultado para Unity, Unreal, Houdini, Blender ou qualquer programa que leia alturas.

![A janela do YmirLand: vistas 3D e 2D acima dos nodes, biblioteca à esquerda, propriedades à direita](/images/ui/main.webp)

O YmirLand é gratuito e de código aberto. [Baixe](https://forge.sims.dev.br/br/ymirland/#download) para Windows, macOS ou Linux, ou veja o [código-fonte](https://github.com/SimStm/YmirLand).

## TL;DR

1. [Instale e abra o app](guide/install.md). A janela de boas-vindas aparece.
2. Clique em um modelo, por exemplo **Serra**. O terreno aparece em 3D em poucos segundos.
3. Clique em um node, mova os controles em **Propriedades** e veja o terreno mudar.
4. Aperte `Ctrl+S` para salvar o projeto e `Ctrl+E` para exportar um ZIP com alturas, cor e malhas.

## Assista e acompanhe {#watch}

Cada tutorial é um vídeo de cerca de um minuto, com legendas, e os mesmos passos escritos logo abaixo.

| Você quer fazer… | Tutorial |
| --- | --- |
| montanhas com floresta, rocha e neve | [Terreno montanhoso](tutorials/mountains.md) |
| um rio sinuoso em um vale | [Um rio cortando um vale](tutorials/river.md) |
| uma floresta com paredões e quedas d'água | [Floresta, paredões e quedas d'água](tutorials/forest.md) |
| desfiladeiros com camadas de rocha | [Cânions e desfiladeiros](tutorials/canyon.md) |
| o terreno de um lugar real | [Um lugar real como terreno](tutorials/real-map.md) |
| um bairro real na Unity | [Do mapa para a Unity](tutorials/map-to-unity.md) |

O caminho mais completo, escrito para a primeira vez: [Um lugar real na Unity, passo a passo](real-place/index.md), da exportação até um mundo dividido em blocos que você pode editar.

## Formas de usar {#what}

| Você quer… | Use |
| --- | --- |
| trabalhar com o mouse, com painéis que você organiza | o **app desktop** ([Tour pela interface](guide/interface.md)) |
| automatizar ou rodar num pipeline de build | a **linha de comando**, `ymirland-cli` ([Referência da linha de comando](reference/cli.md)) |
| deixar um assistente de IA (Claude, Codex, Cursor…) usar o app | o **servidor MCP** ([Configurar o servidor MCP](mcp/index.md)) |
| usar com outro app do Forge | o **contrato de apps do Forge** ([Outros apps do Forge](apps/index.md)) |

## Comece por aqui {#start}

1. [Seu primeiro terreno](guide/first-project.md) vai de um modelo até o ZIP exportado.
2. [Seu primeiro mapa real](guide/first-map.md) vai de um endereço até o terreno.
3. [Como os nodes funcionam](terrain/nodes.md) explica o grafo.

## Nomes nesta documentação {#names}

Comandos, features, tools do MCP, campos do arquivo e argumentos mantêm o nome original em inglês em todos os idiomas, escritos como `new-project`, `items` ou `--sample`. Os menus e botões aparecem com o nome que o app mostra no idioma escolhido, como **Arquivo → Abrir projeto**.
