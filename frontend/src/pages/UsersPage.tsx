import { useState, type FormEvent } from "react";
import { addUser, getUsers, updateUser } from "../api";
import { Button } from "../components/Button";
import { CheckField, TextField } from "../components/Fields";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, PageHeader, Panel, StatusTag } from "../components/Parts";
import { Table } from "../components/Table";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { Account } from "../types";
import { readForm, text } from "../components/formText";

/** One form for a new account and for a change. An email never changes. */
function AccountForm({ account, close }: { account: Account | null; close: (saved: boolean) => void }) {
  const { run, busy, error, fields } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    const name = text(form, "name");
    void run(async () => {
      if (account) await updateUser(account.id, { name, is_active: form.has("is_active") });
      else await addUser(name, text(form, "email"), text(form, "password"));
      close(true);
    });
  }

  return (
    <Panel className="max-w-[680px]">
      <form onSubmit={submit} className="flex flex-col gap-4" noValidate>
        <h2 className="text-xl font-bold">{account ? `Edit ${account.name || account.email}` : "Add user"}</h2>
        <TextField name="name" label="Name" defaultValue={account?.name} error={fields.name} autoFocus />
        {!account && <TextField name="email" label="Email" type="email" error={fields.email} />}
        {!account && (
          <TextField name="password" label="First password, at least 12 characters" type="password" autoComplete="new-password" error={fields.password} />
        )}
        {account && <CheckField name="is_active" label="Account is active" defaultChecked={account.is_active} />}
        <ErrorMessage error={error} />
        <div className="flex flex-wrap gap-3">
          <Button type="submit" disabled={busy}>
            Save
          </Button>
          <Button look="plain" onClick={() => close(false)}>
            Cancel
          </Button>
        </div>
      </form>
    </Panel>
  );
}

export function UsersPage() {
  const state = useLoad(getUsers);
  const [editing, setEditing] = useState<Account | "new" | null>(null);

  function close(saved: boolean) {
    setEditing(null);
    if (saved) state.reload();
  }

  return (
    <>
      <PageHeader title="Users" action={<Button onClick={() => setEditing("new")}>Add user</Button>}>
        You manage accounts here. You cannot see the contents of a case unless you are added to it.
      </PageHeader>
      {editing && <AccountForm key={editing === "new" ? "new" : editing.id} account={editing === "new" ? null : editing} close={close} />}
      <Loaded state={state}>
        {(accounts) => (
          <Table
            label="Users"
            columns={[["Name", 26], ["Email", 40], ["Status", 18], ["", 16]]}
            rows={accounts.map((one) => ({
              key: one.id,
              cells: [
                one.name || "No name yet",
                one.email,
                <StatusTag>{one.is_active ? "Active" : "Disabled"}</StatusTag>,
                <button type="button" className="-my-2.5 min-h-11 min-w-11 cursor-pointer text-left text-teal underline" onClick={() => setEditing(one)}>
                  Edit<span className="sr-only"> {one.name || one.email}</span>
                </button>,
              ],
            }))}
            empty="There are no accounts yet."
          />
        )}
      </Loaded>
      <p className="max-w-[44em] text-[15px] text-soft">
        Give a new person their first password yourself, and ask them to change it in their profile.
        Accounts are disabled, never deleted, because old custody records still name these people.
      </p>
    </>
  );
}
