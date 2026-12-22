# Pictures of the terrain, and Explorer previews

- Every save draws the final output twice (`ymirland/portrait.py`, numpy only): 3D from a fixed camera (640x360) and from
  above (320x320). `thumbnail.jpg`, `thumbnail-map.jpg`, and both inside the document as `preview`, first in the file.
- `save_project` takes `thumbnail: false`; `project_thumbnail` draws later. A failed drawing never loses a save: the
  answer has `thumbnail_error`. Feature answers and history snapshots leave `preview` out.
- The core draws them, not the page, so the CLI and MCP get them too. This replaces the POST of a page picture.
- Welcome window and Open project show the 3D picture with the map in the corner.
- Windows: `.ymirland` file type, double-click to open, and a thumbnail handler (`packaging/preview/`, C++) that only reads
  the picture at the start of the file. Installer task `associate`, on by default, removed by the uninstaller.
- A double-click hands the file to the page through a one-time name (`/?open=`); the address never has a path.

## Checks

- `tests/test_portrait.py`, `tests/test_server.py`, `tests/test_history.py`; about 2 s per terrain.
- `scripts/check_preview.py` called the built DLL on a real project, without registering it: a correct 256x192 picture.
- **Not run**: the installer script and the changed release workflow (Inno Setup is not on this computer), and Explorer
  itself with the handler registered.
- Not done: Finder and Linux file managers (`knowledge/product/desktop-release.md`, Open points).
