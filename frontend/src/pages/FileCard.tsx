import { useState } from "react";
import { useNavigate } from "react-router";
import { checkHash, examineFile, getFileLink } from "../api";
import { Button, LinkButton } from "../components/Button";
import { TextField } from "../components/Fields";
import { count, formatSize } from "../components/format";
import { text } from "../components/formText";
import { InlineForm } from "../components/InlineForm";
import { Check, ErrorMessage, Panel, StatusTag } from "../components/Parts";
import { useAction } from "../components/useAction";
import type { DigitalFile } from "../types";

function Hash({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="text-sm text-muted">{label}</div>
      <div className="mt-1.5 font-mono text-sm leading-normal wrap-anywhere">{value}</div>
    </div>
  );
}

interface FileCardProps {
  file: DigitalFile;
  canCheck: boolean;
  /** A reviewer may check a stored file, but may not type a hash. */
  canType: boolean;
  canExamine: boolean;
  reload: () => void;
}

export function FileCard({ file, canCheck, canType, canExamine, reload }: FileCardProps) {
  const [typing, setTyping] = useState(false);
  const { run, busy, error } = useAction();
  const outside = file.kind === "OUTSIDE";
  const last = file.hash_checks.at(-1);
  const navigate = useNavigate();
  const examined = file.examination;

  function close(saved: boolean) {
    setTyping(false);
    if (saved) reload();
  }

  return (
    <Panel className="flex flex-col gap-4">
      <div className="flex flex-wrap justify-between gap-3">
        <strong className="text-[17px]">
          {file.number}: {file.name}, {formatSize(file.size)}
        </strong>
        <StatusTag>{outside ? "Kept outside CaseTrace" : "Stored in CaseTrace"}</StatusTag>
      </div>
      <div className="grid grid-cols-[repeat(auto-fit,minmax(280px,1fr))] gap-5">
        <Hash label={outside ? `Hash when it was made, recorded by ${file.registered_by}` : "Hash when it was added, calculated by CaseTrace"} value={file.sha256} />
        {last && <Hash label={`Hash ${last.reason}, recorded by ${last.checked_by}`} value={last.sha256} />}
      </div>
      {last && <Check ok={last.matches}>{last.matches ? "The two hashes match" : "The two hashes are different"}</Check>}
      {outside && (
        <p className="text-[15px] leading-normal text-soft">
          A person typed these values from {file.tool}. CaseTrace did not calculate them.
        </p>
      )}
      {examined && (
        <Check ok={!examined.alert_count}>
          Examined: {count(examined.files, "file")}, {examined.deleted} deleted, {count(examined.alert_count, "alert")}
        </Check>
      )}
      <ErrorMessage error={error} />
      {typing && (
        <InlineForm
          title="Record a new hash"
          button="Compare"
          close={close}
          save={(form) => checkHash(file.id, text(form, "sha256"), text(form, "reason"))}
        >
          {(fields) => (
            <>
              <TextField name="sha256" label="SHA-256 hash from the tool" error={fields.sha256} autoFocus />
              <TextField name="reason" label="When or why" placeholder="For example, before examination" />
            </>
          )}
        </InlineForm>
      )}
      <div className="flex flex-wrap gap-3">
        {examined && <LinkButton to={`/files/${file.id}/examination`}>Open the examination</LinkButton>}
        {canExamine && !outside && (
          <Button look={examined ? "plain" : "main"} disabled={busy} onClick={() => run(() => examineFile(file.id).then(() => navigate(`/files/${file.id}/examination`)))}>
            {busy ? "Working…" : examined ? "Examine again" : "Examine"}
          </Button>
        )}
        {!outside && (
          <Button look="plain" disabled={busy} onClick={() => run(() => getFileLink(file.id).then((link) => window.location.assign(link)))}>
            Download
          </Button>
        )}
        {canCheck && !typing && (!outside || canType) && (
          <Button look="plain" disabled={busy} onClick={() => (outside ? setTyping(true) : run(() => checkHash(file.id).then(reload)))}>
            {outside ? "Record a new hash" : "Check the file now"}
          </Button>
        )}
      </div>
    </Panel>
  );
}
