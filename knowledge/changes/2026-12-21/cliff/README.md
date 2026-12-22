# Lateral displacement

YL-016 adds a Cliff preset and a side camera. Final Surface nodes can displace vertices along a compass direction using an elevation ramp and optional mask. Raster and native heightfield exports stay unchanged. Adaptive residuals use both horizontal and vertical errors. Full PLY rows stream into the archive.

Run `python -m pytest tests/test_displacement.py` and after building web run `node scripts/docs_screenshots.mjs --cliff`. Check the inspector, silhouette and project reload. The local out/Cliff sample exposes the adaptive cap of 200 rows and columns. The 8 m target is missed at 69.78 m maximum error. All 263169 PLY elevations match the exported 513 square field. Extreme settings can create intersections. No external importer certification.
