import type { FormEvent } from "react";
import { Link, useNavigate } from "react-router";
import { login, loginWithGoogle, resetStore } from "../api";
import { Button } from "../components/Button";
import { TextField } from "../components/Fields";
import { useAction } from "../components/useAction";
import { AuthFrame } from "./AuthFrame";
import { readForm, text } from "../components/formText";

function PrototypeHelp() {
  return (
    <div className="rounded-lg bg-head p-4 text-sm leading-normal text-soft">
      <strong>Prototype with invented data.</strong> Log in as sana, ali, bilal, hina or omar, followed by
      @example.com. The password is sample-password.
      <button type="button" className="block min-h-11 cursor-pointer underline" onClick={resetStore}>
        Put the sample data back
      </button>
    </div>
  );
}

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
      <Button look="plain" disabled={busy} onClick={() => run(() => loginWithGoogle().then(() => navigate("/")))}>
        Continue with Google
      </Button>
      <div className="flex items-center gap-3 text-sm text-muted before:h-px before:flex-1 before:bg-line after:h-px after:flex-1 after:bg-line">
        or use your email
      </div>
      <form onSubmit={submit} className="flex flex-col gap-5" noValidate>
        <TextField name="email" label="Email" type="email" autoComplete="email" />
        <TextField name="password" label="Password" type="password" autoComplete="current-password" error={error?.message} />
        <Button type="submit" disabled={busy}>
          Log in
        </Button>
      </form>
      <p className="text-[15px] text-muted">
        <Link to="/password/reset">Forgot password?</Link>
      </p>
      <p className="text-[15px] text-muted">
        New here? <Link to="/signup">Create an account</Link>
      </p>
      <PrototypeHelp />
    </AuthFrame>
  );
}
