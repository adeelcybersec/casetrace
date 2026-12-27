import { useCallback, useState } from "react";
import { Link, useParams } from "react-router";
import { getExamination, recoverFile } from "../api";
import { Button } from "../components/Button";
import { count, formatDiskTime, formatExactTime, formatSize } from "../components/format";
import { Loaded } from "../components/Loaded";
import { Check, ErrorMessage, Facts, Message, PageHeader, Panel, Section } from "../components/Parts";
import { Table } from "../components/Table";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { Examination, FoundFile } from "../types";

const hasAlert = (file: FoundFile) => file.disguised || file.rules.length > 0;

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
        {file.kind || "Kind not known"}
        {file.disguised && ", but the name hides this"}
      </span>
      {file.rules.map((one) => (
        <span key={one.rule} className="font-semibold text-bad">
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

export function ExaminationPage() {
  const { id = "" } = useParams();
  const state = useLoad(useCallback(() => getExamination(id), [id]));
  return (
    <Loaded state={state}>
      {(result) => {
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
            <Section title="Alerts">
              <Panel className="flex flex-col gap-3">
                {result.alerts.length ? (
                  result.alerts.map((alert) => (
                    <Check key={alert} ok={false}>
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
