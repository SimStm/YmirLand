# One giant building no longer stops a city import

Importing 2 km of central São Paulo failed with "Large footprint": one block (osm:way/8100248) needs more than 5,000
window modules, and the modular importer refused the whole city.

Such a building now keeps its plain mass, whose walls already have windows drawn on them for the distant level
([building-lods](../building-lods/README.md)), and the Console names it. All others keep their modules.

## Checks

- Central São Paulo in Unity 6000.6.10f1: 6,815 buildings import, save and reopen; one has painted windows. Looked at in a render.
- Synthetic city: all checks pass.
- Also imported with modular buildings, without failures: Ouro Preto (351 buildings), East Montpelier (612), a highway junction
  in São Paulo (11,043, 3.3 km) and Curitiba (9,251, 5 km).
