# Set up the MCP server

The MCP server lets an AI assistant (Claude Code, Claude Desktop, Codex, Cursor…) use YmirLand. It offers one tool
per feature, the same features as the command line, so anything you can ask the assistant you can also script
([MCP tools](tools.md)).

## TL;DR

1. Add the command `ymirland-cli mcp` to the MCP settings of your assistant ([examples](#stdio)).
2. Restart the assistant.
3. Ask for something, for example: "Create a terrain with seed 42 and export it for Unity".
4. The files appear in the app folder.

## Pick a transport {#transport}

| Transport | When | How it runs |
| --- | --- | --- |
| **stdio** (default) | the assistant runs on this computer | the assistant starts `ymirland-cli mcp` itself |
| **HTTP** | the assistant connects to a server you leave running | you start `ymirland-cli mcp --transport http` |

## stdio {#stdio}

Tell your assistant to start the command. With the program installed, use `ymirland-cli`; from the source folder,
use the full path of `ymirland-cli.cmd` (or `ymirland-cli.sh`).

Claude Code:

```powershell
claude mcp add ymirland -- ymirland-cli mcp
```

Claude Desktop, Cursor and other clients that read a JSON file (`mcpServers`):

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

## HTTP, with or without a token {#http}

Start the server and leave it running. It answers at `http://127.0.0.1:8801/mcp`:

```powershell
ymirland-cli mcp --transport http
ymirland-cli mcp --transport http --port 9000 --token my-secret
```

| Option | What it does |
| --- | --- |
| `--host` | address to listen on; `127.0.0.1` by default (this computer only) |
| `--port` | port; `8801` by default |
| `--token` | every request must send `Authorization: Bearer <token>`; also read from `YMIRLAND_MCP_TOKEN` |

Listening on any address other than this computer requires a token. Connect a client with the token in a header:

```powershell
claude mcp add --transport http ymirland http://127.0.0.1:9000/mcp --header "Authorization: Bearer my-secret"
```

Prefer `YMIRLAND_MCP_TOKEN` to `--token` on shared machines: a command line can be seen by other users.

## What the assistant may touch {#safety}

- Tools read and write inside the [app folder](../guide/app-folder.md) only. Add a folder with `--allow DIR` (repeat
  it for more), for example to import files from a downloads folder:

```powershell
ymirland-cli mcp --allow "D:/Downloads"
```

- Tools that change the app itself (`set_home`, `link_app`, `unlink_app`) are refused over MCP: do those in
  Preferences or on the command line.
- Every tool says whether it only reads, changes files or removes data, so the assistant can ask you before removing
  anything.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The assistant does not show the tools | it was open when you changed its settings | restart it |
| A path is refused | it is outside the app folder | start the server with `--allow` and that folder |
| The HTTP server does not start on another address | it requires a token there | add `--token` |

## Related

- [MCP tools](tools.md)
- [Command line reference](../reference/cli.md)
- [The app folder](../guide/app-folder.md)
