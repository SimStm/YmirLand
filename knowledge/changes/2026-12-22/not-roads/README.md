# Stations, platforms and unbuilt roads are no longer drawn as roads

OpenStreetMap uses the `highway` tag for more than roads. Outlines of bus stations and rest areas, platforms, passages
inside buildings and roads under construction arrived in `roads` of city.json, and the engines paved them 5 m wide.

`NOT_ROADS` in `ymirland/city.py` leaves them out. A way that is also a building or water keeps that part. Extract an
area again to update an existing city.json.

## Checks

- In the maps extracted for the road tests, 110 of 9,358 lines in Curitiba and 26 of 2,708 in central São Paulo were such ways.
- `test_stations_platforms_and_unbuilt_roads_are_not_roads`; whole Python suite: 554 passed.
