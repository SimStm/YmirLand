# Install

YmirLand runs on Windows, macOS and Linux. There are two ways to get it: the installed program, or the source folder.
Both work the same, and other Forge apps can use either one ([Other Forge apps](../apps/index.md)).

## TL;DR

1. [Download YmirLand](https://forge.sims.dev.br/en/ymirland/#download) for your system.
2. Run the installer on Windows, drag the app to Applications on macOS, or unzip the folder on Linux.
3. Open YmirLand. The first time, Windows or macOS asks for confirmation ([why](#first-start)).
4. The welcome window appears. Pick a template.

## Installed program {#installer}

Download it from [forge.sims.dev.br](https://forge.sims.dev.br/en/ymirland/#download) or from the
[releases on GitHub](https://github.com/SimStm/YmirLand/releases/latest). Python and Node are not needed.

| System | File | What to do |
| --- | --- | --- |
| Windows x64 | `ymirland-<version>-windows-x64-setup.exe` | run it |
| macOS, Apple Silicon | `ymirland-<version>-macos-arm64.dmg` | open it and drag YmirLand to Applications |
| Linux x64 | `ymirland-<version>-linux-x64.zip` | unzip it and run `./ymirland` |

Windows and macOS also have a zip that runs from any folder. On Windows the installer writes, without asking for
administrator rights, into:

```text
%LOCALAPPDATA%\Programs\YmirLand\
  ymirland.exe        the desktop app (its own window)
  ymirland-cli.exe    the command line and the MCP server
```

The installer can also open `.ymirland` files with a double-click and show their terrain in Explorer
([Pictures of the terrain](file-format.md#pictures)).

Open **YmirLand** from the Start menu. The Windows installer also puts `ymirland-cli` on your `PATH` (an option, ticked by
default). The zips and the disk image have an *add to PATH* script for the same.

### The first start {#first-start}

The programs are not signed yet, so the system asks once:

- **Windows**: in the SmartScreen window, choose **More info**, then **Run anyway**.
- **macOS**: try to open the app once, then go to **System Settings > Privacy & Security** and choose **Open Anyway**.

## From the source folder {#source}

You need Python 3.13 and Node.js 22 or newer.

1. Clone `https://github.com/SimStm/YmirLand.git` and open a terminal in its folder.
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

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Windows or macOS blocks the app | the program is not signed yet | follow [The first start](#first-start) |
| `ymirland-cli` is not found | the terminal was open before the install, or it is not on `PATH` | open a new terminal, or run the *add to PATH* script of the zip |
| A Mac with an Intel chip does not open it | the build is for Apple Silicon | run it from the [source folder](#source) |

## Related

- [Your first terrain](first-project.md)
- [The app folder](app-folder.md)
