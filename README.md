# YmirLand

Shape the land. Forge your world.

Create reusable graph panels with the [extension SDK](knowledge/product/extensions.md) and the [Fjord Strata example](web/src/fjord.extension.json).

A local SIMSDEV Forge terrain editor for artists and game developers. It runs on your computer, without an account.

## Download

Get the [latest release](https://github.com/SimStm/YmirLand/releases/latest), or pick your system on [forge.sims.dev.br](https://forge.sims.dev.br/ymirland/#download). No Python or Node needed.

| System | File |
| --- | --- |
| Windows x64 | `ymirland-<version>-windows-x64-setup.exe` (no administrator needed) or the `.zip` |
| macOS, Apple Silicon | `ymirland-<version>-macos-arm64.dmg` or the `.zip` |
| Linux x64 | `ymirland-<version>-linux-x64.zip` |
| Unity | in the Package Manager, **Install package from git URL**: `https://github.com/SimStm/YmirLand.git?path=/engine/unity`. Or `YmirLand-Unity-<version>.zip`; terrain exports already include it |

The programs are not signed yet: Windows SmartScreen asks once (**More info > Run anyway**), and macOS asks for **System Settings > Privacy & Security > Open Anyway**. `SHA256SUMS.txt` lists the checksums. Documentation: [forge.sims.dev.br/ymirland/docs](https://forge.sims.dev.br/ymirland/docs/).

![Terrain editor](docs/site/public/images/ui/main.webp)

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
Connect heights, masks and textures in a React Flow graph with 104 node types. Edit properties, draw paths and export terrain bundles. Enable [Unity tiles](engine/unity/README.md) to import up to 16 × 16 connected Terrains with baked colour layers. Choose Unreal Landscape or Houdini to include [Landscape staging](engine/unreal/README.md) or a [Python SOP](engine/houdini/README.md) in the ZIP. Native editor verification is pending. See the [node guide](docs/site/terrain/nodes.md) and the [video tutorials](docs/site/tutorials/index.md).

A graph holds up to 64 nodes and exports up to 8193 × 8193 heights ([large terrains](docs/site/terrain/large-terrains.md)). Unity grid export supports a streaming refinement pass up to 65537 samples per side. Synthetic detail is opt-in. Real extracts are
limited to 16 tile pairs. Project save stores procedural settings and notes. Keep imported ZIP files separately.
See [verification notes](knowledge/product/verification.md). Run pytest, npm --prefix web test and npm --prefix docs/site run build:forge.

GPL-3.0-only for the app. Data retains its own attribution and terms. See [providers](knowledge/product/providers.md).
