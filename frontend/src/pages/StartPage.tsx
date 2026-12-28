import type { ChangeEvent, FormEvent } from "react";
import { Link, useNavigate } from "react-router";
import { examineFile, getDashboard, getExaminations, getPeople, getSample, makeDemo, quickCheck } from "../api";
import { Button } from "../components/Button";
import { FileField, SelectField } from "../components/Fields";
import { readForm, text } from "../components/formText";
import { count } from "../components/format";
import { useChecked, useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, Message, PageHeader, Panel, Section, Steps } from "../components/Parts";
import { Table } from "../components/Table";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { Examinations } from "../types";
import { CheckedFile } from "./CheckedFile";
import { STEPS } from "./steps";

/** Name, what the person learns, tool, and the invented or public sample. */
const TOOLS: [string, string, string, string?][] = [
  ["Disk or USB image", "See all files, find deleted ones and files with a false name.", "The Sleuth Kit, YARA", "laptop.dd"],
  ["Suspicious email", "Is it phishing? See a false sender, false links and dangerous attachments.", "Email examiner", "phishing.eml"],
  ["Windows event log", "Was the computer attacked? See new administrators, logins and cleared logs.", "Hayabusa, Sigma rules", "new-user.evtx"],
  ["Browser history", "See visits, searches and downloads of Chrome, Edge or Firefox.", "History examiner", "History"],
  ["Office document", "Does it hold a dangerous macro?", "olevba"],
  ["Photo or any file", "Where was the photo taken? Is the file really what its name says?", "Photo data, YARA"],
];

function CheckForm() {
  const [, setChecked] = useChecked();
  const { run, busy, error, fields } = useAction();
  const check = (load: () => Promise<File>) =>
    run(async () => {
      const file = await load();
      setChecked({ file, result: await quickCheck(file) });
      window.scrollTo(0, 0);
    });

  function choose(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = ""; // so that the same file can be chosen again after an error
    if (file) void check(async () => file);
  }

  return (
    <>
      <Panel className="flex flex-col gap-4">
        <FileField name="file" label="Choose a file from your computer, up to 500 MB" error={fields.file} onChange={choose} disabled={busy} />
        <p className="text-[15px] text-soft">The check starts at once. You need no case, and CaseTrace does not keep the file.</p>
        {busy && <Message look="wait">Checking the file. A large disk image can take some minutes…</Message>}
        <ErrorMessage error={error} />
      </Panel>
      <Section title="What you can check">
        <ul className="grid list-none grid-cols-[repeat(auto-fit,minmax(260px,1fr))] gap-3 p-0">
          {TOOLS.map(([name, what, tool, sample]) => (
            <li key={name}>
              <Panel className="flex h-full flex-col gap-2">
                <strong className="text-lg">{name}</strong>
                <p>{what}</p>
                <p className="text-sm text-muted">With: {tool}</p>
                {sample && (
                  <div className="mt-auto pt-2">
                    <Button look="plain" disabled={busy} onClick={() => check(() => getSample(sample))}>
                      Try a sample<span className="sr-only">: {name}</span>
                    </Button>
                  </div>
                )}
              </Panel>
            </li>
          ))}
        </ul>
      </Section>
    </>
  );
}

function Waiting() {
  const { data } = useLoad(getDashboard);
  if (!data?.tasks.length) return null;
  return (
    <Message look="wait">
      {count(data.tasks.length, "task")} waiting for you. <Link to="/tasks">Open your tasks</Link>
    </Message>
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
              one.can_examine && <Button look="plain" disabled={busy} onClick={() => run(() => examineFile(one.id).then(reload))}>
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
    void run(async () => {
      const { case_id, complete } = await makeDemo(investigator);
      const notice = "Not every demo file was examined, because the examiner was busy. Open Check a file and choose Examine beside it.";
      navigate(`/cases/${case_id}/findings`, { state: complete ? null : { notice } });
    });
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

/** The first screen: check a file, look at the result, and only then think about a case. */
export function StartPage() {
  const me = useMe();
  const [checked] = useChecked();
  const state = useLoad(getExaminations);
  if (checked) return <CheckedFile checked={checked} places={state} />;
  return (
    <>
      <PageHeader title="What do you want to check?">Choose a file or try a sample. You see the findings at once, and can then save the file as evidence.</PageHeader>
      <Steps label="How CaseTrace works" steps={STEPS} current={0} />
      <Waiting />
      <CheckForm />
      <Loaded state={state}>{({ files }) => <>{files.length > 0 && <Files files={files} reload={state.reload} />}</>}</Loaded>
      {me.can_create_cases && <Demo />}
    </>
  );
}
