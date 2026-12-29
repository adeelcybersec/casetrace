// Two small charts drawn as SVG, so that no chart package is needed. Each chart also has a
// legend with the numbers, so the meaning never depends on colour or on seeing the picture.

import { useState } from "react";

export interface Slice {
  label: string;
  value: number;
  colour: string;
}

/** A ring cut into slices, with the total in the middle. Pointing at a slice, or at its line in
 * the legend, makes the slice grow and shows its name and number in the middle. */
export function DonutChart({ title, slices }: { title: string; slices: Slice[] }) {
  const [active, setActive] = useState<number | null>(null);
  const total = slices.reduce((sum, one) => sum + one.value, 0);
  const radius = 60;
  const length = 2 * Math.PI * radius;
  const parts = slices.map((one) => (total ? (one.value / total) * length : 0));
  const starts = parts.map((_, index) => parts.slice(0, index).reduce((sum, part) => sum + part, 0));
  const shown = active === null ? null : slices[active];
  const share = shown && total ? Math.round((shown.value / total) * 100) : 0;
  const point = (index: number | null) => ({ onMouseEnter: () => setActive(index), onMouseLeave: () => setActive(null) });
  return (
    <div className="flex flex-wrap items-center gap-6">
      <svg viewBox="0 0 160 160" className="size-44 flex-none overflow-visible" role="img" aria-label={`${title}: ${total} in all`}>
        <circle cx="80" cy="80" r={radius} fill="none" stroke="var(--color-off)" strokeWidth="22" />
        {slices.map((one, index) => (
          <circle
            key={one.label}
            {...point(index)}
            cx="80"
            cy="80"
            r={radius}
            fill="none"
            stroke={one.colour}
            strokeWidth={active === index ? 30 : 22}
            strokeDasharray={`${parts[index]} ${length - parts[index]}`}
            strokeDashoffset={-starts[index]}
            transform="rotate(-90 80 80)"
            opacity={active === null || active === index ? 1 : 0.35}
            className="cursor-pointer transition-all duration-200"
          />
        ))}
        <text x="80" y={shown ? 74 : 78} textAnchor="middle" className="pointer-events-none fill-ink text-[26px] font-bold">
          {shown ? shown.value : total}
        </text>
        <text x="80" y={shown ? 92 : 98} textAnchor="middle" className="pointer-events-none fill-muted text-[11px]">
          {shown ? shown.label : "cases"}
        </text>
        {shown && (
          <text x="80" y="107" textAnchor="middle" className="pointer-events-none fill-muted text-[11px]">
            {share}% of {total}
          </text>
        )}
      </svg>
      <ul className="flex min-w-[150px] flex-1 flex-col gap-1 text-[15px]">
        {slices.map((one, index) => (
          <li key={one.label}>
            {/* A button, so that the keyboard can show a slice as well as the mouse. */}
            <button
              type="button"
              {...point(index)}
              onFocus={() => setActive(index)}
              onBlur={() => setActive(null)}
              className={`flex w-full cursor-pointer items-center justify-between gap-3 rounded px-2 py-1 text-left ${active === index ? "bg-off" : ""}`}
            >
              <span className="flex items-center gap-2">
                <span className="size-3 rounded-sm" style={{ background: one.colour }} />
                {one.label}
              </span>
              <strong>{one.value}</strong>
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}

export interface Series {
  name: string;
  values: number[];
  colour: string;
}

const WIDTH = 600;
const HEIGHT = 220;
const LEFT = 36;
// Room for half of the last month label, which is centred on the last dot.
const RIGHT = 36;
const BOTTOM = 30;
// The drawing shrinks with its box, so a narrow box needs larger text to stay readable.
const AXIS_TEXT = "fill-muted text-[11px] @max-[600px]:text-[14px] @max-lg:text-[23px]";

/** Lines over the months, with dots on each value. */
export function LineChart({ title, labels, series }: { title: string; labels: string[]; series: Series[] }) {
  const top = Math.max(4, ...series.flatMap((one) => one.values));
  const x = (index: number) => LEFT + (index * (WIDTH - LEFT - RIGHT)) / Math.max(1, labels.length - 1);
  const y = (value: number) => 8 + (1 - value / top) * (HEIGHT - BOTTOM - 8);
  const steps = [0, Math.round(top / 2), top];
  return (
    <div className="@container flex flex-col gap-3">
      <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} className="w-full" role="img" aria-label={`${title}, ${labels[0]} to ${labels.at(-1)}`}>
        {steps.map((step) => (
          <g key={step}>
            <line x1={LEFT} x2={WIDTH} y1={y(step)} y2={y(step)} stroke="var(--color-line)" />
            <text x={LEFT - 6} y={y(step)} textAnchor="end" dominantBaseline="central" className={AXIS_TEXT}>
              {step}
            </text>
          </g>
        ))}
        {labels.map((label, index) => (
          <text key={label} x={x(index)} y={HEIGHT - 6} textAnchor="middle" className={(labels.length - 1 - index) % 2 ? `${AXIS_TEXT} @max-lg:hidden` : AXIS_TEXT}>
            {label}
          </text>
        ))}
        {series.map((one) => (
          <g key={one.name}>
            <polyline points={one.values.map((value, index) => `${x(index)},${y(value)}`).join(" ")} fill="none" stroke={one.colour} strokeWidth="2.5" strokeLinejoin="round" />
            {one.values.map((value, index) => (
              <circle key={index} cx={x(index)} cy={y(value)} r="3.5" fill={one.colour}>
                <title>{`${one.name}, ${labels[index]}: ${value}`}</title>
              </circle>
            ))}
          </g>
        ))}
      </svg>
      <ul className="flex flex-wrap justify-center gap-5 text-sm text-soft">
        {series.map((one) => (
          <li key={one.name} className="flex items-center gap-2">
            <span className="size-3 rounded-full" style={{ background: one.colour }} />
            {one.name}: {one.values.reduce((sum, value) => sum + value, 0)} in all
          </li>
        ))}
      </ul>
    </div>
  );
}
