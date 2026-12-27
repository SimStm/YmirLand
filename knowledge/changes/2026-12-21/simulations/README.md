# Terrain simulation and parameter controls

Twelve new graph operators, arithmetic variables and per-node grid caps. Existing graphs keep their original operations. Simulation steps are dimensionless. No physical calibration or persisted solver checkpoint. Graph parameters are included in the embedded project and resolved before cache lookup. Inspect the sorted profile for evaluated intensity and resolution.

Run pytest, the web build and tests, docs checks and the gallery commands in knowledge/product/verification.md. Use tests/test_simulation.py for closed boundaries, mass, competition and tracer transport. Use tests/test_parameters.py for expression errors and mixed grids.
