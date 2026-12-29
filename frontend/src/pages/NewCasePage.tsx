import type { FormEvent } from "react";
import { useNavigate } from "react-router";
import { getPeople, openCase } from "../api";
import { Button, LinkButton } from "../components/Button";
import { CheckField, SelectField, TextArea, TextField } from "../components/Fields";
import { CATEGORIES, PRIORITIES } from "../components/format";
import { useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, PageHeader, Panel } from "../components/Parts";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { Person } from "../types";
import { readForm, text, texts } from "../components/formText";

function PeopleChoice({ name, title, people }: { name: string; title: string; people: Person[] }) {
  return (
    <fieldset>
      <legend className="text-[15px] font-semibold">{title}</legend>
      {people.map((person) => (
        <CheckField key={person.id} name={name} value={person.id} label={person.name} />
      ))}
    </fieldset>
  );
}

export function NewCasePage() {
  const me = useMe();
  const navigate = useNavigate();
  const people = useLoad(getPeople);
  const { run, busy, error, fields } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(async () => {
      const id = await openCase({
        title: text(form, "title"),
        authority: text(form, "authority"),
        description: text(form, "description"),
        category: text(form, "category"),
        priority: text(form, "priority"),
        investigators: texts(form, "investigators"),
        analysts: texts(form, "analysts"),
      });
      navigate(`/cases/${id}`);
    });
  }

  return (
    <>
      <PageHeader title="New case" back={[{ to: "/cases", text: "Cases" }]}>
        The case stays a draft until it has at least one investigator.
      </PageHeader>
      <Loaded state={people}>
        {(all) => {
          const others = all.filter((person) => person.id !== me.id);
          return (
            <form onSubmit={submit} className="flex max-w-[680px] flex-col gap-7" noValidate>
              <Panel className="flex flex-col gap-5">
                <TextField name="title" label="Title" error={fields.title} />
                <TextField name="authority" label="Authority for this case" placeholder="For example, a request letter number" error={fields.authority} />
                <TextArea name="description" label="Description" error={fields.description} />
                <div className="grid gap-5 sm:grid-cols-2">
                  <SelectField name="category" label="Category" defaultValue="OTHER" error={fields.category}>
                    {Object.entries(CATEGORIES).map(([value, name]) => <option key={value} value={value}>{name}</option>)}
                  </SelectField>
                  <SelectField name="priority" label="Priority" defaultValue="MEDIUM" error={fields.priority}>
                    {Object.entries(PRIORITIES).map(([value, name]) => <option key={value} value={value}>{name}</option>)}
                  </SelectField>
                </div>
                <div className="grid gap-5 sm:grid-cols-2">
                  <PeopleChoice name="investigators" title="Investigators" people={others} />
                  <PeopleChoice name="analysts" title="Forensic analysts" people={others} />
                </div>
              </Panel>
              <ErrorMessage error={error} />
              <div className="flex flex-wrap gap-3">
                <Button type="submit" disabled={busy}>
                  Create case
                </Button>
                <LinkButton look="plain" to="/cases">
                  Cancel
                </LinkButton>
              </div>
            </form>
          );
        }}
      </Loaded>
    </>
  );
}
