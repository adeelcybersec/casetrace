import type { FormEvent } from "react";

/** Read a submitted form without reloading the page. */
export function readForm(event: FormEvent<HTMLFormElement>): FormData {
  event.preventDefault();
  return new FormData(event.currentTarget);
}

export const text = (form: FormData, name: string) => String(form.get(name) ?? "");
export const texts = (form: FormData, name: string) => form.getAll(name).map(String);
export const file = (form: FormData, name: string) => form.get(name) as File | null;
