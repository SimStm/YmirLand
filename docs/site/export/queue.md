# Queue and memory

Line up several exports, run them one after the other, and see how much memory each one takes.

## TL;DR

1. Open **History → Builds** and click **Save and queue**.
2. Change the node or the settings and queue again.
3. Click **Run queue** and leave the app open.
4. Compare the estimated and the measured memory in each report.

## Queue builds {#queue}

1. Under **History → Builds**, click **Save and queue**. Change the selected node or profile and add another job. Each entry holds a copy of the document and settings at that moment.
2. Remove a pending job with ×. Click **Run queue** and keep the editor open. Jobs run in order and the queue stops on the first error. Failed entries remain available for retry or cancellation. To change parameters, cancel the job and add a new copy.
3. Open a build JSON report to inspect timings, options and diagnostics. On failure, check the stage and message. Memory in successful reports measures retained graph arrays.

## Compare export memory {#build-memory}

1. Open the **Output** tab in Properties. **Estimated peak** includes the active graph, the export process and the package. Try a draft, a smaller area or a different 3D target. A crop still evaluates the full source grid.
2. Save a job to the queue. Its estimate stays with the saved settings. Run it and open **History → Builds** to compare the blue estimate and green measurement. Both bars use the same scale within each report.
3. Download the JSON for the byte counts. A negative error_percent means the estimate was too low. **Retained graph** describes arrays held after evaluation. The worker peak also includes temporary arrays and mesh generation.

![Peak memory in three build reports](/images/ui/finished.webp)

The estimate is approximate. Leave headroom for the browser, server, GPU and other programs. The measurement covers one fresh export process. Older reports and some platforms may lack a measurement.

## Related

- [Files in the export](formats.md)
- [Large terrains and the graphics card](../terrain/large-terrains.md)
