import { useCallback, useState, type ReactNode } from "react";
import { Link, useParams } from "react-router";
import { getCase, getCustody, getExhibits, getNotes } from "../api";
import { Button, LinkButton } from "../components/Button";
import { CASE_STATES, count, formatExactTime, formatTime, ROLES } from "../components/format";
import { Loaded } from "../components/Loaded";
import { Check, EvidenceTag, Facts, PageHeader, Panel, Section, Steps } from "../components/Parts";
import { Table } from "../components/Table";
import { useLoad } from "../components/useLoad";
import type { CaseDetail, CaseState, CustodyRecord, Exhibit, Note, Role } from "../types";
import { AddNoteForm, AddPersonForm, ReopenForm } from "./CaseForms";

const STATES = Object.keys(CASE_STATES) as CaseState[];

function names(detail: CaseDetail, role: Role): string {
  return detail.people.filter((one) => one.role === role).map((one) => one.name).join(", ") || "Nobody yet";
}

function CaseFacts({ detail }: { detail: CaseDetail }) {
  return (
    <Panel>
      <Facts
        items={[
          ["Case", <span className="font-mono">{detail.number}</span>],
          ["Authority", detail.authority],
          ["Lead", names(detail, "LEAD")],
          ["Investigators", names(detail, "INVESTIGATOR")],
          ["Reviewer", names(detail, "REVIEWER")],
          ["Your role", ROLES[detail.my_role]],
        ]}
      />
    </Panel>
  );
}

function filesText(exhibit: Exhibit): string {
  const files = exhibit.files.filter((file) => file.kind !== "PHOTO").length;
  return files ? `${count(files, "file")}, hash recorded` : "No files yet";
}

function EvidenceTable({ exhibits }: { exhibits: Exhibit[] }) {
  return (
    <Table
      label="Evidence"
      columns={[["Number", 20], ["Item", 34], ["Held by", 20], ["Files", 26]]}
      rows={exhibits.map((one) => ({
        key: one.id,
        cells: [
          <Link to={`/exhibits/${one.id}`} className="no-underline">
            <EvidenceTag number={one.number} />
          </Link>,
          one.make_model,
          one.outcome ? CASE_OUTCOMES[one.outcome] : one.holder.name,
          filesText(one),
        ],
      }))}
      empty="No evidence is registered yet."
    />
  );
}

const CASE_OUTCOMES = { RETURNED: "Returned", KEPT: "Kept", DISPOSED: "Disposed of" };

function NotesTable({ notes }: { notes: Note[] }) {
  return (
    <Table
      label="Notes and findings"
      columns={[["Note", 56], ["Evidence", 18], ["Written by", 26]]}
      rows={notes.map((note) => ({
        key: note.id,
        cells: [
          note.text,
          note.exhibit_number ? <EvidenceTag number={note.exhibit_number} /> : "",
          `${note.author}, ${formatTime(note.created_at)}`,
        ],
      }))}
      empty="No notes yet."
    />
  );
}

function recordText(record: CustodyRecord): string {
  if (record.valid) return "Record is unchanged";
  if (record.changed_item) return `Record was changed. ${record.changed_item} does not match its entries.`;
  return `Record was changed. Entry ${record.broken_at} is the first that does not fit.`;
}

function CustodyTable({ record }: { record: CustodyRecord }) {
  return (
    <Section
      title="Custody record"
      action={
        <Check ok={record.valid}>{recordText(record)}</Check>
      }
    >
      <Table
        label="Custody record"
        columns={[["No.", 8], ["What happened", 40], ["Recorded by", 17], ["Time", 17], ["Hash", 18]]}
        rows={record.entries.map((entry) => ({
          key: entry.sequence,
          marked: entry.sequence === record.broken_at,
          cells: [
            entry.sequence,
            entry.summary,
            entry.actor,
            formatExactTime(entry.occurred_at),
            <span className="font-mono text-sm">{entry.entry_hash.slice(0, 12)}</span>,
          ],
        }))}
        empty="No entries yet."
      />
    </Section>
  );
}

