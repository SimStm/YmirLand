# Step 1: export the place from YmirLand

Choose a real place on the map, download its relief, streets, buildings and trees, and save a ZIP for Unity.

## TL;DR

1. Open **Real map** and search for the place.
2. Set **Side (m)** and choose **Large region**.
3. Set **One sample every (m)**, and **Over the relief** to **Streets, buildings, water and land use**.
4. Click **Import region** and wait.
5. Under **Saved regions**, choose the tiles and click **Unity**.
6. Extract the ZIP to a folder that will not move.

## Find the place {#find}

1. Open YmirLand and click **Real map**, at the top.
2. In **Place**, type `Palácio Nacional de Sintra` and press `Enter`.
3. Click the result. The map goes there.
4. In **Side (m)**, type `4000`. A square of 4 × 4 km appears.
5. To move the square, drag it. To change its size, drag a corner.

Search for a building or a square in the middle of the place, not only for the name of the town. `Sintra, Portugal` goes to an air base a few kilometres away.

## Choose what to download {#choose}

1. On the right, click **Large region**.
2. Set the fields of the table.
3. Read the plan below them: download, disk and time.

| Field | Value | What it does |
| --- | --- | --- |
| **Elevation** | **Terrarium · AWS** | where the relief comes from. It covers the whole world |
| **Imagery** | **Sentinel-2 · EOX** | where the picture of the ground comes from |
| **One sample every (m)** | `8` | the distance between two heights. Smaller is finer and larger to download |
| **Over the relief** | **Streets, buildings, water and land use** | what comes with the relief. Trees come with this choice only |
| **Narrowest road (m)** | `0` | leaves narrower roads out. `0` keeps all |

![The area and the choices of the example, in Real map](/images/ui/place-choose.webp)

**Large region** also works for a small area. Use it here because it writes the tiles of Unity straight from the measured heights.

## Download it {#download}

1. Click **Import region**.
2. Wait until every line has a check mark.

If a line fails, click **Continue**. Only what is missing is asked for again.

## Save the ZIP {#save}

The region is now under **Saved regions**, and stays there for the next time.

1. In **Unity tiles**, choose **4 × 4**.
2. In **Tile samples**, choose **257 × 257**.
3. Click **Unity**.
4. Read the path below the button. The ZIP is in `regions/<name>/exports`, in the [app folder](../guide/app-folder.md).
5. Extract the whole ZIP to a folder that will not move, such as `C:/Maps/Sintra`.

![The region saved, with the tiles chosen and the path of the ZIP](/images/ui/place-saved.webp)

## What is in the ZIP {#files}

| File | What it is |
| --- | --- |
| `unity/terrain.json` | the file you open in Unity |
| `unity/tiles/` | heights and picture of each tile |
| `unity/city.json` | roads, buildings and trees |
| `unity/Package/` | the package for Unity, to install without internet |

Do not move files out of the folder: Unity finds the others beside `terrain.json`.

## For a larger place {#larger}

| Side of the place | **One sample every (m)** | **Unity tiles** | **Tile samples** |
| --- | --- | --- | --- |
| up to 4 km | 4 to 8 | 4 × 4 | 257 × 257 |
| 10 km | 5 to 10 | 8 × 8 | 257 × 257 |
| 20 km | 5 to 10 | 16 × 16 | 257 × 257 |
| an island, 50 km or more | 20 | 16 × 16 | 257 × 257 or 513 × 513 |

- Tiles of 1 to 2 km are a good size for driving.
- **Streets, buildings, water and land use** goes up to about 0.8° × 0.8°. For more, choose only roads: see [Large regions](../maps/regions.md#roads).
- Do the 4 km example first. It shows in minutes whether your computer has room for more.

## The names in English and Portuguese {#names}

The pictures and this guide use the app in English. The button **EN** or **PT**, at the top right, changes the language.

| English | Portuguese |
| --- | --- |
| **Real map** | **Mapa real** |
| **Place** | **Lugar** |
| **Side (m)** | **Lado (m)** |
| **Large region** | **Região grande** |
| **Elevation** | **Relevo** |
| **Imagery** | **Imagem** |
| **One sample every (m)** | **Um ponto a cada (m)** |
| **Over the relief** | **Sobre o relevo** |
| **Streets, buildings, water and land use** | **Ruas, prédios, água e uso do solo** |
| **Narrowest road (m)** | **Largura mínima da rua (m)** |
| **Import region** | **Importar região** |
| **Saved regions** | **Regiões guardadas** |
| **Unity tiles** | **Blocos Unity** |
| **Tile samples** | **Amostras por bloco** |

## You are ready when {#ready}

- the folder you extracted has `unity/terrain.json` and `unity/city.json`.

Next: [Step 2: import the place into Unity](import.md).

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The map goes to another place | several places have the same name | type a building or a square of the place |
| **Incomplete**, or a line that failed | a map server did not answer | click **Continue** a little later |
| "Many road requests" | the area is large | choose a smaller area, or **Go on** |
| 0 buildings or 0 trees | **Over the relief** brought only roads, or nobody mapped them there | choose **Streets, buildings, water and land use** and import again |
| There is no `city.json` in the ZIP | **Over the relief** was **Nothing** | import the region again with roads |

## Related

- [A real place in Unity, step by step](index.md)
- [Large regions](../maps/regions.md)
- [Map sources](../maps/sources.md)
