# Edit a split world

Open a world that was split into tiles, whole or only a few tiles, change it, and bring the changes into the game.

## TL;DR

1. Open the scene of the world and choose **Tools → YmirLand → Terrain Builder**.
2. Click the tiles you want to change on the map.
3. In **World**, click **Edit Selected Tiles**. For everything, click **Edit Whole World**.
4. Change the ground, the roads and the objects.
5. Click **Update Tiles**.

## The two sides of the world {#sides}

The game loads the **tiles**. You work on the **editable world**, which is kept beside them and never goes into the game. **Update Tiles** makes the tiles again from the editable world. **World** always says how the two stand:

| What it says | What to do |
| --- | --- |
| The tiles are up to date | nothing |
| There are changes that are not saved | click **Update Tiles**: it saves them too |
| Some tiles are older than the editable world | click **Update Tiles** |
| Another version made these tiles | click **Update Tiles** once, and from then on it knows |

On the map, open tiles are green, and tiles older than the editable world are orange.

## Edit some tiles {#some}

A few tiles open fast and take little memory, however large the world is.

1. Click a tile on the map. `Ctrl` or `Cmd` adds one, and `Shift` takes the rectangle up to it.
2. Read the line under the buttons: it says how many tiles open.
3. Click **Edit Selected Tiles**.

![Two tiles open for editing](/images/ui/unityWorldPart.webp)

- Use the terrain brushes of Unity, move and add objects, and edit the roads that are open.
- Roads of Arcade Road Builder in parts open by themselves. A part shapes all the ground under it, so the other tiles under it open too.
- Where a road goes on in a part that is closed, leave its last point in place. The rest of the road can change, and both sides still meet.
- The border of a closed tile follows the open one beside it, so no crack appears.
- **Heights**, **Seams**, **Textures** and **Import** work on the whole ground. Open the whole world for them.

## Edit the whole world {#whole}

Click **Edit Whole World**. All the tools of the Terrain Builder work, as before the split.

Some worlds open only this way, and the window says why:

| Why | What to do |
| --- | --- |
| The roads are one network of Arcade Road Builder | to edit by tiles, import the roads again with [In Parts](unity-streaming.md#large) |
| Some objects point to objects on other tiles | take those links out, for example by finding the object when the game starts |
| The terrain data is not in files of its own | save it as assets of the project |

## Update or close {#update}

- **Update Tiles** makes only the tiles that a change reached. When none is old, it makes all of them.
- **Close Without Updating** puts the editable world away. Saved changes wait there, and the tiles they reach stay orange until you update.
- An update can be cancelled. Your changes stay in the editable world, and the tiles stay orange. They may miss their roads until the next **Update Tiles**.
- The ground of the game changes as soon as you save, because both sides use the same terrain data. Roads and objects change only with **Update Tiles**.

## Your own objects {#objects}

Everything inside the terrain in the **Hierarchy** is shared out among the tiles: houses, stones, fences, lights, your prefabs.

- A folder, an empty object that only holds others, is shared out object by object. A folder inside another is too, when its objects are spread over more than 64 m. A smaller one counts as one thing made of parts, such as a cart with its wheels, and stays whole.
- An object with a component, or a prefab, stays in one piece, with all its children. It goes with the tile below its middle.
- An object that was off stays off.

**World** and **Tiles** list the objects that stand on the terrain without being part of it. Mark the ones you want and click **Bring In**. The others stay loaded all the time, also when the ground under them is not. An object that you bring in moves from the scene of the game to the world, so save both scenes.

![Objects outside the terrain, with Bring In](/images/ui/unityWorldOutside.webp)

Cameras, the sun, players and objects that move by physics are not in the list: they belong to the scene of the game. The window also names each object larger than a tile, because it comes and goes with one tile only. Break it into smaller ones when that shows.

## The files {#files}

They are in the folder `<name> Streamed`, beside the scene. Keep all of them in version control.

| File | What it is |
| --- | --- |
| `Tile_x_y.unity` | a tile of the game. Made again by every update: do not edit it |
| `Edit_x_y.unity`, `Edit.unity` | the editable world, a scene for each tile |
| `Source.unity` | the tiles that are open now. Worlds that only open whole stay in it |
| `World.asset` | what the tiles were made from, to know which ones are old |

## Worlds split by 1.2.1 or earlier {#older}

They open and update as they are. The first time you use **Edit Selected Tiles**, the world gets a scene for each tile. Its old scene stays as `Source before tiles.unity`: delete it when you have seen that all is in place.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Edit Selected Tiles** is off | no tile is selected, or the world opens only whole | select a tile, or read the line under the buttons |
| More tiles open than you selected | the roads there reach them | nothing: they have to open together |
| `World.asset` was deleted | it only says what the tiles were made from | click **Update Tiles**: the file is made again, and so are all the tiles |
| "The scene to edit this world is missing" | the files of the editable world were deleted | bring them back from version control, or import and split again |
| A change does not show in the game | the tiles are older | click **Update Tiles** |
| A change to a tile scene disappeared | the update made it again | make the change in the editable world |

## Related

- [A real place in Unity, step by step](../real-place/index.md)
- [Worlds that load by distance](unity-streaming.md)
- [Terrain Builder in Unity](unity-builder.md)
- [Arcade Road Builder](../about/arcade-road-builder.md)
