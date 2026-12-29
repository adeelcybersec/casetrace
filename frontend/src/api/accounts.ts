import type { Account, AuditEntry, Me, Paged, Person } from "../types";
import { ApiError, get, patch, post, send } from "./http";

const AUTH = "/_allauth/browser/v1";

interface LoginError {
  message: string;
  param?: string;
}

/** Login belongs to django-allauth, which describes its errors in its own way. */
async function auth(method: string, address: string, data?: object): Promise<number> {
  const response = await send(method, `${AUTH}/${address}`, data);
  // 401 only means "not logged in after this step", which is right after logging out.
  if (response.ok || response.status === 401) return response.status;
  const body = (await response.json().catch(() => ({}))) as { errors?: LoginError[] };
  const errors = body.errors ?? [];
  const fields = Object.fromEntries(errors.filter((one) => one.param).map((one) => [one.param, one.message]));
  const busy = response.status === 429 ? "Too many tries. Wait a few minutes." : undefined;
  throw new ApiError(response.status, { message: busy ?? errors[0]?.message, fields });
}

export const getMe = () => get<Me>("me");
export const logout = () => auth("DELETE", "auth/session").then(() => undefined);

export async function login(email: string, password: string): Promise<void> {
  const tryLogin = () => auth("POST", "auth/login", { email, password });
  await tryLogin().catch(async (error: ApiError) => {
    if (error.status !== 409) throw error;
    await logout(); // 409: someone is already logged in on this browser
    return tryLogin();
  });
}

export async function changePassword(current: string, password: string): Promise<void> {
  await auth("POST", "account/password/change", { current_password: current, new_password: password });
}

export const giveName = (name: string) => patch<Me>("me", { name }).then(() => undefined);
export const getPeople = () => get<Person[]>("people");
export const getUsers = () => get<Account[]>("users");
export const addUser = (name: string, email: string, password: string) =>
  post<Account>("users", { name, email, password });
export const updateUser = (id: string, changes: Pick<Account, "name" | "is_active">) =>
  patch<Account>(`users/${id}`, changes);

export const getAuditLog = (page: number) => get<Paged<AuditEntry>>(`audit?page=${page}`);
