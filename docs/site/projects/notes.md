# Notes and items

Keep a short list of tasks and notes inside the project, beside the terrain.

## TL;DR

1. Open **Notes** in the **Explorer**.
2. Press `Ctrl+N` to add an item and type its name.
3. Set its **Kind**, **Colour** and **Size** in **Properties**.
4. Save the project. The notes travel with it.

![The context menu of an item: Rename, Duplicate, Move, Delete](/images/ui/context-menu.webp)

## On the command line {#cli}

`read-project` shows the item ids (`i1`, `i2`…) that the other commands use:

```powershell
ymirland-cli add-item Garden "Check the river mouth" --kind task --color green
ymirland-cli read-project Garden
ymirland-cli update-item Garden i2 --size 80 --no-enabled
ymirland-cli export-project Garden --format csv
```

Each command saves the file before it answers. A value that does not fit (a `--size` of 150, an unknown `--kind`) is refused and nothing is written.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| A command does not find the item | it uses the id, not the name | run `read-project` to see the ids |
| A value is refused | it is outside the limits | see the limits in [Project files](../guide/file-format.md#items) |

## Related

- [Project files](../guide/file-format.md)
- [Command line reference](../reference/cli.md)
