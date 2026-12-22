---
type: Playbook
title: Bilingual UI
description: Portuguese (pt-BR) is the default, English the switch; every visible string lives in web/src/i18n.ts.
tags: [agents, rules, language, ui]
---

# Bilingual UI

- Do keep every visible string of the page in `web/src/i18n.ts`, in both `pt` and `en`, and read it with `t()` /
  `tr()`. TypeScript refuses a key missing from one language.
- Do default to Portuguese (pt-BR); English is the switch (title bar, View menu, Preferences).
- Do send data-driven help from the server in both languages (`{"pt": ..., "en": ...}` as `Text`).
- Do write `{app}` instead of the app's name in strings; `i18n.ts` replaces it with `APP.name`.
- Do not hard-code UI text in components, not even in tooltips, `aria-label`s or toasts.
