---
type: Playbook
title: One app folder, one project folder
description: Everything the app keeps lives in its app folder (default Documents/<App>, movable); a project is a folder with a JSON document under the app's own extension.
tags: [agents, rules, files]
---

# One app folder, one project folder

- Do keep every file the app writes in the app folder (`ymirland/home.py`): `projects/`, `samples/`, `config/`.
  The only exception is the pointer `location.json` in the system's settings folder.
- Do let the user move the app folder (Preferences ▸ App folder, `set-home`), and honour `--home` / `<SLUG>_HOME` for
  one run without remembering it.
- Do save the app's data as JSON with the app's own extension (`<name>.ymirland`), with `format`, `version` and the
  envelope (`app`, `name`, `created`, `modified`). Write atomically.
- Do put a project's extra files inside its folder (`assets/`, `exports/`, or the structure the app needs) and store
  paths relative to the project folder.
- Do bump `version` and add a migration step for every format change; refuse documents from a newer version.
- Do not overwrite user files in `samples/` once copied; do not write outside the app folder without an explicit path
  from the user.
- See also: `knowledge/product/app-folder.md`, `knowledge/product/file-format.md`.
