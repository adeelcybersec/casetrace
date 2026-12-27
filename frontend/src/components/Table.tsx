import type { ReactNode } from "react";

interface TableProps {
  label: string;
  /** Heading and width in percent. */
  columns: [string, number][];
  rows: { key: string | number; cells: ReactNode[]; marked?: boolean }[];
  empty: string;
}

const CELL = "px-4 py-3.5 text-left align-top leading-snug border-row";

export function Table({ label, columns, rows, empty }: TableProps) {
  if (!rows.length) {
    return <p className="rounded-[10px] border border-line bg-white p-6 text-soft">{empty}</p>;
  }
  return (
    // A table wider than a phone scrolls inside this box. tabIndex lets the keyboard scroll it,
    // and "relative" keeps the hidden heading for screen readers inside it.
    <div className="relative overflow-x-auto rounded-[10px] border border-line bg-white" role="region" aria-label={label} tabIndex={0}>
      <table className="w-full min-w-[620px] border-collapse">
        <thead>
          <tr className="border-b border-line bg-head text-sm text-soft">
            {columns.map(([heading, width]) => (
              <th key={heading} scope="col" style={{ width: `${width}%` }} className="px-4 py-3 text-left font-semibold">
                {heading || <span className="sr-only">Action</span>}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.key} className={`border-b border-row last:border-b-0 ${row.marked ? "bg-wait" : ""}`}>
              {row.cells.map((cell, index) =>
                index === 0 ? (
                  <th key={index} scope="row" className={`${CELL} font-semibold`}>
                    {cell}
                  </th>
                ) : (
                  <td key={index} className={CELL}>
                    {cell}
                  </td>
                ),
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
