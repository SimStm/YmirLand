# YmirLand

[Aprenda a criar terrenos com nodes](guide/nodes.md)

Crie um terreno para um jogo ou explore o relevo de uma região real.

1. Use **Semente** 42, **Altitude** 1600 e **Erosão** 4. Arraste para girar e use a roda para aproximar.
2. Salve os parâmetros procedurais em um projeto .ymirland. Baixe **PNG · 16 bit** e **Dados e créditos**. Os painéis laterais guardam notas e arquivos. Arquivo → Exportar gera um ZIP da saída selecionada.
3. Escolha **Mapa real**, busque Parque Ibirapuera, selecione o resultado e clique em **Importar área**. Também é possível digitar sul, oeste, norte e leste em graus decimais.
4. Arraste um retângulo na imagem e importe novamente. Alterne para **3D** ou baixe o ZIP com imagem, relevo, metadados e geometria opcional do OSM. A seleção geográfica é temporária.

O Nominatim recebe a busca. Faça apenas consultas manuais ocasionais e evite endereços privados. AWS e EOX recebem a localização dos blocos. Para vetores, o Overpass recebe os limites e pode haver nova tentativa via private.coffee. A pasta cache/geography do app armazena respostas, inclusive endereços. Remova essa pasta para limpar o cache. Mantenha os créditos ao compartilhar. Altura em metros = min_m + pixel / 65535 × (max_m − min_m).

![A janela do YmirLand com o Explorador, o Editor, as Propriedades e o Registro](/images/ui/main.png)

## O que dá para fazer {#what}

| Você quer… | Use |
| --- | --- |
| trabalhar com o mouse, com painéis que você organiza | o **app desktop** ([Tour pela interface](guide/interface.md)) |
| automatizar ou rodar num pipeline de build | a **linha de comando**, `ymirland-cli` ([Referência da linha de comando](reference/cli.md)) |
| deixar um assistente de IA (Claude, Codex, Cursor…) usar o app | o **servidor MCP** ([Configurar o servidor MCP](mcp/index.md)) |
| usar o app a partir de outro app do Forge, ou usar outro app a partir dele | o **contrato de apps do Forge** ([Outros apps do Forge](apps/index.md)) |

Toda feature existe em todos eles: o que o servidor MCP faz, a linha de comando também faz, e vice-versa.

## Comece por aqui {#start}

1. [Instale](guide/install.md) o app, ou rode a partir da pasta do código-fonte.
2. Siga [Seu primeiro projeto](guide/first-project.md): crie um projeto a partir de um exemplo, altere e exporte.
3. Veja onde cada coisa fica guardada: [A pasta do app](guide/app-folder.md) e [Arquivos de projeto](guide/file-format.md).

## Nomes nesta documentação {#names}

Comandos, features, tools do MCP, campos do arquivo e argumentos mantêm o nome original em inglês em todos os idiomas,
escritos como `new-project`, `items` ou `--sample`. Assim a página e a linha de comando usam sempre a mesma palavra. Os
menus e botões aparecem com o nome que o app mostra no idioma escolhido, como **Arquivo → Abrir projeto**.
