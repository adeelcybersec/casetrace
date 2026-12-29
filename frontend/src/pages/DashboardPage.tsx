import type { ReactNode } from "react";
import { Link } from "react-router";
import { getDashboard, getMyOrganization } from "../api";
import { DonutChart, LineChart } from "../components/Charts";
import { CASE_STATES, CATEGORIES, count, formatDate, formatTime } from "../components/format";
import { useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { EvidenceTag, PriorityTag, Section, StatusTag } from "../components/Parts";
import { Table } from "../components/Table";
import { useLoad } from "../components/useLoad";
import type { CaseState, Dashboard, Task } from "../types";
import { InvitationRow, RequestRow } from "./OrganizationPage";

const STATE_COLOURS: Record<CaseState, string> = {
  DRAFT: "var(--color-edge)",
  OPEN: "var(--color-chart-1)",
  IN_REVIEW: "var(--color-chart-3)",
  APPROVED: "var(--color-chart-2)",
  CLOSED: "var(--color-chart-4)",
};

function taskLink(task: Task): [string, string] {
  if (task.kind === "HANDOVER") return ["/handovers", "Confirm"];
  if (task.kind === "REVIEW") return [`/reports/${task.report_id}/review`, "Review"];
  return [`/cases/${task.case_id}/report`, "Open report"];
}

function Card({ title, action, children, className = "" }: { title: string; action?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section aria-label={title} className={`flex flex-col gap-4 rounded-[10px] border border-line bg-card p-5 ${className}`}>
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-[15px] font-semibold text-soft">{title}</h2>
        {action}
      </div>
      {children}
    </section>
  );
}

function Stat({ label, value, note }: { label: string; value: number; note: string }) {
  return (
    <div className="rounded-[10px] border border-line bg-card p-5">
      <div className="text-sm text-muted">{label}</div>
      <div className="mt-1 text-3xl font-bold">{value}</div>
      <div className="mt-1 text-sm text-soft">{note}</div>
    </div>
  );
}

function greeting(name: string): string {
  const hour = new Date().getHours();
  const part = hour < 12 ? "morning" : hour < 18 ? "afternoon" : "evening";
  return `Good ${part}, ${name}!`;
}

/** "2026-03" becomes "Mar 26", like the axis of a chart. */
function monthLabel(month: string): string {
  const [year, number] = month.split("-").map(Number);
  return new Date(year, number - 1, 1).toLocaleDateString("en-GB", { month: "short", year: "2-digit" });
}

function Figures({ data }: { data: Dashboard }) {
  const working = data.by_state.OPEN + data.by_state.IN_REVIEW;
  const late = data.late_task_count ? `${data.late_task_count} past the deadline` : "None past the deadline";
  return (
    <>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Stat label="All cases" value={data.case_count} note={`${data.by_state.CLOSED} closed`} />
        <Stat label="Investigations in progress" value={working} note={`${data.by_state.IN_REVIEW} in review`} />
        <Stat label="Evidence items" value={data.exhibit_count} note={`${data.held_by_me} held by you`} />
        <Stat label="Your open tasks" value={data.open_task_count} note={late} />
      </div>
      <div className="grid gap-4 lg:grid-cols-[minmax(300px,1fr)_2fr]">
        <Card title="Cases by state">
          <DonutChart title="Cases by state" slices={(Object.keys(CASE_STATES) as CaseState[]).map((state) => ({ label: CASE_STATES[state], value: data.by_state[state], colour: STATE_COLOURS[state] }))} />
        </Card>
        <Card title="Cases and evidence (last 12 months)">
          <LineChart
            title="Cases and evidence per month"
            labels={data.months.map(monthLabel)}
            series={[
              { name: "Cases", values: data.cases_per_month, colour: "var(--color-chart-1)" },
              { name: "Evidence items", values: data.exhibits_per_month, colour: "var(--color-chart-2)" },
            ]}
          />
        </Card>
      </div>
    </>
  );
}

function Lists({ data }: { data: Dashboard }) {
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <Card title="Upcoming tasks">
        {data.my_tasks.length ? (
          <ul className="flex flex-col divide-y divide-row">
            {data.my_tasks.map((task) => (
              <li key={task.id} className="flex items-start justify-between gap-3 py-2.5">
                <span>
                  {task.title}
                  <span className="block text-sm text-muted">Due {formatDate(task.deadline)}</span>
                </span>
                <span className="flex flex-none items-center gap-2">
                  <PriorityTag priority={task.priority} />
                  <Link to={`/cases/${task.case_id}`} className="inline-block py-1 font-mono text-sm">{task.case_number}</Link>
                </span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-soft">No open task is given to you.</p>
        )}
      </Card>
      <Card title="Recent activity">
        {data.activity.length ? (
          <ul className="flex flex-col divide-y divide-row">
            {data.activity.map((entry) => (
              <li key={entry.id} className="flex items-start justify-between gap-3 py-2.5">
                <span>
                  {entry.summary}
                  <span className="block text-sm text-muted">
                    {entry.actor}, {formatTime(entry.at)}
                  </span>
                </span>
                {entry.case_id && <Link to={`/cases/${entry.case_id}`} className="flex-none py-0.5 font-mono text-sm">{entry.case_number}</Link>}
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-soft">Nothing has happened in your cases yet.</p>
        )}
      </Card>
    </div>
  );
}

/** Invitations for me, and requests to join for the owner, with their answers right here. */
function Notices() {
  const state = useLoad(getMyOrganization);
  if (!state.data) return null;
  const { organization, invitations } = state.data;
  const requests = organization?.my_role === "OWNER" ? organization.requests : [];
  if (!invitations.length && !requests.length) return null;
  return (
    <Card title="Notifications" action={<Link to="/organization" className="font-semibold">Organization</Link>}>
      {invitations.map((one) => <InvitationRow key={one.id} invitation={one} reload={state.reload} />)}
      {requests.map((one) => <RequestRow key={one.id} request={one} reload={state.reload} />)}
    </Card>
  );
}

export function DashboardPage() {
  const me = useMe();
  return (
    <Loaded state={useLoad(getDashboard)}>
      {(data) => (
        <>
          <header className="flex flex-col gap-1.5">
            <h1 className="text-3xl/tight font-bold">{greeting(me.name)}</h1>
            <p className="text-[17px] text-soft">Here is what is happening with your cases today.</p>
          </header>
          <Notices />
          <Figures data={data} />
          <Section title="Waiting for you">
            <Table
              label="Waiting for you"
              columns={[["Task", 46], ["Case", 22], ["Since", 16], ["", 16]]}
              rows={data.tasks.map((task) => {
                const [to, action] = taskLink(task);
                return {
                  key: `${task.kind}-${task.case_id}-${task.exhibit_number}`,
                  cells: [
                    // The task itself is a link too, so there is a large place to click or touch.
                    <Link to={to}>
                      {task.text} {task.exhibit_number && <EvidenceTag number={task.exhibit_number} />}
                    </Link>,
                    <Link to={`/cases/${task.case_id}`} className="font-semibold">{task.case_number}</Link>,
                    formatTime(task.since),
                    <Link to={to} className="font-semibold">{action}</Link>,
                  ],
                };
              })}
              empty="You have no tasks now."
            />
          </Section>
          <Section title="My cases" action={<Link to="/cases" className="font-semibold">See all cases</Link>}>
            <Table
              label="My cases"
              columns={[["Case", 16], ["Title", 30], ["Category", 16], ["Priority", 12], ["State", 13], ["You hold", 13]]}
              rows={data.open_cases.map((one) => ({
                key: one.id,
                cells: [
                  <Link to={`/cases/${one.id}`} className="font-mono">{one.number}</Link>,
                  one.title,
                  CATEGORIES[one.category],
                  <PriorityTag priority={one.priority} />,
                  <StatusTag>{CASE_STATES[one.state]}</StatusTag>,
                  one.held_by_me ? count(one.held_by_me, "item") : "Nothing",
                ],
              }))}
              empty="You do not belong to an open case yet. A case manager must add you."
            />
          </Section>
          <Lists data={data} />
        </>
      )}
    </Loaded>
  );
}
