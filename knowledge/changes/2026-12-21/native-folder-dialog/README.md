# Native folder dialog

- `ymirland/nativepick.py`, copied from AskrGarden (standard library only, no tkinter): Windows comdlg32 / shell32
  through ctypes, macOS osascript, Linux zenity or kdialog. Labels for `.ymirland` and GeoTIFF; guard
  `YMIRLAND_NO_NATIVE_PICK`.
- `POST /api/pick` (`{mode, title, dir?, name?, ext?}` → `{path}`; 501 without a native dialog; 400 on a bad body).
- Page: `api.pickNative`, and `askFolder` in the Preferences dialog: App folder ▸ Change and Forge apps ▸ Link a folder
  open the system's folder dialog, and fall back to the typed prompt on 501 (or after an error, shown as a toast).
- Tests never open a real dialog: `conftest.py` sets the guard, and the UI smoke test starts the server with it.
- `knowledge/product/server.md` route table; roadmap `native-file-dialogs` moved to `in-validation`.

## Checks

- `tests/test_nativepick.py` (55 passed), `tests/test_server.py::test_native_pick_route` (501, 400, picked path,
  cancelled). pytest: 398 passed. Web build OK, web tests 21 passed.
- UI smoke test: with `--home` the Change button is disabled (checked); Link a folder falls back to the prompt.
- Not tried: a real dialog on the desktop (it would open on the owner's screen); left for a manual check.
