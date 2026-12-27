# World relief: Copernicus

A second world relief, for places where the default one is wrong or out of service.

## TL;DR

1. In **Real map**, set **Elevation** to **Copernicus GLO-30 · AWS**.
2. Click **Import area**.
3. Remember that heights include trees and buildings.

## World relief from Copernicus DEM {#copernicus}

Copernicus DEM GLO-30 covers the world at about 30 m, from the public AWS bucket, with no key.

1. In **Real map**, set **Elevation** to **Copernicus GLO-30 · AWS**. The tile zoom goes up to 14.
2. **Import area**. Only the parts of the files that the area needs are downloaded, and they are cached.

It is a **surface** model: tree crowns and buildings are part of the heights. In a city or a forest, the ground is lower than what you get; with roads and buildings on, [the hills under tall buildings are taken out](buildings.md#bare-ground). The ocean is 0 m. A few countries (Armenia and Azerbaijan among them) are not released at 30 m; YmirLand uses the 90 m model there.

Terrarium stays the default. In the same São Paulo area the two agree closely (correlation 0.96); Copernicus is 5.7 m lower on average and reads 733 to 822 m, against 739 to 835 m.

The licence asks for this notice, which YmirLand adds to the metadata and shows on the view: "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". The organisations in charge of the Copernicus programme do not incur any liability for its use.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Hills where there are only buildings | Copernicus measures roofs and tree tops | leave **Take buildings out of the relief** on |
| The relief has little detail | the data has a point every 30 m | use a national source from [Map sources](sources.md) |

## Related

- [Map sources](sources.md)
- [When a map service is down](fallbacks.md)
