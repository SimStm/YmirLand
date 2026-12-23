# Sources with an API key

Optional providers add data when you have an account with them. Everything else in YmirLand works without one.

## TL;DR

1. Open **Preferences → API keys**.
2. Paste the key of the provider.
3. Click **Test and save**. A refused key is not saved.
4. Choose the provider in **Real map**.

## Use optional sources with an API key {#keys}

The real-map extract works without any key: Terrarium elevation, Sentinel-2 imagery and OpenStreetMap vectors. Optional providers add sharper data when you have an account with them.

1. Open **Preferences → API keys**. Each row shows what the provider adds (elevation, imagery or textures), whether a key is saved and the last test.
2. Paste the key and choose **Test and save**. YmirLand asks the provider first; a refused key is not saved. **Test** repeats the check later and **Remove** forgets the key.
3. In **Real map**, pick **Elevation** (MapTiler or OpenTopography COP30) and **Imagery** (MapTiler Satellite). **Image detail** ×2 to ×8 fetches imagery from deeper zooms, so the texture is sharper than the height grid. Up to 64 image tiles per extract.

![Preferences, API keys tab](/images/ui/prefs-keys.webp)

On Windows the key is sealed for your user (DPAPI) in `config/keys.json` inside the app folder; on macOS and Linux that file can only be read by your user. It is never shown back, not even to the CLI or MCP tools: they see the last four characters. A variable such as `YMIRLAND_KEY_MAPTILER` wins over the saved key and is never written. Each extract lists its sources in `metadata.json` (`sources`, `credits`). Keyed providers have their own terms: read them before you publish a game or a map that uses their data. The MapTiler Cloud terms (read on 2026-12-22) forbid exporting map content without a written agreement and limit the free plan to non-commercial use.

With an OpenRouter key, `ymirland-cli generate-texture road_cobblestone --subject "grey granite setts, wet"` (or the MCP tool `generate_texture`) asks an image model for the material, makes it tileable and writes `textures/road_cobblestone/albedo.png` and `normal.png` in the app folder. Copy that folder next to city.json and the Unity importer uses it. Each call is billed to your OpenRouter account.

## Related

- [Map sources](sources.md)
- [Add your own map source](own-sources.md)
