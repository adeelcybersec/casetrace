// These types follow the interface agreement in docs/02_DESIGN.md section 8.

export type Role = "MANAGER" | "INVESTIGATOR" | "ANALYST";
export type CaseState = "DRAFT" | "OPEN" | "IN_REVIEW" | "APPROVED" | "CLOSED";
export type Category = "FRAUD" | "INTRUSION" | "DATA_THEFT" | "HARASSMENT" | "MALWARE" | "INTERNAL" | "OTHER";
export type Priority = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
export type HandoverState = "PENDING" | "ACCEPTED" | "REJECTED" | "CANCELLED";
export type ReportState = "DRAFT" | "IN_REVIEW" | "APPROVED" | "RETURNED";
export type Outcome = "RETURNED" | "KEPT" | "DISPOSED";
export type FileKind = "PHOTO" | "UPLOADED" | "OUTSIDE";

/** Another person. Their email is not sent, except to the owner of their organization. */
export interface Person {
  id: string;
  name: string;
  email?: string;
}

export type OrgRole = "OWNER" | "MANAGER" | "MEMBER";

export interface Me extends Person {
  email: string;
  is_administrator: boolean;
  can_create_cases: boolean;
  organization: { id: number; name: string } | null;
  org_role: OrgRole | null;
  email_notifications: boolean;
}

export interface OrgMember extends Person {
  role: OrgRole;
}

/** A request to join (the person asked) or an invitation (the owner asked). */
export interface JoinItem {
  id: number;
  kind: "REQUEST" | "INVITE";
  role: OrgRole | null;
  organization: string;
  name: string;
  email: string;
  message: string;
  state: string;
  created_at: string;
}

export interface Organization {
  id: number;
  name: string;
  my_role: OrgRole;
  members: OrgMember[];
  requests: JoinItem[];
  invited: JoinItem[];
}

export interface MyOrganization {
  organization: Organization | null;
  my_requests: JoinItem[];
  invitations: JoinItem[];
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
  manager: string;
  state: CaseState;
  category: Category;
  priority: Priority;
  created_at: string;
  exhibit_count: number;
  held_by_me: number;
  my_role: Role;
}

export interface CaseDetail {
  id: number;
  number: string;
  title: string;
  authority: string;
  state: CaseState;
  description: string;
  category: Category;
  priority: Priority;
  created_at: string;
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
  action: string;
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

export interface ListedExhibit extends ExhibitFields {
  id: string;
  case_id: number;
  number: string;
  holder: Person;
  outcome: Outcome | null;
  outcome_note: string;
  case_number: string;
  case_title: string;
  registered_at: string;
  file_count: number;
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

export interface AuditEntry {
  id: number;
  actor: string;
  action: string;
  summary: string;
  case_id: number | null;
  case_number: string | null;
  at: string;
}

export interface Dashboard {
  tasks: Task[];
  open_cases: CaseSummary[];
  case_count: number;
  by_state: Record<CaseState, number>;
  by_priority: Partial<Record<Priority, number>>;
  exhibit_count: number;
  held_by_me: number;
  open_task_count: number;
  late_task_count: number;
  months: string[];
  cases_per_month: number[];
  exhibits_per_month: number[];
  my_tasks: CaseTask[];
  activity: AuditEntry[];
}

export interface Condition {
  text: string;
  met: boolean;
}

export interface Closing {
  conditions: Condition[];
  fingerprint: string;
}

export type TaskStatus = "TO_DO" | "IN_PROGRESS" | "DONE";

export interface CaseTask {
  id: number;
  case_id: number;
  case_number: string;
  title: string;
  details: string;
  assignee: Person;
  priority: Priority;
  deadline: string;
  status: TaskStatus;
  method: string;
  tool: string;
  created_at: string;
  done_at: string | null;
}

export interface Notice {
  id: number;
  kind: string;
  text: string;
  link: string;
  created_at: string;
  read: boolean;
}

/** One page of a long list, as DRF's page class sends it. */
export interface Paged<T> {
  count: number;
  page: number;
  pages: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
