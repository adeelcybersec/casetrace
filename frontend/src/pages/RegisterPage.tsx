import { useCallback, useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router";
import { ApiError, getCase, registerExhibit } from "../api";
import { Button, LinkButton } from "../components/Button";
import { FileField, SelectField, TextField } from "../components/Fields";
import { file, readForm, text } from "../components/formText";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, PageHeader, Panel, Steps } from "../components/Parts";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { ExhibitFields } from "../types";

const STEPS = ["1. The item", "2. Condition and seal", "3. Photo"];
const KINDS = ["Mobile phone", "Computer", "Storage device", "Other"];
const STEP_FIELDS: Record<string, string>[] = [
  { make_model: "Make and model", serial_number: "Serial number", received_from: "Received from" },
  { condition: "Condition", seal_number: "Seal number", storage_place: "Storage place" },
];

function emptyFields(form: FormData, step: number): Record<string, string> {
  const missing = Object.entries(STEP_FIELDS[step] ?? {}).filter(([name]) => !text(form, name).trim());
  return Object.fromEntries(missing.map(([name, label]) => [name, `Enter: ${label.toLowerCase()}.`]));
}

function readFields(form: FormData): ExhibitFields {
  const names = ["kind", ...STEP_FIELDS.flatMap((fields) => Object.keys(fields))];
  return Object.fromEntries(names.map((name) => [name, text(form, name).trim()])) as unknown as ExhibitFields;
}

/** The first step that holds a field the server refused. */
function wrongStep(fields: Record<string, string>): number {
  const step = STEP_FIELDS.findIndex((names) => Object.keys(names).some((name) => name in fields));
  return step === -1 ? 2 : step;
}

function RegisterForm({ caseId }: { caseId: number }) {
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [missing, setMissing] = useState<Record<string, string>>({});
  const { run, busy, error, fields } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    const found = emptyFields(form, step);
    setMissing(found);
    if (Object.keys(found).length) return;
    if (step < 2) return setStep(step + 1);
    void run(async () => {
      const id = await registerExhibit(caseId, readFields(form), file(form, "photo")).catch((reason) => {
        if (reason instanceof ApiError) setStep(wrongStep(reason.fields));
        throw reason;
      });
      navigate(`/exhibits/${id}`);
    });
  }

  return (
    <>
      <div className="max-w-[720px]">
        <Steps label="Steps" steps={STEPS} current={step} />
      </div>
      <Panel className="max-w-[720px]">
        {/* Every step stays in the form and is only hidden, so going back loses nothing. */}
        <form onSubmit={submit} className="flex flex-col gap-6" noValidate>
          {STEP_FIELDS.map((names, index) => (
            <div key={index} hidden={step !== index}>
              <div className="grid grid-cols-[repeat(auto-fit,minmax(230px,1fr))] gap-5">
                {index === 0 && (
                  <SelectField name="kind" label="Type">
                    {KINDS.map((kind) => (
                      <option key={kind}>{kind}</option>
                    ))}
                  </SelectField>
                )}
                {Object.entries(names).map(([name, label]) => (
                  <TextField key={name} name={name} label={label} error={missing[name] ?? fields[name]} />
                ))}
              </div>
            </div>
          ))}
          <div hidden={step !== 2}>
            <FileField name="photo" label="Photo of the item" accept="image/jpeg,image/png" error={fields.photo} />
            <p className="mt-3.5 text-[15px] text-soft">JPEG or PNG, up to 15 MB. You cannot delete it after saving.</p>
          </div>
          <ErrorMessage error={error} />
          <div className="flex flex-wrap gap-3">
            <Button type="submit" disabled={busy}>
              {step < 2 ? "Next" : "Save evidence"}
            </Button>
            {step > 0 ? (
              <Button look="plain" onClick={() => setStep(step - 1)}>
                Back
              </Button>
            ) : (
              <LinkButton look="plain" to={`/cases/${caseId}`}>
                Cancel
              </LinkButton>
            )}
          </div>
        </form>
      </Panel>
    </>
  );
}

export function RegisterPage() {
  const id = Number(useParams().id);
  const state = useLoad(useCallback(() => getCase(id), [id]));
  return (
    <Loaded state={state}>
      {(detail) => (
        <>
          <PageHeader title="Register evidence" back={[{ to: "/cases", text: "Cases" }, { to: `/cases/${id}`, text: detail.number }]}>
            Record the item exactly as you received it.
          </PageHeader>
          <RegisterForm caseId={id} />
        </>
      )}
    </Loaded>
  );
}
