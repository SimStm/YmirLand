---
type: Playbook
title: Keep the shared Forge shell
description: Every Forge app keeps the same window, menus, commands, dock, dialogs and look; changes start here.
tags: [agents, rules, ui]
---

# Keep the shared Forge shell

- Do follow `knowledge/product/ui-shell.md`: title bar, menu order (File, Edit, View, Help), standard keys, dock
  behaviour, dialogs (Preferences, Keyboard shortcuts, Leave your feedback, About), status bar, CSS tokens.
- Do make every action a `Command` and reach it from the menu bar, the palette, a context menu or a key from that one
  object. No action lives only in a button handler.
- Do use the shared components (`ui.tsx`, `components/`) and CSS variables; no CSS framework, no hard-coded colours
  outside the tokens.
- Do use `confirmBox` / `promptBox` / `toast` instead of `window.confirm`, `window.prompt` and `alert`.
- Do put `data-*` hooks on what a test drives.
- Do improve the shell in the boilerplate first (`forge.boilerplate.apps`), then carry it to the apps, so they stay
  alike.
