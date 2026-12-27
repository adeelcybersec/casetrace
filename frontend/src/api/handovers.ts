import type { Handover } from "../types";
import { ApiError, get, post } from "./http";

const done = () => undefined;

export const getHandovers = () => get<Handover[]>("handovers");

export async function sendHandover(exhibitId: string, receiver: string, purpose: string): Promise<void> {
  if (!receiver) {
    const fields = { receiver: "Choose who will receive it." };
    throw new ApiError(400, { message: "Please correct the marked fields.", fields });
  }
  await post(`exhibits/${exhibitId}/handovers`, { receiver, purpose });
}

/** Returns the number of the new custody entry. */
export const acceptHandover = (id: number) =>
  post<Handover & { entry: number }>(`handovers/${id}/accept`).then((one) => one.entry);
export const rejectHandover = (id: number, reason: string) => post(`handovers/${id}/reject`, { reason }).then(done);
export const cancelHandover = (id: number) => post(`handovers/${id}/cancel`).then(done);
