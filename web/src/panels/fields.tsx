// Fields shared by Properties, the view's Display card and the map area.
import type { ReactNode } from "react";

export function Slider({
  label,
  value,
  max = 100,
  min = 0,
  unit,
  initial,
  resetLabel,
  onChange,
}: {
  label: string;
  value: number;
  max?: number;
  min?: number;
  unit?: string;
  /** the default: a small button brings it back when the value differs */
  initial?: number;
  resetLabel?: string;
  onChange: (v: number) => void;
}) {
  return (
    <div className="yl-slider-row">
      <label className="yl-slider">
        <span>
          {label}
          {unit ? <i> {unit}</i> : null}
        </span>
        <input type="number" min={min} max={max} value={value} onChange={(e) => e.target.validity.valid && e.target.value !== "" && onChange(+e.target.value)} />
        <input type="range" min={min} max={max} value={value} aria-label={label} onChange={(e) => onChange(+e.target.value)} />
      </label>
      {initial !== undefined && value !== initial && (
        <button type="button" className="yl-reset" data-reset title={`${resetLabel ?? ""} (${initial})`} aria-label={`${resetLabel ?? ""}: ${label}`} onClick={() => onChange(initial)}>
          ↺
        </button>
      )}
    </div>
  );
}

export function Check({ label, checked, onChange, title, ...rest }: { label: ReactNode; checked: boolean; title?: string; onChange: (v: boolean) => void } & Record<`data-${string}`, string | boolean | undefined>) {
  return (
    <label title={title}>
      {label}
      <input type="checkbox" checked={checked} onChange={(e) => onChange(e.target.checked)} {...rest} />
    </label>
  );
}
