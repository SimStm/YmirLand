# Instalação

O YmirLand roda no Windows, no macOS e no Linux. Há dois jeitos de ter o app: o programa instalado ou a pasta do
código-fonte. Os dois funcionam igual, e outros apps do Forge conseguem usar qualquer um deles
([Outros apps do Forge](../apps/index.md)).

## TL;DR

1. [Baixe o YmirLand](https://forge.sims.dev.br/br/ymirland/#download) para o seu sistema.
2. Execute o instalador no Windows, arraste o app para Aplicativos no macOS, ou descompacte a pasta no Linux.
3. Abra o YmirLand. Na primeira vez, o Windows ou o macOS pede confirmação ([por quê](#first-start)).
4. A janela de boas-vindas aparece. Escolha um modelo.

## Programa instalado {#installer}

Baixe em [forge.sims.dev.br](https://forge.sims.dev.br/br/ymirland/#download) ou nas
[releases do GitHub](https://github.com/SimStm/YmirLand/releases/latest). Não precisa de Python nem de Node.

| Sistema | Arquivo | O que fazer |
| --- | --- | --- |
| Windows x64 | `ymirland-<version>-windows-x64-setup.exe` | execute |
| macOS, Apple Silicon | `ymirland-<version>-macos-arm64.dmg` | abra e arraste o YmirLand para Aplicativos |
| Linux x64 | `ymirland-<version>-linux-x64.zip` | descompacte e rode `./ymirland` |

Windows e macOS também têm um zip que roda de qualquer pasta. No Windows o instalador grava, sem pedir permissão de
administrador, em:

```text
%LOCALAPPDATA%\Programs\YmirLand\
  ymirland.exe        o app desktop (janela própria)
  ymirland-cli.exe    a linha de comando e o servidor MCP
```

O instalador também pode abrir arquivos `.ymirland` com dois cliques e mostrar o terreno deles no Explorer
([Fotos do terreno](file-format.md#pictures)).

Abra o **YmirLand** pelo menu Iniciar. O instalador do Windows também coloca o `ymirland-cli` no `PATH` (uma opção, já
marcada). Os zips e a imagem de disco trazem um script *add to PATH* para isso.

### A primeira abertura {#first-start}

Os programas ainda não são assinados, então o sistema pergunta uma vez:

- **Windows**: na janela do SmartScreen, escolha **Mais informações** e depois **Executar assim mesmo**.
- **macOS**: tente abrir o app uma vez, depois vá em **Ajustes do Sistema > Privacidade e Segurança** e escolha **Abrir Mesmo Assim**.

## Pela pasta do código-fonte {#source}

Você precisa do Python 3.13 e do Node.js 22 ou mais novo.

1. Clone `https://github.com/SimStm/YmirLand.git` e abra um terminal na pasta.
2. Crie o ambiente Python e gere a página uma vez:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
cd web; npm install; npm run build; cd ..
```

3. Abra o app pelos launchers da pasta:

| Launcher | O que abre |
| --- | --- |
| `ymirland.cmd` (`ymirland.sh` no macOS e no Linux) | o app desktop em janela própria; fechar a janela encerra o app |
| `ymirland-cli.cmd` (`ymirland-cli.sh`) | a linha de comando, igual ao `ymirland-cli.exe` |

`ymirland-cli serve --open` roda o servidor de páginas e abre o navegador padrão (http://127.0.0.1:8800).

## Confira se funcionou {#check}

```powershell
ymirland-cli app-info
```

Ele mostra a versão e a [pasta do app](app-folder.md) em JSON. A primeira execução cria essa pasta nos seus Documentos
e copia os exemplos para dentro dela.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| O Windows ou o macOS bloqueia o app | o programa ainda não é assinado | siga [A primeira abertura](#first-start) |
| `ymirland-cli` não é encontrado | o terminal já estava aberto na instalação, ou ele não está no `PATH` | abra um terminal novo, ou rode o script *add to PATH* do zip |
| Um Mac com chip Intel não abre | a versão é para Apple Silicon | rode pela [pasta do código](#source) |

## Veja também

- [Seu primeiro terreno](first-project.md)
- [A pasta do app](app-folder.md)
