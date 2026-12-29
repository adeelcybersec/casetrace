import { createContext, useCallback, useContext, useState, type ReactNode } from "react";
import { Link } from "react-router";

type Show = (text: string, link?: string) => void;
const ToastContext = createContext<Show>(() => undefined);

// More than this many at once would cover the screen, so the older ones stack behind.
const SHOWN = 5;
const STAY = 6000;

interface Toast {
  id: number;
  text: string;
  link?: string;
}

function Card({ toast, close }: { toast: Toast; close: () => void }) {
  return (
    <div className="flex items-start justify-between gap-3 rounded-lg border border-teal/40 bg-card px-4 py-3 shadow-lg">
      {toast.link ? (
        <Link to={toast.link} onClick={close} className="font-semibold text-ink no-underline">
          {toast.text}
        </Link>
      ) : (
        <span className="font-semibold">{toast.text}</span>
      )}
      <button type="button" aria-label="Close" onClick={close} className="grid size-6 flex-none cursor-pointer place-items-center text-muted hover:text-ink">
        ×
      </button>
    </div>
  );
}

/** Short messages: that an action worked, or that a new notice arrived. */
export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);
  const close = useCallback((id: number) => setToasts((now) => now.filter((one) => one.id !== id)), []);
  const show = useCallback<Show>(
    (text, link) => {
      const id = Date.now() + Math.random();
      setToasts((now) => [...now, { id, text, link }]);
      setTimeout(() => close(id), STAY);
    },
    [close],
  );
  const hidden = toasts.slice(0, Math.max(0, toasts.length - SHOWN));
  const shown = toasts.slice(-SHOWN);
  return (
    <ToastContext.Provider value={show}>
      {children}
      <div role="status" aria-live="polite" className="fixed right-5 bottom-5 z-50 flex w-[340px] max-w-[calc(100vw-40px)] flex-col gap-2">
        {hidden.length > 0 && (
          // The stack: two thin edges show that more are behind, with how many.
          <div className="relative pt-2">
            <div className="absolute inset-x-4 top-0 h-3 rounded-t-lg border border-line bg-head" />
            <div className="absolute inset-x-2 top-1 h-3 rounded-t-lg border border-line bg-card" />
            <div className="relative flex items-center justify-between rounded-lg border border-line bg-card px-4 py-2 text-sm text-soft shadow-lg">
              +{hidden.length} more
              <button type="button" className="cursor-pointer py-0.5 font-semibold text-teal" onClick={() => setToasts(shown)}>
                Clear
              </button>
            </div>
          </div>
        )}
        {shown.map((one) => (
          <Card key={one.id} toast={one} close={() => close(one.id)} />
        ))}
      </div>
    </ToastContext.Provider>
  );
}

export const useToast = () => useContext(ToastContext);
