import type { Closing, Report, ReportChecks, ReportText } from "../types";
import { get, post, put } from "./http";

const done = () => undefined;

export const getReports = (caseId: number) => get<Report[]>(`cases/${caseId}/reports`);
export const getReport = (reportId: number) => get<Report & { checks: ReportChecks }>(`reports/${reportId}`);
export const startVersion = (caseId: number) => post(`cases/${caseId}/reports`).then(done);
export const saveDraft = (reportId: number, text: ReportText) => put(`reports/${reportId}`, text).then(done);
export const sendForReview = (reportId: number) => post(`reports/${reportId}/send`).then(done);
export const approveReport = (reportId: number) => post(`reports/${reportId}/approve`).then(done);
export const returnReport = (reportId: number, comment: string) =>
  post(`reports/${reportId}/return`, { comment }).then(done);
export const getPdfLink = (reportId: number) => get<{ link: string }>(`reports/${reportId}/pdf`).then((one) => one.link);

export const getClosing = (caseId: number) => get<Closing>(`cases/${caseId}/closing`);
export const closeCase = (caseId: number) => post(`cases/${caseId}/close`).then(done);
export const exportAddress = (caseId: number) => `/api/cases/${caseId}/export`;
