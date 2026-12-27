import type { CaseDetail, CaseSummary, CustodyRecord, Dashboard, Exhibit, Member, Note, Role, Task } from "../types";
import type { Store, StoredCase } from "./sampleData";
import { addEntry, ApiError, demoView, findCase, me, read, request, requireState, requireText } from "./store";

function summary(store: Store, one: StoredCase): CaseSummary {
  const exhibits = store.exhibits.filter((item) => item.case_id === one.id);
  return {
    id: one.id,
    number: one.number,
    title: one.title,
    state: one.state,
    lead: one.people.find((person) => person.role === "LEAD")?.name ?? "",
    exhibit_count: exhibits.length,
    held_by_me: exhibits.filter((item) => item.holder.id === store.my_id && !item.outcome).length,
  };
}

function myCases(store: Store): StoredCase[] {
  const myId = me(store).id;
  if (demoView() === "empty") return [];
  return store.cases.filter((one) => one.people.some((person) => person.id === myId));
}

export const getCases = (search: string) =>
  read((store): CaseSummary[] => {
    const text = search.trim().toLowerCase();
    const matches = (one: StoredCase) =>
      [one.number, one.title, ...store.exhibits.filter((item) => item.case_id === one.id).map((item) => item.serial_number)]
        .some((value) => value.toLowerCase().includes(text));
    return myCases(store).filter(matches).map((one) => summary(store, one));
  });

export const openCase = (title: string, authority: string, investigators: string[], reviewers: string[]) =>
  request((store): number => {
    const lead = me(store);
    if (!lead.can_create_cases) throw new ApiError(403, "Ask an administrator to allow you to open cases.");
    requireText(
      { title, authority },
      { title: "Enter a title.", authority: "Enter the letter or order that allows this case." },
    );
    if (investigators.some((id) => reviewers.includes(id))) {
      throw new ApiError(400, "One person cannot be both investigator and reviewer in a case.");
    }
    const pick = (ids: string[], role: Role): Member[] =>
      store.accounts.filter((one) => ids.includes(one.id)).map(({ id, name, email }) => ({ id, name, email, role }));
    const id = Math.max(...store.cases.map((one) => one.id)) + 1;
    store.cases.push({
      id,
      number: `CT-2026-${String(id).padStart(4, "0")}`,
      title: title.trim(),
      authority: authority.trim(),
      state: investigators.length ? "OPEN" : "DRAFT",
      people: [...pick([lead.id], "LEAD"), ...pick(investigators, "INVESTIGATOR"), ...pick(reviewers, "REVIEWER")],
    });
    addEntry(store, id, "Case opened");
    return id;
  });

export const getCase = (caseId: number) => read((store): CaseDetail => findCase(store, caseId));

export const getExhibits = (caseId: number) =>
  read((store): Exhibit[] => {
    findCase(store, caseId);
    return demoView() === "empty" ? [] : store.exhibits.filter((item) => item.case_id === caseId);
  });

export const getNotes = (caseId: number) =>
  read((store): Note[] => {
    findCase(store, caseId);
    return demoView() === "empty" ? [] : store.notes.filter((note) => note.case_id === caseId);
  });

export const getCustody = (caseId: number) =>
  read((store): CustodyRecord => {
    findCase(store, caseId);
    const entries = store.entries
      .filter((one) => one.case_id === caseId)
      .map((one, index) => ({ ...one, sequence: index + 1 }));
    // ?view=changed shows how a changed record looks.
    const changed = demoView() === "changed";
    return { entries, valid: !changed, broken_at: changed ? 2 : null };
  });

export const addMember = (caseId: number, userId: string, role: Role) =>
  request((store) => {
    const found = findCase(store, caseId, ["LEAD"]);
    requireState(found, "DRAFT", "OPEN", "IN_REVIEW", "APPROVED");
    requireText({ user: userId }, { user: "Choose a person." });
    if (found.people.some((person) => person.id === userId)) {
      throw new ApiError(409, "This person already has a role in the case.");
    }
    const { id, name, email } = store.accounts.find((one) => one.id === userId)!;
    found.people.push({ id, name, email, role });
    if (role === "INVESTIGATOR" && found.state === "DRAFT") found.state = "OPEN";
    addEntry(store, caseId, `${name} added to the case`);
  });

export const addNote = (caseId: number, text: string, exhibitNumber: string) =>
  request((store) => {
    requireState(findCase(store, caseId, ["LEAD", "INVESTIGATOR"]), "OPEN");
    requireText({ text }, { text: "Write the note first." });
    store.notes.push({
      id: store.notes.length + 1,
      case_id: caseId,
      text: text.trim(),
      exhibit_number: exhibitNumber || null,
      author: me(store).name,
      created_at: new Date().toISOString(),
    });
  });

export const reopenCase = (caseId: number, reason: string) =>
  request((store) => {
    const found = findCase(store, caseId, ["LEAD"]);
    requireState(found, "APPROVED", "CLOSED");
    requireText({ reason }, { reason: "Give a reason for reopening the case." });
    found.state = "OPEN";
    addEntry(store, caseId, `Case reopened: ${reason.trim()}`);
  });

function reportTasks(store: Store, one: StoredCase): Task[] {
  const mine = me(store);
  const last = store.reports.filter((report) => report.case_id === one.id).at(-1);
  const since = store.entries.filter((item) => item.case_id === one.id).at(-1)!.occurred_at;
  const base = { exhibit_number: null, case_id: one.id, case_number: one.number, since };
  const isReviewer = one.people.some((person) => person.id === mine.id && person.role === "REVIEWER");
  if (last?.state === "RETURNED" && last.author.id === mine.id) {
    const text = `Correct the report returned by ${last.review?.reviewer}`;
    return [{ ...base, kind: "RETURNED_REPORT", text, report_id: last.id }];
  }
  if (last?.state === "IN_REVIEW" && isReviewer) {
    return [{ ...base, kind: "REVIEW", text: `Review the report by ${last.author.name}`, report_id: last.id }];
  }
  return [];
}

export const getDashboard = () =>
  read((store): Dashboard => {
    const cases = myCases(store);
    const handovers = store.handovers.filter((one) => one.state === "PENDING" && one.receiver.id === me(store).id);
    const received: Task[] = handovers.map((one) => ({
      kind: "HANDOVER",
      text: "Confirm that you received",
      exhibit_number: one.exhibit_number,
      case_id: one.case_id,
      case_number: one.case_number,
      since: one.sent_at,
      report_id: null,
    }));
    return {
      tasks: demoView() === "empty" ? [] : [...received, ...cases.flatMap((one) => reportTasks(store, one))],
      open_cases: cases.filter((one) => one.state !== "CLOSED").map((one) => summary(store, one)),
    };
  });
