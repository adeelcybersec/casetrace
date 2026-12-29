import type { DigitalFile, Exhibit, ExhibitFields, ListedExhibit, Outcome, Paged } from "../types";
import { ApiError, formData, get, post } from "./http";

const MAX_FILE = 500 * 1024 * 1024;
const BYTES_IN_GB = 1e9;
const done = () => undefined;

export const getExhibit = (exhibitId: string) => get<Exhibit>(`exhibits/${exhibitId}`);
export const getFileLink = (fileId: string) => get<{ link: string }>(`files/${fileId}/link`).then((one) => one.link);

export const registerExhibit = (caseId: number, fields: ExhibitFields, photo: File | null) =>
  post<Exhibit>(`cases/${caseId}/exhibits`, formData({ ...fields, photo })).then((exhibit) => exhibit.id);

/** The server checks the size too. Checking here first saves a long upload. */
function refuseLargeFile(file: File | null, advice: string) {
  if (!file || file.size <= MAX_FILE) return;
  const text = `The file is larger than 500 MB. ${advice}`;
  throw new ApiError(400, { message: "Please correct the marked fields.", fields: { file: text } });
}

async function storeFile(exhibitId: string, file: File | null): Promise<DigitalFile> {
  refuseLargeFile(file, "Record it as an outside file.");
  return post<DigitalFile>(`exhibits/${exhibitId}/files`, formData({ file }));
}

export const addFile = (exhibitId: string, file: File | null) => storeFile(exhibitId, file).then(done);

export const addOutsideFile = (exhibitId: string, name: string, sizeGb: string, sha256: string, tool: string) => {
  const size = Math.round(Number(sizeGb) * BYTES_IN_GB) || null;
  return post(`exhibits/${exhibitId}/outside-files`, { name, size, sha256: sha256.trim(), tool }).then(done);
};

/** The server checks a stored file itself. For an outside file, a person types the new hash. */
export const checkHash = (fileId: string, sha256 = "", reason = "") =>
  post(`files/${fileId}/hash-checks`, sha256 || reason ? { sha256: sha256.trim(), reason } : {}).then(done);

const OUTCOME_TEXT: Record<Outcome, string> = {
  RETURNED: "returned to",
  KEPT: "kept in",
  DISPOSED: "disposed of by",
};

export const describeOutcome = (exhibit: Pick<Exhibit, "number" | "outcome" | "outcome_note">) =>
  exhibit.outcome ? `${exhibit.number} was ${OUTCOME_TEXT[exhibit.outcome]} ${exhibit.outcome_note}` : "";

export const recordOutcome = (exhibitId: string, outcome: Outcome, note: string) =>
  post(`exhibits/${exhibitId}/outcome`, { outcome, note }).then(done);

export function getEvidence(filters: Record<string, string>) {
  const chosen = Object.entries(filters).filter(([, value]) => value.trim());
  return get<Paged<ListedExhibit>>(`evidence?${new URLSearchParams(chosen.map(([name, value]) => [name, value.trim()]))}`);
}
