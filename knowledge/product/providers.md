---
type: Reference
title: Data providers
description: Usage policies and attribution of the geographic services the app contacts.
tags: [maps, licences, attribution]
---

# Geographic inputs

Use [Nominatim](https://operations.osmfoundation.org/policies/nominatim/) for deliberate occasional public place
searches only. Never autocomplete or batch. The one request per second limit applies across all installations.
Local throttling cannot ensure that. Resolve aggregate traffic before distributing to a wider audience.
Use [Overpass](https://dev.overpass-api.de/overpass-doc/en/preface/commons.html) within a small bounding box.
Keep [ODbL](https://www.openstreetmap.org/copyright) attribution and review share-alike for derived databases.
[EOX](https://cloudless.eox.at/documentation/faq) 2016 only, CC BY 4.0. No bulk prefetch. Review endpoint fair use before release.
[AWS](https://registry.opendata.aws/terrain-tiles/) heights require regional [source credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
Keep the original ZIP and metadata. Review applicable regional notices before redistributing outputs.

## Simulation reference

[SideFX HeightField Erode](https://www.sidefx.com/docs/houdini/nodes/sop/heightfield_erode.html), reviewed via Firecrawl.
Separate rainfall input, weathering and transported solids. Compare a closed inclined plane and an open drainage basin.
Track integrated elevation change, suspended mass and boundary flux separately. The current thermal pass models
only downhill material relaxation. No hydraulic solver is implied.
