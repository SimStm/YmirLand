---
type: Change
title: "Documentation on one model, with a page for every node"
description: "TL;DR in its own box, one action per step, a page and a picture for each of the 104 nodes."
tags: [docs]
---

# Documentation on one model, with a page for every node

- Every page follows the model of Arcade Weather Physics: a short introduction, the TL;DR in a box of its own, one section for each task, tables for values, troubleshooting and related pages. `check-locales.mjs` checks the order.
- `prepare.mjs` and `check-locales.mjs` are now the ones every Forge app shares, copied from `forge-boilerplate`; they also check the three columns of the troubleshooting table and the 3 to 7 steps of the TL;DR. What belongs to YmirLand (the tutorial videos and `llms.txt`) moved to `pages.mjs`.
- In Portuguese the last sections are called "Solução de problemas" and "Relacionados", as in the other apps.
- The dense guides were rewritten with one action in each step, in English and Portuguese: nodes, erosion, rock, colour, roads, imports, display, photos, Unity, Unreal, Houdini, queue, buildings, API keys, extensions, versions, library and groups.
- Each of the 104 nodes has a page with a before-and-after picture, its inputs and all its settings. `scripts/docs_nodes.py` writes the pages from `docs/site/nodes.toml` and the code, and fails when a node has no text or picture. `scripts/docs_node_pictures.py` draws the pictures.
- The site has the green of the app, its logo and links to GitHub and to the Forge.
- The tip about copying `YmirLandKit` left the Unity tutorial: the modules come inside the package since 1.0.0.
