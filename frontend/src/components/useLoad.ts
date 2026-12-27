import { useCallback, useEffect, useState } from "react";
import { ApiError } from "../api";

export interface Loading<T> {
  data: T | null;
  error: ApiError | null;
  reload: () => void;
}

/** Load data when a screen opens. Wrap `load` in useCallback, or it would load for ever. */
export function useLoad<T>(load: () => Promise<T>): Loading<T> {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [turn, setTurn] = useState(0);

  useEffect(() => {
    // An answer that arrives after the person left the screen is ignored.
    let current = true;
    load()
      .then((result) => {
        if (!current) return;
        setData(result);
        setError(null);
      })
      .catch((reason: ApiError) => current && setError(reason));
    return () => {
      current = false;
    };
  }, [load, turn]);

  const reload = useCallback(() => setTurn((before) => before + 1), []);
  return { data, error, reload };
}
