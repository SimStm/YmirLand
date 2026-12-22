# Trees with an impostor keep their height

- Unity measured a tree over all its LODs. An AskrGarden impostor card has wider bounds on purpose, so a 14 m tree came
  out 10.5 m high. The first LOD alone gives the size now.
- The guide says how to plant thousands of trees: an AskrGarden export with the impostor, its Unity package (URP or
  HDRP) and the `_Tree` prefab. The example package keeps the plain FBX, which also works in the Built-in pipeline.

## Checks

URP 17.6, Unity 6000.6, San Francisco with 4,003 trees, no buildings, 1920 x 1080 (`out/TreePerf`, not committed).
Heights 7.0-14.0 m as in `city.json`, with and without the impostor. Triangles of the visible trees, LOD0-2 switch at
0.6 / 0.3 / 0.12 of the screen height for the impostor prefab:

| View | Plain oak, 3 LODs | With impostor |
| --- | --- | --- |
| Street, 661-664 trees | 3.62 M | 0.76 M |
| From the air, 3,679-3,693 trees | 14.85 M | 0.06 M |

The oak of the AskrGarden library (textured; its impostor is off by default, so export it with `--impostor`) gives the
same counts. With its own switch heights the impostor only starts at 2 % of the screen: 12.29 M from the air.
That was a defect of AskrGarden 1.5.1, fixed there (its bundle `impostor-switch-size`): a new export switches at 12 %
with no change by hand, 0.06 M from the air and 0.94 M from the street. Frame times varied by a factor of two between equal runs, with other programs on the GPU, so they
prove nothing. Renders compared: same shape, the impostors slightly lighter.

`CityGridCheck` and `RealGridCheck` measured trees over all LODs too; they now use the first one, with the same
tolerances. Synthetic city (58 oaks) and San Francisco (4,003 trees, 3,746 buildings) passed.
