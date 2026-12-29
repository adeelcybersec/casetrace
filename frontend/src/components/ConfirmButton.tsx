import { useState, type ReactNode } from "react";
import { Button } from "./Button";

interface ConfirmButtonProps {
  label: string;
  /** What will happen, said plainly, and whether it can be undone. */
  question: ReactNode;
  yes: string;
  disabled?: boolean;
  onConfirm: () => void;
}

/** A button for an action that cannot be undone. It asks once more in a small window. */
export function ConfirmButton({ label, question, yes, disabled, onConfirm }: ConfirmButtonProps) {
  const [asking, setAsking] = useState(false);
  return (
    <>
      <Button disabled={disabled} onClick={() => setAsking(true)}>
        {label}
      </Button>
      {asking && (
        <div className="fixed inset-0 z-40 grid place-items-center bg-page/80 p-4">
          <div role="dialog" aria-modal="true" aria-labelledby="confirm-title" className="flex w-full max-w-[460px] flex-col gap-5 rounded-xl border border-line bg-card p-6 shadow-2xl">
            <h2 id="confirm-title" className="text-xl font-bold">
              {label}?
            </h2>
            <div className="text-soft">{question}</div>
            <div className="flex flex-wrap gap-3">
              <Button
                autoFocus
                onClick={() => {
                  setAsking(false);
                  onConfirm();
                }}
              >
                {yes}
              </Button>
              <Button look="plain" onClick={() => setAsking(false)}>
                Cancel
              </Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
