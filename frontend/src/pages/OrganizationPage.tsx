import { useState, type FormEvent } from "react";
import { acceptRequest, answerInvitation, askToJoin, changeOrgRole, getMyOrganization, getOrganizations, invitePerson, makeOrganization, refuseRequest } from "../api";
import { Button } from "../components/Button";
import { SelectField, TextField } from "../components/Fields";
import { formatTime, ORG_ROLES } from "../components/format";
import { readForm, text } from "../components/formText";
import { useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, PageHeader, Panel, Section } from "../components/Parts";
import { Table } from "../components/Table";
import { useToast } from "../components/Toast";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { JoinItem, MyOrganization, Organization, OrgRole } from "../types";

// The owner is made with the organization, so only these two can be given.
const GIVEN: OrgRole[] = ["MANAGER", "MEMBER"];

function RoleChoice({ name, label, value, choose }: { name: string; label: string; value?: OrgRole; choose?: (role: OrgRole) => void }) {
  return (
    <SelectField name={name} label={label} defaultValue={value ?? "MEMBER"} onChange={choose && ((event) => choose(event.target.value as OrgRole))}>
      {GIVEN.map((role) => (
        <option key={role} value={role}>
          {ORG_ROLES[role]}
        </option>
      ))}
    </SelectField>
  );
}

/** An invitation to me: accept or decline. Also used on the dashboard. */
export function InvitationRow({ invitation, reload }: { invitation: JoinItem; reload: () => void }) {
  const { run, busy, error } = useAction();
  const toast = useToast();
  const answer = (accept: boolean) =>
    run(() =>
      answerInvitation(invitation.id, accept).then(() => {
        toast(accept ? `You joined ${invitation.organization}.` : "Invitation declined.");
        if (accept) window.location.assign("/");
        else reload();
      }),
    );
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-line bg-page/40 p-4">
      <span>
        <strong>{invitation.organization}</strong> invites you to join as {ORG_ROLES[invitation.role ?? "MEMBER"]}.
        <span className="block text-sm text-muted">{formatTime(invitation.created_at)}</span>
      </span>
      <span className="flex gap-2">
        <Button disabled={busy} onClick={() => answer(true)}>Accept</Button>
        <Button look="plain" disabled={busy} onClick={() => answer(false)}>Decline</Button>
      </span>
      <ErrorMessage error={error} />
    </div>
  );
}

/** A request to join my organization: the owner picks a role and accepts, or refuses. */
export function RequestRow({ request, reload }: { request: JoinItem; reload: () => void }) {
  const { run, busy, error } = useAction();
  const toast = useToast();
  const [role, setRole] = useState<OrgRole>("MEMBER");
  const accept = () => run(() => acceptRequest(request.id, role).then(() => (toast(`${request.name} joined.`), reload())));
  const refuse = () => run(() => refuseRequest(request.id).then(() => (toast("Request refused."), reload())));
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-line bg-page/40 p-4">
      <span className="min-w-0 flex-1 basis-60">
        <strong>{request.name}</strong> ({request.email}) asks to join.
        {request.message && <span className="block text-soft">"{request.message}"</span>}
        <span className="block text-sm text-muted">{formatTime(request.created_at)}</span>
      </span>
      <span className="flex flex-wrap items-center gap-2">
        {/* The label is for screen readers only, so that the box lines up with the buttons. */}
        <span className="w-full sm:w-44 [&_label]:sr-only">
          <RoleChoice name={`role-${request.id}`} label="Role" value={role} choose={setRole} />
        </span>
        <Button disabled={busy} onClick={accept}>Accept</Button>
        <Button look="plain" disabled={busy} onClick={refuse}>Refuse</Button>
      </span>
      <ErrorMessage error={error} />
    </div>
  );
}

function CreateForm() {
  const { run, busy, error, fields } = useAction();
  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(() => makeOrganization(text(form, "name")).then(() => window.location.assign("/organization")));
  }
  return (
    <Panel>
      <form onSubmit={submit} className="flex flex-col gap-4" noValidate>
        <h2 className="text-xl font-bold">Make your own organization</h2>
        <p className="text-soft">You become its owner. You invite people and give each one a role.</p>
        <TextField name="name" label="Name of the organization" error={fields.name} />
        <ErrorMessage error={error} />
        <div>
          <Button type="submit" disabled={busy}>Make organization</Button>
        </div>
      </form>
    </Panel>
  );
}

