# Outros apps do Forge

Os apps do SIMSDEV Forge trabalham juntos: o YmirLand pode usar o AskrGarden, o PBrokkR ou qualquer outro app do
Forge, e eles podem usar o YmirLand. Cada app roda o outro como um programa separado, pela linha de comando, então
não importa se o outro app está instalado ou é uma pasta de código-fonte.

## TL;DR

1. Instale o outro app do Forge, ou deixe a pasta do código-fonte dele ao lado desta.
2. Abra **Arquivo → Preferências → Apps do Forge**. Ele deve estar na lista.
3. Se não estiver, clique em **Vincular pasta…** e escolha onde ele está.

## Encontrar os outros apps {#find}

Abra **Arquivo → Preferências**, aba **Apps do Forge**. Ela lista todo app do Forge encontrado neste computador, como
ele foi encontrado e onde está.

![Preferências, aba Apps do Forge](/images/ui/prefs-apps.webp)

O app procura nesta ordem e usa o primeiro que achar:

| Ordem | Onde | Aparece como |
| --- | --- | --- |
| 1 | uma pasta que você vinculou (abaixo) | **vinculado** |
| 2 | o registro do Forge: cada app do Forge anota onde está toda vez que roda | **registrado** |
| 3 | um programa `<app>-cli` no seu `PATH` | **no PATH** |
| 4 | as pastas de instalação de sempre (`%LOCALAPPDATA%\Programs\<App>`, `Program Files`, `/Applications`, `/opt`…) | **instalado** |
| 5 | uma pasta de código-fonte ao lado da pasta de código-fonte deste app | **código ao lado** |

Na linha de comando, `--probe` também roda cada app para ler a versão e as features:

```powershell
ymirland-cli list-apps --probe
```

## Vincular uma pasta {#link}

Quando um app está em outro lugar, clique em **Vincular pasta…** e informe um destes:

| Você informa | Exemplo |
| --- | --- |
| a **pasta do programa**, a que tem `<app>.exe` e `<app>-cli.exe` | `C:/Users/you/AppData/Local/Programs/PBrokkR` |
| o próprio **programa de linha de comando** | `D:/Tools/PBrokkR/pbrokkr-cli.exe` |
| a **pasta do código-fonte**, com o `.venv` já configurado | `D:/Code/PBRGenerator` |

```powershell
ymirland-cli link-app "C:/Users/you/AppData/Local/Programs/PBrokkR"
ymirland-cli unlink-app pbrokkr
```

O vínculo fica no `config/settings.json` da [pasta do app](../guide/app-folder.md). **Desvincular** esquece o vínculo
e o app volta a ser encontrado sozinho.

## Usar outro app {#call}

Todo app do Forge responde a dois comandos, o **contrato de apps do Forge**:

| Comando | Resposta |
| --- | --- |
| `<app>-cli manifest` | o nome, a versão e a lista de features do app, com os argumentos |
| `<app>-cli call <feature> --args '{...}'` | roda uma feature e imprime o resultado em JSON |

O `call-app` usa esses comandos por você, esteja o outro app onde estiver:

```powershell
ymirland-cli call-app pbrokkr --feature list_presets
ymirland-cli call-app askrgarden --feature new_project --arguments '{"path": "trees/oak.treegen.json", "preset": "oak"}'
```

Um app que ainda não responde a `manifest` é encontrado mesmo assim, e dá para rodar a linha de comando dele com
argumentos comuns:

```powershell
ymirland-cli call-app pbrokkr --argv="--version"
```

## Exemplo: um app de terrenos {#example}

Imagine um futuro app do Forge que monta terreno, ruas e árvores a partir de um mapa de satélite. Ele não precisa
saber fazer árvores nem texturas, porque outros apps do Forge já fazem:

1. Ele lê o mapa e marca onde ficam as florestas, os campos e as ruas.
2. Para cada floresta, pede ao **AskrGarden** as árvores certas (`call-app askrgarden --feature new_project`, depois
   `export_project`) e posiciona as árvores.
3. Para cada tipo de chão, pede ao **PBrokkR** texturas que repetem sem emenda (`call-app pbrokkr --feature generate`).
4. Ele salva tudo dentro da pasta do próprio projeto (`assets/`), então o projeto continua completo quando é movido.

Cada app continua fazendo bem uma coisa só, e quem tem só os programas instalados chega ao mesmo resultado que um
desenvolvedor com as pastas de código-fonte.

## Deixar o seu app usável pelos outros {#yours}

Não há nada a fazer: toda feature declarada no app está no `manifest` dele e pode ser rodada com `call`, e o app anota
o lugar dele no registro do Forge toda vez que roda. Use `ymirland-cli manifest` para ver o que os outros vão ver.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Um app não está na lista | ele está em outra pasta e nunca rodou | clique em **Vincular pasta…** |
| As features de um app não aparecem | ele ainda não responde ao `manifest` | atualize o app, ou chame com `--argv` |

## Veja também

- [Configurar o servidor MCP](../mcp/index.md)
- [Referência da linha de comando](../reference/cli.md)
