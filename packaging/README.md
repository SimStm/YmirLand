# YmirLand

**Shape the land. Forge your world.** YmirLand is a local terrain editor for artists and game developers: connect
height, mask and texture nodes in a graph, import real elevation and aerial photos for an area, and export terrain
packages for Unity, Unreal and Houdini.

*Português mais abaixo.*

## What is in this folder

| File | What it is |
| --- | --- |
| `ymirland` (`ymirland.exe` on Windows) | The editor: double-click it. It opens in its own window and stops when you close it. |
| `ymirland-cli` (`ymirland-cli.exe`) | The same tool on the command line, for scripts, batches and AI agents. |
| `add-to-path.cmd` (Windows) / `add-to-path.sh` (macOS, Linux) | Puts `ymirland-cli` on your PATH, so any terminal can run it. |
| `_internal/` | Files both programs need. Keep it next to them. |

Nothing is installed: the folder can live anywhere, and deleting it removes the program. Your projects, exports and
settings live outside it (`Documents/YmirLand` by default), so a new version can simply replace this folder.

## First start

- **Windows**: SmartScreen may say the app is unrecognised (it is not signed). Choose *More info* > *Run anyway*.
- **macOS**: try to open `ymirland` once, then choose *Open Anyway* in *System Settings > Privacy & Security*.
- **Linux**: run `./ymirland`. The window uses Edge, Chrome or Chromium when one is installed, otherwise your
  browser.

## The command line on the PATH

- **Windows**: double-click `add-to-path.cmd` (or run `add-to-path.cmd /remove` to undo). It changes only your
  user's PATH. The Windows installer has the same option, ticked by default.
- **macOS and Linux**: run `./add-to-path.sh` in a terminal (`./add-to-path.sh --remove` to undo). It adds one line
  to your shell start-up file. The macOS disk image has the same script as *Add ymirland-cli to PATH.command*.

Then open a new terminal and run `ymirland-cli --version`. Run the script again if you move the folder.

## Using the editor

1. **Open or start a project** (`Ctrl+O`): your saved projects and the examples.
2. **Change the graph**: select a node and edit its fields in the properties panel. The preview updates as you go.
3. **Save** (`Ctrl+S`) into your app folder (`Documents/YmirLand` by default; change it in *Preferences*).
4. **Export**: a ZIP with the height field, textures and, when you ask for them, Unity tiles, Unreal Landscape or
   Houdini files.

*Ctrl+K* finds any command; *F1* lists the shortcuts.

The procedural editor works offline. Only what you ask for reaches the internet: searching an address, importing
real elevation or aerial photos for an area, and *Help > Leave your feedback* (only when you press *Send*).

## Command line

```
ymirland-cli --help                                   # all commands; <command> --help for each one
ymirland-cli new-project Hills                        # a new project in the app folder
ymirland-cli generate-terrain --seed 42               # a height field as JSON with a 16-bit PNG
ymirland-cli build-terrain Hills --tiles 4            # a terrain package (ZIP), here with 4 x 4 Unity tiles
ymirland-cli manifest                                 # name, version and every feature
```

## AI agents (MCP)

`ymirland-cli mcp` runs an MCP server on stdin / stdout with the same features as tools. Point your agent's MCP
configuration at the full path of `ymirland-cli` with the argument `mcp`.

---

# YmirLand (português)

**Modele o terreno. Forje seu mundo.** O YmirLand é um editor de terrenos local para artistas e desenvolvedores de
jogos: ligue nodes de altura, máscara e textura num grafo, importe relevo e fotos aéreas reais de uma área e exporte
pacotes de terreno para Unity, Unreal e Houdini.

## O que tem nesta pasta

| Arquivo | O que é |
| --- | --- |
| `ymirland` (`ymirland.exe` no Windows) | O editor: dê dois cliques. Ele abre numa janela própria e fecha junto com ela. |
| `ymirland-cli` (`ymirland-cli.exe`) | A mesma ferramenta na linha de comando, para scripts, lotes e agentes de IA. |
| `add-to-path.cmd` (Windows) / `add-to-path.sh` (macOS, Linux) | Coloca o `ymirland-cli` no PATH, para qualquer terminal rodá-lo. |
| `_internal/` | Arquivos de que os dois programas precisam. Deixe junto deles. |

Nada é instalado: a pasta pode ficar onde você quiser, e apagá-la remove o programa. Seus projetos, exportações e
configurações ficam fora dela (`Documentos/YmirLand` por padrão), então uma versão nova pode simplesmente substituir
esta pasta.

## Primeira vez

- **Windows**: o SmartScreen pode dizer que o app não é reconhecido (ele não é assinado). Escolha *Mais informações*
  > *Executar assim mesmo*.
- **macOS**: tente abrir `ymirland` uma vez, depois escolha *Abrir Mesmo Assim* em *Ajustes do Sistema > Privacidade e Segurança*.
- **Linux**: rode `./ymirland`. A janela usa o Edge, o Chrome ou o Chromium quando há um instalado; senão, o seu
  navegador.

## A linha de comando no PATH

- **Windows**: dê dois cliques em `add-to-path.cmd` (ou rode `add-to-path.cmd /remove` para desfazer). Ele muda só o
  PATH do seu usuário. O instalador do Windows tem a mesma opção, já marcada.
- **macOS e Linux**: rode `./add-to-path.sh` num terminal (`./add-to-path.sh --remove` para desfazer). Ele acrescenta
  uma linha no arquivo de início do seu shell. A imagem de disco do macOS traz o mesmo script como *Add
  ymirland-cli to PATH.command*.

Depois abra um terminal novo e rode `ymirland-cli --version`. Rode o script de novo se mudar a pasta de lugar.

## Usando o editor

1. **Abra ou comece um projeto** (`Ctrl+O`): seus projetos salvos e os exemplos.
2. **Mude o grafo**: selecione um node e edite os campos no painel de propriedades. A prévia se atualiza na hora.
3. **Salve** (`Ctrl+S`) na sua pasta do app (`Documentos/YmirLand` por padrão; mude em *Preferências*).
4. **Exporte**: um ZIP com o mapa de altura, as texturas e, se você pedir, tiles da Unity, Landscape da Unreal ou
   arquivos do Houdini.

*Ctrl+K* acha qualquer comando; *F1* lista os atalhos.

O editor procedural funciona sem internet. Só o que você pede chega à rede: buscar um endereço, importar relevo e fotos
aéreas reais de uma área e *Ajuda > Deixe seu Feedback* (só quando você clica em *Enviar*).

## Linha de comando

Os mesmos comandos da seção *Command line* acima; `ymirland-cli --help` lista todos, e `ymirland-cli <comando>
--help` explica cada um.

## Agentes de IA (MCP)

`ymirland-cli mcp` roda um servidor MCP pela entrada e saída padrão, com os mesmos recursos como ferramentas. Aponte a
configuração MCP do seu agente para o caminho completo do `ymirland-cli` com o argumento `mcp`.
