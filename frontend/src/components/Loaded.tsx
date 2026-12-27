import type { ReactNode } from "react";
import { Button } from "./Button";
import { ErrorMessage } from "./Parts";
import type { Loading } from "./useLoad";

/** Show the loading view, the error view, or the data. */
export function Loaded<T>({ state, children }: { state: Loading<T>; children: (data: T) => ReactNode }) {
  if (state.error) {
    return (
      <div className="flex flex-col items-start gap-4">
        <ErrorMessage error={state.error} />
        {state.error.status !== 404 && (
          <Button look="plain" onClick={state.reload}>
            Try again
          </Button>
        )}
      </div>
    );
  }
  if (state.data === null) {
    return (
      <p role="status" className="text-[17px] text-soft">
        Loading…
      </p>
    );
  }
  return children(state.data);
}
