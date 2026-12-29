import type { FormEvent } from "react";
import { useNavigate } from "react-router";
import { giveName } from "../api";
import { Button } from "../components/Button";
import { TextField } from "../components/Fields";
import { ErrorMessage } from "../components/Parts";
import { useAction } from "../components/useAction";
import { AuthFrame } from "./AuthFrame";
import { readForm, text } from "../components/formText";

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
