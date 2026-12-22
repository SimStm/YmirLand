// The graph panel: nodes and wires, the cost of the last evaluation, and, when no view panel is open, a floating 3D view.
import { Activity, Timer } from "lucide-react";
import type { ReactNode } from "react";
import type { Report } from "../evaluate";
import { t, type StringKey } from "../i18n";
import { setPrefs, usePrefs } from "../prefs";
import { jsonUrl } from "../viewport";
import Graph, { type CanvasProps } from "./Graph";
import { useState } from "react";

export default function NodesPanel({ report, floating, ...p }: CanvasProps & { report?: Report; floating?: ReactNode }) {
  const T = (k: StringKey) => t(p.lang, k);
  const { nodeTimes } = usePrefs();
  const [stats, setStats] = useState(false);
  return (
    <div className="yl-nodes" data-nodes>
      <Graph {...p} costs={nodeTimes ? p.costs : undefined} />
      <div className="yl-hud tl">
        <span>
          {p.graph.nodes.length}/64 nodes{report ? ` · ${(report.elapsed_ms / 1000).toFixed(2)} s` : ""}
        </span>
        <button type="button" data-node-times aria-pressed={nodeTimes} title={T("nodeTimes")} aria-label={T("nodeTimes")} onClick={() => setPrefs({ nodeTimes: !nodeTimes })}>
          <Timer size={13} />
        </button>
        <button type="button" data-stats aria-pressed={stats} disabled={!report} title={T("statsYL")} aria-label={T("statsYL")} onClick={() => setStats(!stats)}>
          <Activity size={13} />
        </button>
      </div>
      {stats && report && (
        <div className="yl-report">
          <strong>
            {T("statsYL")} · {report.evaluated}/{report.nodes}
          </strong>
          <div>
            {report.edges} ↗ · {report.elapsed_ms} ms · {(report.retained_bytes / 1048576).toFixed(1)} MiB
          </div>
          <h4>{T("costYL")}</h4>
          {report.profile.map((r) => (
            <div key={r.node}>
              #{r.node + 1} {T(r.op)}
              {r.resolution && (
                <span>
                  {" "}
                  · {r.resolution}² · {r.amount}
                </span>
              )}{" "}
              · {r.ms} ms
            </div>
          ))}
          <a download="profile.json" href={jsonUrl(report)}>
            {T("reportYL")}
          </a>
        </div>
      )}
      {floating && <div className="yl-float">{floating}</div>}
    </div>
  );
}
