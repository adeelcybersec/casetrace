import { useCallback, type FormEvent } from "react";
import { Link } from "react-router";
import { changePassword, getCases } from "../api";
import { Button } from "../components/Button";
import { TextField } from "../components/Fields";
import { readForm, text } from "../components/formText";
import { CASE_STATES, ORG_ROLES, ROLES } from "../components/format";
import { useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, Facts, PageHeader, Panel, Section, StatusTag } from "../components/Parts";
import { useToast } from "../components/Toast";
import { useAction } from "../components/useAction";
import { Table } from "../components/Table";
import { useLoad } from "../components/useLoad";

function PasswordForm() {
  const { run, busy, error, fields } = useAction();
  const toast = useToast();

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    const page = event.currentTarget;
    void run(async () => {
      await changePassword(text(form, "current_password"), text(form, "new_password"));
      page.reset();
      toast("Your new password is saved.");
    });
  }

  return (
    <Section title="Change your password">
      <Panel className="max-w-[680px]">
        <form onSubmit={submit} className="flex flex-col gap-4" noValidate>
          <TextField name="current_password" label="Current password" type="password" autoComplete="current-password" error={fields.current_password} />
          <TextField name="new_password" label="New password, at least 12 characters" type="password" autoComplete="new-password" error={fields.new_password} />
          {!Object.keys(fields).length && <ErrorMessage error={error} />}
          <Button type="submit" disabled={busy}>
            Save password
          </Button>
        </form>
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
      <PasswordForm />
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
