# Your first terrain

Go from a template to a terrain you can use in another program, in about five minutes.

## TL;DR

1. In the welcome window, click the **Highlands** template.
2. Select **River erosion** in the graph and move its amount in **Properties**.
3. In the **Terrain** tab, change **Peak elevation** and **Seed**.
4. Press `Ctrl+S`, type a name and save.
5. Press `Ctrl+E` to write a ZIP in the `exports` folder of the project.

## Before you start {#before}

[Install the app](install.md) or run it from the source folder. Nothing else is needed: this page works without the internet.

## 1. Open a template {#open}

1. Open YmirLand. If the [welcome window](interface.md#welcome) is closed, choose **File → Welcome**.
2. Click **Highlands**. The nodes appear at the bottom and the terrain in the 3D view.
3. Drag the 3D view to turn it and scroll to move closer.

![The welcome window](/images/ui/welcome.webp)

## 2. Change the terrain {#change}

1. Click a node in the graph. The views show the result of that node, and **Properties** shows its settings.
2. Select **River erosion** and move the amount to 0, then to 80. You should see the valleys disappear and come back.
3. Open the **Terrain** tab. **Peak elevation** is the height in metres and **Width** is the size of the ground.
4. Change the **Seed** number for another terrain with the same recipe.

Press `Ctrl+Z` to undo any change.

## 3. Save {#save}

`Ctrl+S` writes `projects/<name>/<name>.ymirland` in the [app folder](app-folder.md). The title bar shows **saved** or **unsaved**. Each save keeps the previous version ([Versions](../projects/history.md)).

## 4. Export {#export}

1. Check that the flag is on the node you want. The template puts it on **Surface**, which joins height and colour.
2. In **Properties**, open the **Output** tab to choose the 3D target and more files.
3. Press `Ctrl+E`. The ZIP goes to `projects/<name>/exports/`.
4. Choose **File → Show the project folder** to see the file.

The same on the command line:

```powershell
ymirland-cli list-projects
ymirland-cli build-terrain Fjord
```

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The view does not change when I move a slider | the view is pinned to another node | choose the selected node in the list at the top of the view |
| The ZIP has only an image | the final output is a mask or a texture | right-click a height or **Surface** node and choose **Use as final output** |
| The terrain looks flat | **Width** is large and **Peak elevation** is low | raise **Peak elevation** or lower **Width** |

## Related

- [How nodes work](../terrain/nodes.md)
- [Mountain terrain](../tutorials/mountains.md), the same idea from an empty graph
- [Formats](../export/formats.md)
