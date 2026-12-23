# Instalação

O YmirLand roda no Windows, no macOS e no Linux. Há dois jeitos de ter o app: o programa instalado ou a pasta do
código-fonte. Os dois funcionam igual, e outros apps do Forge conseguem usar qualquer um deles
([Outros apps do Forge](../apps/index.md)).

## TL;DR

1. Ainda não há instalador público. Pegue a pasta do código-fonte.
2. Crie o ambiente do Python e monte a página uma vez ([comandos](#source)).
3. Abra `ymirland.cmd` no Windows, ou `ymirland.sh` no macOS e no Linux.
4. A janela de boas-vindas aparece. Escolha um modelo.

## Programa instalado {#installer}

Quando o app tiver releases, baixe o instalador na página dele em forge.sims.dev.br e execute. No Windows ele instala,
sem pedir permissão de administrador, em:

```text
%LOCALAPPDATA%\Programs\YmirLand\
  ymirland.exe        o app desktop (janela própria)
  ymirland-cli.exe    a linha de comando e o servidor MCP
```

O instalador também pode abrir arquivos `.ymirland` com dois cliques e mostrar o terreno deles no Explorer
([Fotos do terreno](file-format.md#pictures)).

Abra o **YmirLand** pelo menu Iniciar. Para usar a linha de comando de qualquer pasta, coloque essa pasta no `PATH`.

## Pela pasta do código-fonte {#source}

Você precisa do Python 3.13 e do Node.js 22 ou mais novo.

1. Baixe o código-fonte e abra um terminal na pasta dele.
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

## Veja também

- [Seu primeiro terreno](first-project.md)
- [A pasta do app](app-folder.md)
