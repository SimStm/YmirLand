---
type: Change
title: A real place in Unity, step by step
description: Seven pages in two languages from the export to a split world that can be edited, with Arcade Road Builder as an optional branch, for people and for AI assistants.
tags: [change, documentation, unity]
---

# A real place in Unity, step by step

The path from the map to Unity was spread over eight pages, each complete about its own subject. Someone doing it for the first time had to put the order together.

`docs/site/real-place/` follows one example, 4 × 4 km of Sintra, with fixed values:

| Page | What it does |
| --- | --- |
| `index` | what is needed, what is optional, the two ways, times and words |
| `export` | step 1, in the app |
| `import` | step 2, in Unity, with the trees and the painted ground |
| `arcade-roads` | optional, only for who has that asset, which is sold separately |
| `edit` | step 3 |
| `play` | step 4: distances, Play, build and credits |
| `automate` | the same by command, MCP and C# |

- Each page ends with "You are ready when", so a person or an agent can check before going on.
- The names on the screen stay in English in Portuguese too, as in the pictures. `export` has the table of both.
- The pictures of the app come from `scripts/docs_pictures.mjs` (`place-choose`, `place-saved`). Those of Unity were taken by a script that follows the guide in a scratch project.
- The C# of `automate` was run as it is printed.
