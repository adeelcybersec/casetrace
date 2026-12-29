// Small pieces that many screens use.
import type { ReactNode } from "react";
import { Link } from "react-router";
import type { ApiError } from "../api";
import type { Priority } from "../types";
import { PRIORITIES } from "./format";

/** Moves the keyboard and the screen reader to a heading that replaced another screen. */
const focusOnce = (heading: HTMLElement | null) => heading?.focus();

export function PageHeader(props: { title: ReactNode; focus?: boolean; back?: { to: string; text: string }[]; action?: ReactNode; children?: ReactNode }) {
  return (
    <header className="flex flex-col gap-2.5">
      {props.back && (
        <div className="text-[15px] text-muted">
          {props.back.map((step, index) => (
            <span key={step.to}>
              {index > 0 && " / "}
              <Link to={step.to} className="inline-block py-1 font-semibold">
                {step.text}
              </Link>
            </span>
          ))}
        </div>
      )}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-3xl/tight font-bold outline-none" tabIndex={-1} ref={props.focus ? focusOnce : undefined}>{props.title}</h1>
        {props.action}
      </div>
      {props.children && <div className="max-w-[44em] text-[17px] leading-normal text-soft">{props.children}</div>}
    </header>
  );
}

export function Section({ title, action, children }: { title: string; action?: ReactNode; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-3.5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-xl font-bold">{title}</h2>
        {action}
      </div>
      {children}
    </section>
  );
}

export function Panel({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`rounded-[10px] border border-line bg-card p-6 ${className}`}>{children}</div>;
}

export function EvidenceTag({ number, large = false }: { number: string; large?: boolean }) {
  return (
    <span
      className={`inline-flex items-center gap-2 whitespace-nowrap rounded-md bg-label px-2.5 py-1 font-mono font-semibold text-page ${large ? "text-[22px]" : "text-base"}`}
    >
      <span className="size-2 rounded-full bg-page" />
      {number}
    </span>
  );
}

const TAG_LOOKS: Record<string, string> = {
  Open: "bg-info text-info-ink",
  Approved: "bg-good text-good-ink",
  Active: "bg-good text-good-ink",
  "In review": "bg-wait text-wait-ink",
  Returned: "bg-wait text-wait-ink",
};

export function StatusTag({ children }: { children: string }) {
  const look = TAG_LOOKS[children] ?? "bg-off text-soft";
  return <span className={`inline-block whitespace-nowrap rounded-md px-2.5 py-1 text-sm font-semibold ${look}`}>{children}</span>;
}

const PRIORITY_LOOKS: Record<Priority, string> = {
  LOW: "bg-off text-soft",
  MEDIUM: "bg-info text-info-ink",
  HIGH: "bg-wait text-wait-ink",
  CRITICAL: "bg-bad text-page",
};

/** The word is always shown, so the priority never depends on colour alone. */
export function PriorityTag({ priority }: { priority: Priority }) {
  return <span className={`inline-block whitespace-nowrap rounded-md px-2.5 py-1 text-sm font-semibold ${PRIORITY_LOOKS[priority]}`}>{PRIORITIES[priority]}</span>;
}

/** A tick or a cross with words, so that the meaning never depends on colour alone. */
export function Check({ ok, children }: { ok: boolean; children: ReactNode }) {
  return (
    <span className={`flex items-start gap-2.5 ${ok ? "" : "font-semibold text-bad"}`}>
      <svg width="18" height="18" viewBox="0 0 18 18" role="img" aria-label={ok ? "Yes:" : "No:"} className={`mt-1 flex-none ${ok ? "text-good-ink" : "text-bad"}`}>
        <path d={ok ? "M3 9.5L7 13.5L15 4.5" : "M4 4L14 14M14 4L4 14"} fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      <span>{children}</span>
    </span>
  );
}

export function Message({ look, children }: { look: "good" | "wait"; children: ReactNode }) {
  const colours = look === "good" ? "bg-good text-good-ink" : "bg-wait text-wait-ink";
  return (
    <div role="status" className={`rounded-lg p-4 text-[17px] font-semibold leading-snug [&_a]:text-inherit ${colours}`}>
      {children}
    </div>
  );
}

export function ErrorMessage({ error }: { error: ApiError | null }) {
  if (!error) return null;
  return (
    <div role="alert" className="rounded-lg border border-bad bg-card p-4 text-bad">
      <strong>{error.message}</strong>
      <div className="mt-1 text-sm">Reference: {error.reference}</div>
    </div>
  );
}

export function Facts({ items }: { items: [string, ReactNode][] }) {
  return (
    <dl className="grid grid-cols-[repeat(auto-fit,minmax(170px,1fr))] gap-x-6 gap-y-4">
      {items.map(([name, value]) => (
        <div key={name}>
          <dt className="text-sm text-muted">{name}</dt>
          <dd className="mt-1 font-semibold leading-snug">{value}</dd>
        </div>
      ))}
    </dl>
  );
}

/** The row of steps on the case and register screens. */
export function Steps({ label, steps, current }: { label: string; steps: string[]; current: number }) {
  const look = (index: number) =>
    index === current ? "bg-teal text-page" : index < current ? "bg-info text-info-ink" : "bg-off text-muted";
  return (
    <ol aria-label={label} className="flex flex-wrap gap-2">
      {steps.map((step, index) => (
        <li
          key={step}
          aria-current={index === current ? "step" : undefined}
          className={`flex-[1_1_110px] rounded-md px-3.5 py-2.5 text-[15px] font-semibold ${look(index)}`}
        >
          {step}
        </li>
      ))}
    </ol>
  );
}
