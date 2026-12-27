# Project files

A YmirLand project is a folder. Inside it, the document `<name>.ymirland` is plain JSON with its own extension: you
can read it in any text editor, keep it in Git and compare versions.

## TL;DR

1. A project is a folder. Copy the folder to copy the project.
2. The `.ymirland` file inside is plain JSON. Keep it in Git if you like.
3. The `exports` folder can be deleted: the app writes it again.

## The project folder {#folder}

```text
projects/Garden/
  Garden.ymirland   the document (JSON)
  thumbnail.jpg     the terrain in 3D, always from the same camera
  thumbnail-map.jpg the terrain seen from above
  assets/           files the items point to (images, meshes…)
  exports/          what Export writes; safe to delete
```

Paths inside the document are relative to the project folder (`assets/logo.svg`), so you can move or copy the whole
folder to another computer and it still works. To bring a file in, use `import-asset`: it copies the file into
`assets/` and adds an item that points to it.

```powershell
ymirland-cli import-asset Garden "C:/Pictures/rose.png"
```

## The document {#document}

```json
{
  "format": "ymirland-project",
  "version": 1,
  "app": { "name": "YmirLand", "version": "1.0.0" },
  "name": "Garden",
  "created": "2026-12-20T00:00:00Z",
  "modified": "2026-12-20T00:00:00Z",
  "items": [
    { "id": "i1", "name": "Welcome", "kind": "note", "color": "blue", "size": 60, "enabled": true, "notes": "" },
    { "id": "i4", "name": "Logo", "kind": "asset", "color": "violet", "size": 80, "enabled": true, "notes": "",
      "file": "assets/logo.svg" }
  ]
}
```

| Field | What it holds |
| --- | --- |
| `format` | always `ymirland-project`: tells this file apart from any other JSON |
| `version` | the version of the format (not of the app); see [Older and newer files](#versions) |
| `app` | the app and version that saved it last |
| `name` | the project name, the same as the folder |
| `created`, `modified` | when it was created and last saved (UTC) |
| `preview` | the two pictures above, embedded (`view`, `map`), so they travel with the file |
| `items` | the content of the project |

## Pictures of the terrain {#pictures}

Every save draws the final output of the terrain twice: in 3D, always from the same side and distance, and from above.
The welcome window and **Open project** show them. They are saved next to the document and inside it, in `preview`,
so a file sent alone to someone else still has them.

With the **Windows installer**, the option **Open .ymirland files with YmirLand and show their terrain in Explorer**
makes Explorer show the 3D picture as the icon of the file, and a double-click opens the project. Only the picture
inside the file is read: Explorer never runs the app for it. macOS Finder and the Linux file managers do not show it
yet; `thumbnail.jpg` in the folder is an ordinary picture everywhere.

A script that saves many projects can skip the drawing (about 2 seconds each) with `thumbnail: false` in
`save_project`; `ymirland-cli project-thumbnail` draws them later.

## Items {#items}

| Field | Rule |
| --- | --- |
| `id` | unique in the project (`i1`, `i2`…); the commands and MCP tools use it |
| `name` | 1 to 80 characters |
| `kind` | `note`, `task` or `asset` |
| `color` | `slate`, `green`, `blue`, `amber`, `violet` or `red` |
| `size` | a number from 0 to 100 |
| `enabled` | `true` or `false` |
| `notes` | text up to 2000 characters |
| `file` | only for assets: a path relative to the project folder |

Any other field is reported as unknown. Check a project, including whether every `file` exists, with:

```powershell
ymirland-cli validate-project Garden
```

## Older and newer files {#versions}

When the format changes, `version` goes up and the app brings older documents forward when it opens them (the file is
rewritten in the new version the next time you save). A document from a newer app is refused with a message asking to
update the app, so nothing is lost by an older app saving over it.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The app asks to be updated to open a file | a newer version saved it | install the latest version |
| Explorer does not show the terrain | the option of the installer was not ticked | run the installer again and tick it |
| An item points to a missing file | the file was moved out of `assets/` | run `validate-project` to find it and put it back |

## Related

- [The app folder](app-folder.md)
- [Versions of a project](../projects/history.md)
