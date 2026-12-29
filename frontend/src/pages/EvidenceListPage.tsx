import { Fragment, useCallback, useState } from "react";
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
const CELL = "px-4 py-3 text-left align-top";

function where(item: ListedExhibit): string {
  if (item.outcome) return describeOutcome(item);
  if (item.pending_handover) return `Being handed to ${item.pending_handover.receiver.name}`;
  return item.storage_place;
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
    <div className="relative overflow-x-auto rounded-[10px] border border-line bg-card" role="region" aria-label="Evidence items" tabIndex={0}>
      <table className="w-full min-w-[900px] border-collapse">
        <thead>
          <tr className="border-b border-line bg-head text-sm text-soft">
            <th scope="col" className="w-10 px-2">
              <span className="sr-only">Details</span>
            </th>
            {HEADINGS.map((heading) => (
              <th key={heading} scope="col" className={`${CELL} font-semibold`}>
                {heading}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {items.map((item) => {
            const shown = open === item.id;
            return (
              <Fragment key={item.id}>
                <tr className="border-b border-row">
                  <td className="px-2 py-2 align-top">
                    <button type="button" aria-expanded={shown} aria-label={`Details of ${item.number}`} className="grid size-8 cursor-pointer place-items-center rounded text-soft hover:bg-off hover:text-ink" onClick={() => setOpen(shown ? null : item.id)}>
                      <svg viewBox="0 0 24 24" aria-hidden="true" className={`size-4 transition-transform ${shown ? "rotate-90" : ""}`} fill="none" stroke="currentColor" strokeWidth="2.2">
                        <path d="M9 6l6 6-6 6" />
                      </svg>
                    </button>
                  </td>
                  <th scope="row" className={CELL}>
                    <EvidenceTag number={item.number} />
                  </th>
                  <td className={CELL}>
                    <Link to={`/cases/${item.case_id}`} className="font-mono">{item.case_number}</Link>
                    <span className="block text-sm text-muted">{item.case_title}</span>
                  </td>
                  <td className={CELL}>{formatDate(item.registered_at)}</td>
                  <td className={CELL}>{item.kind}</td>
                  <td className={CELL}>{item.make_model}</td>
                  <td className={`${CELL} font-mono text-sm`}>{item.serial_number}</td>
                  <td className={CELL}>{item.outcome ? <StatusTag>{where(item)}</StatusTag> : where(item)}</td>
                  <td className={CELL}>{item.holder.name}</td>
                </tr>
                {shown && (
                  <tr className="border-b border-row">
                    <td colSpan={HEADINGS.length + 1} className="px-4 py-4">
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
