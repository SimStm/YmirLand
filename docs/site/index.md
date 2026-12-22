# YmirLand

[Learn terrain nodes](guide/nodes.md)

Create a landscape for a game or inspect real elevation.

1. Set **Seed** to 42, **Peak** to 1600 and **Erosion** to 4. Drag to orbit and scroll to zoom.
2. Save procedural settings in a .ymirland project. Download **PNG · 16 bit** and **Data and credits**. The side panels hold project notes and assets. File → Export builds the selected terrain output as a ZIP.
3. Choose **Real map**, search for Parque Ibirapuera, select a result and click **Import area**. Alternatively enter south, west, north and east in decimal degrees.
4. Drag a rectangle across the image and import again. Switch to **3D** or download the ZIP with imagery, elevation, metadata and optional OSM geometry. Geographic selections are temporary.

Search sends text to Nominatim. Use occasional manual searches only. Avoid private addresses. Tile requests disclose location to AWS and EOX. Optional vector requests send bounds to Overpass and may retry via private.coffee. Cached responses including addresses are stored under cache/geography in the app folder. Remove that folder to clear them. Keep credits when sharing. Height in metres equals min_m + pixel / 65535 × (max_m − min_m).

![The YmirLand window with the Explorer, the Editor, the Properties and the Log](/images/ui/main.png)

## What you can do {#what}

| You want to… | Use |
| --- | --- |
| work with the mouse, with panels you arrange | the **desktop app** ([Interface tour](guide/interface.md)) |
| script it or run it in a build pipeline | the **command line**, `ymirland-cli` ([Command line reference](reference/cli.md)) |
| let an AI assistant (Claude, Codex, Cursor…) use it | the **MCP server** ([Set up the MCP server](mcp/index.md)) |
| use it from another Forge app, or use another Forge app from it | the **Forge app contract** ([Other Forge apps](apps/index.md)) |

Every feature exists in all of them: what the MCP server can do, the command line can do, and the other way around.

## Start here {#start}

1. [Install](guide/install.md) the app, or run it from the source folder.
2. Follow [Your first project](guide/first-project.md): create a project from an example, change it and export it.
3. Learn where things are kept: [The app folder](guide/app-folder.md) and [Project files](guide/file-format.md).

## Names in this documentation {#names}

Commands, features, MCP tools, file fields and arguments keep their original English names in every language,
written like `new-project`, `items` or `--sample`. That way the page and the command line always use the same word.
Menus and buttons are named as the app shows them in the chosen language, like **File → Open project**.
