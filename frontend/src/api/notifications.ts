import type { Notice, Paged } from "../types";
import { get, post } from "./http";

export const getNotifications = (page = 1, size = 20, unreadOnly = false) =>
  get<Paged<Notice> & { unread: number }>(`notifications?page=${page}&size=${size}${unreadOnly ? "&unread=true" : ""}`);
export const markNoticeRead = (noticeId: number) => post(`notifications/${noticeId}/read`).then(() => undefined);
/** No ids: every notice of mine. */
export const markNoticesRead = (ids?: number[]) => post("notifications/read", ids ? { ids } : {}).then(() => undefined);
