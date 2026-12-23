# Versions of a project

Go back to an earlier save, compare it with the current one, and keep both.

## TL;DR

1. Save with `Ctrl+S` as you work. Each changed save keeps the one before it.
2. Open **History → Versions** and click a date.
3. Click **Restore in editor**, look at the result and press `Ctrl+S` to keep it.

## Compare and restore revisions {#history}

1. Save your project, change a node and save again. Open **History → Versions**. Each changed save keeps the previous document under .ymirland-history in the project folder.
2. Select a date to compare the seed and nodes by position. **Restore in editor** brings back the graph, terrain and notes. Ctrl+Z undoes the restore. Press Ctrl+S to write your choice to disk.
3. Move the entire folder with the project. Snapshots contain embedded images but external files remain references. History consumes disk space and has no automatic cleanup.

## Related

- [The app folder](../guide/app-folder.md)
- [Project files](../guide/file-format.md)
