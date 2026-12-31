---
type: Playbook
title: Documentation in English and Portuguese
description: The app's documentation is an Astro Starlight site in English and Brazilian Portuguese, simple and step by step, with screenshots, and keeps original names untranslated.
tags: [agents, rules, documentation]
---

# Documentation in English and Portuguese

- Do keep the user documentation in `docs/site/`: English at the root, Brazilian Portuguese in `pt-BR/`, the same
  files with the same headings, code blocks and images (`npm run check` fails otherwise).
- Do keep one task per page, listed in `docs/site/scripts/pages.mjs`, with a TL;DR of numbered steps right after the
  first paragraph. The TL;DR is its own section and the first one; the site draws a box around it.
- Do give each task its own `##` section, with one action in each numbered step. Put values and limits in a table, not
  inside the steps. End with "Troubleshooting" (what you see, why, fix) and then "Related"; `npm run check` fails when
  these sections are out of order.
- Do give every node a page. A new node needs its text in English and Portuguese in `docs/site/nodes.toml` and a
  picture (`python scripts/docs_node_pictures.py --only <op>`), then `python scripts/docs_nodes.py`.
- Do write simply: what it is for, then numbered steps, then an example the reader can copy. Show the desktop app
  and the matching command.
- Do keep original names in both languages: commands, features, MCP tools, arguments, JSON fields, file and folder
  names. Name menus and buttons as the app shows them in that language.
- Do keep the names of the Unity windows, and in `real-place/` also those of the app, in English in both languages, as
  in the pictures. The Portuguese page gives the meaning in brackets the first time, and `real-place/export.md` has the
  table of the names in the two languages.
- Do say that Arcade Road Builder is optional and sold separately wherever a page uses it, and keep the way without it
  complete. No price.
- Do regenerate the reference after changing a feature (`python scripts/docs_reference.py`) and the screenshots after
  changing the interface (`node scripts/docs_pictures.mjs`). Screenshots never show a real user name or path.
- Do take new pictures with the interface in English only and use them in both languages, as the market does. The
  Portuguese pictures in `public/images/ui-pt/` stay until that screen is taken again; do not add new ones. The
  alternative text follows the language of the page.
- Do add a short video when a flow is easier to watch than to read (`scripts/tutorials/`), in both languages, with
  subtitles and the same steps written below it. Films go to the CDN, subtitles to `public/videos/`.
- Do run `npm run build:forge` in `docs/site/` before finishing; CI runs it too.
- See also: `knowledge/product/docs.md`.
