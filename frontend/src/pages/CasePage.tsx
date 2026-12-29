import { useCallback, useState, type ReactNode } from "react";
import { Link, useParams } from "react-router";
import { getCase, getCustody, getExhibits, getNotes, getTasks } from "../api";
import { Button, LinkButton } from "../components/Button";
import { CASE_STATES, CATEGORIES, count, formatTime, PRIORITIES, ROLES } from "../components/format";
import { Loaded } from "../components/Loaded";
import { EvidenceTag, Facts, PageHeader, Panel, Section, Steps } from "../components/Parts";
import { Table } from "../components/Table";
import { useLoad } from "../components/useLoad";
import type { CaseDetail, CaseState, Exhibit, Note, Role } from "../types";
import { CustodyTimeline } from "./CustodyTimeline";
import { TaskSection } from "./TaskSection";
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
          ["Category", CATEGORIES[detail.category]],
          ["Priority", PRIORITIES[detail.priority]],
          ["Case manager", names(detail, "MANAGER")],
          ["Investigators", names(detail, "INVESTIGATOR")],
          ["Forensic analysts", names(detail, "ANALYST")],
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

/** One sentence and one link: what this person can do now. */
function nextStep(detail: CaseDetail, exhibits: Exhibit[]): [string, string?, string?] {
  const role = detail.my_role;
  if (detail.state === "DRAFT" && role !== "MANAGER") return ["The case manager must add an investigator. Then the case opens."];
  if (detail.state === "DRAFT") return ["Add an investigator. Then the case opens, and evidence can be registered."];
  if (detail.state === "IN_REVIEW") return ["The case manager reads the report, and approves or returns it."];
  if (detail.state === "APPROVED") return ["The case manager closes the case and exports the signed file."];
  if (detail.state === "CLOSED") return ["The case is closed. The case manager can export it or reopen it."];
  if (!exhibits.length && role === "ANALYST") return ["An investigator registers the evidence first."];
  if (!exhibits.length) return ["Register the first item of evidence.", `/cases/${detail.id}/register`, "Register evidence"];
  if (role === "MANAGER") return ["The investigators and analysts are working. You get a task when a report is ready for review."];
  return ["Add the files of each item, hand items over when needed, and then write the report.", `/cases/${detail.id}/report`, "Open the report"];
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
  const manager = detail.my_role === "MANAGER";
  if (manager && ["APPROVED", "CLOSED"].includes(detail.state)) {
    return <LinkButton to={`/cases/${detail.id}/close`}>{detail.state === "CLOSED" ? "Export" : "Close and export"}</LinkButton>;
  }
  if (!manager && detail.state === "OPEN") {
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
      const [detail, exhibits, notes, custody, tasks] = await Promise.all([getCase(id), getExhibits(id), getNotes(id), getCustody(id), getTasks(id)]);
      return { detail, exhibits, notes, custody, tasks };
    }, [id]),
  );
  const close = (saved: boolean) => {
    setForm(null);
    if (saved) state.reload();
  };

  return (
    <Loaded state={state}>
      {({ detail, exhibits, notes, custody, tasks }) => {
        const manager = detail.my_role === "MANAGER";
        const isOpen = detail.state === "OPEN";
        const canRegister = isOpen && detail.my_role !== "ANALYST";
        return (
          <>
            <PageHeader title={detail.title} back={[{ to: "/cases", text: "Cases" }]} action={mainAction(detail)} />
            <Steps label="Case progress" steps={STATES.map((one) => CASE_STATES[one])} current={STATES.indexOf(detail.state)} />
            <NextStep detail={detail} exhibits={exhibits} />
            <CaseFacts detail={detail} />
            {manager && !form && (
              <div className="flex flex-wrap gap-3">
                {detail.state !== "CLOSED" && <Button look="plain" onClick={() => setForm("person")}>Add person</Button>}
                {["APPROVED", "CLOSED"].includes(detail.state) && <Button look="plain" onClick={() => setForm("reopen")}>Reopen case</Button>}
              </div>
            )}
            {form === "person" && <AddPersonForm detail={detail} close={close} />}
            {form === "reopen" && <ReopenForm caseId={id} close={close} />}
            <Section title="Evidence" action={
                <div className="flex flex-wrap gap-3">
                  {canRegister && <LinkButton look="plain" to={`/cases/${id}/register`}>Register evidence</LinkButton>}
                </div>
              }>
              <EvidenceTable exhibits={exhibits} />
            </Section>
            <TaskSection detail={detail} tasks={tasks} reload={state.reload} />
            <Section title="Notes and findings" action={isOpen && !form && <Button look="plain" onClick={() => setForm("note")}>Add note</Button>}>
              {form === "note" && <AddNoteForm caseId={id} exhibits={exhibits} close={close} />}
              <NotesTable notes={notes} />
            </Section>
            <CustodyTimeline record={custody} />
          </>
        );
      }}
    </Loaded>
  );
}
