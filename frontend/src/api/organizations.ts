import type { Me, MyOrganization, OrgMember, OrgRole } from "../types";
import { get, patch, post } from "./http";

const done = () => undefined;

export const getMyOrganization = () => get<MyOrganization>("organization");
export const makeOrganization = (name: string) => post("organization", { name }).then(done);
export const getOrganizations = () => get<{ id: number; name: string }[]>("organizations");
export const askToJoin = (organizationId: number, message: string) =>
  post(`organizations/${organizationId}/join`, { message }).then(done);
export const acceptRequest = (requestId: number, role: OrgRole) => post(`join-requests/${requestId}/accept`, { role }).then(done);
export const refuseRequest = (requestId: number) => post(`join-requests/${requestId}/refuse`).then(done);
export const invitePerson = (email: string, role: OrgRole) => post("organization/invitations", { email, role }).then(done);
export const answerInvitation = (invitationId: number, accept: boolean) =>
  post(`invitations/${invitationId}/${accept ? "accept" : "decline"}`).then(done);
export const changeOrgRole = (userId: string, role: OrgRole) => patch<OrgMember>(`organization/members/${userId}`, { role });
export const setEmailNotifications = (allowed: boolean) => patch<Me>("me/settings", { email_notifications: allowed });
