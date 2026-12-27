# Add your own map source

Use the relief or the photos of your city, your state or a company you have a contract with.

## TL;DR

1. Put the rectangle on a place the service covers.
2. Choose **Your map sources…** and paste the address of the service.
3. Write the credit line and confirm that its terms allow export.
4. Click **Test and save**. The source is selected at once.

## Add your own map source {#own-sources}

Many cities and agencies publish photos and relief that YmirLand does not list. Add their service once and use it like the others.

![Your map sources, with a service that answered](/images/ui/own-sources.webp)

1. Put the box over a place the service covers. The test uses the centre of the box.
2. In **Real map**, choose **Your map sources…**.
3. Fill in **Name**, what it **Gives** (imagery or elevation) and the **Service**:
   - **Tiles (XYZ)**: an address with `{z}`, `{x}` and `{y}`, or `{-y}` when rows count from the south;
   - **WMS**: the address of the service and the name of the **Layer**, as listed in its GetCapabilities document.
4. For elevation, tiles hold metres as colours: choose **Terrarium** or **Terrain-RGB**. A WMS must send a GeoTIFF with heights in metres.
5. If the service needs a key, write `{key}` in the address where it goes and fill in **Key**.
6. Write the **credit line** its licence asks for, confirm that its terms let you download and export the data, and choose **Test and save**. Nothing is saved when the service does not answer.

The new source is selected at once, and it can also be a fallback. Where it has no tiles, Sentinel-2 or Terrarium fills in. Past its **deepest zoom**, its tiles are enlarged.

**The rights are yours to check.** Many commercial services (Google Maps, Mapbox, HERE and others) forbid storing or exporting their data, even with a paid key. Your credit line and the date you confirmed the terms are saved with every area made from the source.

The key is sealed like the other API keys, only travels over HTTPS and is never shown again. Addresses on your computer or local network are refused, redirects included, and a system proxy is not used.

From the command line: `ymirland-cli add-source "My city" --kind imagery --service wms --url https://example.org/wms --layer ortho --credit "City of Example, CC BY 4.0" --rights --lat -23.5 --lon -46.6`, then `--imagery custom:my-city`. `list-sources`, `test-source` and `remove-source` manage them. MCP clients can use a source but not add one: a person has to confirm the terms.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Nothing is saved | the service did not answer in the centre of the rectangle | move the rectangle to a place it covers |
| Elevation comes out as noise | the colours of the tiles use the other encoding | change between **Terrarium** and **Terrain-RGB** |
| A local address is refused | for safety, only public HTTPS addresses are used | publish the service on a public address |

## Related

- [Map sources](sources.md)
- [Sources with an API key](keys.md)
