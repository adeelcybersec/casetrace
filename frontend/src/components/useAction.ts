import { useState } from "react";
import { ApiError } from "../api";

/** Run something that changes data. While it runs, `busy` stops a second click. */
export function useAction() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  async function run(work: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    setError(null);
    try {
      await work();
    } catch (reason) {
      if (!(reason instanceof ApiError)) throw reason;
      setError(reason);
    } finally {
      setBusy(false);
    }
  }

  return { run, busy, error, fields: error?.fields ?? {} };
}
