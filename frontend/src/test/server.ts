// A pretend server for the tests. Each test says what the server answers.
import { vi } from "vitest";
import type { CaseDetail, Exhibit, Handover, Me, Person, Report, ReportChecks } from "../types";

type Answer = object | ((data: Record<string, unknown>) => object);
export interface Reply {
  status: number;
  body: object;
}
export const refuse = (status: number, message: string, fields = {}): Reply => ({
  status,
  body: { message, reference: "ABC123", fields },
});
const isReply = (value: object): value is Reply => "status" in value && "body" in value;

/** Keys look like "GET /api/me". An address that a test did not expect answers 404. */
export function serve(answers: Record<string, Answer>) {
  const calls: string[] = [];
  const fetchFake = vi.fn(async (address: string, options: RequestInit = {}) => {
    const key = `${options.method ?? "GET"} ${address.split("?")[0]}`;
    calls.push(key);
    const data = typeof options.body === "string" ? JSON.parse(options.body) : {};
    const answer = answers[key] ?? refuse(404, "This page does not exist.");
    const result = typeof answer === "function" ? await answer(data) : answer;
    const { status, body } = isReply(result) ? result : { status: 200, body: result };
    return new Response(JSON.stringify(body), { status });
  });
  vi.stubGlobal("fetch", fetchFake);
  return calls;
}

export const ali: Person = { id: "ali", name: "Ali", email: "ali@example.com" };
export const bilal: Person = { id: "bilal", name: "Bilal", email: "bilal@example.com" };
export const hina: Person = { id: "hina", name: "Hina", email: "hina@example.com" };
export const me = (person: Person): Me => ({ ...person, is_administrator: false, can_create_cases: false });

export const phoneCase = (changes: Partial<CaseDetail> = {}): CaseDetail => ({
  id: 1,
  number: "CT-2026-0001",
  title: "Stolen phone",
  authority: "Letter 12",
  state: "OPEN",
  people: [
    { ...ali, role: "INVESTIGATOR" },
    { ...bilal, role: "INVESTIGATOR" },
    { ...hina, role: "REVIEWER" },
  ],
  my_role: "INVESTIGATOR",
  ...changes,
});

export const phone = (changes: Partial<Exhibit> = {}): Exhibit => ({
  id: "e1",
  case_id: 1,
  number: "E01",
  kind: "Mobile phone",
  make_model: "Samsung Galaxy A14",
  serial_number: "R58X00SAMPLE",
  received_from: "Hostel office",
  condition: "Screen cracked",
  seal_number: "S-1042",
  storage_place: "Locker 3",
  holder: ali,
  held_since: "2026-12-01T09:40:00Z",
  outcome: null,
  outcome_note: "",
  files: [],
  pending_handover: null,
  ...changes,
});

export const handover: Handover = {
  id: 7,
  exhibit_id: "e1",
  exhibit_number: "E01",
  make_model: "Samsung Galaxy A14",
  seal_number: "S-1042",
  case_id: 1,
  case_number: "CT-2026-0001",
  sender: ali,
  receiver: bilal,
  purpose: "Make a copy",
  state: "PENDING",
  reason: "",
  sent_at: "2026-12-01T10:20:00Z",
};

export const report = (checks: Partial<ReportChecks> = {}): Report & { checks: ReportChecks } => ({
  id: 3,
  case_id: 1,
  version: 1,
  author: bilal,
  state: "IN_REVIEW",
  summary: "Summary",
  method: "Method",
  limits: "Limits",
  findings: [{ text: "One photo is new.", exhibit_id: "e1" }],
  review: null,
  checks: { custody_unchanged: true, hashes_match: true, not_author: true, ...checks },
});
