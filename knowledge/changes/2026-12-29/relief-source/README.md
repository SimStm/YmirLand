---
type: Change
title: Relief of USGS and IGN near the sea
description: The mountains of an island keep their height, and the false peaks and holes at the coast are gone.
tags: [change, maps, elevation]
---

# Relief of USGS and IGN near the sea

- **Blurred islands.** `destair` repairs sources that repeat rows. It took the flat sea for repeated rows and blurred the whole island. It now looks only where there is relief.
- **False heights at the coast.** The USGS server answers with sparse TIFF files: a block of open sea has offset 0 and no data. The decoder then read the header of the file as heights. `geography.py` finds those blocks (`absent_blocks`) and treats them as no data.
- **IGN.** The service blends its "no data" number, -99999, with the shore. Samples mixed with the marker are taken out (`mixed_with_marker`).
- **Terrarium.** It has threads of samples thousands of metres deep where two surveys meet at a coast, also a "no data" marker blended with the shore. `mend_tears` gives them the height of their rim; a wide sea floor stays. The same marker makes single peaks, up to 32,767 m: `cut_spikes` lowers one or two samples in a row that rise steeper than any mountain.
- **False land in the sea.** Off a steep coast Terrarium has a sea floor of about 2 km a sample, and the land spreads into the water in square steps, over 100 m high at times. `clear_sea` asks Copernicus, which has the sea at exactly 0, and lowers to 0 what Terrarium has above it there. Only blocks that touch the level of the sea ask.
- **Notice.** With `compare_relief`, which the page uses, the import compares the relief with Terrarium over land and warns when they differ a lot.

## Checks

| Area | Before | After |
| --- | --- | --- |
| Oahu, 70 km, highest | 967 m | 1209 m (the mountain is about 1227 m) |
| Oahu, lowest | -387 m | 0 m |
| Oahu, mean slope on land | 3.9° | 8.4° (Terrarium 9.2°) |
| East coast of Oahu, 10 km, highest | 2824 m | 847 m |
| Mount Kaʻala, 5 km, land only | 1232 m | 1232 m |
| Nice, IGN, lowest | -8945 m | -3.5 m |
| Isle of Man, Terrarium, lowest | -16,709 m (699 samples) | -82 m |
| Japan, 240 m a sample, Terrarium, highest | 32,767 m | 3,715 m (Fuji) |

`tests/test_relief_source.py` uses small local files: an island with a flat sea, a missing block, a hole.

## Trap

Terrarium has the sea floor and the others have a flat sea: compare them on land only. Its tiles also meet with a small step of their own (Isle of Man: 0.7 m on average across a tile border, 0.4 m beside it): it is in the files, not in how they are joined.
