import type { ReactNode } from "react";

interface TableProps {
  label: string;
  /** Heading and width in percent. */
  columns: [string, number][];
  rows: { key: string | number; cells: ReactNode[]; marked?: boolean }[];
  empty: string;
}

// Below @2xl (the box, not the screen, is narrower than 672px) every row is a card.
// Links get a 24px target. The negative margin keeps the row height.
const CELL =
  "px-4 py-1.5 text-left align-top leading-snug border-row wrap-anywhere @2xl:py-3.5 @2xl:wrap-normal [&_a]:-my-0.5 [&_a]:inline-block [&_a]:py-0.5";

export function Table({ label, columns, rows, empty }: TableProps) {
  if (!rows.length) {
    return <p className="rounded-[10px] border border-line bg-card p-6 text-soft">{empty}</p>;
  }
  return (
    // "relative" keeps the hidden heading for screen readers inside the box. tabIndex lets the
    // keyboard scroll a table that is still wider than the box. The roles are written out because
    // a browser forgets what a table is when CSS changes its display.
    <div className="@container relative overflow-x-auto rounded-[10px] border border-line bg-card" role="region" aria-label={label} tabIndex={0}>
      <table role="table" className="block w-full border-collapse @2xl:table @2xl:min-w-[620px]">
        <thead role="rowgroup" className="hidden @2xl:table-header-group">
          <tr role="row" className="border-b border-line bg-head text-sm text-soft">
            {columns.map(([heading, width]) => (
              <th key={heading} role="columnheader" scope="col" style={{ width: `${width}%` }} className="px-4 py-3 text-left font-semibold">
                {heading || <span className="sr-only">Action</span>}
              </th>
            ))}
          </tr>
        </thead>
        <tbody role="rowgroup" className="block @2xl:table-row-group">
          {rows.map((row) => (
            <tr key={row.key} role="row" className={`block border-b border-row py-2 last:border-b-0 @2xl:table-row @2xl:py-0 ${row.marked ? "bg-wait" : ""}`}>
              {row.cells.map((cell, index) => {
                if (index === 0) {
                  return (
                    <th key={index} role="rowheader" scope="row" className={`${CELL} block font-semibold @2xl:table-cell`}>
                      {cell}
                    </th>
                  );
                }
                const heading = columns[index][0];
                const blank = cell === "" || cell === false || cell === null || cell === undefined;
                const shape = blank ? "hidden" : heading ? "grid grid-cols-[7.5rem_minmax(0,1fr)] gap-x-3" : "block";
                return (
                  <td key={index} role="cell" className={`${CELL} ${shape} @2xl:table-cell`}>
                    {heading && <span className="text-sm text-muted @2xl:hidden">{heading}</span>}
                    <div className="min-w-0">{cell}</div>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
