---
type: Playbook
title: One headless pipeline
description: The CLI, the page, the MCP server and other apps call the same core through the features; the page never computes what the core computes.
tags: [agents, rules, architecture]
---

# One headless pipeline

- Do put the app's real work in a core module of the Python package (JSON in, files and JSON out) and reach it
  through a feature (`features-everywhere.md`), so the CLI, the page, the MCP server and other apps share it.
- Do make every feature work headless before it gets UI.
- Do not compute in the page what the core computes; the page shows what the server returns. Pure interface logic
  (layout, selection, undo of interface state) stays in the page.
- Do not add a code path that only one front end takes for the same result.
- See also: `knowledge/product/architecture.md`, `features-everywhere.md`.
