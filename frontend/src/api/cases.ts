import type { CaseDetail, CaseSummary, CustodyRecord, Dashboard, Exhibit, Note, Role, Paged } from "../types";
import { get, post } from "./http";

const done = () => undefined;

export const getDashboard = () => get<Dashboard>("dashboard");
/** Empty filters are left out, because the server reads a missing filter as "any". */
export function getCases(filters: Record<string, string>) {
  const chosen = Object.entries(filters).filter(([, value]) => value.trim());
  return get<Paged<CaseSummary>>(`cases?${new URLSearchParams(chosen.map(([name, value]) => [name, value.trim()]))}`);
}

export interface NewCase {
  title: string;
  authority: string;
  description: string;
  category: string;
  priority: string;
  investigators: string[];
  analysts: string[];
}
export const openCase = (fields: NewCase) => post<CaseDetail>("cases", fields).then((created) => created.id);

export const getCase = (caseId: number) => get<CaseDetail>(`cases/${caseId}`);
export const getExhibits = (caseId: number) => get<Exhibit[]>(`cases/${caseId}/exhibits`);
export const getNotes = (caseId: number) => get<Note[]>(`cases/${caseId}/notes`);
export const getCustody = (caseId: number) => get<CustodyRecord>(`cases/${caseId}/custody`);

export const addMember = (caseId: number, user: string, role: Role) =>
  post(`cases/${caseId}/members`, { user, role }).then(done);
export const addNote = (caseId: number, text: string, exhibitId: string) =>
  post(`cases/${caseId}/notes`, { text, exhibit: exhibitId || null }).then(done);
export const reopenCase = (caseId: number, reason: string) => post(`cases/${caseId}/reopen`, { reason }).then(done);
