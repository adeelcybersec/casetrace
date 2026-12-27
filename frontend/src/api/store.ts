// The prototype's stand-in for the server. It keeps the sample data in this browser tab.
import type { CaseDetail, Me, Role } from "../types";
import { newStore, sampleHash, type Store, type StoredCase } from "./sampleData";

const KEY = "casetrace-prototype";
const DELAY_MS = import.meta.env.MODE === "test" ? 0 : 250;

export class ApiError extends Error {
  status: number;
  fields: Record<string, string>;
  reference: string;

  constructor(status: number, message: string, fields: Record<string, string> = {}) {
    super(message);
    this.status = status;
    this.fields = fields;
    this.reference = sampleHash().slice(0, 6).toUpperCase();
  }
}

export function loadStore(): Store {
  const saved = sessionStorage.getItem(KEY);
  return saved ? (JSON.parse(saved) as Store) : newStore();
}

export function resetStore(): void {
  sessionStorage.removeItem(KEY);
}

// Adding ?view=loading, ?view=empty or ?view=error to an address shows that view of the screen.
export function demoView(): string | null {
  return new URLSearchParams(window.location.search).get("view");
}

/** Run one pretend request: wait a moment, do the work, then save the sample data. */
export async function request<T>(work: (store: Store) => T): Promise<T> {
  await new Promise((done) => setTimeout(done, DELAY_MS));
  const store = loadStore();
  try {
    return structuredClone(work(store));
  } finally {
    sessionStorage.setItem(KEY, JSON.stringify(store));
  }
}

/** Like request, for reading data a screen shows first. It obeys ?view=. */
export async function read<T>(work: (store: Store) => T): Promise<T> {
  if (demoView() === "loading") return new Promise<T>(() => {});
  if (demoView() === "error") throw new ApiError(500, "Something went wrong. Please try again.");
  return request(work);
}

export function me(store: Store): Me {
  const account = store.accounts.find((one) => one.id === store.my_id);
  if (!account) throw new ApiError(401, "Please log in.");
  return account;
}

export function findCase(store: Store, caseId: number, roles?: Role[]): StoredCase & CaseDetail {
  const myId = me(store).id;
  const found = store.cases.find((one) => one.id === caseId);
  const member = found?.people.find((person) => person.id === myId);
  if (!found || !member) throw new ApiError(404, "This page does not exist.");
  if (roles && !roles.includes(member.role)) {
    throw new ApiError(403, "Your role in this case does not allow this.");
  }
  return Object.assign(found, { my_role: member.role });
}

export function requireState(found: StoredCase, ...states: StoredCase["state"][]): void {
  if (!states.includes(found.state)) {
    throw new ApiError(409, "This is not possible in the present state of the case.");
  }
}

/** Refuse empty text. The names in the result match the form fields. */
export function requireText(values: Record<string, string>, messages: Record<string, string>): void {
  const wrong = Object.entries(messages).filter(([name]) => !values[name]?.trim());
  if (wrong.length) throw new ApiError(400, "Please correct the marked fields.", Object.fromEntries(wrong));
}

export function addEntry(store: Store, caseId: number, summary: string): number {
  store.entries.push({
    case_id: caseId,
    summary,
    actor: me(store).name,
    occurred_at: new Date().toISOString(),
    entry_hash: sampleHash(),
  });
  return store.entries.filter((one) => one.case_id === caseId).length;
}
