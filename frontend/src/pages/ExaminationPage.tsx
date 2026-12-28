import { useCallback, useState, type FormEvent } from "react";
import { Link, useParams } from "react-router";
import { getExamination, recoverFile, searchFile } from "../api";
import { Button } from "../components/Button";
import { TextField } from "../components/Fields";
import { readForm, text } from "../components/formText";
import { count, formatDiskTime, formatExactTime, formatSize } from "../components/format";
import { Loaded } from "../components/Loaded";
import { Check, ErrorMessage, Facts, Message, PageHeader, Panel, Section } from "../components/Parts";
import { Table } from "../components/Table";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { Examination, FoundFile, FoundWords } from "../types";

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

function Files({ fileId, result }: { fileId: string; result: Examination }) {
  const [filter, setFilter] = useState(0);
  const [recovered, setRecovered] = useState("");
  const { run, busy, error } = useAction();
  const canRecover = result.can_recover && result.disk_image;

  const recover = (number: number) =>
    run(async () => {
      const file = await recoverFile(fileId, number);
      setRecovered(`${file.name} was recovered and added as ${file.number}.`);
    });

  const rows = result.files
    .map((file, number) => ({ file, number }))
    .filter(({ file }) => FILTERS[filter][1](file))
    .map(({ file, number }) => ({
      key: number,
      cells: [
        <Name file={file} />,
        <Details file={file} />,
        formatDiskTime(file.modified),
        formatSize(file.size),
        canRecover && file.sha256 && file.size > 0 && (
          <Button look="plain" disabled={busy} onClick={() => recover(number)}>
            {file.deleted ? "Recover" : "Take out"}
            <span className="sr-only"> {file.path}</span>
          </Button>
        ),
      ],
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
      {recovered && (
        <Message look="good">
          {recovered} <Link to={`/exhibits/${result.exhibit_id}`}>Open the item</Link>
        </Message>
      )}
      <ErrorMessage error={error} />
      <Table label="Files" columns={[["File", 25], ["What it is", 36], ["Changed", 14], ["Size", 10], ["", 15]]} rows={rows} empty="No file fits." />
      <p className="max-w-[44em] text-[15px] text-soft">Times are shown exactly as the disk stores them. The disk may not say which time zone it used.</p>
    </Section>
  );
}

/** What each email, history, log or document tells. */
function Reports({ files }: { files: FoundFile[] }) {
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

function SearchInside({ fileId }: { fileId: string }) {
  const [found, setFound] = useState<FoundWords[] | null>(null);
  const { run, busy, error, fields } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const words = text(readForm(event), "words");
    void run(async () => setFound(await searchFile(fileId, words)));
  }

  return (
    <Section title="Search inside">
      <form onSubmit={submit} className="flex flex-wrap items-end gap-3" noValidate>
        <div className="flex-[1_1_260px]">
          <TextField name="words" label="Words in any file, also deleted ones" error={fields.words} />
        </div>
        <Button type="submit" disabled={busy}>
          {busy ? "Searching…" : "Search"}
        </Button>
      </form>
      <ErrorMessage error={error} />
      {found && (
        <Table
          label="Search results"
          columns={[["File", 35], ["Text around the words", 65]]}
          rows={found.map((one, index) => ({ key: index, cells: [one.path, <span className="font-mono text-sm wrap-anywhere">{one.text}</span>] }))}
          empty="No file that could be read holds these words."
        />
      )}
    </Section>
  );
}

export function ExaminationPage() {
  const { id = "" } = useParams();
  const state = useLoad(useCallback(() => getExamination(id), [id]));
  return (
    <Loaded state={state}>
      {(result) => {
        const unread = result.files.filter((file) => file.note || file.report?.title.startsWith("Damaged")).length;
        const hidden = result.alert_count - result.alerts.length;
        return (
          <>
            <PageHeader
              back={[{ to: "/cases", text: "Cases" }, { to: `/exhibits/${result.exhibit_id}`, text: result.exhibit_number }]}
              title={`Examination of ${result.file_number}`}
            >
              {result.file_name}: {result.disk_image ? "a disk image with " : ""}
              {count(result.files.length, "file")}, {result.files.filter((file) => file.deleted).length} deleted.
            </PageHeader>
            {!result.complete && <Message look="wait">Only the first {result.files.length} files were examined.</Message>}
            {Boolean(result.lost_folders) && <Message look="wait">{count(result.lost_folders ?? 0, "folder")} could not be read.</Message>}
            {unread > 0 && <Message look="wait">{count(unread, "file")} could not be read completely. Look at the notes below.</Message>}
            <Section title="Alerts">
              <Panel className="flex flex-col gap-3">
                {result.alerts.length ? (
                  result.alerts.map((alert, index) => (
                    <Check key={index} ok={false}>
                      {alert}
                    </Check>
                  ))
                ) : (
                  <Check ok>Nothing suspicious was found.</Check>
                )}
                {hidden > 0 && <p>And {hidden} more. Use the filter below.</p>}
                <p className="text-[15px] text-soft">An alert is a hint for a person. It proves nothing by itself.</p>
              </Panel>
            </Section>
            <Reports files={result.files} />
            <SearchInside fileId={id} />
            <Files fileId={id} result={result} />
            <Section title="How it was examined">
              <Panel>
                <Facts
                  items={[
                    ["Examined by", `${result.examined_by}, ${formatExactTime(result.examined_at)}`],
                    ["Tools", result.tools],
                    ["Original", "Not changed. A copy with the same hash was examined."],
                    ["Hash of the original", <span className="font-mono text-sm wrap-anywhere">{result.file_sha256}</span>],
                    ["Hash of this result", <span className="font-mono text-sm wrap-anywhere">{result.result_sha256}</span>],
                  ]}
                />
              </Panel>
            </Section>
          </>
        );
      }}
    </Loaded>
  );
}
