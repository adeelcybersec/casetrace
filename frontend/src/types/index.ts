// These types follow the interface agreement in docs/02_DESIGN.md section 8.

export type Role = "LEAD" | "INVESTIGATOR" | "REVIEWER";
export type CaseState = "DRAFT" | "OPEN" | "IN_REVIEW" | "APPROVED" | "CLOSED";
export type HandoverState = "PENDING" | "ACCEPTED" | "REJECTED" | "CANCELLED";
export type ReportState = "DRAFT" | "IN_REVIEW" | "APPROVED" | "RETURNED";
export type Outcome = "RETURNED" | "KEPT" | "DISPOSED";
export type FileKind = "PHOTO" | "UPLOADED" | "OUTSIDE";

export interface Person {
  id: string;
  name: string;
  email: string;
}

export interface Me extends Person {
  is_administrator: boolean;
  can_create_cases: boolean;
}

export interface Account extends Me {
  is_active: boolean;
  login: string;
}

export interface Member extends Person {
  role: Role;
}

export interface CaseSummary {
  id: number;
  number: string;
  title: string;
  lead: string;
  state: CaseState;
  exhibit_count: number;
  held_by_me: number;
}

export interface CaseDetail {
  id: number;
  number: string;
  title: string;
  authority: string;
  state: CaseState;
  people: Member[];
  my_role: Role;
}

export interface Note {
  id: number;
  text: string;
  exhibit_number: string | null;
  author: string;
  created_at: string;
}

export interface CustodyEntry {
  sequence: number;
  summary: string;
  actor: string;
  occurred_at: string;
  entry_hash: string;
}

export interface CustodyRecord {
  entries: CustodyEntry[];
  valid: boolean;
  broken_at: number | null;
  /** Something whose details differ from the custody entries. */
  changed_item: string | null;
}

export interface HashCheck {
  id: number;
  sha256: string;
  reason: string;
  matches: boolean;
  checked_by: string;
  checked_at: string;
}

export interface DigitalFile {
  id: string;
  number: string;
  kind: FileKind;
  name: string;
  size: number;
  sha256: string;
  tool: string;
  registered_by: string;
  hash_checks: HashCheck[];
  examination: { files: number; deleted: number; alert_count: number; examined_at: string } | null;
}

/** One file that the examiner found, in a disk image or alone. */
export interface FoundFile {
  path: string;
  size: number;
  deleted: boolean;
  created: string;
  modified: string;
  sha256: string;
  kind: string;
  disguised: boolean;
  photo: { camera?: string; taken?: string; place?: string; damaged?: string };
  rules: { rule: string; meaning: string; technique: string }[];
  report: FileReport | null;
  note: string;
}

/** What an email, a browser history, a Windows log or an Office document tells. */
export interface FileReport {
  title: string;
  facts: [string, string][];
  events: { time: string; text: string }[];
  alerts: { meaning: string; technique: string }[];
}

/** What the tools found in a file. A quick check gives only this. */
export interface QuickCheck {
  file_name: string;
  file_sha256: string;
  tools: string;
  disk_image: boolean;
  complete: boolean;
  lost_folders?: number;
  alerts: string[];
  alert_count: number;
  files: FoundFile[];
}

export interface Examinations {
  items: { id: string; name: string }[];
  cases: { id: number; name: string }[];
  files: {
    id: string;
    name: string;
    number: string;
    exhibit_id: string;
    case_id: number;
    case_number: string;
    examined: boolean;
    can_examine: boolean;
    alert_count: number;
    deleted: number;
  }[];
}

export interface FoundWords {
  path: string;
  text: string;
}

export interface Timeline {
  complete: boolean;
  lines: { time: string; clock: string; text: string; file_id: string; file: string; path: string }[];
}

export interface Indicator {
  kind: string;
  value: string;
  files: string[];
  cases: { id: number; number: string }[];
}

export interface Examination extends QuickCheck {
  file_number: string;
  exhibit_id: string;
  exhibit_number: string;
  case_id: number;
  examined_by: string;
  examined_at: string;
  result_sha256: string;
  can_recover: boolean;
}

export interface Handover {
  id: number;
  exhibit_id: string;
  exhibit_number: string;
  make_model: string;
  seal_number: string;
  case_id: number;
  case_number: string;
  sender: Person;
  receiver: Person;
  purpose: string;
  state: HandoverState;
  reason: string;
  sent_at: string;
}

export interface ExhibitFields {
  kind: string;
  make_model: string;
  serial_number: string;
  received_from: string;
  condition: string;
  seal_number: string;
  storage_place: string;
}

export interface Exhibit extends ExhibitFields {
  id: string;
  case_id: number;
  number: string;
  holder: Person;
  held_since: string;
  outcome: Outcome | null;
  outcome_note: string;
  files: DigitalFile[];
  pending_handover: Handover | null;
}

export interface Finding {
  text: string;
  exhibit_id: string;
}

export interface ReportText {
  summary: string;
  method: string;
  limits: string;
  findings: Finding[];
}

export interface Review {
  reviewer: string;
  decision: "APPROVED" | "RETURNED";
  comment: string;
}

export interface Report extends ReportText {
  id: number;
  case_id: number;
  version: number;
  author: Person;
  state: ReportState;
  review: Review | null;
}

export interface ReportChecks {
  custody_unchanged: boolean;
  hashes_match: boolean;
  not_author: boolean;
}

export interface Task {
  kind: "HANDOVER" | "RETURNED_REPORT" | "REVIEW";
  text: string;
  exhibit_number: string | null;
  case_id: number;
  case_number: string;
  since: string;
  report_id: number | null;
}

export interface Dashboard {
  tasks: Task[];
  open_cases: CaseSummary[];
}

export interface Condition {
  text: string;
  met: boolean;
}

export interface Closing {
  conditions: Condition[];
  fingerprint: string;
}
