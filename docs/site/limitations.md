# Limitations

What YmirLand does not do, so you know before you plan around it. Keep this page honest as the app grows.

## Local only {#local}

The page server listens on `127.0.0.1` only. The MCP server over HTTP listens on `127.0.0.1` by default; to listen on
another address it requires a token (`--token`), and it still has no TLS: put it behind a proxy you trust.

## One window per app folder {#one-window}

Two windows (or a window and a command) that save the same project at the same time do not merge their changes: the
last save wins. Projects are plain files, so keep them in Git or another backup if they matter.

## Other Forge apps {#apps}

YmirLand calls other Forge apps as separate programs. An app that does not answer `manifest` yet (the Forge app
contract) is still found and can be called with raw arguments (`argv`), but its features are not listed
([Other Forge apps](apps/index.md)).

## Terrain {#example}

Up to 64 nodes, 1025 pixels per side above 20 nodes or 2049 pixels per side and 16 tile pairs per region. Map selections are temporary. If Overpass fails, the ZIP includes only rasters and metadata.
