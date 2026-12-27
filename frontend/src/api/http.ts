// Every request to the server goes through this file.

const CSRF_COOKIE = /(?:^|; )csrftoken=([^;]+)/;
const NO_CONNECTION = "The server cannot be reached. Check your connection and try again.";

interface ErrorBody {
  message?: string;
  reference?: string;
  fields?: Record<string, string>;
}

export class ApiError extends Error {
  status: number;
  fields: Record<string, string>;
  reference: string;

  constructor(status: number, body: ErrorBody) {
    super(body.message ?? "Something went wrong. Please try again.");
    this.status = status;
    this.fields = body.fields ?? {};
    this.reference = body.reference ?? "none";
  }
}

const csrfToken = () => CSRF_COOKIE.exec(document.cookie)?.[1] ?? "";

/** Send one request. The browser adds the login cookie, and we add the CSRF token. */
export async function send(method: string, address: string, data?: object): Promise<Response> {
  if (method !== "GET" && !csrfToken()) await send("GET", "/api/me"); // this answer sets the cookie
  const headers: Record<string, string> = method === "GET" ? {} : { "X-CSRFToken": csrfToken() };
  let body: BodyInit | undefined;
  if (data instanceof FormData) body = data;
  else if (data) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(data);
  }
  try {
    return await fetch(address, { method, headers, body });
  } catch {
    throw new ApiError(0, { message: NO_CONNECTION });
  }
}

async function request<T>(method: string, address: string, data?: object): Promise<T> {
  const response = await send(method, `/api/${address}`, data);
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new ApiError(response.status, body as ErrorBody);
  return body as T;
}

export const get = <T>(address: string) => request<T>("GET", address);
export const post = <T>(address: string, data: object = {}) => request<T>("POST", address, data);
export const put = <T>(address: string, data: object) => request<T>("PUT", address, data);
export const patch = <T>(address: string, data: object) => request<T>("PATCH", address, data);

/** Make form data for an upload. An empty file field is left out. */
export function formData(values: Record<string, string | File | null>): FormData {
  const form = new FormData();
  for (const [name, value] of Object.entries(values)) {
    if (value === null || (value instanceof File && !value.name)) continue;
    form.append(name, value);
  }
  return form;
}
