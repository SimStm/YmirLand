# Arquivos de projeto

Um projeto do YmirLand é uma pasta. Dentro dela, o documento `<name>.ymirland` é JSON comum com extensão própria: dá
para ler em qualquer editor de texto, guardar no Git e comparar versões.

## TL;DR

1. Um projeto é uma pasta. Copie a pasta para copiar o projeto.
2. O arquivo `.ymirland` dentro dela é JSON comum. Guarde no Git se quiser.
3. A pasta `exports` pode ser apagada: o app a cria de novo.

## A pasta do projeto {#folder}

```text
projects/Garden/
  Garden.ymirland   o documento (JSON)
  thumbnail.jpg     o terreno em 3D, sempre da mesma câmera
  thumbnail-map.jpg o terreno visto de cima
  assets/           arquivos para os quais os itens apontam (imagens, malhas…)
  exports/          o que o Exportar grava; pode ser apagada
```

Os caminhos dentro do documento são relativos à pasta do projeto (`assets/logo.svg`), então dá para mover ou copiar a
pasta inteira para outro computador e tudo continua funcionando. Para trazer um arquivo, use `import-asset`: ele copia
o arquivo para `assets/` e adiciona um item que aponta para ele.

```powershell
ymirland-cli import-asset Garden "C:/Pictures/rose.png"
```

## O documento {#document}

```json
{
  "format": "ymirland-project",
  "version": 1,
  "app": { "name": "YmirLand", "version": "1.0.0" },
  "name": "Garden",
  "created": "2026-12-20T00:00:00Z",
  "modified": "2026-12-20T00:00:00Z",
  "items": [
    { "id": "i1", "name": "Welcome", "kind": "note", "color": "blue", "size": 60, "enabled": true, "notes": "" },
    { "id": "i4", "name": "Logo", "kind": "asset", "color": "violet", "size": 80, "enabled": true, "notes": "",
      "file": "assets/logo.svg" }
  ]
}
```

| Campo | O que guarda |
| --- | --- |
| `format` | sempre `ymirland-project`: diferencia este arquivo de qualquer outro JSON |
| `version` | a versão do formato (não do app); veja [Arquivos mais velhos e mais novos](#versions) |
| `app` | o app e a versão que salvaram por último |
| `name` | o nome do projeto, igual ao da pasta |
| `created`, `modified` | quando foi criado e salvo pela última vez (UTC) |
| `preview` | as duas fotos do terreno embutidas (`view`, `map`), para irem junto com o arquivo |
| `items` | o conteúdo do projeto |

## Fotos do terreno {#pictures}

Cada salvamento desenha a saída final do terreno duas vezes: em 3D, sempre do mesmo lado e distância, e vista de cima.
As boas-vindas e **Abrir projeto** mostram essas fotos. Elas ficam ao lado do documento e dentro dele, em `preview`,
então um arquivo enviado sozinho para outra pessoa continua com elas.

No **instalador do Windows**, a opção de abrir arquivos .ymirland com o YmirLand e mostrar o terreno no Explorer faz o
Explorer usar a foto 3D como ícone do arquivo, e dois cliques abrem o projeto. Só a foto de dentro do arquivo é lida: o
Explorer nunca executa o app para isso. O Finder do macOS e os gerenciadores de arquivos do Linux ainda não mostram;
`thumbnail.jpg`, na pasta, é uma imagem comum em qualquer sistema.

Um script que salva muitos projetos pode pular o desenho (cerca de 2 segundos cada) com `thumbnail: false` em
`save_project`; `ymirland-cli project-thumbnail` desenha depois.

## Itens {#items}

| Campo | Regra |
| --- | --- |
| `id` | único no projeto (`i1`, `i2`…); os comandos e as tools do MCP usam ele |
| `name` | de 1 a 80 caracteres |
| `kind` | `note`, `task` ou `asset` |
| `color` | `slate`, `green`, `blue`, `amber`, `violet` ou `red` |
| `size` | um número de 0 a 100 |
| `enabled` | `true` ou `false` |
| `notes` | texto de até 2000 caracteres |
| `file` | só para assets: um caminho relativo à pasta do projeto |

Qualquer outro campo é apontado como desconhecido. Confira um projeto, inclusive se cada `file` existe, com:

```powershell
ymirland-cli validate-project Garden
```

## Arquivos mais velhos e mais novos {#versions}

Quando o formato muda, `version` sobe e o app atualiza documentos antigos ao abrir (o arquivo é regravado na versão
nova no próximo salvamento). Um documento de um app mais novo é recusado com uma mensagem pedindo para atualizar o
app, assim um app mais velho nunca salva por cima e perde dados.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| O app pede uma atualização para abrir um arquivo | uma versão mais nova o salvou | instale a versão mais recente |
| O Explorer não mostra o terreno | a opção do instalador não foi marcada | rode o instalador de novo e marque a opção |
| Um item aponta para um arquivo que falta | o arquivo foi tirado de `assets/` | rode `validate-project` para achá-lo e ponha de volta |

## Veja também

- [A pasta do app](app-folder.md)
- [Versões de um projeto](../projects/history.md)
