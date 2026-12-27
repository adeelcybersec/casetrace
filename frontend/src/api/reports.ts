import type { Closing, Report, ReportChecks, ReportText } from "../types";
import { describeOutcome } from "./evidence";
import type { Store } from "./sampleData";
import { addEntry, ApiError, demoView, findCase, me, read, request, requireState, requireText } from "./store";

function findReport(store: Store, reportId: number): Report {
  const report = store.reports.find((one) => one.id === reportId);
  if (!report) throw new ApiError(404, "This page does not exist.");
  findCase(store, report.case_id);
  return report;
}

const versions = (store: Store, caseId: number) => store.reports.filter((one) => one.case_id === caseId);

export const getReports = (caseId: number) =>
  read((store): Report[] => {
    findCase(store, caseId);
    return demoView() === "empty" ? [] : versions(store, caseId);
  });

export const getReport = (reportId: number) =>
  read((store): Report & { checks: ReportChecks } => {
    const report = findReport(store, reportId);
    const wrote = versions(store, report.case_id).some((one) => one.author.id === me(store).id);
    const checks = { custody_unchanged: demoView() !== "changed", hashes_match: true, not_author: !wrote };
    return { ...report, checks };
  });

export const startVersion = (caseId: number) =>
  request((store) => {
    requireState(findCase(store, caseId, ["LEAD", "INVESTIGATOR"]), "OPEN");
    const last = versions(store, caseId).at(-1);
    if (last?.state === "DRAFT") throw new ApiError(409, "There is already an unfinished version.");
    const empty: ReportText = { summary: "", method: "", limits: "", findings: [{ text: "", exhibit_id: "" }] };
    store.reports.push({
      ...(last ?? empty),
      id: store.reports.length + 1,
      case_id: caseId,
      version: (last?.version ?? 0) + 1,
      author: me(store),
      state: "DRAFT",
      review: null,
    });
  });

function myDraft(store: Store, reportId: number): Report {
  const report = findReport(store, reportId);
  if (report.author.id !== me(store).id) throw new ApiError(403, "Only the author can change this version.");
  if (report.state !== "DRAFT") throw new ApiError(409, "This version cannot be changed any more.");
  return report;
}

export const saveDraft = (reportId: number, text: ReportText) =>
  request((store) => {
    Object.assign(myDraft(store, reportId), text);
  });

export const sendForReview = (reportId: number) =>
  request((store) => {
    const report = myDraft(store, reportId);
    requireText(
      { summary: report.summary, method: report.method, limits: report.limits },
      { summary: "Write a summary.", method: "Write the method.", limits: "Write what was not examined." },
    );
    if (!report.findings.length || report.findings.some((finding) => !finding.text.trim())) {
      throw new ApiError(400, "Please correct the marked fields.", { finding: "Write the finding, or remove it." });
    }
    report.state = "IN_REVIEW";
    findCase(store, report.case_id).state = "IN_REVIEW";
  });

function reviewable(store: Store, reportId: number): Report {
  const report = findReport(store, reportId);
  findCase(store, report.case_id, ["REVIEWER"]);
  if (versions(store, report.case_id).some((one) => one.author.id === me(store).id)) {
    throw new ApiError(403, "You cannot review a report that you wrote.");
  }
  if (report.state !== "IN_REVIEW") throw new ApiError(409, "This version was already reviewed.");
  return report;
}

export const approveReport = (reportId: number) =>
  request((store) => {
    const report = reviewable(store, reportId);
    report.state = "APPROVED";
    report.review = { reviewer: me(store).name, decision: "APPROVED", comment: "" };
    findCase(store, report.case_id).state = "APPROVED";
    addEntry(store, report.case_id, `Report version ${report.version} approved`);
  });

export const returnReport = (reportId: number, comment: string) =>
  request((store) => {
    const report = reviewable(store, reportId);
    requireText({ comment }, { comment: "Say what should be corrected." });
    report.state = "RETURNED";
    report.review = { reviewer: me(store).name, decision: "RETURNED", comment: comment.trim() };
    findCase(store, report.case_id).state = "OPEN";
  });

function closing(store: Store, caseId: number): Closing {
  const found = findCase(store, caseId, ["LEAD"]);
  const last = versions(store, caseId).at(-1);
  const exhibits = store.exhibits.filter((one) => one.case_id === caseId);
  const approved = last?.state === "APPROVED" && ["APPROVED", "CLOSED"].includes(found.state);
  const waiting = exhibits.filter((one) => one.pending_handover);
  return {
    conditions: [
      { text: approved ? `Report version ${last.version} is approved` : "The report is not approved yet", met: approved },
      {
        text: waiting.length ? `${waiting[0].number} has a waiting handover` : "No handover is waiting",
        met: !waiting.length,
      },
      ...exhibits.map((one) => ({
        text: one.outcome ? describeOutcome(one) : `${one.number} has no outcome yet`,
        met: Boolean(one.outcome),
      })),
    ],
    fingerprint: "9D60 7DC9 B4B3 9AF7 3C96 2533 A615 8CA5",
  };
}

export const getClosing = (caseId: number) => read((store) => closing(store, caseId));

export const closeCase = (caseId: number) =>
  request((store) => {
    if (closing(store, caseId).conditions.some((one) => !one.met)) {
      throw new ApiError(409, "The case is not ready to close.");
    }
    const found = findCase(store, caseId, ["LEAD"]);
    requireState(found, "APPROVED");
    found.state = "CLOSED";
    addEntry(store, caseId, "Case closed");
  });
