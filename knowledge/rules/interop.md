---
type: Playbook
title: Forge apps work together
description: Every Forge app answers the Forge app contract (manifest, call) and finds the others whether they are installed programs or source folders.
tags: [agents, rules, interop]
---

# Forge apps work together

- Do keep the Forge app contract: `<cli> manifest` (format `forge-app-manifest`) and `<cli> call <feature> --args
  JSON`, both printing JSON. They come for free from the feature registry; do not break them.
- Do call another Forge app only through `ymirland/interop.py` (`call-app` / `call_app`): as a separate program,
  never by importing its code.
- Do accept both an installed program folder (`<slug>-cli.exe`) and a source folder (package + `.venv`) wherever the
  user picks another app; never require the source.
- Do add a new sibling app to `KNOWN_APPS` (slug, name, source package, folder aliases) in every app that needs it.
- Do not change the registration file (`%APPDATA%/SIMSDEV Forge/apps/<slug>.json`) without updating every app.
- See also: `knowledge/product/interop.md`.
