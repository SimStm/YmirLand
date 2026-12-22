# Unreal Landscape

1. Extract the full ZIP. From its unreal folder run **python landscape.py ../LandscapeImport**. Python 3 needs no extra packages. Use a dedicated folder. The script checks the grid and stages the R16, three PNG weights and JSON in stable paths.
2. In Landscape mode choose Import from File and select LandscapeImport/height.r16. Set the square resolution to vertices, section size to 63, sections per component to the square of sections_per_component_axis and component count on both axes to components_per_axis.
3. Apply scale_xyz_cm values without rounding to integers. Align the first vertex to first_vertex_cm. For a centred grid use center_cm. Y increases southward. Leave vertical origin at zero. Check a known landmark before changing Flip Y.
4. Use a landscape material with soil, rock and snow weight-blended layers. Assign matching layer infos and import the three grayscale PNGs. Keep the original credits in manifest.json.
5. To refresh, run the script from the new export against the same LandscapeImport folder, then use Landscape reimport for the height and layers. The script refuses an incompatible grid or transform. Back up manual painting before reimport. No live editor connection.

[Landscape sizes and Z scale](https://dev.epicgames.com/documentation/unreal-engine/landscape-technical-guide-in-unreal-engine)
