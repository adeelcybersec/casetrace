import { useCallback, useState } from "react";
import { Link } from "react-router";
import { getCases, setEmailNotifications } from "../api";
import { CASE_STATES, ORG_ROLES, ROLES } from "../components/format";
import { useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, Facts, PageHeader, Panel, Section, StatusTag } from "../components/Parts";
import { useToast } from "../components/Toast";
import { useAction } from "../components/useAction";
import { Table } from "../components/Table";
import { useLoad } from "../components/useLoad";

function EmailSetting({ allowed }: { allowed: boolean }) {
  const [on, setOn] = useState(allowed);
  const { run, busy, error } = useAction();
  const toast = useToast();
  const flip = () =>
    run(() =>
      setEmailNotifications(!on).then((me) => {
        setOn(me.email_notifications);
        toast(me.email_notifications ? "Email notifications are on." : "Email notifications are off.");
      }),
    );
  return (
    <Section title="Settings">
      <Panel>
        <div className="flex flex-wrap items-center justify-between gap-4">
          <span>
            <strong id="email-label">Email notifications</strong>
            <span className="block text-soft">Invitations, requests to join, answers and handover reminders. The dashboard shows them either way.</span>
          </span>
          <button type="button" role="switch" aria-checked={on} aria-labelledby="email-label" disabled={busy} onClick={flip} className={`relative h-7 w-12 flex-none cursor-pointer rounded-full transition-colors ${on ? "bg-teal" : "bg-off"}`}>
            <span className={`absolute top-1 size-5 rounded-full bg-ink transition-all ${on ? "left-6" : "left-1"}`} />
          </button>
        </div>
        <ErrorMessage error={error} />
      </Panel>
    </Section>
  );
}

export function ProfilePage() {
  const me = useMe();
  const cases = useLoad(useCallback(() => getCases({}), []));
  const kind = me.is_administrator ? "Site administrator" : me.org_role ? ORG_ROLES[me.org_role] : "Not in an organization yet";
  return (
    <>
      <PageHeader title="Your profile">The owner of your organization decides your role there.</PageHeader>
      <Panel>
        <Facts items={[["Name", me.name], ["Email", me.email], ["Organization", me.organization?.name ?? "None"], ["Role", kind]]} />
      </Panel>
      <EmailSetting allowed={me.email_notifications} />
      <Section title="Your roles in cases">
        <Loaded state={cases}>
          {({ results: all }) => (
            <Table
              label="Your roles in cases"
              columns={[["Case", 22], ["Title", 40], ["Your role", 20], ["State", 18]]}
              rows={all.map((one) => ({
                key: one.id,
                cells: [<Link to={`/cases/${one.id}`} className="font-mono">{one.number}</Link>, one.title, ROLES[one.my_role], <StatusTag>{CASE_STATES[one.state]}</StatusTag>],
              }))}
              empty="You do not belong to a case yet."
            />
          )}
        </Loaded>
      </Section>
    </>
  );
}
