// What the map source seems to miss in an imported area.
import type { MapGaps } from "../evaluate";
import { t } from "../i18n";
import type { Lang } from "../types";

/** Says when the map source has much less than what the ground shows. */
export function Gaps({ gaps, lang }: { gaps?: MapGaps; lang: Lang }) {
  const say = (key: "fewRoads" | "fewTrees", values?: Record<string, number>) =>
    values && (
      <small role="status" className="warn" data-map-gap={key}>
        {Object.entries(values).reduce((text, [k, v]) => text.replace(`{${k}}`, v.toLocaleString(lang === "pt" ? "pt-BR" : "en")), t(lang, key))}
      </small>
    );
  return (
    <>
      {say("fewRoads", gaps?.few_roads)}
      {say("fewTrees", gaps?.few_trees)}
    </>
  );
}
