import type { Account, Me, Person } from "../types";
import { SAMPLE_PASSWORD } from "./sampleData";
import { ApiError, demoView, me, read, request, requireText } from "./store";

const MAX_FAILED_LOGINS = 3;
const MIN_PASSWORD_LENGTH = 12;

export const getMe = () => request((store): Me => me(store));

export const login = (email: string, password: string) =>
  request((store) => {
    if (store.failed_logins >= MAX_FAILED_LOGINS) {
      throw new ApiError(400, "Too many failed tries. Wait 15 minutes, or reset your password.");
    }
    const account = store.accounts.find((one) => one.email === email.trim().toLowerCase());
    if (!account?.is_active || password !== SAMPLE_PASSWORD) {
      store.failed_logins += 1;
      throw new ApiError(
        400,
        "Email or password is wrong. After 3 failed tries, the account locks for 15 minutes.",
      );
    }
    store.failed_logins = 0;
    store.my_id = account.id;
  });

export const loginWithGoogle = () =>
  request((store) => {
    store.my_id = "bilal";
  });

export const logout = () =>
  request((store) => {
    store.my_id = null;
  });

export const signUp = (email: string, password: string) =>
  request((store) => {
    requireText({ email }, { email: "Enter your email." });
    if (password.length < MIN_PASSWORD_LENGTH) {
      throw new ApiError(400, "Please correct the marked fields.", {
        password: `Use at least ${MIN_PASSWORD_LENGTH} characters.`,
      });
    }
    const address = email.trim().toLowerCase();
    // The answer is the same for a known email, so a stranger cannot learn who has an account.
    if (store.accounts.some((one) => one.email === address)) return;
    store.accounts.push({
      id: address,
      name: "",
      email: address,
      login: "Email",
      is_active: true,
      is_administrator: false,
      can_create_cases: false,
    });
  });

export const verifyEmail = (key: string) =>
  request(() => {
    if (key === "expired") throw new ApiError(400, "This link is too old. Sign up again to get a new one.");
  });

export const requestPasswordReset = (email: string) =>
  request(() => requireText({ email }, { email: "Enter your email." }));

export const resetPassword = (password: string) =>
  request((store) => {
    if (password.length < MIN_PASSWORD_LENGTH) {
      throw new ApiError(400, "Please correct the marked fields.", {
        password: `Use at least ${MIN_PASSWORD_LENGTH} characters.`,
      });
    }
    store.failed_logins = 0;
  });

export const giveName = (name: string) =>
  request((store) => {
    requireText({ name }, { name: "Enter your name." });
    const account = me(store);
    if (account.name) throw new ApiError(409, "Your name is already saved.");
    account.name = name.trim();
  });

export const getPeople = () =>
  read((store): Person[] => store.accounts.filter((one) => one.is_active && one.name));

function requireAdministrator(account: Me): void {
  if (!account.is_administrator) throw new ApiError(403, "Only an administrator can manage accounts.");
}

export const getUsers = () =>
  read((store): Account[] => {
    requireAdministrator(me(store));
    return demoView() === "empty" ? [] : store.accounts;
  });

export const addUser = (name: string, email: string, canCreateCases: boolean) =>
  request((store) => {
    requireAdministrator(me(store));
    requireText({ name, email }, { name: "Enter a name.", email: "Enter an email." });
    const address = email.trim().toLowerCase();
    if (store.accounts.some((one) => one.email === address)) {
      throw new ApiError(400, "Please correct the marked fields.", { email: "This email already has an account." });
    }
    store.accounts.push({
      id: address,
      name: name.trim(),
      email: address,
      login: "Email",
      is_active: true,
      is_administrator: false,
      can_create_cases: canCreateCases,
    });
  });

export const updateUser = (
  id: string,
  changes: Pick<Account, "name" | "can_create_cases" | "is_active">,
) =>
  request((store) => {
    requireAdministrator(me(store));
    requireText({ name: changes.name }, { name: "Enter a name." });
    if (id === store.my_id && !changes.is_active) {
      throw new ApiError(409, "You cannot disable your own account.");
    }
    const account = store.accounts.find((one) => one.id === id);
    if (!account) throw new ApiError(404, "This account does not exist.");
    Object.assign(account, changes);
  });
