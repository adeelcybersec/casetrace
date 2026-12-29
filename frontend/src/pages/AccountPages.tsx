// The small pages that open from an emailed link, and the one that asks for a name.
import { useState, type FormEvent, type ReactNode } from "react";
import { Link, useNavigate, useParams } from "react-router";
import { giveName, requestPasswordReset, resetPassword, verifyEmail } from "../api";
import { Button } from "../components/Button";
import { TextField } from "../components/Fields";
import { ErrorMessage, Message } from "../components/Parts";
import { useAction } from "../components/useAction";
import { AuthFrame } from "./AuthFrame";
import { readForm, text } from "../components/formText";

interface OneStepProps {
  title: string;
  button: string;
  done: string;
  work: (form: FormData) => Promise<void>;
  children?: (fields: Record<string, string>) => ReactNode;
}

/** A page with one form. After it succeeds, it shows a message and a link to log in. */
function OneStepPage({ title, button, done, work, children }: OneStepProps) {
  const { run, busy, error, fields } = useAction();
  const [finished, setFinished] = useState(false);

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(async () => {
      await work(form);
      setFinished(true);
    });
  }

  return (
    <AuthFrame title={title}>
      {finished ? (
        <Message look="good">{done}</Message>
      ) : (
        <form onSubmit={submit} className="flex flex-col gap-5" noValidate>
          {children?.(fields)}
          <ErrorMessage error={error} />
          <Button type="submit" disabled={busy}>
            {button}
          </Button>
        </form>
      )}
      <Link to="/login" className="inline-block py-1">Go to log in</Link>
    </AuthFrame>
  );
}

export function VerifyEmailPage() {
  const { key = "" } = useParams();
  return (
    <OneStepPage title="Confirm your email" button="Confirm" done="Your email is confirmed." work={() => verifyEmail(key)} />
  );
}

export function PasswordForgottenPage() {
  return (
    <OneStepPage
      title="Reset your password"
      button="Send link"
      done="If this email has an account, we sent it a link."
      work={(form) => requestPasswordReset(text(form, "email"))}
    >
      {(fields) => <TextField name="email" label="Email" type="email" error={fields.email} />}
    </OneStepPage>
  );
}

export function PasswordResetPage() {
  const { key = "" } = useParams();
  return (
    <OneStepPage
      title="Choose a new password"
      button="Save password"
      done="Your new password is saved."
      work={(form) => resetPassword(key, text(form, "password"))}
    >
      {(fields) => (
        <TextField name="password" label="New password, at least 12 characters" type="password" error={fields.password} />
      )}
    </OneStepPage>
  );
}

export function NamePage() {
  const navigate = useNavigate();
  const { run, busy, error, fields } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    const form = readForm(event);
    void run(async () => {
      await giveName(text(form, "name"));
      navigate("/");
    });
  }

  return (
    <AuthFrame title="What is your name?">
      <p className="text-soft">Custody records keep your name for ever, so write it as your team knows it.</p>
      <form onSubmit={submit} className="flex flex-col gap-5" noValidate>
        <TextField name="name" label="Name" autoComplete="name" error={fields.name} />
        <ErrorMessage error={error} />
        <Button type="submit" disabled={busy}>
          Save name
        </Button>
      </form>
    </AuthFrame>
  );
}
