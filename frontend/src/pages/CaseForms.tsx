// The small forms on the case screen.
import { addMember, addNote, getPeople, reopenCase } from "../api";
import { SelectField, TextArea, TextField } from "../components/Fields";
import { ROLES } from "../components/format";
import { InlineForm } from "../components/InlineForm";
import { Loaded } from "../components/Loaded";
import { useLoad } from "../components/useLoad";
import type { CaseDetail, Exhibit, Role } from "../types";
import { text } from "../components/formText";

type Close = (saved: boolean) => void;

export function AddPersonForm({ detail, close }: { detail: CaseDetail; close: Close }) {
  const people = useLoad(getPeople);
  const save = (form: FormData) => addMember(detail.id, text(form, "user"), text(form, "role") as Role);
  return (
    <Loaded state={people}>
      {(all) => (
        <InlineForm title="Add a person" button="Add person" save={save} close={close}>
          {(fields) => (
            <>
              <SelectField name="user" label="Person" error={fields.user} autoFocus>
                <option value="">Choose a person</option>
                {all
                  .filter((one) => !detail.people.some((member) => member.id === one.id))
                  .map((one) => (
                    <option key={one.id} value={one.id}>
                      {one.name}, {one.email}
                    </option>
                  ))}
              </SelectField>
              <SelectField name="role" label="Role in this case" defaultValue="INVESTIGATOR">
                {Object.entries(ROLES).map(([value, name]) => (
                  <option key={value} value={value}>
                    {name}
                  </option>
                ))}
              </SelectField>
            </>
          )}
        </InlineForm>
      )}
    </Loaded>
  );
}

export function ReopenForm({ caseId, close }: { caseId: number; close: Close }) {
  return (
    <InlineForm title="Reopen the case" button="Reopen case" save={(form) => reopenCase(caseId, text(form, "reason"))} close={close}>
      {(fields) => <TextField name="reason" label="Reason" error={fields.reason} autoFocus />}
    </InlineForm>
  );
}

export function AddNoteForm({ caseId, exhibits, close }: { caseId: number; exhibits: Exhibit[]; close: Close }) {
  const save = (form: FormData) => addNote(caseId, text(form, "text"), text(form, "exhibit"));
  return (
    <InlineForm title="Add a note" button="Save note" save={save} close={close}>
      {(fields) => (
        <>
          <TextArea name="text" label="Note. You cannot change it after saving." error={fields.text} autoFocus />
          <SelectField name="exhibit" label="Evidence (optional)">
            <option value="">None</option>
            {exhibits.map((one) => (
              <option key={one.id} value={one.number}>
                {one.number} {one.make_model}
              </option>
            ))}
          </SelectField>
        </>
      )}
    </InlineForm>
  );
}
