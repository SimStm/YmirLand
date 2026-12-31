# YmirLand

YmirLand is a free terrain generator for games, with nodes and real maps. Build a landscape from nodes, or turn a real place on the map into terrain, streets, buildings and trees, and take the result to Unity, Unreal, Houdini, Blender or any program that reads heights.

![The YmirLand window: 3D and 2D views above the nodes, library on the left, properties on the right](/images/ui/main.webp)

YmirLand is free and open source. [Download it](https://forge.sims.dev.br/en/ymirland/#download) for Windows, macOS or Linux, or read the [source code](https://github.com/SimStm/YmirLand).

## TL;DR

1. [Install and open the app](guide/install.md). The welcome window appears.
2. Click a template, for example **Highlands**. The terrain shows in 3D in a few seconds.
3. Click a node, move its sliders in **Properties** and watch the terrain change.
4. Press `Ctrl+S` to save the project and `Ctrl+E` to export a ZIP with heights, colour and meshes.

## Watch and follow {#watch}

Each tutorial is a video of about a minute, with subtitles, and the same steps written below it.

| You want to make… | Tutorial |
| --- | --- |
| mountains with forest, rock and snow | [Mountain terrain](tutorials/mountains.md) |
| a winding river in a valley | [A river across a valley](tutorials/river.md) |
| a forest with cliffs and waterfalls | [Forest, cliffs and waterfalls](tutorials/forest.md) |
| gorges with layers of rock | [Canyons and gorges](tutorials/canyon.md) |
| terrain of a real place | [A real place as terrain](tutorials/real-map.md) |
| a real neighbourhood in Unity | [From the map to Unity](tutorials/map-to-unity.md) |

The longest way, written for a first time: [A real place in Unity, step by step](real-place/index.md), from the export to a world split into tiles that you can edit.

## Ways to use it {#what}

| You want to… | Use |
| --- | --- |
| work with the mouse, with panels you arrange | the **desktop app** ([Interface tour](guide/interface.md)) |
| script it or run it in a build pipeline | the **command line**, `ymirland-cli` ([Command line reference](reference/cli.md)) |
| let an AI assistant (Claude, Codex, Cursor…) use it | the **MCP server** ([Set up the MCP server](mcp/index.md)) |
| use it with another Forge app | the **Forge app contract** ([Other Forge apps](apps/index.md)) |

## Start here {#start}

1. [Your first terrain](guide/first-project.md) goes from a template to an exported ZIP.
2. [Your first real map](guide/first-map.md) goes from an address to terrain.
3. [How nodes work](terrain/nodes.md) explains the graph.

## Names in this documentation {#names}

Commands, features, MCP tools, file fields and arguments keep their original English names in every language, written like `new-project`, `items` or `--sample`. Menus and buttons are named as the app shows them in the chosen language, like **File → Open project**.
