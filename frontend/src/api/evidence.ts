import type { DigitalFile, Exhibit, ExhibitFields, Outcome } from "../types";
import { sampleHash, type Store } from "./sampleData";
import { addEntry, ApiError, findCase, me, read, request, requireState, requireText } from "./store";

const MB = 1024 * 1024;
const MAX_PHOTO = 15 * MB;
const MAX_FILE = 500 * MB;

export function findExhibit(store: Store, exhibitId: string): Exhibit {
  const exhibit = store.exhibits.find((one) => one.id === exhibitId);
  if (!exhibit) throw new ApiError(404, "This page does not exist.");
  findCase(store, exhibit.case_id);
  return exhibit;
}

export const getExhibit = (exhibitId: string) => read((store): Exhibit => findExhibit(store, exhibitId));

function newFile(store: Store, exhibit: Exhibit, values: Partial<DigitalFile>): DigitalFile {
  const letter = values.kind === "PHOTO" ? "P" : "F";
  const count = exhibit.files.filter((file) => (file.kind === "PHOTO") === (letter === "P")).length;
  const file: DigitalFile = {
    id: `${exhibit.id}-${letter}${count + 1}`,
    number: `${exhibit.number}-${letter}${count + 1}`,
    kind: "UPLOADED",
    name: "",
    size: 0,
    // The prototype does not calculate a real hash. The server does this from stage 4.
    sha256: sampleHash(),
    tool: "",
    registered_by: me(store).name,
    hash_checks: [],
    ...values,
  };
  exhibit.files.push(file);
  return file;
}

function checkPhoto(photo: File | null): string | null {
  if (!photo?.size) return "Choose a photo of the item.";
  if (!["image/jpeg", "image/png"].includes(photo.type)) return "Use a JPEG or PNG photo.";
  return photo.size > MAX_PHOTO ? "The photo is larger than 15 MB." : null;
}

export const registerExhibit = (caseId: number, fields: ExhibitFields, photo: File | null) =>
  request((store): string => {
    const found = findCase(store, caseId, ["LEAD", "INVESTIGATOR"]);
    requireState(found, "OPEN");
    const wrong = checkPhoto(photo);
    if (wrong) throw new ApiError(400, "Please correct the marked fields.", { photo: wrong });
    const count = store.exhibits.filter((one) => one.case_id === caseId).length + 1;
    const number = `E${String(count).padStart(2, "0")}`;
    const exhibit: Exhibit = {
      ...fields,
      id: `c${caseId}-${number.toLowerCase()}`,
      case_id: caseId,
      number,
      holder: me(store),
      held_since: new Date().toISOString(),
      outcome: null,
      outcome_note: "",
      files: [],
      pending_handover: null,
    };
    store.exhibits.push(exhibit);
    newFile(store, exhibit, { kind: "PHOTO", name: photo!.name, size: photo!.size });
    addEntry(store, caseId, `${number} registered, seal ${fields.seal_number}`);
    addEntry(store, caseId, `${number} photo added`);
    return exhibit.id;
  });

function editableExhibit(store: Store, exhibitId: string): Exhibit {
  const exhibit = findExhibit(store, exhibitId);
  requireState(findCase(store, exhibit.case_id, ["LEAD", "INVESTIGATOR"]), "OPEN");
  return exhibit;
}

export const addFile = (exhibitId: string, upload: File | null) =>
  request((store) => {
    const exhibit = editableExhibit(store, exhibitId);
    const wrong = !upload?.name
      ? "Choose a file."
      : upload.size === 0
        ? "The file is empty."
        : upload.size > MAX_FILE
          ? "The file is larger than 500 MB. Record it as an outside file."
          : null;
    if (wrong) throw new ApiError(400, "Please correct the marked fields.", { file: wrong });
    const file = newFile(store, exhibit, { name: upload!.name, size: upload!.size });
    addEntry(store, exhibit.case_id, `${file.number} file added`);
  });

function requireHash(sha256: string): string {
  const hash = sha256.trim().toLowerCase();
  if (!/^[0-9a-f]{64}$/.test(hash)) {
    throw new ApiError(400, "Please correct the marked fields.", {
      sha256: "A SHA-256 hash has 64 characters, using 0 to 9 and a to f.",
    });
  }
  return hash;
}

export const addOutsideFile = (exhibitId: string, name: string, sizeGb: string, sha256: string, tool: string) =>
  request((store) => {
    const exhibit = editableExhibit(store, exhibitId);
    requireText({ name, tool }, { name: "Enter the file name.", tool: "Enter the tool that made the hash." });
    const size = Number(sizeGb) * 1e9;
    if (!(size > 0)) throw new ApiError(400, "Please correct the marked fields.", { size: "Enter the size in GB." });
    const file = newFile(store, exhibit, { kind: "OUTSIDE", name, size, sha256: requireHash(sha256), tool });
    addEntry(store, exhibit.case_id, `${file.number} image hash recorded`);
  });

/** A stored file is checked by the server. For an outside file, a person types the new hash. */
export const checkHash = (exhibitId: string, fileId: string, typedHash?: string, reason = "check") =>
  request((store) => {
    const exhibit = findExhibit(store, exhibitId);
    requireState(findCase(store, exhibit.case_id), "OPEN", "IN_REVIEW", "APPROVED");
    const file = exhibit.files.find((one) => one.id === fileId);
    if (!file) throw new ApiError(404, "This file does not exist.");
    const sha256 = file.kind === "OUTSIDE" ? requireHash(typedHash ?? "") : file.sha256;
    const matches = sha256 === file.sha256;
    file.hash_checks.push({
      id: file.hash_checks.length + 1,
      sha256,
      reason: reason.trim() || "check",
      matches,
      checked_by: me(store).name,
      checked_at: new Date().toISOString(),
    });
    addEntry(store, exhibit.case_id, `${file.number} hash checked, ${matches ? "it matches" : "it does not match"}`);
  });

const OUTCOME_TEXT: Record<Outcome, string> = {
  RETURNED: "returned to",
  KEPT: "kept in",
  DISPOSED: "disposed of by",
};

export const describeOutcome = (exhibit: Exhibit) =>
  exhibit.outcome ? `${exhibit.number} was ${OUTCOME_TEXT[exhibit.outcome]} ${exhibit.outcome_note}` : "";

export const recordOutcome = (exhibitId: string, outcome: Outcome, note: string) =>
  request((store) => {
    const exhibit = findExhibit(store, exhibitId);
    requireState(findCase(store, exhibit.case_id), "OPEN", "IN_REVIEW", "APPROVED");
    if (exhibit.holder.id !== me(store).id) throw new ApiError(403, "Only the holder can record the outcome.");
    if (exhibit.pending_handover) throw new ApiError(409, "A handover of this item is still waiting.");
    if (exhibit.outcome) throw new ApiError(409, "This item already has an outcome.");
    requireText({ note }, { note: "Say where the item went, or how it was disposed of." });
    Object.assign(exhibit, { outcome, outcome_note: note.trim() });
    addEntry(store, exhibit.case_id, describeOutcome(exhibit));
  });
