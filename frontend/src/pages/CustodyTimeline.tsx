import { useState } from "react";
// The full time with its zone, because custody times are compared across places.
import { formatDate, formatExactTime } from "../components/format";
import { Check, Section } from "../components/Parts";
import type { CustodyEntry, CustodyRecord } from "../types";

// Each kind of entry gets a colour and a short word, so a long record can be read at a glance.
// The word is always written out: colour alone never carries the meaning.
const KINDS: Record<string, [word: string, look: string]> = {
  CASE_OPENED: ["Case", "bg-info text-info-ink"],
  CASE_CLOSED: ["Case", "bg-info text-info-ink"],
  CASE_REOPENED: ["Case", "bg-wait text-wait-ink"],
  MEMBER_ADDED: ["Team", "bg-off text-soft"],
  EXHIBIT_REGISTERED: ["Evidence", "bg-good text-good-ink"],
  FILE_ADDED: ["File", "bg-good text-good-ink"],
  HASH_CHECKED: ["Hash", "bg-good text-good-ink"],
  HANDOVER_ACCEPTED: ["Handover", "bg-wait text-wait-ink"],
  OUTCOME_RECORDED: ["Outcome", "bg-off text-soft"],
  REPORT_APPROVED: ["Report", "bg-info text-info-ink"],
};

function recordText(record: CustodyRecord): string {
  if (record.valid) return "Record is unchanged";
  if (record.changed_item) return `Record was changed. ${record.changed_item} does not match its entries.`;
  return `Record was changed. Entry ${record.broken_at} is the first that does not fit.`;
}

/** Entries of the same day together, the newest day first. */
function byDay(entries: CustodyEntry[]): [string, CustodyEntry[]][] {
  const days = new Map<string, CustodyEntry[]>();
  for (const entry of [...entries].reverse()) {
    const day = formatDate(entry.occurred_at);
    days.set(day, [...(days.get(day) ?? []), entry]);
  }
  return [...days];
}

function Entry({ entry, broken }: { entry: CustodyEntry; broken: boolean }) {
  const [word, look] = KINDS[entry.action] ?? ["Entry", "bg-off text-soft"];
  return (
    <li className="relative pl-10">
      <span className={`absolute top-4 left-0 grid size-[26px] place-items-center rounded-full border-4 border-page text-[11px] font-bold ${broken ? "bg-bad text-page" : "bg-teal text-page"}`}>{entry.sequence}</span>
      <div className={`flex flex-col gap-2 rounded-lg border bg-card p-4 ${broken ? "border-bad" : "border-line"}`}>
        <div className="flex flex-wrap items-center gap-3">
          <span className={`rounded-md px-2 py-0.5 text-xs font-semibold ${look}`}>{word}</span>
          <span className="text-sm text-muted">
            {formatExactTime(entry.occurred_at)}, {entry.actor}
          </span>
          {broken && <strong className="text-sm text-bad">This entry does not fit the one before it</strong>}
        </div>
        <p>{entry.summary}</p>
        <span className="font-mono text-xs text-muted" title={entry.entry_hash}>
          Hash {entry.entry_hash.slice(0, 16)}
        </span>
      </div>
    </li>
  );
}

const FIRST_DAYS = 5;

/** The custody record as a timeline. Every entry is linked to the one before it by its hash. */
export function CustodyTimeline({ record }: { record: CustodyRecord }) {
  const [all, setAll] = useState(false);
  const days = byDay(record.entries);
  const shown = all ? days : days.slice(0, FIRST_DAYS);
  return (
    <Section title="Custody record" action={<Check ok={record.valid}>{recordText(record)}</Check>}>
      {days.length ? (
        <div className="relative flex flex-col gap-6 before:absolute before:top-2 before:bottom-2 before:left-[12px] before:w-0.5 before:bg-line">
          {shown.map(([day, entries]) => (
            <div key={day} className="flex flex-col gap-3">
              <h3 className="relative ml-10 text-sm font-semibold text-soft">
                {day} <span className="font-normal text-muted">({entries.length === 1 ? "1 entry" : `${entries.length} entries`})</span>
              </h3>
              <ol className="flex flex-col gap-3">
                {entries.map((entry) => (
                  <Entry key={entry.sequence} entry={entry} broken={entry.sequence === record.broken_at} />
                ))}
              </ol>
            </div>
          ))}
        </div>
      ) : (
        <p className="text-soft">No entries yet.</p>
      )}
      {days.length > FIRST_DAYS && (
        <button type="button" className="cursor-pointer self-start font-semibold text-teal" onClick={() => setAll(!all)}>
          {all ? "Show the newest days only" : `Show all ${days.length} days`}
        </button>
      )}
    </Section>
  );
}
