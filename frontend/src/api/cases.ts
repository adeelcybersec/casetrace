import type { CaseDetail, CaseSummary, CustodyRecord, Dashboard, Exhibit, Note, Role } from "../types";
import { get, post } from "./http";

const done = () => undefined;

export const getDashboard = () => get<Dashboard>("dashboard");
export const getCases = (search: string) => get<CaseSummary[]>(`cases?search=${encodeURIComponent(search.trim())}`);
export const openCase = (title: string, authority: string, investigators: string[], reviewers: string[]) =>
  post<CaseDetail>("cases", { title, authority, investigators, reviewers }).then((created) => created.id);

export const getCase = (caseId: number) => get<CaseDetail>(`cases/${caseId}`);
export const getExhibits = (caseId: number) => get<Exhibit[]>(`cases/${caseId}/exhibits`);
export const getNotes = (caseId: number) => get<Note[]>(`cases/${caseId}/notes`);
export const getCustody = (caseId: number) => get<CustodyRecord>(`cases/${caseId}/custody`);

export const addMember = (caseId: number, user: string, role: Role) =>
  post(`cases/${caseId}/members`, { user, role }).then(done);
export const addNote = (caseId: number, text: string, exhibitId: string) =>
  post(`cases/${caseId}/notes`, { text, exhibit: exhibitId || null }).then(done);
export const reopenCase = (caseId: number, reason: string) => post(`cases/${caseId}/reopen`, { reason }).then(done);
