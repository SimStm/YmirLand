# Other Forge apps

SIMSDEV Forge apps work together: YmirLand can use AskrGarden, PBrokkR or any other Forge app, and they can use
YmirLand. Each app runs the other as a separate program, through its command line, so it does not matter whether the
other app is installed or is a source folder.

## TL;DR

1. Install the other Forge app, or keep its source folder beside this one.
2. Open **File → Preferences → Forge apps**. It should be in the list.
3. If it is not, click **Link a folder…** and choose where it is.

## Find the other apps {#find}

Open **File → Preferences**, tab **Forge apps**. It lists every Forge app found on this computer, how it was found
and where it is.

![Preferences, Forge apps tab](/images/ui/prefs-apps.webp)

The app looks in this order and uses the first one it finds:

| Order | Where | Shown as |
| --- | --- | --- |
| 1 | a folder you linked (below) | **linked** |
| 2 | the Forge registry: each Forge app writes where it is every time it runs | **registered** |
| 3 | a `<app>-cli` program on your `PATH` | **on PATH** |
| 4 | the usual install folders (`%LOCALAPPDATA%\Programs\<App>`, `Program Files`, `/Applications`, `/opt`…) | **installed** |
| 5 | a source folder next to this app's source folder | **source beside** |

On the command line, `--probe` also runs each app to read its version and features:

```powershell
ymirland-cli list-apps --probe
```

## Link a folder {#link}

When an app is somewhere else, click **Link a folder…** and give one of these:

| You give | Example |
| --- | --- |
| the **program folder**, the one with `<app>.exe` and `<app>-cli.exe` | `C:/Users/you/AppData/Local/Programs/PBrokkR` |
| the **command line program** itself | `D:/Tools/PBrokkR/pbrokkr-cli.exe` |
| the **source folder**, with its `.venv` already set up | `D:/Code/PBRGenerator` |

```powershell
ymirland-cli link-app "C:/Users/you/AppData/Local/Programs/PBrokkR"
ymirland-cli unlink-app pbrokkr
```

The link is kept in `config/settings.json` of the [app folder](../guide/app-folder.md). **Unlink** forgets it and the
app is found automatically again.

## Use another app {#call}

Every Forge app answers two commands, the **Forge app contract**:

| Command | Answer |
| --- | --- |
| `<app>-cli manifest` | the app's name, version and the list of its features with their arguments |
| `<app>-cli call <feature> --args '{...}'` | runs one feature and prints its JSON result |

`call-app` uses them for you, wherever the other app is:

```powershell
ymirland-cli call-app pbrokkr --feature list_presets
ymirland-cli call-app askrgarden --feature new_project --arguments '{"path": "trees/oak.treegen.json", "preset": "oak"}'
```

An app that does not answer `manifest` yet is still found, and you can run its command line with plain arguments:

```powershell
ymirland-cli call-app pbrokkr --argv="--version"
```

## Example: a terrain app {#example}

Picture a future Forge app that builds terrain, roads and trees from a satellite map. It does not need to know how to
make trees or textures, because other Forge apps already do:

1. It reads the map and marks where the forests, fields and roads are.
2. For each forest it asks **AskrGarden** for the right trees (`call-app askrgarden --feature new_project`, then
   `export_project`) and places them.
3. For each ground type it asks **PBrokkR** for tileable textures (`call-app pbrokkr --feature generate`).
4. It saves everything inside its own project folder (`assets/`), so the project stays complete when moved.

Each app keeps doing one thing well, and a user who has only the installed programs gets the same result as a
developer with the source folders.

## Make your app usable by others {#yours}

Nothing to do: every feature declared in the app is in its `manifest` and can be run with `call`, and the app writes
its place in the Forge registry each time it runs. Use `ymirland-cli manifest` to see what others will see.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| An app is not in the list | it is in another folder and never ran | click **Link a folder…** |
| The features of an app are not listed | it does not answer `manifest` yet | update it, or call it with `--argv` |

## Related

- [Set up the MCP server](../mcp/index.md)
- [Command line reference](../reference/cli.md)
