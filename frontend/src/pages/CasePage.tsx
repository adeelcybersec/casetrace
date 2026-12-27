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
