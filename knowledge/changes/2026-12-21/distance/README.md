# Distance-based preview detail

The optional selector changes triangle indices on 16-cell patches, preserving all perimeter vertices. A pixel tolerance estimates projected vertical error. Hysteresis limits switching near boundaries. Overhangs keep their fixed geometry.

Run npm --prefix web test and node scripts/docs_screenshots.mjs --lod. A 513² scene used 65,920 triangles at rest and 69,760 after zooming, out of 524,288. The browser compared two 2K PNGs byte for byte and checked restoration. Counts measure geometry, not frame rate.
