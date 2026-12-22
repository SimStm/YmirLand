# Pitched roofs on near-rectangular footprints

Before, only footprints with exactly four corners got a gabled, hipped or skillion roof. Mapped buildings often have
small notches, bays or extra vertices, so most of them stayed flat.

`city.json` buildings with a pitched `roof_shape` now carry `roof_frame`: the four corners of the footprint's minimum
rotated rectangle. The conditions:

- a single ring, with no courtyard;
- the footprint fills at least 85% of the rectangle;
- every side is at least 3 m;
- the rectangle stays inside the frame, because the Unity importer rejects coordinates outside the terrain.

The Unity importer (`Facades.Corners`) places the roof module on `roof_frame`. Notches and bays sit under the eaves.
Files without the field keep the old four-corner rule. Orthogonal footprints (L, T, U) get `roof_frames`. The axes come from the longest wall, because the minimum rectangle of
the hull turns diagonal for T shapes. Strips between the distinct x coordinates are merged when their spans match.
The result is accepted when it has at most four pieces, sides of 3 m or more and covers the footprint within 8%. Each
piece gets its own roof module. Hips or gables meet at the junction without a modelled valley. Other footprints stay
flat.

## Checks

- `pytest tests/test_city.py`: notched rectangles, an L shape, a thin box, a courtyard, flat roofs, a frame in metres
  and the frame-edge guard. Full suite: 312 passed.
- `CityGridCheck` (Unity 6000.6.10f1, batch mode): the synthetic fixture now notches 9 of its 18 pitched buildings.
  Result: `YMIR_CITY_ROOFS 3 variants, 9 on notched footprints` and `YMIR_CITY_PASS 45 buildings …`. The roof bounds
  match the rotated rectangle, notch included. Picture: `out/CityGrid/Notched.png`.
- With 9 more buildings turned into Ls: `YMIR_CITY_ROOFS 3 variants, 27 on notched footprints, 9 split into
  rectangles`. Picture: `out/CityGrid/Split.png`. The T shape is tested at four rotations in pytest.
