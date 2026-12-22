# City kit

MIT, see [engine license](../../LICENSE.md). This offline asset generator uses Blender 5.3 and its bundled Python.
No add-ons, source models, textures or network calls are required by the generator.

From the repository root in PowerShell, with Blender on PATH, run

```powershell
blender -b --factory-startup --python-exit-code 1 --python engine/blender/city_kit/generate.py -- --width 9 --depth 7.5 --levels 2 --roof gabled
```

The dimensions in metres (minimum 3 each) and positive integer level count apply to all three houses.
The roof option controls the villa. The cottage and townhouse keep their hip and shed roofs.
Use `--skip-preview` for geometry checks or `--output PATH` for a separate catalogue.
Rebuilding replaces generated files with the same names. Whole-building previews use Cycles.
Each style has a spaced inspection library in kit.blend and two export libraries with all origins at zero.
Select individual children by name from [the catalogue](kit.schema.md) before placing them.

Blender checks each convex component for manifold edges, consistent outward normals, unique faces,
used vertices and UVs. It checks facade extents to 1 mm and enforces 500 triangles per panel.
Read validation.json after a successful exit. An interrupted build can leave older reports.

## Unity regression

With the default output directory and Unity 6000.6.10f1 installed and licensed, run

```powershell
./engine/blender/city_kit/check.ps1 -Unity "C:/Program Files/Unity/Hub/Editor/6000.6.10f1/Editor/Unity.exe"
```

The script creates or reuses only out/city-kit/UnityCheck. Close that project before running.
It imports FBX files, checks transforms, dimensions, normals, UV counts, triangles and material names,
then assembles a street in an unsaved scene and checks edge closure. It needs a graphics device.
Look for CITY PASS in unity.log and inspect unity-street.png. The error counter covers the test method.
Check the full log separately for startup and importer diagnostics. GLB is an alternative export,
not exercised by this Unity test. The test street uses default house dimensions for framing.
