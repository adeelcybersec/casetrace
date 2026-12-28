import type { FormEvent } from "react";
import { Link, useNavigate } from "react-router";
import { saveAndExamine } from "../api";
import { Button, LinkButton } from "../components/Button";
import { SelectField } from "../components/Fields";
import { readForm, text } from "../components/formText";
import { useChecked, useMe, type Checked } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, Facts, PageHeader, Panel, Section, Steps } from "../components/Parts";
import { useAction } from "../components/useAction";
import type { Loading } from "../components/useLoad";
import type { Examinations } from "../types";
import { Alerts, Events, FoundFiles, Reports, summaryText, Warnings } from "./ResultView";
import { STEPS } from "./steps";

function SaveToItem({ checked, items }: { checked: Checked; items: Examinations["items"] }) {
  const navigate = useNavigate();
  const [, setChecked] = useChecked();
  const { run, error, fields } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const item = text(readForm(event), "item");
    void run(async () => {
      setChecked({ ...checked, saving: true });
      try {
        const { id, problem } = await saveAndExamine(item, checked.file);
        setChecked(null);
        const notice = `The file was saved, but not examined at that time: ${problem} Choose Examine beside the file.`;
        if (problem) navigate(`/exhibits/${item}`, { state: { notice } });
        else navigate(`/files/${id}/examination`);
      } catch (reason) {
        setChecked(checked);
        throw reason;
      }
    });
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-4" noValidate>
      <SelectField name="item" label="The item that this file comes from" error={fields.file}>
        {items.map((item) => (
          <option key={item.id} value={item.id}>
            {item.name}
          </option>
        ))}
      </SelectField>
      <ErrorMessage error={error} />
      <div>
        <Button type="submit" disabled={checked.saving}>
          {checked.saving ? "Saving and examining…" : "Save as evidence"}
        </Button>
      </div>
      <p className="text-[15px] text-soft">CaseTrace stores the file, examines it again and writes both in the custody record. You cannot delete it later.</p>
    </form>
  );
}

/** Evidence always belongs to an item, so say how to get one. The checked file waits meanwhile. */
function OtherPlaces({ cases, first }: { cases: Examinations["cases"]; first: boolean }) {
  const me = useMe();
  return (
    <div className="flex flex-col gap-3">
      <p>
        {first ? "Evidence belongs to an item, such as a laptop, and an item belongs to a case. " : "Not in the list? "}
        {cases.length ? "Register the item in one of your cases. " : "You have no open case yet. "}
        This file waits here while you do that. Do not close or reload the page.
      </p>
      <ul className="flex list-none flex-wrap gap-3 p-0">
        {cases.map((one) => (
          <li key={one.id}>
            <LinkButton look="plain" to={`/cases/${one.id}/register`}>
              Register an item in {one.name}
            </LinkButton>
          </li>
        ))}
        {me.can_create_cases && (
          <li>
            <LinkButton look={first && !cases.length ? "main" : "plain"} to="/cases/new">
              Open a new case
            </LinkButton>
          </li>
        )}
      </ul>
      {!cases.length && !me.can_create_cases && <p>Ask a case lead to add you to a case, or an administrator to allow you to open cases.</p>}
      {!cases.length && (
        <p>
          A case needs an investigator who is not its lead, so a second person must have an account. Until then it is a draft. See <Link to="/cases">your cases</Link>.
        </p>
      )}
    </div>
  );
}

export function CheckedFile({ checked, places }: { checked: Checked; places: Loading<Examinations> }) {
  const [, setChecked] = useChecked();
  const { result } = checked;
  return (
    <>
      <PageHeader title="Result of the check" focus action={<Button look="plain" disabled={checked.saving} onClick={() => setChecked(null)}>Check another file</Button>}>
        {summaryText(result)}
      </PageHeader>
      <Steps label="How CaseTrace works" steps={STEPS} current={1} />
      <Warnings result={result} />
      <Alerts result={result} />
      <Section title="Save it in a case">
        <Panel className="flex flex-col gap-6">
          <Loaded state={places}>
            {({ items, cases }) => (
              <>
                {items.length > 0 && <SaveToItem checked={checked} items={items} />}
                <OtherPlaces cases={cases} first={!items.length} />
              </>
            )}
          </Loaded>
        </Panel>
      </Section>
      <Reports files={result.files} />
      <Events files={result.files} />
      <FoundFiles result={result} />
      <Section title="How it was checked">
        <Panel>
          <Facts
            items={[
              ["Tools", result.tools],
              ["SHA-256 of the file", <span className="font-mono text-sm wrap-anywhere">{result.file_sha256}</span>],
              ["Saved", "No. This result is not evidence until you save the file in a case."],
            ]}
          />
        </Panel>
      </Section>
    </>
  );
}
