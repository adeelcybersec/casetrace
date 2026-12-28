import { useCallback, useState, type FormEvent } from "react";
import { Link, useParams } from "react-router";
import { getExamination, recoverFile, searchFile } from "../api";
import { Button } from "../components/Button";
import { TextField } from "../components/Fields";
import { readForm, text } from "../components/formText";
import { formatExactTime } from "../components/format";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, Facts, Message, PageHeader, Panel, Section } from "../components/Parts";
import { Table } from "../components/Table";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { Examination, FoundFile, FoundWords } from "../types";
import { Alerts, Events, FoundFiles, Reports, summaryText, Warnings } from "./ResultView";

function Files({ fileId, result }: { fileId: string; result: Examination }) {
  const [recovered, setRecovered] = useState("");
  const { run, busy, error } = useAction();
  const canRecover = result.can_recover && result.disk_image;

  const recover = (number: number) =>
    run(async () => {
      const file = await recoverFile(fileId, number);
      setRecovered(`${file.name} was recovered and added as ${file.number}.`);
    });

  const button = (file: FoundFile, number: number) =>
    canRecover &&
    file.sha256 &&
    file.size > 0 && (
      <Button look="plain" disabled={busy} onClick={() => recover(number)}>
        {file.deleted ? "Recover" : "Take out"}
        <span className="sr-only"> {file.path}</span>
      </Button>
    );

  return (
    <FoundFiles result={result} action={button}>
      {recovered && (
        <Message look="good">
          {recovered} <Link to={`/exhibits/${result.exhibit_id}`}>Open the item</Link>
        </Message>
      )}
      <ErrorMessage error={error} />
    </FoundFiles>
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
      {(result) => (
        <>
          <PageHeader
            back={[{ to: "/cases", text: "Cases" }, { to: `/exhibits/${result.exhibit_id}`, text: result.exhibit_number }]}
            title={`Examination of ${result.file_number}`}
          >
            {summaryText(result)}
          </PageHeader>
          <Warnings result={result} />
          <Alerts result={result} />
          <Reports files={result.files} />
          <Events files={result.files} />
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
      )}
    </Loaded>
  );
}
