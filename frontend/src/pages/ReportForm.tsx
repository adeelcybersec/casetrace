import { useState } from "react";
import { useNavigate } from "react-router";
import { saveDraft, sendForReview } from "../api";
import { Button } from "../components/Button";
import { SelectField, TextArea } from "../components/Fields";
import { ErrorMessage, Panel } from "../components/Parts";
import { useAction } from "../components/useAction";
import type { Exhibit, Finding, Report, ReportText } from "../types";

interface FindingFieldsProps {
  number: number;
  finding: Finding;
  exhibits: Exhibit[];
  error?: string;
  change: (finding: Finding) => void;
}

function FindingFields({ number, finding, exhibits, error, change }: FindingFieldsProps) {
  return (
    <>
      <TextArea
        name={`finding-${number}`}
        label={`Finding ${number}`}
        error={finding.text.trim() ? undefined : error}
        value={finding.text}
        onChange={(event) => change({ ...finding, text: event.target.value })}
      />
      <SelectField
        name={`evidence-${number}`}
        label={`Evidence for finding ${number}`}
        value={finding.exhibit_id}
        onChange={(event) => change({ ...finding, exhibit_id: event.target.value })}
      >
        <option value="">None</option>
        {exhibits.map((one) => (
          <option key={one.id} value={one.id}>
            {one.number} {one.make_model}
          </option>
        ))}
      </SelectField>
    </>
  );
}

export function ReportForm({ report, exhibits }: { report: Report; exhibits: Exhibit[] }) {
  const navigate = useNavigate();
  const { run, busy, error, fields } = useAction();
  const [content, setContent] = useState<ReportText>({
    summary: report.summary,
    method: report.method,
    limits: report.limits,
    findings: report.findings,
  });
  const { findings } = content;
  const setFindings = (changed: Finding[]) => setContent({ ...content, findings: changed });
  const area = (name: "summary" | "method" | "limits", label: string) => (
    <TextArea name={name} label={label} error={fields[name]} value={content[name]} onChange={(event) => setContent({ ...content, [name]: event.target.value })} />
  );

  const save = (send: boolean) =>
    run(async () => {
      await saveDraft(report.id, content);
      if (send) await sendForReview(report.id);
      navigate(`/cases/${report.case_id}`);
    });

  return (
    <div className="flex max-w-[760px] flex-col gap-7">
      <Panel className="flex flex-col gap-5">
        {area("summary", "Summary")}
        {area("method", "Method")}
        {findings.map((finding, index) => (
          <FindingFields
            key={index}
            number={index + 1}
            finding={finding}
            exhibits={exhibits}
            error={fields.finding}
            change={(changed) => setFindings(findings.map((one, at) => (at === index ? changed : one)))}
          />
        ))}
        <div className="flex flex-wrap gap-3">
          <Button look="plain" onClick={() => setFindings([...findings, { text: "", exhibit_id: "" }])}>
            Add finding
          </Button>
          {findings.length > 1 && (
            <Button look="plain" onClick={() => setFindings(findings.slice(0, -1))}>
              Remove finding {findings.length}
            </Button>
          )}
        </div>
        {area("limits", "Limits")}
      </Panel>
      <ErrorMessage error={error} />
      <div className="flex flex-wrap gap-3">
        <Button disabled={busy} onClick={() => save(true)}>
          Send for review
        </Button>
        <Button look="plain" disabled={busy} onClick={() => save(false)}>
          Save draft
        </Button>
      </div>
    </div>
  );
}
