import { useCallback, useState } from "react";
import { useParams } from "react-router";
import { cancelHandover, describeOutcome, getCase, getExhibit, getFileLink } from "../api";
import { Button } from "../components/Button";
import { formatTime } from "../components/format";
import { useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { ErrorMessage, EvidenceTag, Facts, Message, PageHeader, Panel, Section } from "../components/Parts";
import { useAction } from "../components/useAction";
import { useLoad } from "../components/useLoad";
import type { DigitalFile, Exhibit, Handover } from "../types";
import { AddFileForm, HandOverForm, OutcomeForm, OutsideFileForm } from "./EvidenceForms";
import { FileCard } from "./FileCard";

function Photo({ file }: { file: DigitalFile }) {
  const link = useLoad(useCallback(() => getFileLink(file.id), [file.id]));
  if (!link.data) return <>Photo of the item: {file.name}</>;
  return <img src={link.data} alt={`Photo of the item: ${file.name}`} className="max-h-full max-w-full rounded" />;
}

function ItemFacts({ exhibit }: { exhibit: Exhibit }) {
  const photo = exhibit.files.find((file) => file.kind === "PHOTO");
  return (
    <Panel className="flex flex-wrap gap-7">
      <div className="flex aspect-4/3 w-60 items-center justify-center rounded-lg bg-off p-3 text-center text-[15px] text-soft">
        {photo ? <Photo file={photo} /> : "Photo of the item"}
      </div>
      <div className="flex-[1_1_340px]">
        <Facts
          items={[
            ["Held by", `${exhibit.holder.name}, since ${formatTime(exhibit.held_since)}`],
            ["Seal", exhibit.seal_number],
            ["Serial number", <span className="font-mono">{exhibit.serial_number}</span>],
            ["Condition", exhibit.condition],
            ["Received from", exhibit.received_from],
            ["Storage place", exhibit.storage_place],
          ]}
        />
      </div>
    </Panel>
  );
}

function WaitingHandover({ handover, reload }: { handover: Handover; reload: () => void }) {
  const isMine = useMe().id === handover.sender.id;
  const { run, busy, error } = useAction();
  const holder = isMine ? "You still hold" : `${handover.sender.name} still holds`;
  return (
    <Message look="wait">
      Waiting for {handover.receiver.name} to confirm. {holder} this item.
      {isMine && (
        <div className="mt-3">
          <Button look="plain" disabled={busy} onClick={() => run(() => cancelHandover(handover.id).then(reload))}>
            Cancel the handover
          </Button>
        </div>
      )}
      <ErrorMessage error={error} />
    </Message>
  );
}

type OpenForm = "handover" | "outcome" | "file" | "outside" | null;

export function EvidencePage() {
  const { id = "" } = useParams();
  const me = useMe();
  const [form, setForm] = useState<OpenForm>(null);
  const state = useLoad(
    useCallback(async () => {
      const exhibit = await getExhibit(id);
      return { exhibit, detail: await getCase(exhibit.case_id) };
    }, [id]),
  );
  const close = (saved: boolean) => {
    setForm(null);
    if (saved) state.reload();
  };

  return (
    <Loaded state={state}>
      {({ exhibit, detail }) => {
        const free = !exhibit.outcome && !exhibit.pending_handover && !["DRAFT", "CLOSED"].includes(detail.state);
        const canMove = free && exhibit.holder.id === me.id && !form;
        const canAdd = detail.state === "OPEN" && detail.my_role !== "REVIEWER" && !form;
        const files = exhibit.files.filter((file) => file.kind !== "PHOTO");
        return (
          <>
            <PageHeader
              back={[{ to: "/cases", text: "Cases" }, { to: `/cases/${detail.id}`, text: detail.number }]}
              title={
                <span className="inline-flex flex-wrap items-center gap-3.5">
                  <EvidenceTag number={exhibit.number} large />
                  {exhibit.make_model}
                </span>
              }
              action={
                canMove && (
                  <div className="flex flex-wrap gap-3">
                    <Button onClick={() => setForm("handover")}>Hand over</Button>
                    <Button look="plain" onClick={() => setForm("outcome")}>Record outcome</Button>
                  </div>
                )
              }
            />
            {form === "handover" && <HandOverForm exhibit={exhibit} people={detail.people} close={close} />}
            {form === "outcome" && <OutcomeForm exhibit={exhibit} close={close} />}
            {exhibit.pending_handover && <WaitingHandover handover={exhibit.pending_handover} reload={state.reload} />}
            {exhibit.outcome && <Message look="good">{describeOutcome(exhibit)}.</Message>}
            <ItemFacts exhibit={exhibit} />
            <Section
              title="Files"
              action={
                canAdd && (
                  <div className="flex flex-wrap gap-3">
                    <Button look="plain" onClick={() => setForm("file")}>Add file</Button>
                    <Button look="plain" onClick={() => setForm("outside")}>Record outside file</Button>
                  </div>
                )
              }
            >
              {form === "file" && <AddFileForm exhibitId={id} close={close} />}
              {form === "outside" && <OutsideFileForm exhibitId={id} close={close} />}
              {files.length ? (
                files.map((file) => (
                  <FileCard key={file.id} file={file} canCheck={!["DRAFT", "CLOSED"].includes(detail.state)} canType={detail.my_role !== "REVIEWER"} canExamine={detail.state === "OPEN" && detail.my_role !== "REVIEWER"} reload={state.reload} />
                ))
              ) : (
                <Panel>No files yet.</Panel>
              )}
            </Section>
          </>
        );
      }}
    </Loaded>
  );
}