function JoinList({ mine }: { mine: MyOrganization }) {
  const labs = useLoad(getOrganizations);
  const { run, busy, error } = useAction();
  const toast = useToast();
  const asked = new Set(mine.my_requests.map((one) => one.organization));
  const ask = (id: number, name: string) => run(() => askToJoin(id, "").then(() => (toast(`Request sent to ${name}.`), window.location.reload())));
  return (
    <Section title="Or ask to join an organization">
      <ErrorMessage error={error} />
      <Loaded state={labs}>
        {(all) => (
          <Table
            label="Organizations"
            columns={[["Organization", 70], ["", 30]]}
            rows={all.map((lab) => ({
              key: lab.id,
              cells: [lab.name, asked.has(lab.name) ? <span className="text-soft">Waiting for the owner</span> : <Button look="plain" disabled={busy} onClick={() => ask(lab.id, lab.name)}>Ask to join</Button>],
            }))}
            empty="There is no organization yet. Make the first one."
          />
        )}
      </Loaded>
    </Section>
  );
}

function NoOrganization({ mine, reload }: { mine: MyOrganization; reload: () => void }) {
  return (
    <>
      <PageHeader title="Join your team">You work inside one organization. Only its people can see its cases.</PageHeader>
      {mine.invitations.length > 0 && (
        <Section title="Invitations for you">
          {mine.invitations.map((one) => <InvitationRow key={one.id} invitation={one} reload={reload} />)}
        </Section>
      )}
      <CreateForm />
      <JoinList mine={mine} />
    </>
  );
}

function InviteForm({ reload }: { reload: () => void }) {
  const { run, busy, error, fields } = useAction();
  const toast = useToast();
  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    const element = event.currentTarget;
    void run(() =>
      invitePerson(text(form, "email"), text(form, "role") as OrgRole).then(() => {
        toast("Invitation sent.");
        element.reset();
        reload();
      }),
    );
  }
  return (
    <form onSubmit={submit} className="grid items-end gap-4 sm:grid-cols-[2fr_1fr_auto]" noValidate>
      <TextField name="email" label="Email of a person who has an account" type="email" error={fields.email} />
      <RoleChoice name="role" label="Role" />
      <Button type="submit" disabled={busy}>Invite</Button>
      <div className="sm:col-span-3"><ErrorMessage error={error} /></div>
    </form>
  );
}

function MemberRole({ userId, role, reload }: { userId: string; role: OrgRole; reload: () => void }) {
  const { run, error } = useAction();
  const toast = useToast();
  return (
    <>
      <div className="max-w-60 [&_label]:sr-only">
        <RoleChoice name={`member-${userId}`} label="Role" value={role} choose={(next) => run(() => changeOrgRole(userId, next).then(() => (toast("Role changed."), reload())))} />
      </div>
      <ErrorMessage error={error} />
    </>
  );
}

function OwnOrganization({ organization, reload }: { organization: Organization; reload: () => void }) {
  const owner = organization.my_role === "OWNER";
  return (
    <>
      <PageHeader title={organization.name}>
        Your role: {ORG_ROLES[organization.my_role]}. Only the people below can see this organization's cases.
      </PageHeader>
      {owner && organization.requests.length > 0 && (
        <Section title="Asking to join">
          {organization.requests.map((one) => <RequestRow key={one.id} request={one} reload={reload} />)}
        </Section>
      )}
      {owner && (
        <Section title="Invite a person">
          <Panel><InviteForm reload={reload} /></Panel>
          {organization.invited.length > 0 && <p className="text-soft">Waiting for an answer: {organization.invited.map((one) => one.name).join(", ")}</p>}
        </Section>
      )}
      <Section title="Members">
        <Table
          label="Members"
          columns={owner ? [["Name", 30], ["Email", 40], ["Role", 30]] : [["Name", 60], ["Role", 40]]}
          rows={organization.members.map((one) => {
            const role = owner && one.role !== "OWNER" ? <MemberRole userId={one.id} role={one.role} reload={reload} /> : ORG_ROLES[one.role];
            // Only the owner gets emails from the server, so only the owner has this column.
            return { key: one.id, cells: owner ? [one.name, one.email, role] : [one.name, role] };
          })}
          empty="Nobody yet."
        />
      </Section>
    </>
  );
}

export function OrganizationPage() {
  const me = useMe();
  // The server refuses a site administrator who asks to join or makes an organization.
  if (me.is_administrator && !me.organization) {
    return <PageHeader title="Organization">Administrators look after accounts and stay outside every organization.</PageHeader>;
  }
  return <Membership />;
}

function Membership() {
  const state = useLoad(getMyOrganization);
  return (
    <Loaded state={state}>
      {(mine) => (mine.organization ? <OwnOrganization organization={mine.organization} reload={state.reload} /> : <NoOrganization mine={mine} reload={state.reload} />)}
    </Loaded>
  );
}
