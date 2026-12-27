# Versions of a project

Go back to an earlier save, compare it with the current one, and keep both.

## TL;DR

1. Save with `Ctrl+S` as you work. Each changed save keeps the one before it.
2. Open **History → Versions** and click a date.
3. Click **Restore in editor**, look at the result and press `Ctrl+S` to keep it.

## Go back to an earlier save {#history}

1. Open **History → Versions**.
2. Click a date. YmirLand compares its seed and its nodes with the current project.
3. Click **Restore in editor**. The graph, the terrain and the notes come back.
4. Press `Ctrl+Z` if you prefer what you had.
5. Press `Ctrl+S` to keep the restored version. Until then, nothing changes on disk.

## Where the versions are {#files}

Each save with a change keeps the previous one in the `.ymirland-history` folder, inside the project folder.

- Move the whole project folder, and the versions go with it.
- Pictures stored in the project are part of each version. External files stay as references.
- The versions take disk space, and nothing deletes them for you.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| No version in the list | the project was saved only once, or without changes | change something and save again |
| The project folder grows | every version stays there | delete old files in `.ymirland-history` |

## Related

- [The app folder](../guide/app-folder.md)
- [Project files](../guide/file-format.md)
