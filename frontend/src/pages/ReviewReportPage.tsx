import { useCallback, useState, type FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router";
import { approveReport, getCase, getExhibits, getPdfLink, getReport, returnReport } from "../api";
import { Button } from "../components/Button";
import { TextArea } from "../components/Fields";
import { REPORT_STATES } from "../components/format";
import { readForm, text } from "../components/formText";
import { Loaded } from "../components/Loaded";
import { Check, ErrorMessage, EvidenceTag, PageHeader, Panel, StatusTag } from "../components/Parts";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { CaseDetail, Exhibit, Report, ReportChecks } from "../types";

function Part({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="mb-5 last:mb-0">
      <h2 className="text-[17px] font-bold">{title}</h2>
      <div className="mt-1.5 leading-relaxed">{children}</div>
    </section>
  );
}

function ReportText({ report, exhibits }: { report: Report; exhibits: Exhibit[] }) {
  return (
    <Panel>
      <Part title="Summary">{report.summary}</Part>
      <Part title="Method">{report.method}</Part>
      {report.findings.map((finding, index) => {
        const exhibit = exhibits.find((one) => one.id === finding.exhibit_id);
        return (
          <Part key={index} title={`Finding ${index + 1}`}>
            {finding.text}{" "}
            {exhibit && (
              <>
                Evidence: <EvidenceTag number={exhibit.number} />
              </>
            )}
          </Part>
        );
      })}
      <Part title="Limits">{report.limits}</Part>
    </Panel>
  );
}

function ReturnForm({ report, back }: { report: Report; back: () => void }) {
  const navigate = useNavigate();
  const { run, busy, error, fields } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(() => returnReport(report.id, text(form, "comment")).then(() => navigate("/")));
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-3" noValidate>
      <TextArea name="comment" label={`What should ${report.author.name} correct?`} rows={4} error={fields.comment} autoFocus />
      {!fields.comment && <ErrorMessage error={error} />}
      <Button type="submit" disabled={busy}>
        Return report
      </Button>
      <Button look="plain" onClick={back}>
        Back
      </Button>
    </form>
  );
}

function Decision({ report, reload }: { report: Report; reload: () => void }) {
  const [step, setStep] = useState<"choose" | "approve" | "return">("choose");
  const { run, busy, error } = useAction();
  const back = () => setStep("choose");
  if (step === "return") return <ReturnForm report={report} back={back} />;
  return (
    <div className="flex flex-col gap-3">
      {step === "approve" && <p>After you approve, version {report.version} cannot be changed.</p>}
      <ErrorMessage error={error} />
      {step === "approve" ? (
        <>
          <Button disabled={busy} onClick={() => run(() => approveReport(report.id).then(reload))}>
            Yes, approve
          </Button>
          <Button look="plain" onClick={back}>
            Back
          </Button>
        </>
      ) : (
        <>
          <Button onClick={() => setStep("approve")}>Approve</Button>
          <Button look="plain" onClick={() => setStep("return")}>
            Return with comments
          </Button>
        </>
      )}
    </div>
  );
}

function Checks({ checks }: { checks: ReportChecks }) {
  return (
    <Panel>
      <h2 className="mb-3 text-lg font-bold">Checks</h2>
      <div className="flex flex-col gap-2.5">
        <Check ok={checks.custody_unchanged}>{checks.custody_unchanged ? "Custody record is unchanged" : "Custody record was changed"}</Check>
        <Check ok={checks.hashes_match}>{checks.hashes_match ? "File hashes match" : "A file hash does not match"}</Check>
        <Check ok={checks.not_author}>{checks.not_author ? "You did not write this report" : "You wrote this report, so you cannot review it"}</Check>
      </div>
    </Panel>
  );
}

function Result({ report, detail }: { report: Report; detail: CaseDetail }) {
  const { run, busy, error } = useAction();
  const manager = detail.people.find((one) => one.role === "MANAGER");
  if (report.state !== "APPROVED") return <p>This version was returned.</p>;
  return (
    <div className="flex flex-col gap-3">
      <strong className="text-good-ink">Version {report.version} is approved.</strong>
      <span>{manager?.name} can now close the case.</span>
      <Button look="plain" disabled={busy} onClick={() => run(() => getPdfLink(report.id).then((link) => window.location.assign(link)))}>
        Download the PDF
      </Button>
      <ErrorMessage error={error} />
      <Link to={`/cases/${detail.id}`}>Go to the case</Link>
    </div>
  );
}

export function ReviewReportPage() {
  const id = Number(useParams().id);
  const state = useLoad(
    useCallback(async () => {
      const report = await getReport(id);
      const [detail, exhibits] = await Promise.all([getCase(report.case_id), getExhibits(report.case_id)]);
      return { report, detail, exhibits };
    }, [id]),
  );
  return (
    <Loaded state={state}>
      {({ report, detail, exhibits }) => {
        const canDecide = report.state === "IN_REVIEW" && detail.my_role === "MANAGER" && report.checks.not_author;
        const decided = report.state === "APPROVED" || report.state === "RETURNED";
        return (
          <>
            <PageHeader title="Review the report" back={[{ to: "/cases", text: "Cases" }, { to: `/cases/${detail.id}`, text: detail.number }]}>
              Version {report.version}, written by {report.author.name}. <StatusTag>{REPORT_STATES[report.state]}</StatusTag>
            </PageHeader>
            <div className="flex flex-wrap items-start gap-6">
              <article className="min-w-0 flex-[2_1_300px]">
                <ReportText report={report} exhibits={exhibits} />
              </article>
              <aside className="flex flex-[1_1_280px] flex-col gap-5">
                <Checks checks={report.checks} />
                {canDecide && (
                  <Panel>
                    <Decision report={report} reload={state.reload} />
                  </Panel>
                )}
                {decided && (
                  <Panel>
                    <Result report={report} detail={detail} />
                  </Panel>
                )}
              </aside>
            </div>
          </>
        );
      }}
    </Loaded>
  );
}
