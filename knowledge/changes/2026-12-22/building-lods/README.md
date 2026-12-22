# Distant level of detail for modular buildings in Unity

A 2 km view of São Paulo drew all 35 million triangles of its facades in every frame.

- `Distant.cs`: every modular building gets an LODGroup with two levels. The second one is the plain mass that already
  stands behind the facade, with its roof and foundation, so it adds almost nothing to the import.
- The windows of that level come from one 256-pixel texture per kit style, drawn from the position of the glass in the
  style's own module. Wall UVs count bays and storeys, so each painted window sits where the real one is.
- The wall takes the mean colour of its finish and tint. With Lit Windows on, the same texture has lit rooms; they are
  not the same rooms as in the near level.
- The switch is about 150 m from the walls with a 60 degree camera and LOD Bias 1. The last level is never culled.
- A building walled in by neighbours on every side has no facade, and so no LODGroup.

Not done: roads and terrain are unchanged, and distant buildings are not merged, so each still costs two or three draws.

## Checks

- São Paulo (9,272 buildings) in Unity 6000.6.10f1: `RealGridCheck` passes. All facades are 35.2 million triangles in 86,586
  submeshes; the distant level is 0.38 million in 22,892. 17 buildings have no facade.
- Overview frame, 1600 x 1000 with shadows, median of 7 taken in turns: 824 ms with every facade, 239 ms with the distant
  level (2,214 and 442 ms in a run with the computer busier). This is an off-screen editor render, not a game's frame rate.
- Same views in both levels: the overview differs by 2.9/255 on average, a tower at 160 m by 5.9/255, with the same mean
  brightness.
- Synthetic city: all checks pass, with two levels on all 45 buildings and lit windows in the distant one.
- Python suite: 553 passed.
- URP 17.6: the synthetic city imports with URP Lit distant materials; mean brightness 133.6 near and 135.2 far by day,
  17.8 and 21.3 by night. Lit windows are brighter and more orange in the distant level there. HDRP was not run.
