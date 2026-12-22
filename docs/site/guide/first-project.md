# Your first project

In five minutes: create a project from an example, add an item, save it and export it. Each step shows the desktop
app first and then the same thing on the command line.

## 1. Open an example {#open}

The [welcome window](interface.md#welcome) starts a terrain from a template in one click. To follow this page with an
example instead, close it and choose **File → Open project** (`Ctrl+O`). The dialog lists your projects and, below them, the **Samples** that come
with the app.

![The Open project dialog with the Welcome sample](/images/ui/open-project.png)

Click **Use as a new project** next to **Welcome** and type a name, for example `Garden`. The app creates the project
folder `projects/Garden/` in the [app folder](app-folder.md), with a copy of the example inside.

```powershell
ymirland-cli list-projects --samples
ymirland-cli new-project "Garden" --sample welcome
```

## 2. Add and change items {#items}

Open **Notes** in the **Explorer**, right-click and choose **New item** (`Ctrl+N`), or use the **+** button. Select the item and change
its **Name**, **Kind**, **Colour** and **Size** in the **Properties** panel.

![The context menu of an item: Rename, Duplicate, Move, Delete](/images/ui/context-menu.png)

The same on the command line. `read-project` shows the item ids (`i1`, `i2`…) that the other commands use:

```powershell
ymirland-cli add-item Garden "Water the roses" --kind task --color green
ymirland-cli read-project Garden
ymirland-cli update-item Garden i2 --size 80 --no-enabled
```

## 3. Save {#save}

**File → Save** (`Ctrl+S`) writes `projects/Garden/Garden.ymirland`. The title bar shows **saved** or **unsaved**,
and a green notice confirms each save.

![Notices: information, success, warning and error](/images/ui/toasts.png)

Commands save by themselves: every command that changes a project writes the file before it answers. A value that
does not fit (a `--size` of 150, an unknown `--kind`) is refused and nothing is written.

## 4. Export {#export}

**File → Export** (`Ctrl+E`) builds a ZIP of the selected output in projects/Garden/exports/. To export the item list as CSV use the CLI.

```powershell
ymirland-cli export-project Garden --format csv
```

**File → Show the project folder** opens the folder in your file manager.

## Next {#next}

- Learn the panels, menus and shortcuts: [Interface tour](interface.md).
- See what is inside the project file: [Project files](file-format.md).
- Every command and its arguments: [Command line reference](../reference/cli.md).
