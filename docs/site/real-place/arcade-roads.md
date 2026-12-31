# Optional: roads with Arcade Road Builder

If you have Arcade Road Builder, use it for the roads of the same place: lanes, intersections, sidewalks, lamps and bridges. It is a separate product, sold separately, and nothing else in this guide needs it.

## TL;DR

1. Have Arcade Road Builder in the project. It is [coming soon](../about/arcade-road-builder.md) and not part of YmirLand.
2. In **Import**, choose **Arcade Road Builder** and turn on **In Parts**.
3. Click **Import World**. The terrain comes and the **Import Map** window opens.
4. Set **Roads per Part** and click **Import Roads**.
5. Back in the **Terrain Builder**, click **Import What Is Missing**.

![The same place with the roads of Arcade Road Builder](/images/ui/place-arb-air.webp)

## Do you need this page? {#need}

| You have | Do this |
| --- | --- |
| only YmirLand | skip this page. [Step 2](import.md) builds simple roads, for free |
| YmirLand and Arcade Road Builder | follow this page **in place of** the import of step 2 |
| a world with simple roads, and the asset now | start a new scene with the same export, and follow this page |

The export of [step 1](export.md) is the same for both.

## Choose the roads {#choose}

1. Do [Install the package](import.md#install), [Prepare the scene](import.md#scene) and [Choose the export](import.md#choose), as in step 2.
2. In **2. Roads**, choose **Arcade Road Builder**.
3. Set the fields of the table.
4. Choose the buildings, the trees and **Split into Tiles**, as in [step 2](import.md#options).

| Field | Value | What it does |
| --- | --- | --- |
| **Footways and Paths** | on | also builds footways, paths and steps |
| **Sidewalks and Objects** | on | sidewalks, lamps, benches, traffic lights and signs |
| **Street Look** | **Automatic** | the style of the country, read from the map. Sintra gets **Europe** |
| **In Parts** | on | divides the roads into scenes, so that you can open some tiles alone later |

![Import, with Arcade Road Builder and In Parts](/images/ui/place-arb-import.webp)

Without **In Parts**, the roads are one network. It is simpler, but the world then opens for editing only as a whole.

## Import the roads {#roads}

1. Click **Import World**. The terrain appears, and the **Import Map** window opens with your choices.
2. Check that **Import in Parts** is on.
3. In **Roads per Part**, type `500`. The line below says about how many parts it gives.
4. Click **Import Roads** and wait.
5. When it says that all parts are saved, close **Import Map**.

![Import Map, with 500 roads per part](/images/ui/place-arb-map.webp)

| Size of the map | **Roads per Part** |
| --- | --- |
| up to 5,000 roads | 500 |
| 5,000 to 20,000 | 1,000 to 2,000 |
| more | 4,000, the usual value |

Fewer roads in each part need less memory and open fewer tiles together. With the usual 4,000, this example is a single part.

## Import the rest {#rest}

1. Go back to the **Terrain Builder**. **2. Roads** says **In the scene.**
2. Click **Import What Is Missing**. Buildings and trees come onto the ground that the roads shaped, and the world is split.
3. Save the scene.

![A street of the example, with Arcade Road Builder](/images/ui/place-arb-street.webp)

The tiles get finished copies of the roads. The game does not need the parts, so do not add their scenes to the build.

## You are ready when {#ready}

- **Import Map** says that all the parts are saved;
- **World** says **Split into 16 tiles** and **The tiles are up to date**.

Next: [Edit the world](edit.md).

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Arcade Road Builder** is grey in **2. Roads** | the asset is not in the project | import it, or choose **Simple** |
| There is no **In Parts** | the asset is an older version | update it, or import the roads in one piece |
| The import stopped halfway | it was cancelled, or Unity closed | open the scene and click **Continue Import** in **Import Map** |
| "Not enough memory" | each part is too large | lower **Roads per Part** |
| **Edit Selected Tiles** opens many more tiles | a part of the roads lies under all of them | in a small place this is normal. For less, import again with fewer **Roads per Part** |
| Streets in the style of another country | the place is close to a border | choose the country in **Street Look** before you import |

## Related

- [Arcade Road Builder, coming soon](../about/arcade-road-builder.md)
- [A real place in Unity, step by step](index.md)
- [Memory for large maps](../about/arcade-road-builder.md#memory)