/** One sentence and one link: what this person can do now. */
function nextStep(detail: CaseDetail, exhibits: Exhibit[]): [string, string?, string?] {
  const files = exhibits.flatMap((one) => one.files.map((file) => ({ ...file, exhibit: one.id }))).filter((file) => file.kind !== "PHOTO");
  const stored = files.filter((file) => file.kind === "UPLOADED");
  const works = detail.my_role !== "REVIEWER";
  if (detail.state === "DRAFT" && detail.my_role !== "LEAD") return ["The case lead must add an investigator. Then the case opens."];
  if (detail.state === "DRAFT") return ["Add an investigator. Then the case opens, and evidence can be registered."];
  if (detail.state === "IN_REVIEW") return ["The reviewer reads the report, and approves or returns it."];
  if (detail.state === "APPROVED") return ["The case lead closes the case and exports the signed file."];
  if (detail.state === "CLOSED") return ["The case is closed. The case lead can export it or reopen it."];
  if (!works) return ["The investigators are working. You get a task when a report is ready for review."];
  if (!exhibits.length) return ["Register the first item of evidence.", `/cases/${detail.id}/register`, "Register evidence"];
  if (!files.length) return ["Check a file that comes from an item, and save it as evidence.", "/", "Check a file"];
  if (!stored.length) return ["Write the report. Files outside CaseTrace cannot be examined here.", `/cases/${detail.id}/report`, "Open the report"];
  if (!stored.some((file) => file.examination)) return ["Examine the file of this item.", `/exhibits/${stored[0].exhibit}`, "Open the item"];
  return ["Read the findings of all files, and then write the report.", `/cases/${detail.id}/findings`, "Open the findings"];
}

function NextStep({ detail, exhibits }: { detail: CaseDetail; exhibits: Exhibit[] }) {
  const [sentence, to, action] = nextStep(detail, exhibits);
  return (
    <Panel className="flex flex-wrap items-center justify-between gap-4 border-l-4 border-l-teal">
      <p>
        <strong>Next step:</strong> {sentence}
      </p>
      {to && <LinkButton to={to}>{action}</LinkButton>}
    </Panel>
  );
}

function mainAction(detail: CaseDetail): ReactNode {
  const lead = detail.my_role === "LEAD";
  if (lead && ["APPROVED", "CLOSED"].includes(detail.state)) {
    return <LinkButton to={`/cases/${detail.id}/close`}>{detail.state === "CLOSED" ? "Export" : "Close and export"}</LinkButton>;
  }
  if (detail.my_role !== "REVIEWER" && detail.state === "OPEN") {
    return <LinkButton to={`/cases/${detail.id}/report`}>Write report</LinkButton>;
  }
  return null;
}

type OpenForm = "person" | "reopen" | "note" | null;

export function CasePage() {
  const id = Number(useParams().id);
  const [form, setForm] = useState<OpenForm>(null);
  const state = useLoad(
    useCallback(async () => {
      const [detail, exhibits, notes, custody] = await Promise.all([getCase(id), getExhibits(id), getNotes(id), getCustody(id)]);
      return { detail, exhibits, notes, custody };
    }, [id]),
  );
  const close = (saved: boolean) => {
    setForm(null);
    if (saved) state.reload();
  };

  return (
    <Loaded state={state}>
      {({ detail, exhibits, notes, custody }) => {
        const lead = detail.my_role === "LEAD";
        const canWork = detail.my_role !== "REVIEWER" && detail.state === "OPEN";
        return (
          <>
            <PageHeader title={detail.title} back={[{ to: "/cases", text: "Cases" }]} action={mainAction(detail)} />
            <Steps label="Case progress" steps={STATES.map((one) => CASE_STATES[one])} current={STATES.indexOf(detail.state)} />
            <NextStep detail={detail} exhibits={exhibits} />
            <CaseFacts detail={detail} />
            {lead && !form && (
              <div className="flex flex-wrap gap-3">
                {detail.state !== "CLOSED" && <Button look="plain" onClick={() => setForm("person")}>Add person</Button>}
                {["APPROVED", "CLOSED"].includes(detail.state) && <Button look="plain" onClick={() => setForm("reopen")}>Reopen case</Button>}
              </div>
            )}
            {form === "person" && <AddPersonForm detail={detail} close={close} />}
            {form === "reopen" && <ReopenForm caseId={id} close={close} />}
            <Section title="Evidence" action={
                <div className="flex flex-wrap gap-3">
                  <LinkButton look="plain" to={`/cases/${id}/findings`}>Findings</LinkButton>
                  {canWork && <LinkButton look="plain" to={`/cases/${id}/register`}>Register evidence</LinkButton>}
                </div>
              }>
              <EvidenceTable exhibits={exhibits} />
            </Section>
            <Section title="Notes and findings" action={canWork && !form && <Button look="plain" onClick={() => setForm("note")}>Add note</Button>}>
              {form === "note" && <AddNoteForm caseId={id} exhibits={exhibits} close={close} />}
              <NotesTable notes={notes} />
            </Section>
            <CustodyTable record={custody} />
          </>
        );
      }}
    </Loaded>
  );
}
