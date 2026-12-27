import { useCallback, useState } from "react";
import { Link, useParams } from "react-router";
import { getIndicators, getTimeline } from "../api";
import { TextField } from "../components/Fields";
import { formatDiskTime } from "../components/format";
import { Loaded } from "../components/Loaded";
import { Message, PageHeader, Section } from "../components/Parts";
import { Table } from "../components/Table";
import { useLoad } from "../components/useLoad";
import type { Indicator, Timeline } from "../types";

function Indicators({ list }: { list: Indicator[] }) {
  const linked = list.filter((one) => one.cases.length);
  return (
    <Section title="Indicators">
      {linked.length > 0 && <Message look="wait">{linked.length} of these also appear in another case of yours. The cases may be connected.</Message>}
      <Table
        label="Indicators"
        columns={[["Value", 45], ["Kind", 20], ["Found in", 15], ["Other cases", 20]]}
        rows={list.map((one) => ({
          key: one.kind + one.value,
          marked: one.cases.length > 0,
          cells: [
            <span className="font-mono text-sm wrap-anywhere">{one.value}</span>,
            one.kind,
            one.files.join(", "),
            one.cases.map((other) => (
              <Link key={other.id} to={`/cases/${other.id}/findings`} className="mr-3 font-semibold">
                {other.number}
              </Link>
            )),
          ],
        }))}
        empty="No address, site or suspicious file was found yet. Examine a file first."
      />
    </Section>
  );
}

function Lines({ timeline }: { timeline: Timeline }) {
  const [words, setWords] = useState("");
  const small = words.toLowerCase();
  const lines = timeline.lines.filter((line) => `${line.text} ${line.path}`.toLowerCase().includes(small));
  return (
    <Section title="Timeline">
      {!timeline.complete && <Message look="wait">Only the newest {timeline.lines.length} lines are shown.</Message>}
      <TextField name="filter" label="Show only lines with" value={words} onChange={(event) => setWords(event.target.value)} />
      <Table
        label="Timeline"
        columns={[["Time", 20], ["What happened", 50], ["Evidence", 30]]}
        rows={lines.map((line, index) => ({
          key: index,
          cells: [
            <>
              {formatDiskTime(line.time)}
              <div className="text-sm font-normal text-muted">{line.clock}</div>
            </>,
            <span className="wrap-anywhere">{line.text}</span>,
            <span className="wrap-anywhere">
              <Link to={`/files/${line.file_id}/examination`} className="font-semibold">
                {line.file}
              </Link>{" "}
              {line.path}
            </span>,
          ],
        }))}
        empty="No line fits. Examine a file to fill the timeline."
      />
      <p className="max-w-[44em] text-[15px] text-soft">A disk or camera may use its own time zone, so its times can differ from UTC by some hours.</p>
    </Section>
  );
}

/** What all examined files of a case tell together. */
export function FindingsPage() {
  const { id = "" } = useParams();
  const state = useLoad(useCallback(async () => ({ timeline: await getTimeline(id), indicators: await getIndicators(id) }), [id]));
  return (
    <>
      <PageHeader title="Findings" back={[{ to: "/cases", text: "Cases" }, { to: `/cases/${id}`, text: "This case" }]}>
        Everything that the examined files of this case tell, in one place.
      </PageHeader>
      <Loaded state={state}>
        {({ timeline, indicators }) => (
          <>
            <Indicators list={indicators} />
            <Lines timeline={timeline} />
          </>
        )}
      </Loaded>
    </>
  );
}
