import { Link } from "react-router";
import { getDashboard } from "../api";
import { CASE_STATES, count, formatTime } from "../components/format";
import { Loaded } from "../components/Loaded";
import { EvidenceTag, PageHeader, Section, StatusTag } from "../components/Parts";
import { Table } from "../components/Table";
import { useLoad } from "../components/useLoad";
import type { Task } from "../types";

function taskLink(task: Task): [string, string] {
  if (task.kind === "HANDOVER") return ["/handovers", "Confirm"];
  if (task.kind === "REVIEW") return [`/reports/${task.report_id}/review`, "Review"];
  return [`/cases/${task.case_id}/report`, "Open report"];
}

function taskRow(task: Task) {
  const [to, action] = taskLink(task);
  return {
    key: `${task.kind}-${task.case_id}-${task.exhibit_number}`,
    cells: [
      // On a phone the last column is off the screen, so the task itself is a link too.
      <Link to={to}>
        {task.text} {task.exhibit_number && <EvidenceTag number={task.exhibit_number} />}
      </Link>,
      <Link to={`/cases/${task.case_id}`} className="font-semibold">
        {task.case_number}
      </Link>,
      formatTime(task.since),
      <Link to={to} className="font-semibold">
        {action}
      </Link>,
    ],
  };
}

const NUMBERS = ["Nothing", "One thing", "Two things", "Three things", "Four things", "Five things"];

function intro(tasks: number): string {
  return `${NUMBERS[tasks] ?? `${tasks} things`} ${tasks > 1 ? "are" : "is"} waiting for you.`;
}

export function DashboardPage() {
  return (
    <Loaded state={useLoad(getDashboard)}>
      {({ tasks, open_cases }) => (
        <>
          <PageHeader title="Your tasks">{intro(tasks.length)}</PageHeader>
          <Section title="Waiting for you">
            <Table
              label="Waiting for you"
              columns={[["Task", 46], ["Case", 22], ["Since", 16], ["", 16]]}
              rows={tasks.map(taskRow)}
              empty="You have no tasks now."
            />
          </Section>
          <Section title="Your open cases" action={<Link to="/cases" className="font-semibold">See all cases</Link>}>
            <Table
              label="Your open cases"
              columns={[["Case", 22], ["Title", 38], ["State", 18], ["You hold", 22]]}
              rows={open_cases.map((one) => ({
                key: one.id,
                cells: [
                  <Link to={`/cases/${one.id}`}>{one.number}</Link>,
                  one.title,
                  <StatusTag>{CASE_STATES[one.state]}</StatusTag>,
                  one.held_by_me ? count(one.held_by_me, "item") : "Nothing yet",
                ],
              }))}
              empty="You do not belong to an open case yet. A case lead must add you."
            />
          </Section>
        </>
      )}
    </Loaded>
  );
}
