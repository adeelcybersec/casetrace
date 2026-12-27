import type { Handover } from "../types";
import { findExhibit } from "./evidence";
import type { Store } from "./sampleData";
import { addEntry, ApiError, demoView, findCase, me, read, request, requireState, requireText } from "./store";

export const getHandovers = () =>
  read((store): Handover[] => {
    const myId = me(store).id;
    if (demoView() === "empty") return [];
    return store.handovers.filter((one) => one.state === "PENDING" && one.receiver.id === myId);
  });

export const sendHandover = (exhibitId: string, receiverId: string, purpose: string) =>
  request((store) => {
    const exhibit = findExhibit(store, exhibitId);
    const found = findCase(store, exhibit.case_id);
    requireState(found, "OPEN", "IN_REVIEW", "APPROVED");
    const sender = me(store);
    if (exhibit.holder.id !== sender.id) throw new ApiError(403, "Only the holder can hand over this item.");
    if (exhibit.pending_handover) throw new ApiError(409, "A handover of this item is already waiting.");
    if (exhibit.outcome) throw new ApiError(409, "This item already has an outcome.");
    requireText(
      { receiver: receiverId, purpose },
      { receiver: "Choose who will receive it.", purpose: "Enter the purpose." },
    );
    const handover: Handover = {
      id: store.handovers.length + 1,
      exhibit_id: exhibit.id,
      exhibit_number: exhibit.number,
      make_model: exhibit.make_model,
      seal_number: exhibit.seal_number,
      case_id: found.id,
      case_number: found.number,
      sender,
      receiver: found.people.find((person) => person.id === receiverId)!,
      purpose: purpose.trim(),
      state: "PENDING",
      reason: "",
      sent_at: new Date().toISOString(),
    };
    store.handovers.push(handover);
    exhibit.pending_handover = handover;
  });

function finish(store: Store, id: number, who: "sender" | "receiver", state: Handover["state"], reason = ""): Handover {
  const handover = store.handovers.find((one) => one.id === id);
  if (!handover) throw new ApiError(404, "This handover does not exist.");
  if (handover[who].id !== me(store).id) throw new ApiError(403, `Only the ${who} can do this.`);
  if (handover.state !== "PENDING") throw new ApiError(409, "This handover was already answered.");
  Object.assign(handover, { state, reason });
  findExhibit(store, handover.exhibit_id).pending_handover = null;
  return handover;
}

export const acceptHandover = (id: number) =>
  request((store): number => {
    const handover = finish(store, id, "receiver", "ACCEPTED");
    const exhibit = findExhibit(store, handover.exhibit_id);
    exhibit.holder = handover.receiver;
    exhibit.held_since = new Date().toISOString();
    const { exhibit_number: number, sender, receiver } = handover;
    return addEntry(store, handover.case_id, `${number} handed from ${sender.name} to ${receiver.name}`);
  });

export const rejectHandover = (id: number, reason: string) =>
  request((store) => {
    requireText({ reason }, { reason: "Give a reason for the rejection." });
    finish(store, id, "receiver", "REJECTED", reason.trim());
  });

export const cancelHandover = (id: number) =>
  request((store) => {
    finish(store, id, "sender", "CANCELLED");
  });
