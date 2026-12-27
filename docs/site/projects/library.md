# Share a terrain collection

Keep your terrains as presets, use them in any project and send them to another computer.

## TL;DR

1. Open **My terrains** in the **Library**, type a name and click **Store current terrain**.
2. In another project, search for it and click **Apply to project**.
3. Click **JSON** to save the whole collection and **Import** to open it on another computer.

## Store a terrain {#library}

1. Make a terrain, or start from a preset of the **Library** such as **Cliff**.
2. Open **My terrains**.
3. Type a name, such as `Jotunheim`.
4. Click **Store current terrain**. The collection belongs to this computer, not to the open project.

![Local terrain collection](/images/ui/library.webp)

## Use it in another project {#apply}

1. Open the other project.
2. Search for the name in **My terrains**.
3. Click **Apply to project**. The graph and the settings change together, and the notes of the project stay.
4. Press `Ctrl+Z` to go back.

![Cliff restored from a collection](/images/ui/libraryApplied.webp)

## Send the collection to another computer {#share}

1. Click **JSON** to save every terrain of the collection in one file.
2. Check what is in it before you share it: graphs, settings, masks and models stored in the project, simulation history and credits.
3. On the other computer, click **Import** and open the file.

| Limit | Value |
| --- | --- |
| Terrains in a collection | 32 |
| Size of a collection | 24 MiB |

Removing a terrain from the collection does not change the projects that already use it.

::: info Houdini
An export for Houdini has a Python helper that builds these terrains in the background. The `README.md` of the `houdini` folder shows how to start, follow and cancel a job. It always builds the whole terrain, even when the export is a crop.
:::

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The import is refused | a preset with the same name already exists | rename or remove yours, then import again |
| A new preset is not in the list | another window saved it | click **Refresh** |

## Related

- [Reuse a branch as an extension](extensions.md)
- [Versions of a project](history.md)
