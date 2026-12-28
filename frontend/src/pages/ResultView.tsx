// What the tools found. The page of an examination and the quick check both use it.
import { useState, type ReactNode } from "react";
import { Button } from "../components/Button";
import { count, formatDiskTime, formatSize } from "../components/format";
import { Check, Message, Panel, Section } from "../components/Parts";
import { Table } from "../components/Table";
import type { FoundFile, QuickCheck } from "../types";

const MAX_EVENTS = 200;

const hasAlert = (file: FoundFile) => file.disguised || file.rules.length > 0 || Boolean(file.report?.alerts.length);

const FILTERS: [string, (file: FoundFile) => boolean][] = [
  ["All", () => true],
  ["Deleted", (file) => file.deleted],
  ["With alerts", hasAlert],
  ["Photos with a place", (file) => Boolean(file.photo.place)],
];

function Name({ file }: { file: FoundFile }) {
  return (
    <>
      <span className="wrap-anywhere">{file.path}</span>
      {file.deleted && <div className="mt-1 text-sm font-semibold text-bad">Deleted</div>}
    </>
  );
}

function Details({ file }: { file: FoundFile }) {
  const { camera, taken, place, damaged } = file.photo;
  const lines = [camera && `Camera: ${camera}`, taken && `Taken: ${taken}`, place && `Place: ${place}`, damaged, file.note].filter(Boolean);
  return (
    <div className="flex flex-col gap-1.5">
      <span className={file.disguised ? "font-semibold text-bad" : ""}>
        {file.kind || (file.report ? "Text" : "Kind not known")}
        {file.disguised && ", but the name hides this"}
      </span>
      {file.report && <span className="font-semibold">{file.report.title}</span>}
      {[...file.rules, ...(file.report?.alerts ?? [])].map((one) => (
        <span key={one.meaning} className="font-semibold text-bad">
          {one.meaning}
          {one.technique && ` (${one.technique})`}
        </span>
      ))}
      {lines.map((line) => (
        <span key={line} className="text-[15px] text-soft">
          {line}
        </span>
      ))}
      {file.sha256 && <span className="font-mono text-xs text-muted wrap-anywhere">SHA-256 {file.sha256}</span>}
    </div>
  );
}

interface FilesProps {
  result: QuickCheck;
  /** The button beside one file, when the page has one. */
  action?: (file: FoundFile, number: number) => ReactNode;
  children?: ReactNode;
}

export function FoundFiles({ result, action, children }: FilesProps) {
  const [filter, setFilter] = useState(0);
  const rows = result.files
    .map((file, number) => ({ file, number }))
    .filter(({ file }) => FILTERS[filter][1](file))
    .map(({ file, number }) => ({
      key: number,
      cells: [<Name file={file} />, <Details file={file} />, formatDiskTime(file.modified), formatSize(file.size), action?.(file, number)],
    }));

  return (
    <Section title="Files">
      <div className="flex flex-wrap gap-3" role="group" aria-label="Show">
        {FILTERS.map(([label, fits], index) => (
          <Button key={label} look={index === filter ? "main" : "plain"} aria-pressed={index === filter} onClick={() => setFilter(index)}>
            {label} ({result.files.filter(fits).length})
          </Button>
        ))}
      </div>
      {children}
      <Table label="Files" columns={[["File", 25], ["What it is", 36], ["Changed", 14], ["Size", 10], ["", 15]]} rows={rows} empty="No file fits." />
      <p className="max-w-[44em] text-[15px] text-soft">Times are shown exactly as the disk stores them. The disk may not say which time zone it used.</p>
    </Section>
  );
}

/** What each email, history, log or document tells. */
export function Reports({ files }: { files: FoundFile[] }) {
  const told = files.filter((file) => file.report?.facts.length);
  if (!told.length) return null;
  return (
    <Section title="What the files tell">
      {told.map((file, index) => (
        <Panel key={index}>
          <details>
            <summary className="min-h-11 cursor-pointer content-center font-semibold wrap-anywhere">
              {file.report?.title}: {file.path}
            </summary>
            <dl className="mt-3 flex flex-col gap-2">
              {file.report?.facts.map(([label, value], index) => (
                <div key={index} className="flex flex-wrap gap-x-4">
                  <dt className="w-44 text-[15px] text-muted">{label}</dt>
                  <dd className="min-w-0 flex-1 wrap-anywhere">{value}</dd>
                </div>
              ))}
            </dl>
          </details>
        </Panel>
      ))}
    </Section>
  );
}

/** Visits, logins and other events of all files in one list, in the order of time. */
export function Events({ files }: { files: FoundFile[] }) {
  const events = files.flatMap((file) => (file.report?.events ?? []).map((event) => ({ ...event, path: file.path })));
  if (!events.length) return null;
  events.sort((one, other) => one.time.localeCompare(other.time));
  const last = events.slice(-MAX_EVENTS);
  return (
    <Section title="What happened, in order">
      {events.length > last.length && <p>Only the last {MAX_EVENTS} of {events.length} events are shown.</p>}
      <Table
        label="Events"
        columns={[["Time (UTC)", 20], ["What happened", 55], ["Found in", 25]]}
        rows={last.map((event, index) => ({
          key: index,
          cells: [formatDiskTime(event.time), <span className="wrap-anywhere">{event.text}</span>, <span className="wrap-anywhere">{event.path}</span>],
        }))}
        empty="No events."
      />
    </Section>
  );
}

const unreadCount = (result: QuickCheck) => result.files.filter((file) => file.note || file.report?.title.startsWith("Damaged")).length;

/** "Nothing suspicious" may be said only when everything was read. */
const isWhole = (result: QuickCheck) => result.complete && !result.lost_folders && !unreadCount(result);

/** Says what could not be read, so that nobody takes a short list for a complete one. */
export function Warnings({ result }: { result: QuickCheck }) {
  const unread = unreadCount(result);
  return (
    <>
      {!result.complete && <Message look="wait">Only the first {result.files.length} files were examined.</Message>}
      {Boolean(result.lost_folders) && <Message look="wait">{count(result.lost_folders ?? 0, "folder")} could not be read.</Message>}
      {unread > 0 && <Message look="wait">{count(unread, "file")} could not be read completely. Look at the notes below.</Message>}
    </>
  );
}

export function Alerts({ result }: { result: QuickCheck }) {
  const hidden = result.alert_count - result.alerts.length;
  return (
    <Section title={result.alert_count ? `Alerts (${result.alert_count})` : "Alerts"}>
      <Panel className="flex flex-col gap-3">
        {result.alerts.length ? (
          result.alerts.map((alert, index) => (
            <Check key={index} ok={false}>
              {alert}
            </Check>
          ))
        ) : isWhole(result) ? (
          <Check ok>Our tools found nothing suspicious.</Check>
        ) : (
          <p className="font-semibold">No alert in the parts that could be read. The other parts were not checked.</p>
        )}
        {hidden > 0 && <p>And {hidden} more. Use the filter below.</p>}
        <p className="text-[15px] text-soft">An alert is a hint for a person. It proves nothing by itself.</p>
      </Panel>
    </Section>
  );
}

export function summaryText(result: QuickCheck): string {
  const kind = result.disk_image ? "a disk image with " : "";
  return `${result.file_name}: ${kind}${count(result.files.length, "file")}, ${result.files.filter((file) => file.deleted).length} deleted.`;
}
