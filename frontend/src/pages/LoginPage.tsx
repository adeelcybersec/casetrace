import type { FormEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";
import { login, loginWithGoogle } from "../api";
import { Button } from "../components/Button";
import { TextField } from "../components/Fields";
import { Message } from "../components/Parts";
import { useAction } from "../components/useAction";
import { AuthFrame } from "./AuthFrame";
import { readForm, text } from "../components/formText";

// Off until the team has set up a Google client (docs/GOOGLE_SETUP.md). Set to true to show it again.
const GOOGLE_LOGIN_ENABLED = false;

export function LoginPage() {
  const navigate = useNavigate();
  const { run, busy, error } = useAction();
  const googleFailed = useSearchParams()[0].get("error") === "google";

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(async () => {
      await login(text(form, "email"), text(form, "password"));
      navigate("/");
    });
  }

  return (
    <AuthFrame title="Log in">
      {googleFailed && <Message look="wait">Google login did not work. Try again, or use your email.</Message>}
      {GOOGLE_LOGIN_ENABLED && (
        <>
          <Button look="plain" disabled={busy} onClick={() => run(loginWithGoogle)}>
            Continue with Google
          </Button>
          <div className="flex items-center gap-3 text-sm text-muted before:h-px before:flex-1 before:bg-line after:h-px after:flex-1 after:bg-line">
            or use your email
          </div>
        </>
      )}
      <form onSubmit={submit} className="flex flex-col gap-5" noValidate>
        <TextField name="email" label="Email" type="email" autoComplete="email" />
        <TextField name="password" label="Password" type="password" autoComplete="current-password" error={error?.message} />
        <Button type="submit" disabled={busy}>
          Log in
        </Button>
      </form>
      <p className="text-[15px] text-muted">
        <Link to="/password/reset" className="inline-block py-1">Forgot password?</Link>
      </p>
      <p className="text-[15px] text-muted">
        New here? <Link to="/signup" className="inline-block py-1">Create an account</Link>
      </p>
    </AuthFrame>
  );
}
