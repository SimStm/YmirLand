# OBJ input, adaptive meshes and USDA export

Run pytest tests/test_mesh.py and python scripts/check_mesh.py with optional trimesh 5.2.5 and usd-core 26.11 in an isolated environment. The latter writes a local fixture to out/mesh. The 257-square mountain over 1024 m at 5 m target used 38,808 vertices and 76,830 triangles. Maximum measured vertical error after OBJ reimport was 4.647 m. Both readers checked vertex positions, orientation and connectivity. No claim of native DCC plugin support.

A uniform build remains the default. Error is measured on grid samples, excluding PNG quantization before mesh generation. The adaptive budget can miss the target and reports it.
