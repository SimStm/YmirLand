// Small pieces the demo panels share.
import { FileText, ListChecks, Package } from "lucide-react";
import type { Item } from "../items";

export function KindIcon({ kind, size = 14 }: { kind: Item["kind"]; size?: number }) {
  const C = kind === "task" ? ListChecks : kind === "asset" ? Package : FileText;
  return <C size={size} className={`kind-icon k-${kind}`} aria-hidden />;
}
