import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router";
import { signUp } from "../api";
import { Button } from "../components/Button";
import { TextField } from "../components/Fields";
import { ErrorMessage, Message } from "../components/Parts";
import { useAction } from "../components/useAction";
import { AuthFrame } from "./AuthFrame";
import { readForm, text } from "../components/formText";

export function SignUpPage() {
  const { run, busy, error, fields } = useAction();
  const [sentTo, setSentTo] = useState("");
  const navigate = useNavigate();

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(async () => {
      const loggedIn = await signUp(text(form, "email"), text(form, "password"));
      if (loggedIn) navigate("/");
      else setSentTo(text(form, "email"));
    });
  }

  if (sentTo) {
    return (
      <AuthFrame title="Check your email">
        <Message look="good">We sent a link to {sentTo}. Open it to finish.</Message>
        <Link to="/login" className="inline-block py-1">Back to log in</Link>
      </AuthFrame>
    );
  }
  return (
    <AuthFrame title="Create an account">
      <form onSubmit={submit} className="flex flex-col gap-5" noValidate>
        <TextField name="email" label="Email" type="email" autoComplete="email" error={fields.email} />
        <TextField name="password" label="Password, at least 12 characters" type="password" autoComplete="new-password" error={fields.password} />
        {!Object.keys(fields).length && <ErrorMessage error={error} />}
        <Button type="submit" disabled={busy}>
          Create account
        </Button>
      </form>
      <p className="text-[15px] text-muted">
        Already have an account? <Link to="/login" className="inline-block py-1">Log in</Link>
      </p>
    </AuthFrame>
  );
}
