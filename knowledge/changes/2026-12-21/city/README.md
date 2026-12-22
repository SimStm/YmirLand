# City v1 and Unity massing

Vector-enabled geographic exports include the original OSM response and a normalized city.json. The optional canvas overlay shares the raster crop. Shapely 2.1+ clips geometry and triangulates roofs with courtyard holes. The Unity adapter uses the selected grid's frame identifier and terrain heights.

Run python -m pytest tests/test_city.py tests/test_features.py, then node scripts/docs_screenshots.mjs --city. The offline provider fixture returns 44 buildings, six road segments, 20 trees, a park and a stream. Run python scripts/city_grid.py and CityGridCheck.Run in out/CityGrid/Check. This synthetic scene adds one courtyard and a sloping DEM. The test reloads the scene, checks all 45 foundations against terrain colliders and validates roof area, orientation and frame rejection.

Use out/CityGrid/City.zip for the synthetic example. Copy out/CityGrid/City.png to out/visual/cityUnity.png for the visual gallery. No live services are called by these checks.
CityGridCheck also imports six straight surface roads, checks plan lengths within 1%, tests pavement vertices against terrain colliders and verifies spline persistence. Use out/visual/roadsUnity.png for this capture.
Run scripts/city_grid.py --materials for the local asphalt test. The importer reads textures/road_asphalt_new/albedo.png beside city.json. UVs repeat every four metres. CityGridCheck checks the texture asset and UV length after reload.
The materials fixture now tests four road materials with albedo, normal, occlusion and metallic/smoothness maps. Mixed road types use a 3 cm separation per priority level. Mesh intersections remain unmerged.
Place an AskrGarden english_oak FBX in out/CityGrid/Vegetation/export/english_oak.fbx before running city_grid.py. CityGridCheck validates 20 linked instances, seven-metre height and collider contact after reload. The smoke test uses the default height and one species.
Use scripts/city_grid.py --materials --kits with seven local out/city-kit style directories. CityGridCheck verifies all seven styles, persistent facade meshes and original courtyard geometry after scene reload. The example uses flat roofs and solid finishes.
The roof fixture checks three pitched profiles and 36 wooden entrances after reload. Industrial entrances lack the wooden slot and are excluded from this geometry assertion.
CityGridCheck reloaded 13 building finishes with four persistent texture assets per finish in the built-in render pipeline. The fixture ships 14 building sets and four road sets. Windows remain opaque.

Optional forest fill passed the isolated CityGridCheck using scripts/city_grid.py --materials --kits. The synthetic four-tile scene retained 57 linked oaks after reload, including 37 generated points. See out/CityGrid/Forest.png. Real woodland density and species remain unverified.
