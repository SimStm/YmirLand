// The satellite colour ramps of the core (color_ramps), loaded once and shared by the display and the colour node.
import { useEffect, useState } from "react";
import { feature } from "./api";
import type { RampSet } from "./viewport";

let once: Promise<RampSet> | undefined;
const load = () =>
  (once ??= feature<RampSet>("color_ramps").catch((e) => {
    once = undefined;
    throw e;
  }));

export function useRamps(): RampSet | null {
  const [set, keep] = useState<RampSet | null>(null);
  useEffect(() => {
    let live = true;
    load().then((r) => live && keep(r), () => {});
    return () => {
      live = false;
    };
  }, []);
  return set;
}
