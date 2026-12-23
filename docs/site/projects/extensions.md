# Reuse a branch as an extension

Turn a group of nodes into a small panel with its own sliders, and insert it again with one click.

## TL;DR

1. Select the last node of the branch.
2. Open **Library → Extensions → Create from selection**, type a name and click **Create and install**.
3. Set the sliders of the new panel and click **Insert nodes**.

## Reuse a branch as an extension {#extensions}

1. Save your project before trying the Highlands preset. Select the mountain and open **Library → Extensions → Example**. In Fjord Strata, choose the mountain as the height input, adjust Terraces and click **Insert nodes**. Four connected nodes appear in their own group.
2. Select the new surface and open **Create from selection**. Name the new extension Nordlys. Click **Create and install**. The external mountain becomes an input. Choose a different height to apply the same recipe to another branch.
3. Use the download icon to keep a JSON copy. Load it with **Open JSON** on another machine. The editor checks API v1 compatibility and port types. Up to 16 panels can be stored locally in this browser.

![Generated extension controls](/images/ui/extensionAuthor.webp)

Turn off **Enable panel** to hide its controls. The trash icon removes the installed recipe. Inserted nodes remain editable and the project can be reopened without the extension. New slider values apply on the next insertion.

## Related

- [Share a terrain collection](library.md)
- [Organise a graph](organise.md)
