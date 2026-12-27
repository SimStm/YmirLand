# The app folder

Everything YmirLand keeps is in one folder you can see, copy and back up: your projects, the examples, the settings
and the saved layouts. By default it is `Documents/YmirLand`.

## TL;DR

1. Your projects are in `Documents/YmirLand/projects`, one folder each.
2. Exports go to the `exports` folder of the project.
3. To move everything, open **File → Preferences → App folder** and click **Change…**.
4. Back up the whole folder to keep your work safe.

## What is inside {#layout}

```text
Documents/YmirLand/
  projects/
    Garden/
      Garden.ymirland     the project document
      assets/             files the project uses
      exports/            what Export writes
  samples/                examples copied from the app on the first run
  config/
    settings.json         the app's settings (for example, linked Forge apps)
    layouts/<name>.json   saved window layouts
  cache/geography/        map, relief and photo downloads
```

The examples in `samples/` are copied once and never overwritten, so you can change them. To get the original back,
delete the example folder and start the app again.

Geographic imports keep what they download in `cache/geography/` for a week, so importing the same area again needs
no network. The cache stays under 2 GB: past that the oldest downloads are deleted. **Preferences ▸ App folder ▸
Download cache** shows its size, and **Clear cache** empties it.

## Change the folder {#change}

1. Open **File → Preferences** and choose the **App folder** tab.
2. Click **Change…** and type the full path of the new folder (it is created when missing).
3. Answer whether to **copy** what the current folder holds into the new one. Nothing is deleted from the current
   folder either way.

![Preferences, App folder tab](/images/ui/prefs-files.webp)

**Use the default** goes back to `Documents/YmirLand`, and **Open folder** shows the folder in your file manager. The
same on the command line:

```powershell
ymirland-cli set-home "D:/My YmirLand" --copy
ymirland-cli app-info
```

## How the app remembers it {#pointer}

The only file outside the app folder is a small pointer, `location.json`, in your system's settings folder:

| System | Pointer |
| --- | --- |
| Windows | `%APPDATA%\YmirLand\location.json` |
| macOS | `~/Library/Application Support/YmirLand/location.json` |
| Linux | `~/.config/ymirland/location.json` |

## Use another folder for one run {#one-run}

`--home` (before the command) or the `YMIRLAND_HOME` environment variable use another folder for that run only and do
not change what the app remembers. Handy for tests, for a build machine, or to keep two sets of projects apart:

```powershell
ymirland-cli --home "D:/scratch/YmirLand" list-projects
```

While a run uses `--home`, **Change…** is turned off in Preferences and the tab says why.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The projects are gone after a change of folder | they were not copied to the new one | change back to the old folder: nothing was deleted from it |
| **Change…** is turned off | this run uses `--home` | open the app without it |

## Related

- [Project files](file-format.md)
- [Versions of a project](../projects/history.md)
