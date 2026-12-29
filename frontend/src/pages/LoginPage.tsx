import type { FormEvent } from "react";
import { useNavigate } from "react-router";
import { login } from "../api";
import { Button } from "../components/Button";
import { TextField } from "../components/Fields";
import { useAction } from "../components/useAction";
import { AuthFrame } from "./AuthFrame";
import { readForm, text } from "../components/formText";

export function LoginPage() {
  const navigate = useNavigate();
  const { run, busy, error } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(async () => {
      await login(text(form, "email"), text(form, "password"));
      navigate("/");
    });
  }

  return (
    <AuthFrame title="Log in">
      <form onSubmit={submit} className="flex flex-col gap-5" noValidate>
        <TextField name="email" label="Email" type="email" autoComplete="email" />
        <TextField name="password" label="Password" type="password" autoComplete="current-password" error={error?.message} />
        <Button type="submit" disabled={busy}>
          Log in
        </Button>
      </form>
      <p className="text-[15px] text-muted">
        No account, or forgot your password? Ask the site administrator.
      </p>
    </AuthFrame>
  );
}
