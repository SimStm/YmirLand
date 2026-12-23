# Height files from other terrain tools

`read_height_file` reads Terragen `.ter`, Esri `.asc`, SRTM `.hgt`, TIFF (16-bit or float), square raw grids and 16-bit PNG
into a `heightfile` node, with metres and width when the file has them. Drop the file on the graph or choose it in
Properties. Non-square grids keep the middle; gaps are filled from around.

Only formats with a public description. **The app does not read project files of other terrain tools.**

Checks: `tests/test_height_files.py`, 20 tests with files made by the test itself.
