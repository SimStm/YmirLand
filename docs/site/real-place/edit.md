# Step 3: edit the world

Open some tiles of the split world, change the ground and add your own objects, and bring the changes into the game.

## TL;DR

1. Open the scene and choose **Tools → YmirLand → Terrain Builder**.
2. Click the tiles you want on the map.
3. In **World**, click **Edit Selected Tiles**.
4. Change the ground, the roads and the objects.
5. If there are objects of yours in the list, click **Bring In**.
6. Click **Update Tiles**.

## Open some tiles {#open}

1. On the map of the window, click a tile. `Ctrl` or `Cmd` adds another.
2. Read the line under the buttons: it says what will open.
3. Click **Edit Selected Tiles**. The open tiles turn green on the map, and appear in the **Scene** view.

![Two tiles open for editing](/images/ui/place-part.webp)

To change everything, click **Edit Whole World** instead. Two tiles of the example open in about 5 seconds.

| You want to… | Open |
| --- | --- |
| add objects, or change some roads or houses | some tiles |
| use the terrain brushes of Unity | some tiles |
| use **Heights**, **Seams**, **Textures** or **Import** | the whole world |

## Change it {#change}

- **Ground**: select a tile and use the brushes of the **Terrain** component.
- **Objects**: move, delete or add them in the **Scene** view, as in any scene.
- **Simple roads**: select a road and move the points of its **Spline Container**.
- **Roads of Arcade Road Builder**: use the tools of the asset, if you have it.

## Add your own objects {#objects}

1. Drag your prefabs into the scene, onto the ground.
2. Put them in an empty object with a clear name, such as `My Props`. The name becomes a group with [its own distance](play.md#distances).
3. In **World**, look at the list of objects that stand on the terrain without being part of it.
4. Mark the ones that belong to the world and click **Bring In**.

Objects that you do not bring in stay loaded all the time. Leave out the player, the cameras and the sun.

## Bring the changes into the game {#update}

1. Click **Update Tiles**. It saves, and makes again only the tiles that changed.
2. Read **World**: it must say, in green, **The tiles are up to date**.

![Tiles in orange: older than the editable world](/images/ui/place-older.webp)

| Colour of a tile | Meaning | What to do |
| --- | --- | --- |
| none | the game has your last changes | nothing |
| green | open for editing | work on it |
| orange | older than the editable world | click **Update Tiles** |

To stop without updating, click **Close Without Updating**. Your saved changes wait, and the tiles stay orange until you update.

## You are ready when {#ready}

- no tile is orange, and **World** says **The tiles are up to date**.

Next: [Step 4: set the distances and play](play.md).

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Edit Selected Tiles** is grey | no tile is selected, or the world opens only as a whole | click a tile, or read the reason under the buttons |
| More tiles open than you selected | the same roads shape all of them | go on: only what you change is updated |
| My change is not in the game | the tiles are older than the editable world | click **Update Tiles** |
| My object shows without ground around it | it is outside the world | open its tile, mark it and click **Bring In** |

## Related

- [Edit a split world](../export/unity-edit-tiles.md), with every rule
- [A real place in Unity, step by step](index.md)
- [Terrain Builder in Unity](../export/unity-builder.md)
