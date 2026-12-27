// Invented data for the prototype. Stages 3 to 7 replace it with real requests.
import type { Account, CaseState, Exhibit, Handover, Member, Note, Report } from "../types";

export interface StoredCase {
  id: number;
  number: string;
  title: string;
  authority: string;
  state: CaseState;
  people: Member[];
}

export interface StoredEntry {
  case_id: number;
  summary: string;
  actor: string;
  occurred_at: string;
  entry_hash: string;
}

export interface Store {
  my_id: string | null;
  failed_logins: number;
  accounts: Account[];
  cases: StoredCase[];
  exhibits: Exhibit[];
  handovers: Handover[];
  notes: (Note & { case_id: number })[];
  entries: StoredEntry[];
  reports: Report[];
}

export const SAMPLE_PASSWORD = "sample-password";

function at(daysAgo: number, time: string): string {
  const [hours, minutes] = time.split(":").map(Number);
  const date = new Date();
  date.setDate(date.getDate() - daysAgo);
  date.setHours(hours, minutes, 0, 0);
  return date.toISOString();
}

export function sampleHash(): string {
  return (crypto.randomUUID() + crypto.randomUUID()).replaceAll("-", "");
}

function account(name: string, login: string, extra: Partial<Account> = {}): Account {
  const email = `${name.toLowerCase()}@example.com`;
  return {
    id: name.toLowerCase(),
    name,
    email,
    login,
    is_active: true,
    is_administrator: false,
    can_create_cases: false,
    ...extra,
  };
}

const sana = account("Sana", "Email and Google", { can_create_cases: true });
const ali = account("Ali", "Email");
const bilal = account("Bilal", "Google");
const hina = account("Hina", "Email");
const kamran = account("Kamran", "Email", { is_active: false });
const omar = account("Omar", "Email", { is_administrator: true });

function member(person: Account, role: Member["role"]): Member {
  return { id: person.id, name: person.name, email: person.email, role };
}

const team = [
  member(sana, "LEAD"),
  member(ali, "INVESTIGATOR"),
  member(bilal, "INVESTIGATOR"),
  member(hina, "REVIEWER"),
];

function sampleCase(id: number, title: string, state: CaseState, authority: string): StoredCase {
  return { id, number: `CT-2026-000${id}`, title, state, authority, people: [...team] };
}

function exhibit(id: string, caseId: number, make: string, holder: Account): Exhibit {
  return {
    id,
    case_id: caseId,
    number: id.slice(-3).toUpperCase(),
    kind: "Computer",
    make_model: make,
    serial_number: `SN-${id.toUpperCase()}`,
    received_from: "Computer lab",
    condition: "Good, powered off",
    seal_number: `S-20${caseId}${id.slice(-1)}`,
    storage_place: "Locker 1",
    holder,
    held_since: at(5, "11:00"),
    outcome: null,
    outcome_note: "",
    files: [],
    pending_handover: null,
  };
}

const phone: Exhibit = {
  ...exhibit("c1-e01", 1, "Samsung Galaxy A14", ali),
  kind: "Mobile phone",
  serial_number: "R58X00SAMPLE",
  received_from: "Hostel office",
  condition: "Screen cracked, powered off",
  seal_number: "S-1042",
  storage_place: "Locker 3",
  held_since: at(1, "09:40"),
};

const phoneHandover: Handover = {
  id: 1,
  exhibit_id: phone.id,
  exhibit_number: phone.number,
  make_model: phone.make_model,
  seal_number: phone.seal_number,
  case_id: 1,
  case_number: "CT-2026-0001",
  sender: ali,
  receiver: bilal,
  purpose: "Make a copy of the phone",
  state: "PENDING",
  reason: "",
  sent_at: at(0, "10:20"),
};
phone.pending_handover = phoneHandover;

