// How large the chosen square is, and how much of it is land.
import { ExternalLink, Info } from "lucide-react";
import { useEffect, useState } from "react";
import { api, featureTask } from "../api";
import { t, type StringKey } from "../i18n";
import { areaOf, sideMetres, sizeOf, type Bounds } from "../mercator";
import type { Lang } from "../types";

interface Land {
  land_km2: number;
  land_percent: number;
}

export function AreaSize({ box, lang }: { box: Bounds; lang: Lang }) {
  const T = (k: StringKey) => t(lang, k);
  const { south, west, north, east } = box;
  const [land, setLand] = useState<Land | "failed">();
  useEffect(() => {
    const id = crypto.randomUUID();
    let on = true;
    let asked = false;
    setLand(undefined);
    // It asks the network, so it waits for the box to rest, and stops when the box moves on.
    const timer = window.setTimeout(() => {
      asked = true;
      featureTask<Land>(id, "land_area", { south, west, north, east }).then((r) => on && setLand(r), () => on && setLand("failed")).finally(() => (asked = false));
    }, 700);
    return () => {
      on = false;
      window.clearTimeout(timer);
      if (asked) void api.cancelTask(id).catch(() => {});
    };
  }, [south, west, north, east]);
  const size = sizeOf(sideMetres(box), lang);
  const known = typeof land === "object" ? land : undefined;
  const percent = known && known.land_percent.toLocaleString(lang === "pt" ? "pt-BR" : "en", { maximumFractionDigits: known.land_percent < 10 ? 1 : 0 });
  return (
    <div className="yl-size" data-area-size>
      <dl>
        <dt>{T("sizeSides")}</dt>
        <dd>{size.sides}</dd>
        <dt>{T("sizeSquare")}</dt>
        <dd>{size.area}</dd>
        <dt>{T("sizeLand")}</dt>
        <dd data-land-area aria-live="polite">
          {known ? (
            <>
              <strong>≈ {areaOf(known.land_km2, lang)}</strong> · {percent}%
            </>
          ) : (
            <span className="muted">{T(land ? "sizeUnknown" : "sizeMeasuring")}</span>
          )}
        </dd>
      </dl>
      <div className="yl-size-bar" aria-hidden data-waiting={!land || undefined}>
        <i style={{ width: `${known?.land_percent ?? 0}%` }} />
      </div>
      <div className="yl-note">
        <Info size={14} aria-hidden />
        <div>
          <p>{T("sizeNote")}</p>
          <p>{T("sizeUnity")}</p>
          <a href={T("areaSizesLink")} target="_blank" rel="noreferrer" data-area-sizes>
            {T("areaSizes")} <ExternalLink size={11} aria-hidden />
          </a>
        </div>
      </div>
    </div>
  );
}
