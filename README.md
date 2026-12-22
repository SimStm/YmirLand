# YmirLand

Shape the land. Forge your world.

Create reusable graph panels with the [extension SDK](knowledge/product/extensions.md) and the [Fjord Strata example](web/src/fjord.extension.json).

A local SIMSDEV Forge terrain editor for artists and game developers. Source preview 0.1.0. No installer yet.

![Terrain editor](docs/site/public/images/ui/main.png)

## Run from source

Use Python 3.13 and Node 24. On Windows:

    py -3.13 -m venv .venv
    .venv/Scripts/python -m pip install -r requirements.txt
    npm --prefix web ci
    npm --prefix web run build
    ./ymirland.cmd

On macOS/Linux use python3.13, .venv/bin/python and the .sh launcher. See [first terrain](docs/site/index.md)
and [Português](docs/site/pt-BR/index.md) for export, privacy and cache instructions.

Run ymirland-cli.cmd generate-terrain --seed 42 for JSON with a base64 PNG. Run ymirland-cli.cmd mcp for stdio.
Address lookup is manual only. The Forge app registry supports discovery of PBrokkR and AskrGarden.
Connect heights, masks and textures in a React Flow graph with 83 node types. Edit properties, draw paths and export terrain bundles. Enable [Unity tiles](engine/unity/README.md) to import up to 16 × 16 connected Terrains with baked colour layers. Choose Unreal Landscape or Houdini to include [Landscape staging](engine/unreal/README.md) or a [Python SOP](engine/houdini/README.md) in the ZIP. Native editor verification is pending. See the [node tutorials](docs/site/guide/nodes.md).

Preview quality ranges from 65 to 1025 samples per side. Unity grid export supports a streaming refinement pass up to 32769 samples per side. Synthetic detail is opt-in. Base graph output supports 257–2049 pixels per side (1025 above 20 nodes, 64 nodes maximum). Real extracts are
limited to 16 tile pairs. Project save stores procedural settings and notes. Keep imported ZIP files separately.
See [verification notes](knowledge/references/README.md). Run pytest, npm --prefix web test and npm --prefix docs/site run build:forge.

GPL-3.0-only for the app. Data retains its own attribution and terms. See [providers](knowledge/references/providers.md).