const marksDisk: Exhibit = {
  ...exhibit("c2-e01", 2, "Seagate external disk", bilal),
  kind: "Storage device",
  files: [
    {
      id: "c2-e01-f1",
      number: "E01-F1",
      kind: "OUTSIDE",
      name: "disk-image.E01",
      size: 64_000_000_000,
      sha256: "bb45888e03bab03d417d1b93ea1d30826424d265c0bb3a4e7490646befdfea4e",
      tool: "FTK Imager",
      registered_by: "Bilal",
      hash_checks: [
        {
          id: 1,
          sha256: "bb45888e03bab03d417d1b93ea1d30826424d265c0bb3a4e7490646befdfea4e",
          reason: "before examination",
          matches: true,
          checked_by: "Bilal",
          checked_at: at(3, "10:00"),
        },
      ],
    },
  ],
};

const lostLaptop = { outcome: "RETURNED" as const, outcome_note: "the library" };

function report(id: number, caseId: number, state: Report["state"], exhibitId: string): Report {
  return {
    id,
    case_id: caseId,
    version: 1,
    author: bilal,
    state,
    summary: "The item was received sealed and a copy was made for examination.",
    method: "The copy was made with FTK Imager. Its hash was recorded twice, and both values match.",
    limits: "Deleted files were not examined.",
    findings: [{ text: "One file was changed after the reported time.", exhibit_id: exhibitId }],
    review: null,
  };
}

function entry(caseId: number, summary: string, actor: string, occurredAt: string): StoredEntry {
  return { case_id: caseId, summary, actor, occurred_at: occurredAt, entry_hash: sampleHash() };
}

export function newStore(): Store {
  const store: Store = {
    my_id: null,
    failed_logins: 0,
    accounts: [sana, ali, bilal, hina, kamran, omar],
    cases: [
      sampleCase(1, "Stolen phone, hostel block B", "OPEN", "Letter SEC-114"),
      sampleCase(2, "Changed marks file", "OPEN", "Letter EX-031"),
      sampleCase(3, "Fake login page", "IN_REVIEW", "Letter IT-207"),
      sampleCase(4, "Lost laptop", "CLOSED", "Letter LIB-009"),
      sampleCase(5, "Copied exam paper", "APPROVED", "Letter EX-044"),
    ],
    exhibits: [
      phone,
      marksDisk,
      exhibit("c3-e01", 3, "Dell Latitude 5420", bilal),
      exhibit("c3-e02", 3, "HP EliteBook 840", bilal),
      exhibit("c3-e03", 3, "Kingston USB drive", ali),
      { ...exhibit("c4-e01", 4, "Lenovo ThinkPad E14", ali), ...lostLaptop },
      { ...exhibit("c4-e02", 4, "Laptop charger", ali), ...lostLaptop },
      { ...exhibit("c5-e01", 5, "Kingston USB drive", bilal), ...lostLaptop, outcome_note: "the exam office" },
    ],
    handovers: [phoneHandover],
    notes: [
      {
        id: 1,
        case_id: 2,
        text: "The marks file was changed at night.",
        exhibit_number: "E01",
        author: "Bilal",
        created_at: at(3, "15:20"),
      },
    ],
    entries: [
      entry(1, "Case opened", "Sana", at(1, "09:05")),
      entry(1, "E01 registered, seal S-1042", "Ali", at(1, "09:40")),
      entry(1, "E01 photo added", "Ali", at(1, "09:40")),
      ...[2, 3, 4, 5].flatMap((id) => [
        entry(id, "Case opened", "Sana", at(6, "09:00")),
        entry(id, "E01 registered", "Bilal", at(5, "11:00")),
      ]),
    ],
    reports: [
      {
        ...report(1, 2, "RETURNED", "c2-e01"),
        review: { reviewer: "Hina", decision: "RETURNED", comment: "Please add what was not examined." },
      },
      report(2, 3, "IN_REVIEW", "c3-e01"),
      {
        ...report(3, 5, "APPROVED", "c5-e01"),
        review: { reviewer: "Hina", decision: "APPROVED", comment: "" },
      },
    ],
  };
  // A copy, so that starting again never sees changes made to the objects above.
  return structuredClone(store);
}
