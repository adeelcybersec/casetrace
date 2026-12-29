import { useCallback } from "react";
import { useParams } from "react-router";
import { closeCase, exportAddress, getCase, getClosing } from "../api";
import { Button } from "../components/Button";
import { ConfirmButton } from "../components/ConfirmButton";
import { Loaded } from "../components/Loaded";
import { Check, ErrorMessage, Message, PageHeader, Panel } from "../components/Parts";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { Closing } from "../types";

const CONTENTS = ["Approved report, PDF", "Full custody record", "List of evidence and hashes", "Signature"];

function Lists({ closing, ready }: { closing: Closing; ready: boolean }) {
  return (
    <div className="flex flex-wrap items-stretch gap-6">
      <Panel className="flex-[1_1_300px]">
        <h2 className="mb-3.5 text-lg font-bold">{ready ? "Ready to close" : "Not ready to close"}</h2>
        <div className="flex flex-col gap-3">
          {closing.conditions.map((one) => (
            <Check key={one.text} ok={one.met}>
              {one.text}
            </Check>
          ))}
        </div>
      </Panel>
      <Panel className="flex-[1_1_300px]">
        <h2 className="mb-3.5 text-lg font-bold">In the signed file</h2>
        <ul className="flex list-disc flex-col gap-3 pl-5">
          {CONTENTS.map((one) => (
            <li key={one}>{one}</li>
          ))}
        </ul>
      </Panel>
    </div>
  );
}

export function ClosePage() {
  const id = Number(useParams().id);
  const { run, busy, error } = useAction();
  const state = useLoad(
    useCallback(async () => {
      const [detail, closing] = await Promise.all([getCase(id), getClosing(id)]);
      return { detail, closing };
    }, [id]),
  );
  return (
    <Loaded state={state}>
      {({ detail, closing }) => {
        const closed = detail.state === "CLOSED";
        const ready = closing.conditions.every((one) => one.met);
        return (
          <>
            <PageHeader title="Close the case and export" back={[{ to: "/cases", text: "Cases" }, { to: `/cases/${id}`, text: detail.number }]}>
              The signed file lets a lawyer or examiner check the record on their own computer.
            </PageHeader>
            {closed && <Message look="good">This case is closed.</Message>}
            {closed && (
              <div>
                <Button onClick={() => window.location.assign(exportAddress(id))}>Download the signed file</Button>
              </div>
            )}
            <Lists closing={closing} ready={ready} />
            <Panel>
              <div className="text-[15px] text-soft">Key fingerprint. Send this separately from the file, for example by phone.</div>
              <div className="mt-2 font-mono text-lg font-semibold leading-relaxed">{closing.fingerprint}</div>
            </Panel>
            <ErrorMessage error={error} />
            {!closed && (
              <div className="flex flex-wrap items-center gap-4">
                <ConfirmButton
                  label="Close case and download"
                  question="Nobody can add evidence or notes to a closed case. The case manager can reopen it later, but only with a reason that stays in the custody record."
                  yes="Yes, close the case"
                  disabled={busy || !ready}
                  onConfirm={() => run(() => closeCase(id).then(() => {
                    window.location.assign(exportAddress(id));
                    state.reload();
                  }))}
                />
                <span className="text-[15px] text-soft">A closed case can be reopened only with a reason.</span>
              </div>
            )}
          </>
        );
      }}
    </Loaded>
  );
}
