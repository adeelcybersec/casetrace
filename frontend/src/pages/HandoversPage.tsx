import { useState, type FormEvent } from "react";
import { Link } from "react-router";
import { acceptHandover, getHandovers, rejectHandover } from "../api";
import { Button } from "../components/Button";
import { TextField } from "../components/Fields";
import { formatTime } from "../components/format";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, EvidenceTag, Facts, Message, PageHeader, Panel } from "../components/Parts";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { Handover } from "../types";
import { readForm, text } from "../components/formText";

type Step = "ask" | "reject" | "rejected" | { entry: number };

function FromTo({ handover }: { handover: Handover }) {
  const box = "flex-[1_1_180px] rounded-lg bg-page p-4";
  return (
    <div className="flex flex-wrap items-center gap-3.5">
      <div className={box}>
        <div className="text-sm text-muted">From</div>
        <div className="text-xl font-bold">{handover.sender.name}</div>
      </div>
      <span aria-hidden="true" className="text-2xl font-bold">
        →
      </span>
      <div className={box}>
        <div className="text-sm text-muted">To</div>
        <div className="text-xl font-bold">{handover.receiver.name} (you)</div>
      </div>
    </div>
  );
}

function Answer({ handover }: { handover: Handover }) {
  const [step, setStep] = useState<Step>("ask");
  const { run, busy, error, fields } = useAction();

  function reject(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(() => rejectHandover(handover.id, text(form, "reason")).then(() => setStep("rejected")));
  }

  if (step === "rejected") {
    return <Message look="wait">You rejected this item. {handover.sender.name} still holds it.</Message>;
  }
  if (typeof step === "object") {
    return (
      <Message look="good">
        You now hold this item. It is saved as custody entry {step.entry}.{" "}
        <Link to={`/cases/${handover.case_id}`}>See the custody record</Link>
      </Message>
    );
  }
  if (step === "reject") {
    return (
      <form onSubmit={reject} className="flex flex-col gap-3" noValidate>
        <TextField name="reason" label="Why are you rejecting it?" placeholder="For example, the seal is broken" error={fields.reason} autoFocus />
        {!fields.reason && <ErrorMessage error={error} />}
        <div className="flex flex-wrap gap-3">
          <Button type="submit" look="danger" disabled={busy}>
            Send rejection
          </Button>
          <Button look="plain" onClick={() => setStep("ask")}>
            Back
          </Button>
        </div>
      </form>
    );
  }
  return (
    <>
      <ErrorMessage error={error} />
      <div className="flex flex-wrap gap-3">
        <Button disabled={busy} onClick={() => run(() => acceptHandover(handover.id).then((entry) => setStep({ entry })))}>
          Yes, I received it
        </Button>
        <Button look="danger" onClick={() => setStep("reject")}>
          No, reject
        </Button>
      </div>
    </>
  );
}

function HandoverCard({ handover }: { handover: Handover }) {
  return (
    <Panel className="flex max-w-[720px] flex-col gap-5">
      <div className="flex flex-wrap items-center gap-3.5 text-xl font-bold">
        <EvidenceTag number={`${handover.case_number}/${handover.exhibit_number}`} />
        {handover.make_model}
      </div>
      <FromTo handover={handover} />
      <Facts items={[["Seal", handover.seal_number], ["Purpose", handover.purpose], ["Sent", formatTime(handover.sent_at)]]} />
      <Answer handover={handover} />
    </Panel>
  );
}

export function HandoversPage() {
  return (
    <Loaded state={useLoad(getHandovers)}>
      {(handovers) =>
        handovers.length ? (
          <>
            <PageHeader title={handovers.length === 1 ? "Did you receive this item?" : "Did you receive these items?"}>
              Check the seal number before you answer. Until you accept, the sender is still responsible for it.
            </PageHeader>
            {handovers.map((handover) => (
              <HandoverCard key={handover.id} handover={handover} />
            ))}
          </>
        ) : (
          <PageHeader title="Handovers">No item is waiting for you.</PageHeader>
        )
      }
    </Loaded>
  );
}
