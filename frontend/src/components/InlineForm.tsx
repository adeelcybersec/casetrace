import type { FormEvent, ReactNode } from "react";
import { readForm } from "./formText";
import { Button } from "./Button";
import { ErrorMessage, Panel } from "./Parts";
import { useAction } from "./useAction";

interface InlineFormProps {
  title: string;
  button: string;
  save: (form: FormData) => Promise<void>;
  /** Called with true after saving, and with false after Cancel. */
  close: (saved: boolean) => void;
  children: (fields: Record<string, string>) => ReactNode;
}

/** A form that opens inside a screen, with a save button and Cancel. */
export function InlineForm({ title, button, save, close, children }: InlineFormProps) {
  const { run, busy, error, fields } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(() => save(form).then(() => close(true)));
  }

  return (
    <Panel>
      <form onSubmit={submit} className="flex flex-col gap-5" noValidate>
        <h2 className="text-xl font-bold">{title}</h2>
        <div className="grid grid-cols-[repeat(auto-fit,minmax(230px,1fr))] gap-5">{children(fields)}</div>
        <ErrorMessage error={error} />
        <div className="flex flex-wrap gap-3">
          <Button type="submit" disabled={busy}>
            {button}
          </Button>
          <Button look="plain" onClick={() => close(false)}>
            Cancel
          </Button>
        </div>
      </form>
    </Panel>
  );
}
