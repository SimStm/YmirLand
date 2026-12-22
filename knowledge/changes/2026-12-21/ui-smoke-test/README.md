# UI smoke test of the shell

- `scripts/ui_smoke.mjs`: headless Edge or Chrome through the DevTools protocol (Node's built-in WebSocket, no npm
  package), after AskrGarden's. It starts `python -m ymirland --home out/ui-smoke/home serve` on a free port with
  `YMIRLAND_FEEDBACK_URL` pointed at a local stand-in, so nothing leaves the computer, and prints one JSON line.
- Checks: menus File, Edit, View and Help open (7, 7, 9 and 5 items) and close; palette from its command, the toolbar and
  Ctrl+K; Preferences, Shortcuts, About and Feedback open and close with Escape; theme and language switch (the menu
  labels change); a new editor panel; the log's tab dragged onto the right part of the editor's body becomes a group beside it; the side panel's Library, History and Notes tabs; the explorer context menus on
  the empty area and on an item; no page exception or console error.
- `tests/test_ui_smoke.py` runs it from pytest, with pytest's own interpreter (`YMIRLAND_PYTHON`); skipped without node,
  `web/dist` or a browser, or with `YMIRLAND_SKIP_UI_SMOKE=1`. CI already builds `web/dist` before pytest and the
  ubuntu runner has Chrome (`--no-sandbox` when `CI` is set).
- Roadmap item moved to `in-validation` (first CI run pending).

## Checks

- `node scripts/ui_smoke.mjs`: `ok`, 22 checks in about 15 s with Edge. pytest: 340 passed.
