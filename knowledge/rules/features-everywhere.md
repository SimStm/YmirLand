---
type: Playbook
title: Every feature everywhere
description: Each feature is declared once and is at the same time a CLI command, an MCP tool, an HTTP route, a call of the Forge app contract and a reference page.
tags: [agents, rules, architecture, cli, mcp]
---

# Every feature everywhere

- Do declare every feature once, with `@feature` in `ymirland/api.py` (registry: `ymirland/features.py`). It becomes
  the CLI command `<name-with-dashes>`, the MCP tool `<name>`, `POST /api/call/<name>`, `<cli> call <name>` and an
  entry of `<cli> manifest` and of the generated reference pages.
- Do write `title` and `summary` in English and Portuguese, a JSON Schema for the arguments with `description` (en)
  and `x-pt` (pt), `read_only` / `destructive`, and a runnable `example`.
- Do keep the work in the core (`one-pipeline.md`); a feature only parses, calls the core and returns JSON.
- Do not add a CLI command, MCP tool or route by hand for something that is a feature. The exceptions are the
  built-ins (`serve`, `mcp`, `manifest`, `call`) and the page's own routes (settings, layouts, presence, feedback).
- Do not let a feature reach outside `Context.path()` (app folder, plus `--allow` folders for MCP). Features that
  change the app itself (`set_home`, `link_app`, `unlink_app`) refuse MCP and app callers.
- After adding or changing a feature: `python scripts/docs_reference.py`, tests in `tests/test_features.py`, and the
  hand-written docs (`documentation.md`).
- See also: `knowledge/product/mcp.md`, `knowledge/product/interop.md`.
