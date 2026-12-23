# Share a terrain collection

Keep your terrains as presets, use them in any project and send them to another computer.

## TL;DR

1. Open **My terrains** in the **Library**, type a name and click **Store current terrain**.
2. In another project, search for it and click **Apply to project**.
3. Click **JSON** to save the whole collection and **Import** to open it on another computer.

## Share a terrain collection {#library}

1. Choose Cliff in the **Library** and adjust the Surface node. Open **My terrains**, enter Jotunheim and click **Store current terrain**. The local collection is independent of the open project.
2. Click **JSON** to download every preset. The file includes graphs, parameters, embedded masks and models, simulation history and credits. Review the contents before sharing. Collections support 32 presets up to 24 MiB in total.

![Local terrain collection](/images/ui/library.webp)

3. In another installation, click **Import** and open the JSON. A duplicate name rejects the entire import. Use **Refresh** if the collection changed in another window.
4. Search for Jotunheim and click **Apply to project**. Both graph and settings change together. Notes stay in the current project. Use **Undo** to go back. Removing a preset leaves previously applied terrains intact.

![Cliff restored from a collection](/images/ui/libraryApplied.webp)

Houdini exports include a Python helper for background preset processing. The preset covers the entire terrain even for cropped packages. See the README in the houdini folder to start, poll or cancel a job and load its layers into the compositor.

## Related

- [Reuse a branch as an extension](extensions.md)
- [Versions of a project](history.md)
