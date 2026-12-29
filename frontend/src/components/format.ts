import type { CaseState, Category, OrgRole, Priority, ReportState, Role, TaskStatus } from "../types";

export const CASE_STATES: Record<CaseState, string> = {
  DRAFT: "Draft",
  OPEN: "Open",
  IN_REVIEW: "In review",
  APPROVED: "Approved",
  CLOSED: "Closed",
};

export const REPORT_STATES: Record<ReportState, string> = {
  DRAFT: "Draft",
  IN_REVIEW: "In review",
  APPROVED: "Approved",
  RETURNED: "Returned",
};

export const CATEGORIES: Record<Category, string> = {
  FRAUD: "Fraud",
  INTRUSION: "Network intrusion",
  DATA_THEFT: "Data theft",
  HARASSMENT: "Online harassment",
  MALWARE: "Malware",
  INTERNAL: "Internal misconduct",
  OTHER: "Other",
};

export const PRIORITIES: Record<Priority, string> = {
  LOW: "Low",
  MEDIUM: "Medium",
  HIGH: "High",
  CRITICAL: "Critical",
};

export const TASK_STATUSES: Record<TaskStatus, string> = {
  TO_DO: "To do",
  IN_PROGRESS: "In progress",
  DONE: "Done",
};

/** A date without a time, such as a deadline. */
export function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
}

export const ROLES: Record<Role, string> = {
  MANAGER: "Case manager",
  INVESTIGATOR: "Investigator",
  ANALYST: "Forensic analyst",
};

export function formatTime(iso: string): string {
  const date = new Date(iso);
  const time = date.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  if (date.toDateString() === new Date().toDateString()) return `Today, ${time}`;
  return `${date.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" })}, ${time}`;
}

/** A custody time must be clear years later and in another country. */
export function formatExactTime(iso: string): string {
  return new Date(iso).toLocaleString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZoneName: "short",
  });
}

/** A time from a disk, exactly as the disk stores it. We do not know its time zone. */
export function formatDiskTime(iso: string): string {
  if (!iso) return "Not known";
  return new Date(iso).toLocaleString("en-GB", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", timeZone: "UTC" });
}

export function formatSize(bytes: number): string {
  if (bytes >= 1e9) return `${Math.round(bytes / 1e9)} GB`;
  if (bytes >= 1e6) return `${Math.round(bytes / 1e6)} MB`;
  return bytes >= 1e3 ? `${Math.round(bytes / 1e3)} KB` : `${bytes} bytes`;
}

export function count(number: number, word: string): string {
  return `${number} ${word}${number === 1 ? "" : "s"}`;
}

/** The types a new item can have. The server keeps the same list. */
export const KINDS = ["Computer", "Laptop", "Mobile device", "Hard drive", "USB storage", "Memory card", "Network data", "Digital document", "Image", "Other"];

export const ORG_ROLES: Record<OrgRole, string> = {
  OWNER: "Owner",
  MANAGER: "Case manager",
  MEMBER: "Team member",
};
