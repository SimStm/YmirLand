# Sources with an API key

Optional providers add data when you have an account with them. Everything else in YmirLand works without one.

## TL;DR

1. Open **Preferences → API keys**.
2. Paste the key of the provider.
3. Click **Test and save**. A refused key is not saved.
4. Choose the provider in **Real map**.

## Add a key {#keys}

Real maps work without any key. Some services give sharper data when you have an account with them.

1. Open **Preferences → API keys**.
2. Find the service. The row says what it adds: elevation, imagery or textures.
3. Paste the key.
4. Click **Test and save**. A key that the service refuses is not saved.
5. In **Real map**, choose the service in **Elevation** (MapTiler or OpenTopography COP30) or in **Imagery** (MapTiler Satellite).
6. Raise **Image detail** for a sharper photo, up to 64 image tiles in one import.

![Preferences, API keys tab](/images/ui/prefs-keys.webp)

**Test** checks the key again, and **Remove** forgets it.

::: warning Read the terms of each service
They have their own rules for games and maps that use their data. The terms of MapTiler Cloud, read on 2026-12-22, forbid exporting map content without a written agreement, and the free plan is only for non-commercial use.
:::

## Where the key is kept {#storage}

- On Windows, it is encrypted for your user in `config/keys.json`, in the app folder. On macOS and Linux, only your user can read that file.
- The app, the command line and the MCP tools never show it again: only the last four characters.
- A variable such as `YMIRLAND_KEY_MAPTILER` is used before the saved key, and is never written to disk.
- Each import lists its sources and credits in `metadata.json`.

## Make textures with OpenRouter {#textures}

1. Save an OpenRouter key.
2. Run the command below, or ask an AI agent to use the `generate_texture` tool.
3. Copy the new folder from `textures`, in the app folder, to the `textures` folder beside `city.json`.
4. Import the city in Unity. The package uses the new material.

```sh
ymirland-cli generate-texture road_cobblestone --subject "grey granite setts, wet"
```

Each call is billed to your OpenRouter account.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The key is not saved | the provider refused it | copy it again from the page of the provider and check its plan |
| The saved key is not used | a `YMIRLAND_KEY_…` variable comes first | remove the variable and open the app again |

## Related

- [Map sources](sources.md)
- [Add your own map source](own-sources.md)
