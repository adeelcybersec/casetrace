import { useCallback } from "react";
import { useParams } from "react-router";
import { getCase, getExhibits, getReports, startVersion } from "../api";
import { Button } from "../components/Button";
import { REPORT_STATES } from "../components/format";
import { useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, Message, PageHeader, Panel, StatusTag } from "../components/Parts";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { Report } from "../types";
import { ReportForm } from "./ReportForm";

function StartVersion({ caseId, last, reload }: { caseId: number; last?: Report; reload: () => void }) {
  const { run, busy, error } = useAction();
  const next = (last?.version ?? 0) + 1;
  return (
    <Panel className="flex max-w-[760px] flex-col items-start gap-4">
      <p>{last ? `Version ${next} starts with the text of version ${last.version}.` : "This case has no report yet."}</p>
      <ErrorMessage error={error} />
      <Button disabled={busy} onClick={() => run(() => startVersion(caseId).then(reload))}>
        Start version {next}
      </Button>
    </Panel>
  );
}

function ReturnedComment({ report }: { report?: Report }) {
  if (report?.review?.decision !== "RETURNED") return null;
  return (
    <div className="max-w-[760px]">
      <Message look="wait">
        {report.review.reviewer} returned version {report.version}:{" "}
        <span className="font-normal">{report.review.comment}</span>
      </Message>
    </div>
  );
}

export function WriteReportPage() {
  const id = Number(useParams().id);
  const me = useMe();
  const state = useLoad(
    useCallback(async () => {
      const [detail, exhibits, reports] = await Promise.all([getCase(id), getExhibits(id), getReports(id)]);
      return { detail, exhibits, reports };
    }, [id]),
  );
  return (
    <Loaded state={state}>
      {({ detail, exhibits, reports }) => {
        const last = reports.at(-1);
        const draft = last?.state === "DRAFT" ? last : null;
        return (
          <>
            <PageHeader title="Write the report" back={[{ to: "/cases", text: "Cases" }, { to: `/cases/${id}`, text: detail.number }]}>
              {last && (
                <>
                  Version {last.version} <StatusTag>{REPORT_STATES[last.state]}</StatusTag>
                </>
              )}
            </PageHeader>
            <ReturnedComment report={draft ? reports.at(-2) : last} />
            {draft && draft.author.id === me.id && <ReportForm key={draft.id} report={draft} exhibits={exhibits} />}
            {draft && draft.author.id !== me.id && <Panel>{draft.author.name} is writing this version. Only the author can change it.</Panel>}
            {last?.state === "IN_REVIEW" && <Panel>This version is waiting for the case manager's review.</Panel>}
            {!draft && detail.state === "OPEN" && <StartVersion caseId={id} last={last} reload={state.reload} />}
          </>
        );
      }}
    </Loaded>
  );
}
