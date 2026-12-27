# Queue and memory

Line up several exports, run them one after the other, and see how much memory each one takes.

## TL;DR

1. Open **History → Builds** and click **Save and queue**.
2. Change the node or the settings and queue again.
3. Click **Run queue** and leave the app open.
4. Compare the estimated and the measured memory in each report.

## Queue exports {#queue}

1. Open **History → Builds**.
2. Click **Save and queue**. The entry keeps a copy of the project and of the settings as they are now.
3. Change the selected node or the settings.
4. Click **Save and queue** again.
5. Click **×** on an entry you do not want.
6. Click **Run queue** and leave the app open. The exports run in order.

The queue stops at the first error, and the entry stays there for you to run again or cancel. To change its settings, cancel it and add a new one.

## Read a report {#report}

1. In **History → Builds**, open the JSON of an export.
2. Look at the times and the options it used.
3. If it failed, read the stage and the message.

## Compare the memory {#build-memory}

1. Open **Properties → Output** and look at **Estimated peak**. It counts the graph, the export and the package.
2. Try a smaller resolution or another **3D target** and watch the number change. A crop saves little, because the whole terrain is still computed.
3. Queue the export and run it.
4. In **History → Builds**, compare the blue bar (estimated) with the green one (measured).

![Peak memory in three build reports](/images/ui/finished.webp)

| In the JSON | What it is |
| --- | --- |
| **Retained graph** | the heights, masks and colours kept after the graph is computed |
| Worker peak | the most memory the export used, with temporary data and the mesh |
| `error_percent` below zero | the export used more than the estimate |

The estimate is not exact. Leave room for the browser, the app and the other programs.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The queue stopped | an export failed, and the next ones wait | open its report, fix the cause and run the queue again |
| A queued export has old settings | each entry keeps a copy from the moment it was added | remove it and add it again |
| A report has no measured memory | it is an older report, or the system does not give the number | run the export again on Windows to compare |

## Related

- [Files in the export](formats.md)
- [Large terrains and the graphics card](../terrain/large-terrains.md)
