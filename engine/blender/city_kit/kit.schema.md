# City kit contract v1

The root of kit.json is an object with a modules array. Example entry for the default build

```json
{
  "style": "residential_lowrise",
  "type": "wall_plain",
  "width": 3,
  "height": 3,
  "depth": null,
  "lod": 0,
  "file": "residential_lowrise/kit.fbx",
  "glb": "residential_lowrise/kit.glb",
  "object": "residential_lowrise_wall_plain_3000_L0",
  "materials": ["facade_brick_red"],
  "triangles": 12
}
```

Paths are relative to kit.json. Each file is a library. Resolve the exact object name, use the ordered
material slots and choose one LOD. Fall back to L0 when L1 is absent. L1 omits small details including railings.
Triangles count the entire object. Depth is null for panels and numeric for footprint assets.

## Coordinates and assembly

Metres, scale one. Blender authors width along X, inward depth along Y and height along Z.
Both exports are Y-up. GLB stores X right and Z inward. FBX compensates for Unity's X reflection on import.
In Unity the facade plane starts at the lower left exterior corner, extends along +X and faces -Z.
The solid wall extends 0.14 m inward. Sills, frames, balconies and awnings project outward.
Do not recenter by the mesh bounds. Import GLB with a conversion preserving the stated local axes.

Walk the outer loop with the interior to the left on the XZ plan (X right, Z up on paper).
For unit tangent (dx,dz), map local X to (dx,0,dz) and local Z to (-dz,0,dx).
Start consecutive runs at the same polygon vertex. Exterior planes meet directly for convex and reflex
corners without a dedicated corner piece. Backing solids may intersect inside convex corners.
Avoid projecting accessories near tight concave turns. There is no automatic miter or collision trimming.
Split each run into 6, 3 and 1.5 m bays. For off-grid lengths the caller must supply a cut plain filler
with UVs adjusted to the remaining metres. Never round consecutive endpoints independently.

Use wall_plain and wall_window on any level, wall_door only on the ground floor.
Use storefront for a whole 3.6 m commercial ground floor. Stack by adding the actual story height
with no level cap. A mixed block starts at 3.6 m then repeats 3 m. Office walls are 3.6 m,
industrial walls 6 m, all other walls 3 m. Balcony replaces a window bay on residential_lowrise,
residential_tower and commercial_mixed. House and generic_fallback also provide the standard panel set.
Place floor_trim (0.21 m) as an overlay slightly outward across a seam, not as an additional story.
Place parapet (0.6 m) on a bare deck only.

## Roofs and houses

roof_flat includes its perimeter lip. roof_gabled and roof_hipped have a ridge along X.
roof_skillion rises toward +Z. The pitched roof solids extend 0.24 m past the footprint.
The supplied roof modules cover 12 by 9 m. Call roof(width, depth, kind, material) in generate.py
to build other rectangles, using flat, gabled, hipped or skillion.
Width and depth describe the footprint before overhangs. Height includes the ridge.
villa, cottage and townhouse include the entire shell and roof, with the pivot at the front left
footprint corner. They are exterior props. The street fixture uses separate flat caps for its L and
chamfered plans. Arbitrary polygon roof generation is outside this rectangular library.

## Surfaces

UV0 uses an orthonormal basis per planar face, including slopes, at one repeat per metre.
Phases can restart at module boundaries. The fallback palette uses these case-sensitive slots

- facade_brick_red, facade_plaster_light, facade_concrete, facade_glass_curtain
- window_glass, window_frame, window_interior, door_wood, storefront_metal
- roof_tiles_clay, roof_shingles, roof_flat_gravel, roof_metal_sheet
- industrial_metal_siding, trim_concrete

Glazed panels have four wall sections around each opening. Assembled houses use a solid core instead.
For windows, storefronts, balconies and curtain-wall panes, window_glass spans -72 to -62 mm along inward depth
and window_interior spans -12 to -4 mm. Both sit outside the wall so a retained building shell cannot hide the
backing. Doors keep a solid wall.

Components are closed solids with deliberate intersections. The assembled asset is not a Boolean union.
No interiors, transparent openings, physics colliders or lightmap UVs are supplied.
