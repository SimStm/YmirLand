# Reuse a branch as an extension

Turn a group of nodes into a small panel with its own sliders, and insert it again with one click.

## TL;DR

1. Select the last node of the branch.
2. Open **Library → Extensions → Create from selection**, type a name and click **Create and install**.
3. Set the sliders of the new panel and click **Insert nodes**.

## Try the example {#extensions}

1. Save your project, then click the **Highlands** preset in the **Library**.
2. Select the mountain.
3. Open **Library → Extensions → Example**.
4. In **Fjord Strata**, choose the mountain as the height input.
5. Move **Terraces**.
6. Click **Insert nodes**. Four connected nodes appear in a group of their own.

## Make your own {#create}

1. Select the last node of the branch you want to reuse.
2. Open **Create from selection**.
3. Type a name, such as `Nordlys`.
4. Click **Create and install**. The panel appears in the list.
5. Choose a height for its input. Any height outside the branch becomes an input, so the same recipe works on another terrain.
6. Click **Insert nodes**.

![Generated extension controls](/images/ui/extensionAuthor.webp)

## Take it to another computer {#share}

1. Click the download icon of the panel to save it as JSON.
2. On the other computer, open **Library → Extensions**.
3. Click **Open JSON** and choose the file. YmirLand checks the version and the inputs before it installs.

| Control | What it does |
| --- | --- |
| **Enable panel** | hides or shows the sliders of the panel |
| Trash icon | removes the panel; the nodes it already inserted stay, and the project still opens without it |
| Sliders | set the next insertion |

This browser keeps up to 16 panels.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Create and install** is not possible | 16 panels are already stored | remove one with the trash icon |
| A slider of the panel changes nothing | it sets the next insertion, not the nodes already in the graph | change those nodes in **Properties** |

## Related

- [Share a terrain collection](library.md)
- [Organise a graph](organise.md)
