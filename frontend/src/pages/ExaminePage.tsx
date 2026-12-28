import type { FormEvent } from "react";
import { Link, useNavigate } from "react-router";
import { addAndExamine, examineFile, getExaminations, getPeople, makeDemo } from "../api";
import { Button } from "../components/Button";
import { FileField, SelectField } from "../components/Fields";
import { file, readForm, text } from "../components/formText";
import { count } from "../components/format";
import { useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, PageHeader, Panel, Section } from "../components/Parts";
import { Table } from "../components/Table";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { Examinations } from "../types";

const TOOLS: [string, string][] = [
  ["Disk images", "Lists files and recovers deleted ones, with The Sleuth Kit"],
  ["Windows logs", "Finds signs of an attack, with Hayabusa and Sigma rules"],
  ["Emails", "Shows signs of phishing: false sender, links and attachments"],
  ["Browser history", "Shows visits, searches and downloads of Chrome, Edge and Firefox"],
  ["Office files", "Finds dangerous macros, with olevba"],
  ["Every file", "Finds false names, photo places and known patterns, with YARA"],
];

function Tools() {
  return (
    <Section title="What CaseTrace can examine">
      <ul className="grid list-none grid-cols-[repeat(auto-fit,minmax(230px,1fr))] gap-3 p-0">
        {TOOLS.map(([name, what]) => (
          <li key={name}>
            <Panel className="h-full">
              <strong>{name}</strong>
              <p className="mt-1 text-[15px] text-soft">{what}</p>
            </Panel>
          </li>
        ))}
      </ul>
    </Section>
  );
}

function NewExamination({ items }: { items: Examinations["items"] }) {
  const navigate = useNavigate();
  const { run, busy, error, fields } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(async () => {
      const id = await addAndExamine(text(form, "item"), file(form, "file"));
      navigate(`/files/${id}/examination`);
    });
  }

  if (!items.length) {
    return (
      <Panel>
        <p>
          Register an item of evidence first. Open a case under <Link to="/cases">Cases</Link> and choose Register evidence. Then add a file here.
        </p>
      </Panel>
    );
  }
  return (
    <Panel>
      <form onSubmit={submit} className="flex flex-col gap-5" noValidate>
        <div className="grid grid-cols-[repeat(auto-fit,minmax(230px,1fr))] gap-5">
          <SelectField name="item" label="The item it comes from">
            {items.map((item) => (
              <option key={item.id} value={item.id}>
                {item.name}
              </option>
            ))}
          </SelectField>
          <FileField name="file" label="File or disk image, up to 500 MB. You cannot delete it after saving." error={fields.file} />
        </div>
        <ErrorMessage error={error} />
        <div>
          <Button type="submit" disabled={busy}>
            {busy ? "Examining. This can take some minutes…" : "Add and examine"}
          </Button>
        </div>
      </form>
    </Panel>
  );
}

function Files({ files, reload }: { files: Examinations["files"]; reload: () => void }) {
  const { run, busy, error } = useAction();
  return (
    <Section title="Files in your cases">
      <ErrorMessage error={error} />
      <Table
        label="Files in your cases"
        columns={[["File", 30], ["Case", 18], ["Result", 30], ["", 22]]}
        rows={files.map((one) => ({
          key: one.id,
          marked: one.alert_count > 0,
          cells: [
            <>
              <span className="wrap-anywhere">{one.name}</span>
              <div className="text-sm font-normal text-muted">{one.number}</div>
            </>,
            <Link to={`/cases/${one.case_id}/findings`}>{one.case_number}</Link>,
            one.examined ? (
              <span className={one.alert_count ? "font-semibold text-bad" : ""}>
                {count(one.alert_count, "alert")}, {one.deleted} deleted
              </span>
            ) : (
              "Not examined yet"
            ),
            one.examined ? (
              <Link to={`/files/${one.id}/examination`} className="font-semibold">
                Open the result<span className="sr-only"> of {one.name}</span>
              </Link>
            ) : (
              <Button look="plain" disabled={busy} onClick={() => run(() => examineFile(one.id).then(reload))}>
                {busy ? "Working…" : "Examine"}
                <span className="sr-only"> {one.name}</span>
              </Button>
            ),
          ],
        }))}
        empty="No file was added yet."
      />
    </Section>
  );
}

function Demo() {
  const navigate = useNavigate();
  const me = useMe();
  const people = useLoad(getPeople);
  const others = (people.data ?? []).filter((person) => person.id !== me.id);
  const { run, busy, error, fields } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const investigator = text(readForm(event), "investigator");
    void run(async () => navigate(`/cases/${await makeDemo(investigator)}/findings`));
  }

  return (
    <Section title="Try it with invented evidence">
      <Panel>
        <form onSubmit={submit} className="flex flex-col gap-5" noValidate>
          <p>This makes two demo cases with an attacked laptop, a USB stick and a false email. Cases cannot be deleted later.</p>
          <div className="max-w-sm">
            <SelectField name="investigator" label="Investigator in the demo cases" error={fields.investigator}>
              {others.map((person) => (
                <option key={person.id} value={person.id}>
                  {person.name}
                </option>
              ))}
            </SelectField>
          </div>
          {people.data && !others.length && <p>Another person must have an account first.</p>}
          <ErrorMessage error={error ?? people.error} />
          <div>
            <Button type="submit" look="plain" disabled={busy || !others.length}>
              {busy ? "Making and examining…" : "Make the demo cases"}
            </Button>
          </div>
        </form>
      </Panel>
    </Section>
  );
}

/** The start for every examination, so that nobody must search for it inside a case. */
export function ExaminePage() {
  const me = useMe();
  const state = useLoad(getExaminations);
  return (
    <>
      <PageHeader title="Examine evidence">Add a file or a disk image. CaseTrace examines a copy and writes the result in the custody record.</PageHeader>
      <Loaded state={state}>
        {({ items, files }) => (
          <>
            <NewExamination items={items} />
            <Files files={files} reload={state.reload} />
            {me.can_create_cases && <Demo />}
            <Tools />
          </>
        )}
      </Loaded>
    </>
  );
}
