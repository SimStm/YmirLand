# Configurar o servidor MCP

O servidor MCP deixa um assistente de IA (Claude Code, Claude Desktop, Codex, Cursor…) usar o YmirLand. Ele oferece
uma tool por feature, as mesmas features da linha de comando, então tudo o que você pede ao assistente também dá para
automatizar ([Ferramentas MCP](tools.md)).

## TL;DR

1. Adicione o comando `ymirland-cli mcp` às configurações de MCP do seu assistente ([exemplos](#stdio)).
2. Reinicie o assistente.
3. Peça algo, por exemplo: "Crie um terreno com semente 42 e exporte para a Unity".
4. Os arquivos aparecem na pasta do app.

## Escolha o transporte {#transport}

| Transporte | Quando | Como roda |
| --- | --- | --- |
| **stdio** (padrão) | o assistente roda neste computador | o próprio assistente inicia o `ymirland-cli mcp` |
| **HTTP** | o assistente se conecta a um servidor que você deixa rodando | você inicia o `ymirland-cli mcp --transport http` |

## stdio {#stdio}

Diga ao assistente para iniciar o comando. Com o programa instalado, use `ymirland-cli`; pela pasta do código-fonte,
use o caminho completo do `ymirland-cli.cmd` (ou `ymirland-cli.sh`).

Claude Code:

```powershell
claude mcp add ymirland -- ymirland-cli mcp
```

Claude Desktop, Cursor e outros clientes que leem um arquivo JSON (`mcpServers`):

```json
{
  "mcpServers": {
    "ymirland": { "command": "ymirland-cli", "args": ["mcp"] }
  }
}
```

Codex (`~/.codex/config.toml`):

```toml
[mcp_servers.ymirland]
command = "ymirland-cli"
args = ["mcp"]
```

## HTTP, com ou sem token {#http}

Inicie o servidor e deixe rodando. Ele responde em `http://127.0.0.1:8801/mcp`:

```powershell
ymirland-cli mcp --transport http
ymirland-cli mcp --transport http --port 9000 --token my-secret
```

| Opção | O que faz |
| --- | --- |
| `--host` | endereço onde escutar; `127.0.0.1` por padrão (só este computador) |
| `--port` | porta; `8801` por padrão |
| `--token` | toda requisição precisa mandar `Authorization: Bearer <token>`; também lido de `YMIRLAND_MCP_TOKEN` |

Escutar em qualquer endereço que não seja este computador exige um token. Conecte um cliente com o token num header:

```powershell
claude mcp add --transport http ymirland http://127.0.0.1:9000/mcp --header "Authorization: Bearer my-secret"
```

Em máquinas compartilhadas, prefira `YMIRLAND_MCP_TOKEN` ao `--token`: outros usuários conseguem ver uma linha de
comando.

## O que o assistente pode mexer {#safety}

- As tools leem e gravam só dentro da [pasta do app](../guide/app-folder.md). Libere outra pasta com `--allow DIR`
  (repita para mais de uma), por exemplo para importar arquivos de uma pasta de downloads:

```powershell
ymirland-cli mcp --allow "D:/Downloads"
```

- Tools que mudam o próprio app (`set_home`, `link_app`, `unlink_app`) são recusadas pelo MCP: faça isso nas
  Preferências ou pela linha de comando.
- Toda tool diz se só lê, se altera arquivos ou se remove dados, assim o assistente pode perguntar antes de remover
  qualquer coisa.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| O assistente não mostra as ferramentas | ele estava aberto quando você mudou os ajustes | reinicie-o |
| Um caminho é recusado | ele está fora da pasta do app | inicie o servidor com `--allow` e essa pasta |
| O servidor HTTP não inicia em outro endereço | ali ele exige um token | adicione `--token` |

## Veja também

- [Ferramentas MCP](tools.md)
- [Referência da linha de comando](../reference/cli.md)
- [A pasta do app](../guide/app-folder.md)
