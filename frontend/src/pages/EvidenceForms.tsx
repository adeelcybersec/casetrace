// The small forms on the evidence screen.
import { addFile, addOutsideFile, recordOutcome, sendHandover } from "../api";
import { FileField, SelectField, TextField } from "../components/Fields";
import { file, text } from "../components/formText";
import { InlineForm } from "../components/InlineForm";
import type { Exhibit, Member, Outcome } from "../types";

type Close = (saved: boolean) => void;

export function HandOverForm({ exhibit, people, close }: { exhibit: Exhibit; people: Member[]; close: Close }) {
  const save = (form: FormData) => sendHandover(exhibit.id, text(form, "receiver"), text(form, "purpose"));
  return (
    <InlineForm title={`Hand over ${exhibit.number}`} button="Send for confirmation" save={save} close={close}>
      {(fields) => (
        <>
          <SelectField name="receiver" label="Who will receive it?" error={fields.receiver} autoFocus>
            <option value="">Choose a person</option>
            {people
              .filter((person) => person.id !== exhibit.holder.id)
              .map((person) => (
                <option key={person.id} value={person.id}>
                  {person.name}
                </option>
              ))}
          </SelectField>
          <TextField name="purpose" label="Purpose" error={fields.purpose} />
        </>
      )}
    </InlineForm>
  );
}

export function OutcomeForm({ exhibit, close }: { exhibit: Exhibit; close: Close }) {
  const save = (form: FormData) => recordOutcome(exhibit.id, text(form, "outcome") as Outcome, text(form, "note"));
  return (
    <InlineForm title={`What finally happened to ${exhibit.number}?`} button="Save outcome" save={save} close={close}>
      {(fields) => (
        <>
          <SelectField name="outcome" label="Outcome. You cannot change it after saving." autoFocus>
            <option value="RETURNED">Returned</option>
            <option value="KEPT">Kept</option>
            <option value="DISPOSED">Disposed of</option>
          </SelectField>
          <TextField name="note" label="Where, or by whom" placeholder="For example, the hostel office" error={fields.note} />
        </>
      )}
    </InlineForm>
  );
}

export function AddFileForm({ exhibitId, close }: { exhibitId: string; close: Close }) {
  return (
    <InlineForm title="Add a file" button="Save file" save={(form) => addFile(exhibitId, file(form, "file"))} close={close}>
      {(fields) => <FileField name="file" label="File, up to 500 MB. You cannot delete it after saving." error={fields.file} autoFocus />}
    </InlineForm>
  );
}

export function OutsideFileForm({ exhibitId, close }: { exhibitId: string; close: Close }) {
  const save = (form: FormData) =>
    addOutsideFile(exhibitId, text(form, "name"), text(form, "size"), text(form, "sha256"), text(form, "tool"));
  return (
    <InlineForm title="Record a file kept outside CaseTrace" button="Save record" save={save} close={close}>
      {(fields) => (
        <>
          <TextField name="name" label="File name" placeholder="For example, phone-image.E01" error={fields.name} autoFocus />
          <TextField name="size" label="Size in GB" inputMode="decimal" error={fields.size} />
          <TextField name="sha256" label="SHA-256 hash from the tool" error={fields.sha256} />
          <TextField name="tool" label="Tool that made the hash" placeholder="For example, FTK Imager" error={fields.tool} />
        </>
      )}
    </InlineForm>
  );
}
