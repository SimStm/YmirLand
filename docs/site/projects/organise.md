# Organise a graph

Keep a big graph readable with groups, portals and stacks of filters.

## TL;DR

1. Select a node and type a name in **Group / subgroup**.
2. Use **Portal** to carry a height to a far part of the graph without a long link.
3. Put several filters in one **Filter stack** and reorder them with the arrows.

## Put nodes in groups {#groups}

1. Select a node.
2. Type a name in **Group / subgroup**. A slash makes a subgroup, as in `Fjord/Ridge`.
3. Open **Groups** in the Explorer and click the group to select all its nodes.
4. Clear the text to take a node out of the group. The node stays in the graph.

## Carry a height without a long link {#portal}

1. Add **Portal** after the height you want to carry.
2. Type a name for it.
3. Click **Create receiver**.
4. Use the receiver as a normal height, in any part of the graph. It keeps working if you rename the portal.
5. Click **Go to source** on the receiver to jump back to the portal.

## Repeat several filters {#stack}

1. Add **Filter stack** after a height.
2. Add the filters you want, up to twelve.
3. Change their order with the arrows. **Smooth** last rounds the steps of **Terraces**; **Terraces** last makes the edges crisp again.
4. Untick a filter to turn it off without removing it.
5. Raise **Iterations** to run the whole list again, up to twelve times. Zero gives back the input.

![Filter stack with two steps](/images/ui/stackYL.webp)

The amount and the mask of the stack blend the final result with the input.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The stack changes nothing | **Iterations** is 0, or its filters are off | set 1 or more and tick the boxes |
| A portal does not take a colour | it carries heights only | use a normal link for colours and masks |

## Related

- [How nodes work](../terrain/nodes.md)
- [Reuse a branch as an extension](extensions.md)
