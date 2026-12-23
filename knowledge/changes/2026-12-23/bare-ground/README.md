---
type: Change
title: False hills under tall buildings
description: Extracts with buildings take out the hills that towers leave in relief measured from above (SRTM, EU-DEM, Copernicus).
tags: [change, geography, city]
---

# False hills under tall buildings

In central São Paulo the Terrarium relief rises 60 m and falls again within 240 m: SRTM saw the roofs. Streets came out
with ramps above 100 % and tunnels 68 m deep. `extract_area` gains `bare_ground`, on by default, used with `vectors`.

- `ymirland/bare_ground.py`: a morphological opening with a disc of 120 m finds bumps narrower than it; they go only where
  buildings of 18 m or more stand within about 150 m. The opening alone would cut real hills (74 m in Ouro Preto).
- The height of the towers does not limit the change: maps miss many of them (439 buildings in 2 km of Berrini).
- Terrarium mixes surveys. Each tile names its own in the `x-amz-meta-x-imagery-sources` header, read once and cached.
  Bare-ground surveys (United States, Austria, Norway, New Zealand, United Kingdom) are left alone. If the header cannot be
  read the relief is not changed and `metadata.bare_ground.unavailable` says why.
- The city is derived from the cleaned heights, so buildings, roads and `datum_m` match the relief.
- Editor: **Take buildings out of the relief** in Real map, and the largest change under **Area ready**.

## Checks

Against the city's official spot heights (GeoSampa `ponto_cotado`, not stored here), after removing the median offset:

| Area of 2 km | Points | Spread before → after | Worst false hill | Ramp error between points 30–150 m apart |
| --- | --- | --- | --- | --- |
| Centro | 1,097 | 10.0 → 6.5 m | 66 → 23 m | 10.1 → 5.7 % |
| Paulista | 1,225 | 6.2 → 5.4 m | 34 → 22 m | 6.7 → 6.2 % |
| Berrini | 1,707 | 5.9 → 2.7 m | 57 → 13 m | 7.4 → 3.3 % |

Unchanged: Ouro Preto and rural Vermont (no tall buildings). Highway interchange: 0.5 % of the area by over 1 m.

## Limits

The numbers were chosen on these three areas, so expect a little less elsewhere. Around Paulista the avenue runs along a
real ridge with towers, and its worst point below the official height went from 15 to 24 m.

## Drive test

A car (Arcade Vehicle Driver) followed the same four routes, 3.7 km in all, through 1.1 km of central São Paulo at up to
35 km/h, on roads built by Arcade Road Builder. Every route reached its end on both reliefs.

| Route | 95th percentile ramp before → after | Share above 20 % before → after |
| --- | --- | --- |
| 1 | 49 → 21 % | 30 → 6 % |
| 2 | 29 → 16 % | 24 → 0 % |
| 3 | 29 → 14 % | 15 → 0 % |
| 4 | 28 → 14 % | 14 → 0 % |

Route 1 passes under viaducts and the measure takes the highest surface, so part of its share is not the street. The
drive test added building colliders of its own: imported buildings have none.
