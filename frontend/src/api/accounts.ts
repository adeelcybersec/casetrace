import type { Account, AuditEntry, Me, Paged, Person } from "../types";
import { ApiError, get, patch, post, send } from "./http";

const AUTH = "/_allauth/browser/v1/auth";
const MIN_PASSWORD_LENGTH = 12;

interface LoginError {
  message: string;
  param?: string;
}

/** Login belongs to django-allauth, which describes its errors in its own way. */
async function auth(method: string, address: string, data?: object): Promise<number> {
  const response = await send(method, `${AUTH}/${address}`, data);
  // 401 only means "not logged in after this step", for example because the email must be confirmed.
  if (response.ok || response.status === 401) return response.status;
  const body = (await response.json().catch(() => ({}))) as { errors?: LoginError[] };
  const errors = body.errors ?? [];
  const fields = Object.fromEntries(errors.filter((one) => one.param).map((one) => [one.param, one.message]));
  const busy = response.status === 429 ? "Too many tries. Wait a few minutes." : undefined;
  throw new ApiError(response.status, { message: busy ?? errors[0]?.message, fields });
}

export const getMe = () => get<Me>("me");
export const logout = () => auth("DELETE", "session").then(() => undefined);

export async function login(email: string, password: string): Promise<void> {
  const tryLogin = () => auth("POST", "login", { email, password });
  const status = await tryLogin().catch(async (error: ApiError) => {
    if (error.status !== 409) throw error;
    await logout(); // 409: someone is already logged in on this browser
    return tryLogin();
  });
  if (status === 401) {
    throw new ApiError(401, { message: "Confirm your email first. We sent you a link." });
  }
}

/** Google needs a real form, because the browser must leave this page. */
export async function loginWithGoogle(): Promise<void> {
  await send("GET", "/api/me"); // sets the CSRF cookie
  const form = document.createElement("form");
  form.method = "post";
  form.action = `${AUTH}/provider/redirect`;
  const values = {
    provider: "google",
    process: "login",
    callback_url: "/",
    csrfmiddlewaretoken: /csrftoken=([^;]+)/.exec(document.cookie)?.[1] ?? "",
  };
  for (const [name, value] of Object.entries(values)) {
    const input = document.createElement("input");
    Object.assign(input, { type: "hidden", name, value });
    form.append(input);
  }
  document.body.append(form);
  form.submit();
}

function requireLongPassword(password: string): void {
  if (password.length >= MIN_PASSWORD_LENGTH) return;
  const text = `Use at least ${MIN_PASSWORD_LENGTH} characters.`;
  throw new ApiError(400, { message: "Please correct the marked fields.", fields: { password: text } });
}

/** True when the person is logged in at once, because the server does not ask for the email link. */
export async function signUp(email: string, password: string): Promise<boolean> {
  requireLongPassword(password);
  return (await auth("POST", "signup", { email, password })) === 200;
}

export async function verifyEmail(key: string): Promise<void> {
  await auth("POST", "email/verify", { key });
}

export async function requestPasswordReset(email: string): Promise<void> {
  await auth("POST", "password/request", { email });
}

export async function resetPassword(key: string, password: string): Promise<void> {
  requireLongPassword(password);
  await auth("POST", "password/reset", { key, password });
}

export const giveName = (name: string) => patch<Me>("me", { name }).then(() => undefined);
export const getPeople = () => get<Person[]>("people");
export const getUsers = () => get<Account[]>("users");
export const addUser = (name: string, email: string) => post<Account>("users", { name, email });
export const updateUser = (id: string, changes: Pick<Account, "name" | "is_active">) =>
  patch<Account>(`users/${id}`, changes);

export const getAuditLog = (page: number) => get<Paged<AuditEntry>>(`audit?page=${page}`);
