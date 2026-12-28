import type { DigitalFile, Examination, Examinations, Exhibit, ExhibitFields, FoundWords, Indicator, Outcome, QuickCheck, Timeline } from "../types";
import { ApiError, formData, get, post, send } from "./http";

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

/** Examine a file that belongs to no case. The server saves nothing. */
export async function quickCheck(file: File): Promise<QuickCheck> {
  refuseLargeFile(file, "Choose a smaller file.");
  return post<QuickCheck>("quick-checks", formData({ file }));
}

export async function getSample(name: string): Promise<File> {
  const response = await send("GET", `/api/samples/${name}`);
  if (!response.ok) throw new ApiError(response.status, { message: "The sample could not be loaded." });
  return new File([await response.blob()], name);
}

export const addFile = (exhibitId: string, file: File | null) => storeFile(exhibitId, file).then(done);

/** Save a file and examine it. After the file is saved, an error must not look like a failed
 * save: the person would add the same evidence twice, and nobody can delete it. */
export async function saveAndExamine(exhibitId: string, file: File): Promise<{ id: string; problem: string }> {
  const { id } = await storeFile(exhibitId, file);
  try {
    await examineFile(id);
    return { id, problem: "" };
  } catch (reason) {
    if (!(reason instanceof ApiError)) throw reason;
    return { id, problem: reason.message };
  }
}

export const getExaminations = () => get<Examinations>("examinations");
export const makeDemo = (investigator: string) => post<{ case_id: number; complete: boolean }>("demo", { investigator });

export const addOutsideFile = (exhibitId: string, name: string, sizeGb: string, sha256: string, tool: string) => {
  const size = Math.round(Number(sizeGb) * BYTES_IN_GB) || null;
  return post(`exhibits/${exhibitId}/outside-files`, { name, size, sha256: sha256.trim(), tool }).then(done);
};

/** The server checks a stored file itself. For an outside file, a person types the new hash. */
export const checkHash = (fileId: string, sha256 = "", reason = "") =>
  post(`files/${fileId}/hash-checks`, sha256 || reason ? { sha256: sha256.trim(), reason } : {}).then(done);

export const getExamination = (fileId: string) => get<Examination>(`files/${fileId}/examination`);
export const examineFile = (fileId: string) => post<Examination>(`files/${fileId}/examination`);

export const searchFile = (fileId: string, words: string) => post<FoundWords[]>(`files/${fileId}/search`, { words });
export const getTimeline = (caseId: string) => get<Timeline>(`cases/${caseId}/timeline`);
export const getIndicators = (caseId: string) => get<Indicator[]>(`cases/${caseId}/indicators`);

/** Take one file out of the image. The server adds it to the evidence and gives it a number. */
export const recoverFile = (fileId: string, number: number) => post<DigitalFile>(`files/${fileId}/recoveries`, { number });

const OUTCOME_TEXT: Record<Outcome, string> = {
  RETURNED: "returned to",
  KEPT: "kept in",
  DISPOSED: "disposed of by",
};

export const describeOutcome = (exhibit: Exhibit) =>
  exhibit.outcome ? `${exhibit.number} was ${OUTCOME_TEXT[exhibit.outcome]} ${exhibit.outcome_note}` : "";

export const recordOutcome = (exhibitId: string, outcome: Outcome, note: string) =>
  post(`exhibits/${exhibitId}/outcome`, { outcome, note }).then(done);
