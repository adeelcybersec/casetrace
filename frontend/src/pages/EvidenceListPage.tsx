import { Fragment, useCallback, useState, type ReactNode } from "react";
import { Link } from "react-router";
import { describeOutcome, getEvidence } from "../api";
import { TextField } from "../components/Fields";
import { count, formatDate, formatExactTime, KINDS } from "../components/format";
import { Loaded } from "../components/Loaded";
import { Pager } from "../components/Pager";
import { EvidenceTag, Facts, PageHeader, StatusTag } from "../components/Parts";
import { useLoad } from "../components/useLoad";
import type { ListedExhibit } from "../types";
import { Choice } from "./CasesPage";

const NO_FILTER = { search: "", kind: "" };
const HEADINGS = ["Item", "Case", "Registered", "Type", "Make and model", "Serial number", "Where", "Held by"];
// Below @3xl (the box is narrower than 768px) every row is a card, as in components/Table.tsx.
const CELL =
  "px-4 py-1.5 text-left align-top wrap-anywhere @3xl:py-3 @3xl:wrap-normal [&_a]:-my-0.5 [&_a]:inline-block [&_a]:py-0.5";

function where(item: ListedExhibit): string {
  if (item.outcome) return describeOutcome(item);
  if (item.pending_handover) return `Being handed to ${item.pending_handover.receiver.name}`;
  return item.storage_place;
}

/** The cells after the item number, in the order of HEADINGS. */
function values(item: ListedExhibit): ReactNode[] {
  return [
    <>
      <Link to={`/cases/${item.case_id}`} className="font-mono">{item.case_number}</Link>
      <span className="block text-sm text-muted">{item.case_title}</span>
    </>,
    formatDate(item.registered_at),
    item.kind,
    item.make_model,
    item.serial_number,
    item.outcome ? <StatusTag>{where(item)}</StatusTag> : where(item),
    item.holder.name,
  ];
}

/** What opens under a row: the item's details, without leaving the list. */
function Details({ item }: { item: ListedExhibit }) {
  return (
    <div className="flex flex-col gap-4 rounded-lg border border-line bg-page/60 p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="text-sm font-semibold tracking-wider text-muted uppercase">Item details</h3>
        <Link to={`/exhibits/${item.id}`} className="font-semibold">
          Open the item
        </Link>
      </div>
      <div className="grid gap-x-10 gap-y-3 md:grid-cols-2">
        <Facts items={[["Item", item.number], ["Type", item.kind], ["Make and model", item.make_model], ["Serial number", item.serial_number], ["Seal number", item.seal_number]]} />
        <Facts
          items={[
            ["Case", `${item.case_number}, ${item.case_title}`],
            ["Received from", item.received_from],
            ["Condition", item.condition],
            ["Registered", formatExactTime(item.registered_at)],
            ["Files", count(item.file_count, "file")],
          ]}
        />
      </div>
    </div>
  );
}

function EvidenceRows({ items }: { items: ListedExhibit[] }) {
  const [open, setOpen] = useState<string | null>(null);
  if (!items.length) return <p className="rounded-[10px] border border-line bg-card p-6 text-soft">No item matches.</p>;
  return (
    // The roles are written out because a browser forgets what a table is when CSS changes its display.
    <div className="@container relative overflow-x-auto rounded-[10px] border border-line bg-card" role="region" aria-label="Evidence items" tabIndex={0}>
      <table role="table" className="block w-full border-collapse @3xl:table @3xl:min-w-[900px]">
        <thead role="rowgroup" className="hidden @3xl:table-header-group">
          <tr role="row" className="border-b border-line bg-head text-sm text-soft">
            <th role="columnheader" scope="col" className="w-10 px-2">
              <span className="sr-only">Details</span>
            </th>
            {HEADINGS.map((heading) => (
              <th key={heading} role="columnheader" scope="col" className="px-4 py-3 text-left align-top font-semibold">
                {heading}
              </th>
            ))}
          </tr>
        </thead>
        <tbody role="rowgroup" className="block @3xl:table-row-group">
          {items.map((item) => {
            const shown = open === item.id;
            return (
              <Fragment key={item.id}>
                {/* On a card the button sits in the top right corner, beside the item number. */}
                <tr role="row" className="relative block border-b border-row py-2 @3xl:table-row @3xl:py-0">
                  <td role="cell" className="absolute top-1 right-2 block @3xl:static @3xl:table-cell @3xl:px-2 @3xl:py-2 @3xl:align-top">
                    <button type="button" aria-expanded={shown} aria-label={`Details of ${item.number}`} className="grid size-11 cursor-pointer place-items-center rounded text-soft hover:bg-off hover:text-ink @3xl:size-8" onClick={() => setOpen(shown ? null : item.id)}>
                      <svg viewBox="0 0 24 24" aria-hidden="true" className={`size-4 transition-transform ${shown ? "rotate-90" : ""}`} fill="none" stroke="currentColor" strokeWidth="2.2">
                        <path d="M9 6l6 6-6 6" />
                      </svg>
                    </button>
                  </td>
                  <th role="rowheader" scope="row" className={`${CELL} block pr-16 @3xl:table-cell @3xl:pr-4`}>
                    <EvidenceTag number={item.number} />
                  </th>
                  {values(item).map((value, index) => {
                    const heading = HEADINGS[index + 1];
                    const shape = value === "" ? "hidden" : "grid grid-cols-[7.5rem_minmax(0,1fr)] gap-x-3";
                    const serial = heading === "Serial number" ? "font-mono text-sm" : "";
                    // An outcome is a tag that does not wrap by itself, and it can be long.
                    const tag = heading === "Where" ? "@max-3xl:[&_span]:whitespace-normal" : "";
                    return (
                      <td key={heading} role="cell" className={`${CELL} ${shape} ${serial} ${tag} @3xl:table-cell`}>
                        <span className="font-sans text-sm text-muted @3xl:hidden">{heading}</span>
                        <div className="min-w-0">{value}</div>
                      </td>
                    );
                  })}
                </tr>
                {shown && (
                  <tr role="row" className="block border-b border-row @3xl:table-row">
                    <td role="cell" colSpan={HEADINGS.length + 1} className="block px-4 py-4 wrap-anywhere @3xl:table-cell @3xl:wrap-normal">
                      <Details item={item} />
                    </td>
                  </tr>
                )}
              </Fragment>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

export function EvidenceListPage() {
  const [filters, setFilters] = useState(NO_FILTER);
  const [page, setPage] = useState(1);
  const state = useLoad(useCallback(() => getEvidence({ ...filters, page: String(page) }), [filters, page]));
  return (
    <>
      <PageHeader title="Evidence items">Every item in the cases you belong to, newest first, 20 to a page. Open a row to see its details.</PageHeader>
      <div className="grid gap-4 sm:grid-cols-2">
        <TextField name="search" type="search" label="Item, case, model or serial number" value={filters.search} onChange={(event) => (setFilters({ ...filters, search: event.target.value }), setPage(1))} />
        <Choice name="kind" label="Type" options={Object.fromEntries(KINDS.map((kind) => [kind, kind]))} value={filters.kind} choose={(kind) => (setFilters({ ...filters, kind }), setPage(1))} />
      </div>
      <Loaded state={state}>
        {({ results: items, count: total, pages }) => (
          <>
            <p className="text-soft">{count(total, "item")}</p>
            <EvidenceRows items={items} />
            <Pager page={page} pages={pages} choose={setPage} />
          </>
        )}
      </Loaded>
    </>
  );
}
