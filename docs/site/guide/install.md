# Install

YmirLand runs on Windows, macOS and Linux. There are two ways to get it: the installed program, or the source folder.
Both work the same, and other Forge apps can use either one ([Other Forge apps](../apps/index.md)).

## TL;DR

1. There is no public installer yet. Get the source folder.
2. Create the Python environment and build the page once ([commands](#source)).
3. Start `ymirland.cmd` on Windows, or `ymirland.sh` on macOS and Linux.
4. The welcome window appears. Pick a template.

## Installed program {#installer}

When the app has releases, download the installer from its page on forge.sims.dev.br and run it. On Windows it
installs, without asking for administrator rights, into:

```text
%LOCALAPPDATA%\Programs\YmirLand\
  ymirland.exe        the desktop app (its own window)
  ymirland-cli.exe    the command line and the MCP server
```

The installer can also open `.ymirland` files with a double-click and show their terrain in Explorer
([Pictures of the terrain](file-format.md#pictures)).

Open **YmirLand** from the Start menu. To use the command line from any folder, add that folder to your `PATH`.

## From the source folder {#source}

You need Python 3.13 and Node.js 22 or newer.

1. Get the source and open a terminal in its folder.
2. Create the Python environment and build the page once:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
cd web; npm install; npm run build; cd ..
```

3. Start it with the launchers in the folder:

| Launcher | What it opens |
| --- | --- |
| `ymirland.cmd` (`ymirland.sh` on macOS and Linux) | the desktop app in its own window; closing the window stops it |
| `ymirland-cli.cmd` (`ymirland-cli.sh`) | the command line, the same as `ymirland-cli.exe` |

`ymirland-cli serve --open` runs the page server and opens your default browser instead (http://127.0.0.1:8800).

## Check that it works {#check}

```powershell
ymirland-cli app-info
```

It prints the version and the [app folder](app-folder.md) as JSON. The first run creates that folder in your
Documents and copies the examples into it.

## Related

- [Your first terrain](first-project.md)
- [The app folder](app-folder.md)
