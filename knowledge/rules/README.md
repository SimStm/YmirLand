---
type: Reference
title: Always-on agent rules
description: Short, agent-agnostic rules. Load every file in this directory before implementing.
tags: [agents, rules]
---

# Always-on rules

These files are **tool-agnostic**. `AGENTS.md` tells agents to read every `*.md` here (except this README) at the
start of a task. Keep each rule short and enforceable; depth lives in `knowledge/product/`. An app made from the
boilerplate keeps these rules and adds its own (determinism, file format…).

| File | Topic |
| --- | --- |
| [`english-artifacts.md`](./english-artifacts.md) | English for durable artifacts |
| [`bilingual-ui.md`](./bilingual-ui.md) | pt-BR default + English, every string in `i18n.ts` |
| [`ui-shell.md`](./ui-shell.md) | keep the shared Forge look and behaviour |
| [`local-environment.md`](./local-environment.md) | venv, pip cache and node_modules stay inside the repo |
| [`one-pipeline.md`](./one-pipeline.md) | every front end calls the same core; the page never computes what the core computes |
| [`features-everywhere.md`](./features-everywhere.md) | one declaration per feature: CLI command, MCP tool, HTTP call, contract, docs |
| [`app-folder.md`](./app-folder.md) | everything in the app folder; a project is a folder with a JSON document |
| [`interop.md`](./interop.md) | the Forge app contract; installed program or source folder, both accepted |
| [`documentation.md`](./documentation.md) | bilingual Starlight docs, step by step, screenshots, original names |
| [`local-only.md`](./local-only.md) | 127.0.0.1 only, no data leaves except feedback on Send |
| [`originality.md`](./originality.md) | study other tools, never copy their names, branding, UI or files |
| [`roadmap.md`](./roadmap.md) | future work lives only in `knowledge/roadmap/<status>/<item>/` |
