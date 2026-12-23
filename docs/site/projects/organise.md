# Organise a graph

Keep a big graph readable with groups, portals and stacks of filters.

## TL;DR

1. Select a node and type a name in **Group / subgroup**.
2. Use **Portal** to carry a height to a far part of the graph without a long link.
3. Put several filters in one **Filter stack** and reorder them with the arrows.

## Organize a mountain and repeat filters {#stack}

![Filter stack with two steps](/images/ui/stackYL.webp)

1. Select Mountain and enter Fjord/Ridge under **Group / subgroup**. Open Groups in the Explorer to select members. Clear the text to remove a member without deleting its node.
2. Add **Portal**, name the output and click **Create receiver**. Change the receiver group to Fjord/Coast. **Go to source** returns to the sender. This link carries height and survives renaming.
3. From the receiver add **Filter stack**. Use the arrows to swap Terraces and Smooth. Smoothing last rounds the steps. Terracing last restores crisp edges.
4. Each checkbox enables one step. **Iterations** runs the entire sequence zero to twelve times. Zero returns the original input. Overall strength and the mask blend the final output. Use up to twelve filters per stack.

## Related

- [How nodes work](../terrain/nodes.md)
- [Reuse a branch as an extension](extensions.md)
